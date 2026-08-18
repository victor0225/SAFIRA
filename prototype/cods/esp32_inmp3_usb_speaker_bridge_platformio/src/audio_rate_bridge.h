#pragma once

#include <stddef.h>
#include <stdint.h>

namespace safira {

inline int16_t averagePair(int16_t first, int16_t second) {
  return static_cast<int16_t>((static_cast<int32_t>(first) + second) / 2);
}

inline void downsample2x(const int16_t *input16k, int16_t *output8k, size_t outputSamples) {
  for (size_t index = 0; index < outputSamples; ++index) {
    output8k[index] = averagePair(input16k[index * 2], input16k[(index * 2) + 1]);
  }
}

inline void duplicate2x(const int16_t *input8k, int16_t *output16k, size_t inputSamples) {
  for (size_t index = 0; index < inputSamples; ++index) {
    output16k[index * 2] = input8k[index];
    output16k[(index * 2) + 1] = input8k[index];
  }
}

}  // namespace safira
