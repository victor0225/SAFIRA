#include <Arduino.h>
#include <unity.h>

#include "../../esp32_mic_serial_probe/mic_level_stats.h"

static void interleaved_channels_are_measured_separately() {
  const int16_t stereo[] = {
      100, 0,
      -100, 0,
      100, 0,
      -100, 0,
  };

  const SignalStats left = computeInterleavedChannelStats(stereo, 4, 2, 0, 50);
  const SignalStats right = computeInterleavedChannelStats(stereo, 4, 2, 1, 50);

  TEST_ASSERT_EQUAL_UINT32(200, left.peak_to_peak);
  TEST_ASSERT_EQUAL_UINT32(100, left.rms);
  TEST_ASSERT_TRUE(left.active);
  TEST_ASSERT_EQUAL_UINT32(0, right.peak_to_peak);
  TEST_ASSERT_EQUAL_UINT32(0, right.rms);
  TEST_ASSERT_FALSE(right.active);
}

static void adc_stats_ignore_dc_offset_and_detect_voice_level() {
  const uint16_t quiet[] = {2048, 2050, 2047, 2049};
  const uint16_t voice[] = {1700, 2400, 1650, 2450};

  const SignalStats quietStats = computeAdcStats(quiet, 4, 100);
  const SignalStats voiceStats = computeAdcStats(voice, 4, 100);

  TEST_ASSERT_EQUAL_UINT32(3, quietStats.peak_to_peak);
  TEST_ASSERT_FALSE(quietStats.active);
  TEST_ASSERT_EQUAL_UINT32(800, voiceStats.peak_to_peak);
  TEST_ASSERT_TRUE(voiceStats.active);
}

static void rms_active_ignores_peak_to_peak_spikes() {
  SignalStats noisyIdle = {};
  noisyIdle.rms = 279;
  noisyIdle.peak_to_peak = 1535;

  SignalStats speech = {};
  speech.rms = 650;
  speech.peak_to_peak = 1700;

  TEST_ASSERT_FALSE(isRmsActive(noisyIdle, 500));
  TEST_ASSERT_TRUE(isRmsActive(speech, 500));
}

void setup() {
  delay(2000);
  UNITY_BEGIN();
  RUN_TEST(interleaved_channels_are_measured_separately);
  RUN_TEST(adc_stats_ignore_dc_offset_and_detect_voice_level);
  RUN_TEST(rms_active_ignores_peak_to_peak_spikes);
  UNITY_END();
}

void loop() {}
