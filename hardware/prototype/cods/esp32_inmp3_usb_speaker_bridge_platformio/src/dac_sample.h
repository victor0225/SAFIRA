#pragma once
#include <cstdint>

inline int32_t dacSample(int16_t pcm, bool alternate, bool keepAlive) {
  const int32_t value = static_cast<int32_t>(pcm) * 65536;
  if (!keepAlive) return value;
  // One 24-bit LSB, below PCM16 resolution; never overflow at negative full scale.
  const int32_t offset = (alternate || pcm == -32768) ? 256 : -256;
  return value + offset;
}
