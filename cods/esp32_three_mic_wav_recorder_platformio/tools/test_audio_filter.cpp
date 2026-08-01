#include <cassert>
#include <cstdlib>
#include <cstdint>

#include "../include/audio_filter.h"

static void high_pass_reduces_slow_component() {
  HighPassFilterState state = {};
  int64_t inputEnergy = 0;
  int64_t outputEnergy = 0;

  for (int i = 0; i < 160; ++i) {
    const int16_t sample = static_cast<int16_t>(1000 + (i * 2));
    const int16_t filtered = highPassSampleQ15(&state, sample, VOICE_HIGHPASS_ALPHA_Q15);
    inputEnergy += std::abs(sample);
    outputEnergy += std::abs(filtered);
  }

  assert(outputEnergy < inputEnergy / 4);
}

static void high_pass_keeps_fast_changes() {
  HighPassFilterState state = {};
  int16_t maxOutput = 0;

  for (int i = 0; i < 32; ++i) {
    const int16_t sample = (i % 2 == 0) ? 1000 : -1000;
    const int16_t filtered = highPassSampleQ15(&state, sample, VOICE_HIGHPASS_ALPHA_Q15);
    if (std::abs(filtered) > maxOutput) {
      maxOutput = std::abs(filtered);
    }
  }

  assert(maxOutput > 1000);
}

int main() {
  high_pass_reduces_slow_component();
  high_pass_keeps_fast_changes();
  return 0;
}
