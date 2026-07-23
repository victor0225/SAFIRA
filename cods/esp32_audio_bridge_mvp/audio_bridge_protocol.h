#ifndef SAFIRA_AUDIO_BRIDGE_PROTOCOL_H
#define SAFIRA_AUDIO_BRIDGE_PROTOCOL_H

#include <stddef.h>
#include <stdint.h>

static constexpr uint32_t AUDIO_BRIDGE_MAGIC = 0x41534231UL; // "ASB1"
static constexpr uint8_t AUDIO_BRIDGE_VERSION = 1;
static constexpr size_t AUDIO_BRIDGE_HEADER_SIZE = 20;

enum AudioBridgeFrameKind : uint8_t {
  FRAME_KIND_MIC_TO_PI = 1,
  FRAME_KIND_PI_TO_SPK = 2,
  FRAME_KIND_STATUS = 3,
};

struct AudioBridgeFrameHeader {
  uint32_t magic;
  uint8_t version;
  uint8_t kind;
  uint16_t flags;
  uint32_t sequence;
  uint32_t sample_rate_hz;
  uint8_t channel_count;
  uint8_t bits_per_sample;
  uint16_t payload_bytes;
};

static inline void writeLe16(uint8_t *out, uint16_t value) {
  out[0] = static_cast<uint8_t>(value & 0xFF);
  out[1] = static_cast<uint8_t>((value >> 8) & 0xFF);
}

static inline void writeLe32(uint8_t *out, uint32_t value) {
  out[0] = static_cast<uint8_t>(value & 0xFF);
  out[1] = static_cast<uint8_t>((value >> 8) & 0xFF);
  out[2] = static_cast<uint8_t>((value >> 16) & 0xFF);
  out[3] = static_cast<uint8_t>((value >> 24) & 0xFF);
}

static inline uint16_t readLe16(const uint8_t *in) {
  return static_cast<uint16_t>(in[0]) |
         static_cast<uint16_t>(static_cast<uint16_t>(in[1]) << 8);
}

static inline uint32_t readLe32(const uint8_t *in) {
  return static_cast<uint32_t>(in[0]) |
         (static_cast<uint32_t>(in[1]) << 8) |
         (static_cast<uint32_t>(in[2]) << 16) |
         (static_cast<uint32_t>(in[3]) << 24);
}

static inline bool encodeAudioBridgeHeader(
    const AudioBridgeFrameHeader &header,
    uint8_t *out,
    size_t out_size) {
  if (out == nullptr || out_size < AUDIO_BRIDGE_HEADER_SIZE) {
    return false;
  }

  writeLe32(out + 0, header.magic);
  out[4] = header.version;
  out[5] = header.kind;
  writeLe16(out + 6, header.flags);
  writeLe32(out + 8, header.sequence);
  writeLe32(out + 12, header.sample_rate_hz);
  out[16] = header.channel_count;
  out[17] = header.bits_per_sample;
  writeLe16(out + 18, header.payload_bytes);
  return true;
}

static inline bool decodeAudioBridgeHeader(
    const uint8_t *in,
    size_t in_size,
    AudioBridgeFrameHeader &header) {
  if (in == nullptr || in_size < AUDIO_BRIDGE_HEADER_SIZE) {
    return false;
  }

  header.magic = readLe32(in + 0);
  header.version = in[4];
  header.kind = in[5];
  header.flags = readLe16(in + 6);
  header.sequence = readLe32(in + 8);
  header.sample_rate_hz = readLe32(in + 12);
  header.channel_count = in[16];
  header.bits_per_sample = in[17];
  header.payload_bytes = readLe16(in + 18);

  return header.magic == AUDIO_BRIDGE_MAGIC &&
         header.version == AUDIO_BRIDGE_VERSION;
}

#endif
