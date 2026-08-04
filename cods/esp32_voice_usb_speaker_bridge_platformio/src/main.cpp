#include <Arduino.h>
#include <driver/i2s.h>
#include <esp_log.h>

#ifndef I2S_COMM_FORMAT_STAND_I2S
#define I2S_COMM_FORMAT_STAND_I2S I2S_COMM_FORMAT_I2S
#endif

static constexpr uint32_t SERIAL_BAUD = 921600;
static constexpr int SAMPLE_RATE_HZ = 8000;
static constexpr size_t FRAME_SAMPLES = 80;
static constexpr int VOICE_GAIN_SHIFT = 2;

static constexpr int PIN_VOICE_ADC = 35;

static constexpr i2s_port_t I2S_SPK_PORT = I2S_NUM_1;
static constexpr int PIN_I2S_SPK_BCLK = 27;
static constexpr int PIN_I2S_SPK_WS = 14;
static constexpr int PIN_I2S_SPK_DOUT = 22;

static constexpr uint8_t MIC_MAGIC[4] = {'M', 'I', 'C', '0'};
static constexpr uint8_t SPK_MAGIC[4] = {'S', 'P', 'K', '0'};
static constexpr size_t PACKET_HEADER_BYTES = 8;
static constexpr size_t PACKET_PAYLOAD_BYTES = FRAME_SAMPLES * sizeof(int16_t);
static constexpr size_t PACKET_BYTES = PACKET_HEADER_BYTES + PACKET_PAYLOAD_BYTES;

static uint16_t voiceAdc[FRAME_SAMPLES];
static int16_t voicePcm[FRAME_SAMPLES];
static int16_t speakerPcm[FRAME_SAMPLES];
static int16_t silencePcm[FRAME_SAMPLES] = {};
static int16_t stereoOut[FRAME_SAMPLES * 2];
static uint8_t rxPacket[PACKET_BYTES];
static size_t rxLen = 0;
static uint16_t txSequence = 0;
static bool bridgeStarted = false;

static int16_t clamp16(int32_t value) {
  if (value > 32767) {
    return 32767;
  }
  if (value < -32768) {
    return -32768;
  }
  return static_cast<int16_t>(value);
}

static void failFast(const char *label, esp_err_t err) {
  if (err == ESP_OK) {
    return;
  }
  Serial.print(label);
  Serial.print(" failed: ");
  Serial.println(esp_err_to_name(err));
  while (true) {
    delay(1000);
  }
}

static void writeLe16(uint8_t *dst, uint16_t value) {
  dst[0] = static_cast<uint8_t>(value & 0xff);
  dst[1] = static_cast<uint8_t>((value >> 8) & 0xff);
}

static uint16_t readLe16(const uint8_t *src) {
  return static_cast<uint16_t>(src[0]) | (static_cast<uint16_t>(src[1]) << 8);
}

static void configureSpeakerI2s() {
  i2s_config_t config = {};
  config.mode = static_cast<i2s_mode_t>(I2S_MODE_MASTER | I2S_MODE_TX);
  config.sample_rate = SAMPLE_RATE_HZ;
  config.bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT;
  config.channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT;
  config.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  config.intr_alloc_flags = ESP_INTR_FLAG_LEVEL1;
  config.dma_buf_count = 4;
  config.dma_buf_len = FRAME_SAMPLES;
  config.use_apll = false;
  config.tx_desc_auto_clear = true;
  config.fixed_mclk = 0;

  i2s_pin_config_t pins = {};
  pins.bck_io_num = PIN_I2S_SPK_BCLK;
  pins.ws_io_num = PIN_I2S_SPK_WS;
  pins.data_out_num = PIN_I2S_SPK_DOUT;
  pins.data_in_num = I2S_PIN_NO_CHANGE;

  failFast("i2s_driver_install speaker", i2s_driver_install(I2S_SPK_PORT, &config, 0, nullptr));
  failFast("i2s_set_pin speaker", i2s_set_pin(I2S_SPK_PORT, &pins));
  failFast("i2s_zero_dma_buffer speaker", i2s_zero_dma_buffer(I2S_SPK_PORT));
}

static void readVoiceFrame() {
  uint32_t sampleDueAtUs = micros();
  uint32_t sum = 0;

  for (size_t i = 0; i < FRAME_SAMPLES; ++i) {
    while (static_cast<int32_t>(micros() - sampleDueAtUs) < 0) {
      delayMicroseconds(5);
    }
    sampleDueAtUs += 1000000UL / SAMPLE_RATE_HZ;
    voiceAdc[i] = static_cast<uint16_t>(analogRead(PIN_VOICE_ADC));
    sum += voiceAdc[i];
  }

  const int32_t mean = static_cast<int32_t>(sum / FRAME_SAMPLES);
  for (size_t i = 0; i < FRAME_SAMPLES; ++i) {
    const int32_t centered = static_cast<int32_t>(voiceAdc[i]) - mean;
    voicePcm[i] = clamp16(centered << VOICE_GAIN_SHIFT);
  }
}

static void sendVoicePacket() {
  uint8_t header[PACKET_HEADER_BYTES] = {};
  memcpy(header, MIC_MAGIC, sizeof(MIC_MAGIC));
  writeLe16(header + 4, txSequence++);
  writeLe16(header + 6, FRAME_SAMPLES);
  Serial.write(header, sizeof(header));
  Serial.write(reinterpret_cast<const uint8_t *>(voicePcm), PACKET_PAYLOAD_BYTES);
}

static void resetRxSync() {
  rxLen = 0;
}

static bool pushRxByte(uint8_t value) {
  if (rxLen < 4) {
    if (value == SPK_MAGIC[rxLen]) {
      rxPacket[rxLen++] = value;
    } else {
      rxLen = (value == SPK_MAGIC[0]) ? 1 : 0;
      if (rxLen == 1) {
        rxPacket[0] = value;
      }
    }
    return false;
  }

  rxPacket[rxLen++] = value;
  if (rxLen < PACKET_BYTES) {
    return false;
  }

  const uint16_t sampleCount = readLe16(rxPacket + 6);
  if (sampleCount != FRAME_SAMPLES) {
    resetRxSync();
    return false;
  }

  memcpy(speakerPcm, rxPacket + PACKET_HEADER_BYTES, PACKET_PAYLOAD_BYTES);
  resetRxSync();
  return true;
}

static bool readSpeakerPacket() {
  bool gotPacket = false;
  while (Serial.available() > 0) {
    const int value = Serial.read();
    if (value < 0) {
      break;
    }
    gotPacket = pushRxByte(static_cast<uint8_t>(value)) || gotPacket;
  }
  return gotPacket;
}

static void writeSpeakerFrame(const int16_t *mono) {
  for (size_t i = 0; i < FRAME_SAMPLES; ++i) {
    stereoOut[(i * 2) + 0] = mono[i];
    stereoOut[(i * 2) + 1] = mono[i];
  }

  size_t bytesWritten = 0;
  i2s_write(
      I2S_SPK_PORT,
      stereoOut,
      sizeof(stereoOut),
      &bytesWritten,
      pdMS_TO_TICKS(20));
}

void setup() {
  esp_log_level_set("*", ESP_LOG_NONE);
  Serial.begin(SERIAL_BAUD);
  delay(700);

  analogReadResolution(12);
  analogSetPinAttenuation(PIN_VOICE_ADC, ADC_11db);
  configureSpeakerI2s();

  Serial.println("SAFIRA ESP32 voice USB speaker bridge");
  Serial.println("MIC0 packets: ESP32 -> PC");
  Serial.println("SPK0 packets: PC -> ESP32 -> PCM5102A/PAM8403");
  Serial.print("I2S speaker pins: BCLK=");
  Serial.print(PIN_I2S_SPK_BCLK);
  Serial.print(" WS=");
  Serial.print(PIN_I2S_SPK_WS);
  Serial.print(" DOUT=");
  Serial.println(PIN_I2S_SPK_DOUT);
  Serial.println("Send START to begin binary audio.");
  Serial.println("READY");
}

void loop() {
  if (!bridgeStarted) {
    if (Serial.available() > 0) {
      String command = Serial.readStringUntil('\n');
      command.trim();
      if (command == "START") {
        bridgeStarted = true;
        Serial.println("STARTED");
      }
    }
    delay(10);
    return;
  }

  readVoiceFrame();
  sendVoicePacket();

  const bool gotSpeakerFrame = readSpeakerPacket();
  writeSpeakerFrame(gotSpeakerFrame ? speakerPcm : silencePcm);
}
