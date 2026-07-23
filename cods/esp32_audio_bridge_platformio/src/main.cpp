#include <Arduino.h>
#include <driver/i2s.h>
#include <driver/spi_slave.h>
#include <esp_attr.h>
#include <string.h>

#include "../../esp32_audio_bridge_mvp/audio_bridge_protocol.h"

#ifndef I2S_COMM_FORMAT_STAND_I2S
#define I2S_COMM_FORMAT_STAND_I2S I2S_COMM_FORMAT_I2S
#endif

static constexpr int SAMPLE_RATE_HZ = 16000;
static constexpr int BITS_PER_SAMPLE = 16;
static constexpr int CHANNEL_COUNT = 1;
static constexpr size_t SAMPLES_PER_FRAME = 256;
static constexpr size_t AUDIO_PAYLOAD_BYTES = SAMPLES_PER_FRAME * sizeof(int16_t);
static constexpr size_t SPI_FRAME_BYTES = AUDIO_BRIDGE_HEADER_SIZE + AUDIO_PAYLOAD_BYTES;

static constexpr i2s_port_t I2S_MIC_PORT = I2S_NUM_0;
static constexpr i2s_port_t I2S_SPK_PORT = I2S_NUM_1;

// MVP pin map. Change these if your ESP32 board wiring needs different GPIOs.
static constexpr int PIN_I2S_MIC_BCLK = 26;
static constexpr int PIN_I2S_MIC_LRCLK = 25;
static constexpr int PIN_I2S_MIC_DIN = 34;

static constexpr int PIN_I2S_SPK_BCLK = 27;
static constexpr int PIN_I2S_SPK_LRCLK = 14;
static constexpr int PIN_I2S_SPK_DOUT = 22;

static constexpr int PIN_SPI_MOSI = 23;
static constexpr int PIN_SPI_MISO = 19;
static constexpr int PIN_SPI_SCLK = 18;
static constexpr int PIN_SPI_CS = 5;
static constexpr int PIN_SPI_READY = 4;

static constexpr spi_host_device_t SPI_HOST = VSPI_HOST;

static WORD_ALIGNED_ATTR uint8_t spiTxBuffer[SPI_FRAME_BYTES];
static WORD_ALIGNED_ATTR uint8_t spiRxBuffer[SPI_FRAME_BYTES];
static int16_t micSamples[SAMPLES_PER_FRAME];
static int16_t silenceSamples[SAMPLES_PER_FRAME] = {};
static uint32_t txSequence = 0;
static uint32_t framesMoved = 0;
static uint32_t badRxFrames = 0;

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

static void configureMicI2s() {
  i2s_config_t config = {};
  config.mode = static_cast<i2s_mode_t>(I2S_MODE_MASTER | I2S_MODE_RX);
  config.sample_rate = SAMPLE_RATE_HZ;
  config.bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT;
  config.channel_format = I2S_CHANNEL_FMT_ONLY_LEFT;
  config.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  config.intr_alloc_flags = ESP_INTR_FLAG_LEVEL1;
  config.dma_buf_count = 4;
  config.dma_buf_len = SAMPLES_PER_FRAME;
  config.use_apll = false;
  config.tx_desc_auto_clear = false;
  config.fixed_mclk = 0;

  i2s_pin_config_t pins = {};
  pins.bck_io_num = PIN_I2S_MIC_BCLK;
  pins.ws_io_num = PIN_I2S_MIC_LRCLK;
  pins.data_out_num = I2S_PIN_NO_CHANGE;
  pins.data_in_num = PIN_I2S_MIC_DIN;

  failFast("i2s_driver_install mic", i2s_driver_install(I2S_MIC_PORT, &config, 0, nullptr));
  failFast("i2s_set_pin mic", i2s_set_pin(I2S_MIC_PORT, &pins));
  failFast("i2s_zero_dma_buffer mic", i2s_zero_dma_buffer(I2S_MIC_PORT));
}

static void configureSpeakerI2s() {
  i2s_config_t config = {};
  config.mode = static_cast<i2s_mode_t>(I2S_MODE_MASTER | I2S_MODE_TX);
  config.sample_rate = SAMPLE_RATE_HZ;
  config.bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT;
  config.channel_format = I2S_CHANNEL_FMT_ONLY_LEFT;
  config.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  config.intr_alloc_flags = ESP_INTR_FLAG_LEVEL1;
  config.dma_buf_count = 4;
  config.dma_buf_len = SAMPLES_PER_FRAME;
  config.use_apll = false;
  config.tx_desc_auto_clear = true;
  config.fixed_mclk = 0;

  i2s_pin_config_t pins = {};
  pins.bck_io_num = PIN_I2S_SPK_BCLK;
  pins.ws_io_num = PIN_I2S_SPK_LRCLK;
  pins.data_out_num = PIN_I2S_SPK_DOUT;
  pins.data_in_num = I2S_PIN_NO_CHANGE;

  failFast("i2s_driver_install speaker", i2s_driver_install(I2S_SPK_PORT, &config, 0, nullptr));
  failFast("i2s_set_pin speaker", i2s_set_pin(I2S_SPK_PORT, &pins));
  failFast("i2s_zero_dma_buffer speaker", i2s_zero_dma_buffer(I2S_SPK_PORT));
}

static void configureSpiSlave() {
  spi_bus_config_t busConfig = {};
  busConfig.mosi_io_num = PIN_SPI_MOSI;
  busConfig.miso_io_num = PIN_SPI_MISO;
  busConfig.sclk_io_num = PIN_SPI_SCLK;
  busConfig.quadwp_io_num = -1;
  busConfig.quadhd_io_num = -1;
  busConfig.max_transfer_sz = SPI_FRAME_BYTES;

  spi_slave_interface_config_t slaveConfig = {};
  slaveConfig.spics_io_num = PIN_SPI_CS;
  slaveConfig.flags = 0;
  slaveConfig.queue_size = 1;
  slaveConfig.mode = 0;
  slaveConfig.post_setup_cb = nullptr;
  slaveConfig.post_trans_cb = nullptr;

  pinMode(PIN_SPI_READY, OUTPUT);
  digitalWrite(PIN_SPI_READY, LOW);

  failFast("spi_slave_initialize", spi_slave_initialize(SPI_HOST, &busConfig, &slaveConfig, SPI_DMA_CH_AUTO));
}

static size_t readMicFrame() {
  size_t bytesRead = 0;
  const esp_err_t err = i2s_read(
      I2S_MIC_PORT,
      micSamples,
      AUDIO_PAYLOAD_BYTES,
      &bytesRead,
      pdMS_TO_TICKS(100));

  if (err != ESP_OK || bytesRead == 0) {
    memset(micSamples, 0, sizeof(micSamples));
    return AUDIO_PAYLOAD_BYTES;
  }

  if (bytesRead < AUDIO_PAYLOAD_BYTES) {
    memset(reinterpret_cast<uint8_t *>(micSamples) + bytesRead, 0, AUDIO_PAYLOAD_BYTES - bytesRead);
  }
  return AUDIO_PAYLOAD_BYTES;
}

static void prepareMicTxFrame(size_t payloadBytes) {
  AudioBridgeFrameHeader header = {};
  header.magic = AUDIO_BRIDGE_MAGIC;
  header.version = AUDIO_BRIDGE_VERSION;
  header.kind = FRAME_KIND_MIC_TO_PI;
  header.flags = 0;
  header.sequence = txSequence++;
  header.sample_rate_hz = SAMPLE_RATE_HZ;
  header.channel_count = CHANNEL_COUNT;
  header.bits_per_sample = BITS_PER_SAMPLE;
  header.payload_bytes = static_cast<uint16_t>(payloadBytes);

  encodeAudioBridgeHeader(header, spiTxBuffer, SPI_FRAME_BYTES);
  memcpy(spiTxBuffer + AUDIO_BRIDGE_HEADER_SIZE, micSamples, payloadBytes);
}

static void writeSpeakerFrameFromRx() {
  AudioBridgeFrameHeader header = {};
  const bool headerOk = decodeAudioBridgeHeader(spiRxBuffer, SPI_FRAME_BYTES, header);
  const bool payloadOk = header.payload_bytes <= AUDIO_PAYLOAD_BYTES;

  if (!headerOk || !payloadOk || header.kind != FRAME_KIND_PI_TO_SPK) {
    badRxFrames++;
    size_t bytesWritten = 0;
    i2s_write(I2S_SPK_PORT, silenceSamples, AUDIO_PAYLOAD_BYTES, &bytesWritten, pdMS_TO_TICKS(20));
    return;
  }

  size_t bytesWritten = 0;
  i2s_write(
      I2S_SPK_PORT,
      spiRxBuffer + AUDIO_BRIDGE_HEADER_SIZE,
      header.payload_bytes,
      &bytesWritten,
      pdMS_TO_TICKS(20));
}

static void exchangeFrameWithPi() {
  spi_slave_transaction_t transaction = {};
  transaction.length = SPI_FRAME_BYTES * 8;
  transaction.tx_buffer = spiTxBuffer;
  transaction.rx_buffer = spiRxBuffer;

  digitalWrite(PIN_SPI_READY, HIGH);
  const esp_err_t err = spi_slave_transmit(SPI_HOST, &transaction, portMAX_DELAY);
  digitalWrite(PIN_SPI_READY, LOW);

  if (err != ESP_OK) {
    badRxFrames++;
    return;
  }

  framesMoved++;
}

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println();
  Serial.println("SAFIRA ESP32 audio bridge MVP");
  Serial.println("Mode: 1ch I2S mic -> SPI -> Pi -> SPI -> I2S speaker");

  configureMicI2s();
  configureSpeakerI2s();
  configureSpiSlave();

  Serial.println("Audio bridge ready.");
}

void loop() {
  const size_t payloadBytes = readMicFrame();
  prepareMicTxFrame(payloadBytes);
  exchangeFrameWithPi();
  writeSpeakerFrameFromRx();

  if (framesMoved % 100 == 0) {
    Serial.print("frames=");
    Serial.print(framesMoved);
    Serial.print(" bad_rx=");
    Serial.println(badRxFrames);
  }
}
