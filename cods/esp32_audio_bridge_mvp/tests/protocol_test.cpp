#include "../audio_bridge_protocol.h"

#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>

static void frame_header_round_trips() {
  AudioBridgeFrameHeader header{};
  header.magic = AUDIO_BRIDGE_MAGIC;
  header.version = AUDIO_BRIDGE_VERSION;
  header.kind = FRAME_KIND_MIC_TO_PI;
  header.sequence = 42;
  header.sample_rate_hz = 16000;
  header.channel_count = 1;
  header.bits_per_sample = 16;
  header.payload_bytes = 64;

  std::array<uint8_t, AUDIO_BRIDGE_HEADER_SIZE> encoded{};
  const bool encoded_ok = encodeAudioBridgeHeader(header, encoded.data(), encoded.size());
  assert(encoded_ok);

  AudioBridgeFrameHeader decoded{};
  const bool decoded_ok = decodeAudioBridgeHeader(encoded.data(), encoded.size(), decoded);
  assert(decoded_ok);

  assert(decoded.magic == AUDIO_BRIDGE_MAGIC);
  assert(decoded.version == AUDIO_BRIDGE_VERSION);
  assert(decoded.kind == FRAME_KIND_MIC_TO_PI);
  assert(decoded.sequence == 42);
  assert(decoded.sample_rate_hz == 16000);
  assert(decoded.channel_count == 1);
  assert(decoded.bits_per_sample == 16);
  assert(decoded.payload_bytes == 64);
}

static void invalid_magic_is_rejected() {
  std::array<uint8_t, AUDIO_BRIDGE_HEADER_SIZE> encoded{};
  AudioBridgeFrameHeader decoded{};
  const bool decoded_ok = decodeAudioBridgeHeader(encoded.data(), encoded.size(), decoded);
  assert(!decoded_ok);
}

static void short_buffer_is_rejected() {
  AudioBridgeFrameHeader header{};
  std::array<uint8_t, AUDIO_BRIDGE_HEADER_SIZE - 1> encoded{};
  const bool encoded_ok = encodeAudioBridgeHeader(header, encoded.data(), encoded.size());
  assert(!encoded_ok);
}

int main() {
  frame_header_round_trips();
  invalid_magic_is_rejected();
  short_buffer_is_rejected();
  return 0;
}
