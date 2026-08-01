#ifndef SAFIRA_AUDIO_FILTER_H
#define SAFIRA_AUDIO_FILTER_H

#include <stdint.h>

static constexpr int32_t VOICE_HIGHPASS_ALPHA_Q15 = 28700; // about 180 Hz at 8 kHz.

struct HighPassFilterState {
  int32_t previous_input;
  int32_t previous_output;
  bool initialized;
};

static inline int16_t clampAudio16(int32_t sample) {
  if (sample > 32767) {
    return 32767;
  }
  if (sample < -32768) {
    return -32768;
  }
  return static_cast<int16_t>(sample);
}

static inline int16_t highPassSampleQ15(HighPassFilterState *state, int16_t input, int32_t alphaQ15) {
  if (state == nullptr) {
    return input;
  }

  if (!state->initialized) {
    state->previous_input = input;
    state->previous_output = 0;
    state->initialized = true;
    return 0;
  }

  const int32_t unscaled = state->previous_output + input - state->previous_input;
  const int32_t output = (alphaQ15 * unscaled) >> 15;
  state->previous_input = input;
  state->previous_output = output;
  return clampAudio16(output);
}

#endif
