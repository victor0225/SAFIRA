#include "../mic_level_stats.h"

#include <cassert>
#include <cstdint>

static void interleaved_channels_are_measured_separately() {
  const int16_t stereo[] = {
      100, 0,
      -100, 0,
      100, 0,
      -100, 0,
  };

  const SignalStats left = computeInterleavedChannelStats(stereo, 4, 2, 0, 50);
  const SignalStats right = computeInterleavedChannelStats(stereo, 4, 2, 1, 50);

  assert(left.peak_to_peak == 200);
  assert(left.rms == 100);
  assert(left.active);
  assert(right.peak_to_peak == 0);
  assert(right.rms == 0);
  assert(!right.active);
}

static void adc_stats_ignore_dc_offset_and_detect_voice_level() {
  const uint16_t quiet[] = {2048, 2050, 2047, 2049};
  const uint16_t voice[] = {1700, 2400, 1650, 2450};

  const SignalStats quietStats = computeAdcStats(quiet, 4, 100);
  const SignalStats voiceStats = computeAdcStats(voice, 4, 100);

  assert(quietStats.peak_to_peak == 3);
  assert(!quietStats.active);
  assert(voiceStats.peak_to_peak == 800);
  assert(voiceStats.active);
}

int main() {
  interleaved_channels_are_measured_separately();
  adc_stats_ignore_dc_offset_and_detect_voice_level();
  return 0;
}
