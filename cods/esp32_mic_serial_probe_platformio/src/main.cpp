#include <Arduino.h>
#include <driver/i2s.h>
#include <string.h>

#include "../../esp32_mic_serial_probe/mic_level_stats.h"

#ifndef I2S_COMM_FORMAT_STAND_I2S
#define I2S_COMM_FORMAT_STAND_I2S I2S_COMM_FORMAT_I2S
#endif

static constexpr int SERIAL_BAUD = 115200;
static constexpr int SAMPLE_RATE_HZ = 16000;
static constexpr size_t AMBIENT_FRAMES = 256;
static constexpr size_t AMBIENT_CHANNELS = 2;
static constexpr size_t VOICE_ADC_SAMPLES = 128;
static constexpr uint32_t REPORT_INTERVAL_MS = 200;

static constexpr i2s_port_t I2S_AMBIENT_PORT = I2S_NUM_0;

static constexpr int PIN_I2S_AMBIENT_BCLK = 26;
static constexpr int PIN_I2S_AMBIENT_LRCLK = 25;
static constexpr int PIN_I2S_AMBIENT_DIN = 34;
static constexpr int PIN_VOICE_ADC = 35;

// If L/R labels are swapped on your board, change these to 1 and 0.
static constexpr size_t AMBIENT_LEFT_CHANNEL_INDEX = 0;
static constexpr size_t AMBIENT_RIGHT_CHANNEL_INDEX = 1;

static constexpr uint32_t AMBIENT_ACTIVE_THRESHOLD = 400;
static constexpr uint32_t VOICE_STATS_THRESHOLD = 120;
static constexpr uint32_t VOICE_RMS_ACTIVE_THRESHOLD = 500;

static int32_t ambientRaw[AMBIENT_FRAMES * AMBIENT_CHANNELS];
static int16_t ambientPcm[AMBIENT_FRAMES * AMBIENT_CHANNELS];
static uint16_t voiceAdc[VOICE_ADC_SAMPLES];
static uint32_t lastReportMs = 0;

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

static int16_t scaleI2sMicSample(int32_t raw) {
  int32_t scaled = raw >> 14;
  if (scaled > 32767) {
    scaled = 32767;
  }
  if (scaled < -32768) {
    scaled = -32768;
  }
  return static_cast<int16_t>(scaled);
}

static void configureAmbientI2s() {
  i2s_config_t config = {};
  config.mode = static_cast<i2s_mode_t>(I2S_MODE_MASTER | I2S_MODE_RX);
  config.sample_rate = SAMPLE_RATE_HZ;
  config.bits_per_sample = I2S_BITS_PER_SAMPLE_32BIT;
  config.channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT;
  config.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  config.intr_alloc_flags = ESP_INTR_FLAG_LEVEL1;
  config.dma_buf_count = 4;
  config.dma_buf_len = AMBIENT_FRAMES;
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

static size_t readAmbientFrames() {
  size_t bytesRead = 0;
  const esp_err_t err = i2s_read(
      I2S_AMBIENT_PORT,
      ambientRaw,
      sizeof(ambientRaw),
      &bytesRead,
      pdMS_TO_TICKS(100));

  if (err != ESP_OK || bytesRead == 0) {
    memset(ambientPcm, 0, sizeof(ambientPcm));
    return AMBIENT_FRAMES;
  }

  const size_t samplesRead = bytesRead / sizeof(int32_t);
  const size_t framesRead = samplesRead / AMBIENT_CHANNELS;
  const size_t pcmSamples = framesRead * AMBIENT_CHANNELS;

  for (size_t i = 0; i < pcmSamples; ++i) {
    ambientPcm[i] = scaleI2sMicSample(ambientRaw[i]);
  }

  if (pcmSamples < (AMBIENT_FRAMES * AMBIENT_CHANNELS)) {
    memset(ambientPcm + pcmSamples, 0, sizeof(ambientPcm) - (pcmSamples * sizeof(int16_t)));
  }

  return framesRead;
}

static void readVoiceAdc() {
  for (size_t i = 0; i < VOICE_ADC_SAMPLES; ++i) {
    voiceAdc[i] = static_cast<uint16_t>(analogRead(PIN_VOICE_ADC));
    delayMicroseconds(100);
  }
}

static void printStats(
    const SignalStats &ambientLeft,
    const SignalStats &ambientRight,
    const SignalStats &voice,
    bool voiceActive) {
  Serial.print("ambL_rms=");
  Serial.print(ambientLeft.rms);
  Serial.print(" ambL_pp=");
  Serial.print(ambientLeft.peak_to_peak);
  Serial.print(" ambR_rms=");
  Serial.print(ambientRight.rms);
  Serial.print(" ambR_pp=");
  Serial.print(ambientRight.peak_to_peak);
  Serial.print(" voice_rms=");
  Serial.print(voice.rms);
  Serial.print(" voice_pp=");
  Serial.print(voice.peak_to_peak);
  Serial.print(" voice=");
  Serial.println(voiceActive ? 1 : 0);
}

void setup() {
  Serial.begin(SERIAL_BAUD);
  delay(500);
  Serial.println();
  Serial.println("SAFIRA ESP32 mic serial probe");
  Serial.println("Mode: INMP441 L/R + MAX9814 -> USB serial level monitor");

  analogReadResolution(12);
  analogSetPinAttenuation(PIN_VOICE_ADC, ADC_11db);
  configureAmbientI2s();

  Serial.println("Probe ready.");
  Serial.println("Columns: ambL_rms ambL_pp ambR_rms ambR_pp voice_rms voice_pp voice");
}

void loop() {
  const size_t framesRead = readAmbientFrames();
  readVoiceAdc();

  const SignalStats ambientLeft = computeInterleavedChannelStats(
      ambientPcm,
      framesRead,
      AMBIENT_CHANNELS,
      AMBIENT_LEFT_CHANNEL_INDEX,
      AMBIENT_ACTIVE_THRESHOLD);
  const SignalStats ambientRight = computeInterleavedChannelStats(
      ambientPcm,
      framesRead,
      AMBIENT_CHANNELS,
      AMBIENT_RIGHT_CHANNEL_INDEX,
      AMBIENT_ACTIVE_THRESHOLD);
  const SignalStats voice = computeAdcStats(voiceAdc, VOICE_ADC_SAMPLES, VOICE_STATS_THRESHOLD);
  const bool voiceActive = isRmsActive(voice, VOICE_RMS_ACTIVE_THRESHOLD);

  const uint32_t now = millis();
  if (now - lastReportMs >= REPORT_INTERVAL_MS) {
    lastReportMs = now;
    printStats(ambientLeft, ambientRight, voice, voiceActive);
  }
}
