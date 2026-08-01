#include <Arduino.h>
#include <driver/i2s.h>
#include <esp_log.h>
#include <freertos/FreeRTOS.h>
#include <freertos/queue.h>
#include <freertos/task.h>
#include <string.h>

#include "../include/audio_filter.h"
#include "../include/recorder_timing.h"

#ifndef I2S_COMM_FORMAT_STAND_I2S
#define I2S_COMM_FORMAT_STAND_I2S I2S_COMM_FORMAT_I2S
#endif

static constexpr int SERIAL_BAUD = 921600;
static constexpr int SAMPLE_RATE_HZ = 8000;
static constexpr uint32_t RECORD_SECONDS = 30;
static constexpr size_t FRAME_SAMPLES = 128;
static constexpr size_t AMBIENT_CHANNELS = 2;
static constexpr uint32_t TOTAL_SAMPLES = SAMPLE_RATE_HZ * RECORD_SECONDS;
static constexpr size_t PACKET_BUFFER_COUNT = 8;

static constexpr i2s_port_t I2S_AMBIENT_PORT = I2S_NUM_0;

static constexpr int PIN_I2S_AMBIENT_BCLK = 26;
static constexpr int PIN_I2S_AMBIENT_LRCLK = 25;
static constexpr int PIN_I2S_AMBIENT_DIN = 34;
static constexpr int PIN_VOICE_ADC = 35;

static constexpr size_t AMBIENT_LEFT_CHANNEL_INDEX = 0;
static constexpr size_t AMBIENT_RIGHT_CHANNEL_INDEX = 1;

struct __attribute__((packed)) PacketHeader {
  char magic[4];
  uint16_t samples_per_channel;
  uint32_t sequence;
};

struct PacketBuffer {
  size_t sample_count;
  uint32_t sequence;
  int16_t pcm[FRAME_SAMPLES * 3];
};

static int32_t ambientRaw[FRAME_SAMPLES * AMBIENT_CHANNELS];
static uint16_t voiceAdc[FRAME_SAMPLES];
static HighPassFilterState voiceHighPassState = {};
static PacketBuffer packetBuffers[PACKET_BUFFER_COUNT];
static QueueHandle_t freePacketQueue = nullptr;
static QueueHandle_t readyPacketQueue = nullptr;
static TaskHandle_t producerTaskHandle = nullptr;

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

static int16_t clamp16(int32_t sample) {
  return clampAudio16(sample);
}

static int16_t scaleI2sMicSample(int32_t raw) {
  return clamp16(raw >> 14);
}

static void waitUntilMicros(uint32_t dueAtUs) {
  while (static_cast<int32_t>(micros() - dueAtUs) < 0) {
    delayMicroseconds(5);
  }
}

static void configureAmbientI2s() {
  i2s_config_t config = {};
  config.mode = static_cast<i2s_mode_t>(I2S_MODE_MASTER | I2S_MODE_RX);
  config.sample_rate = SAMPLE_RATE_HZ;
  config.bits_per_sample = I2S_BITS_PER_SAMPLE_32BIT;
  config.channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT;
  config.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  config.intr_alloc_flags = ESP_INTR_FLAG_LEVEL1;
  config.dma_buf_count = 6;
  config.dma_buf_len = FRAME_SAMPLES;
  config.use_apll = false;
  config.tx_desc_auto_clear = false;
  config.fixed_mclk = 0;

  i2s_pin_config_t pins = {};
  pins.bck_io_num = PIN_I2S_AMBIENT_BCLK;
  pins.ws_io_num = PIN_I2S_AMBIENT_LRCLK;
  pins.data_out_num = I2S_PIN_NO_CHANGE;
  pins.data_in_num = PIN_I2S_AMBIENT_DIN;

  failFast("i2s_driver_install ambient", i2s_driver_install(I2S_AMBIENT_PORT, &config, 0, nullptr));
  failFast("i2s_set_pin ambient", i2s_set_pin(I2S_AMBIENT_PORT, &pins));
  failFast("i2s_zero_dma_buffer ambient", i2s_zero_dma_buffer(I2S_AMBIENT_PORT));
}

static size_t readAmbientFrames(size_t maxSamples) {
  size_t bytesRead = 0;
  const size_t requestedSamples = maxSamples < FRAME_SAMPLES ? maxSamples : FRAME_SAMPLES;
  const size_t requestedBytes = requestedSamples * AMBIENT_CHANNELS * sizeof(int32_t);

  const esp_err_t err = i2s_read(
      I2S_AMBIENT_PORT,
      ambientRaw,
      requestedBytes,
      &bytesRead,
      pdMS_TO_TICKS(200));

  if (err != ESP_OK || bytesRead == 0) {
    memset(ambientRaw, 0, requestedBytes);
    return requestedSamples;
  }

  const size_t samplesRead = bytesRead / sizeof(int32_t);
  const size_t framesRead = samplesRead / AMBIENT_CHANNELS;
  return framesRead == 0 ? requestedSamples : framesRead;
}

static void readVoiceSamples(PacketBuffer *packet, size_t sampleCount) {
  uint32_t sum = 0;
  const uint32_t frameStartedAtUs = micros();

  for (size_t i = 0; i < sampleCount; ++i) {
    waitUntilMicros(sampleDueAtUs(frameStartedAtUs, i, SAMPLE_RATE_HZ));
    voiceAdc[i] = static_cast<uint16_t>(analogRead(PIN_VOICE_ADC));
    sum += voiceAdc[i];
  }

  const int32_t mean = static_cast<int32_t>(sum / sampleCount);
  for (size_t i = 0; i < sampleCount; ++i) {
    const int32_t centered = static_cast<int32_t>(voiceAdc[i]) - mean;
    const int16_t boosted = clamp16(centered << 4);
    packet->pcm[(i * 3) + 2] = highPassSampleQ15(&voiceHighPassState, boosted, VOICE_HIGHPASS_ALPHA_Q15);
  }
}

static void fillAmbientSamples(PacketBuffer *packet, size_t sampleCount) {
  for (size_t i = 0; i < sampleCount; ++i) {
    packet->pcm[(i * 3) + 0] = scaleI2sMicSample(ambientRaw[(i * AMBIENT_CHANNELS) + AMBIENT_LEFT_CHANNEL_INDEX]);
    packet->pcm[(i * 3) + 1] = scaleI2sMicSample(ambientRaw[(i * AMBIENT_CHANNELS) + AMBIENT_RIGHT_CHANNEL_INDEX]);
  }
}

static void writePacket(const PacketBuffer *packet) {
  PacketHeader header = {{'S', '3', 'P', '1'}, static_cast<uint16_t>(packet->sample_count), packet->sequence};
  Serial.write(reinterpret_cast<const uint8_t *>(&header), sizeof(header));
  Serial.write(reinterpret_cast<const uint8_t *>(packet->pcm), packet->sample_count * 3 * sizeof(int16_t));
}

static void recorderProducerTask(void *) {
  uint32_t samplesProduced = 0;
  uint32_t sequence = 0;

  while (samplesProduced < TOTAL_SAMPLES) {
    PacketBuffer *packet = nullptr;
    xQueueReceive(freePacketQueue, &packet, portMAX_DELAY);

    const size_t remaining = TOTAL_SAMPLES - samplesProduced;
    const size_t sampleCount = remaining < FRAME_SAMPLES ? remaining : FRAME_SAMPLES;

    packet->sample_count = sampleCount;
    packet->sequence = sequence++;
    readVoiceSamples(packet, sampleCount);
    const size_t ambientFrames = readAmbientFrames(sampleCount);
    fillAmbientSamples(packet, ambientFrames);
    packet->sample_count = ambientFrames;

    xQueueSend(readyPacketQueue, &packet, portMAX_DELAY);
    samplesProduced += ambientFrames;
    vTaskDelay(1);
  }

  PacketBuffer *done = nullptr;
  xQueueSend(readyPacketQueue, &done, portMAX_DELAY);
  vTaskDelete(nullptr);
}

static void startProducerTask() {
  freePacketQueue = xQueueCreate(PACKET_BUFFER_COUNT, sizeof(PacketBuffer *));
  readyPacketQueue = xQueueCreate(PACKET_BUFFER_COUNT, sizeof(PacketBuffer *));
  if (freePacketQueue == nullptr || readyPacketQueue == nullptr) {
    Serial.println("queue allocation failed");
    while (true) {
      delay(1000);
    }
  }

  for (size_t i = 0; i < PACKET_BUFFER_COUNT; ++i) {
    PacketBuffer *packet = &packetBuffers[i];
    xQueueSend(freePacketQueue, &packet, portMAX_DELAY);
  }

  xTaskCreatePinnedToCore(recorderProducerTask, "recorderProducer", 4096, nullptr, 3, &producerTaskHandle, 0);
}

static void stopQueues() {
  vQueueDelete(freePacketQueue);
  vQueueDelete(readyPacketQueue);
  freePacketQueue = nullptr;
  readyPacketQueue = nullptr;
  producerTaskHandle = nullptr;
}

static void recordOnce() {
  voiceHighPassState = {};
  Serial.println("START");
  Serial.print("SAFIRA_PCM3_V1 sample_rate=");
  Serial.print(SAMPLE_RATE_HZ);
  Serial.print(" channels=3 bits=16 frames=");
  Serial.print(TOTAL_SAMPLES);
  Serial.print(" frame_samples=");
  Serial.println(FRAME_SAMPLES);

  startProducerTask();

  while (true) {
    PacketBuffer *packet = nullptr;
    xQueueReceive(readyPacketQueue, &packet, portMAX_DELAY);
    if (packet == nullptr) {
      break;
    }

    writePacket(packet);
    xQueueSend(freePacketQueue, &packet, portMAX_DELAY);
  }

  stopQueues();
  Serial.println();
  Serial.println("DONE");
}

void setup() {
  esp_log_level_set("*", ESP_LOG_NONE);
  Serial.begin(SERIAL_BAUD);
  Serial.setTimeout(100);
  delay(500);

  analogReadResolution(12);
  analogSetPinAttenuation(PIN_VOICE_ADC, ADC_11db);
  configureAmbientI2s();

  Serial.println("SAFIRA ESP32 three mic WAV recorder ready.");
  Serial.println("Send REC to stream 30 seconds of 3-channel PCM.");
}

void loop() {
  if (!Serial.available()) {
    delay(20);
    return;
  }

  const String command = Serial.readStringUntil('\n');
  if (command == "REC" || command == "REC\r") {
    recordOnce();
  }
}
