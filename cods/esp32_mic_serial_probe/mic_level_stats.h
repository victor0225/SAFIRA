#ifndef SAFIRA_MIC_LEVEL_STATS_H
#define SAFIRA_MIC_LEVEL_STATS_H

#include <stddef.h>
#include <stdint.h>

struct SignalStats {
  int32_t min;
  int32_t max;
  uint32_t peak_to_peak;
  uint32_t rms;
  bool active;
};

static inline uint32_t integerSqrt(uint64_t value) {
  uint64_t bit = 1ULL << 62;
  while (bit > value) {
    bit >>= 2;
  }

  uint64_t result = 0;
  while (bit != 0) {
    if (value >= result + bit) {
      value -= result + bit;
      result = (result >> 1) + bit;
    } else {
      result >>= 1;
    }
    bit >>= 2;
  }
  return static_cast<uint32_t>(result);
}

static inline SignalStats emptyStats() {
  SignalStats stats = {};
  stats.min = 0;
  stats.max = 0;
  stats.peak_to_peak = 0;
  stats.rms = 0;
  stats.active = false;
  return stats;
}

static inline SignalStats computeSignedStats(const int16_t *samples, size_t count, uint32_t threshold) {
  if (samples == nullptr || count == 0) {
    return emptyStats();
  }

  int32_t minValue = samples[0];
  int32_t maxValue = samples[0];
  uint64_t sumSquares = 0;

  for (size_t i = 0; i < count; ++i) {
    const int32_t sample = samples[i];
    if (sample < minValue) {
      minValue = sample;
    }
    if (sample > maxValue) {
      maxValue = sample;
    }
    sumSquares += static_cast<uint64_t>(sample * sample);
  }

  SignalStats stats = {};
  stats.min = minValue;
  stats.max = maxValue;
  stats.peak_to_peak = static_cast<uint32_t>(maxValue - minValue);
  stats.rms = integerSqrt(sumSquares / count);
  stats.active = stats.rms >= threshold || stats.peak_to_peak >= threshold;
  return stats;
}

static inline SignalStats computeInterleavedChannelStats(
    const int16_t *samples,
    size_t frameCount,
    size_t channelCount,
    size_t channelIndex,
    uint32_t threshold) {
  if (samples == nullptr || frameCount == 0 || channelCount == 0 || channelIndex >= channelCount) {
    return emptyStats();
  }

  int32_t minValue = samples[channelIndex];
  int32_t maxValue = samples[channelIndex];
  uint64_t sumSquares = 0;

  for (size_t frame = 0; frame < frameCount; ++frame) {
    const int32_t sample = samples[(frame * channelCount) + channelIndex];
    if (sample < minValue) {
      minValue = sample;
    }
    if (sample > maxValue) {
      maxValue = sample;
    }
    sumSquares += static_cast<uint64_t>(sample * sample);
  }

  SignalStats stats = {};
  stats.min = minValue;
  stats.max = maxValue;
  stats.peak_to_peak = static_cast<uint32_t>(maxValue - minValue);
  stats.rms = integerSqrt(sumSquares / frameCount);
  stats.active = stats.rms >= threshold || stats.peak_to_peak >= threshold;
  return stats;
}

static inline SignalStats computeAdcStats(const uint16_t *samples, size_t count, uint32_t threshold) {
  if (samples == nullptr || count == 0) {
    return emptyStats();
  }

  uint32_t minValue = samples[0];
  uint32_t maxValue = samples[0];
  uint64_t sum = 0;

  for (size_t i = 0; i < count; ++i) {
    const uint32_t sample = samples[i];
    if (sample < minValue) {
      minValue = sample;
    }
    if (sample > maxValue) {
      maxValue = sample;
    }
    sum += sample;
  }

  const int32_t mean = static_cast<int32_t>(sum / count);
  uint64_t sumSquares = 0;
  for (size_t i = 0; i < count; ++i) {
    const int32_t centered = static_cast<int32_t>(samples[i]) - mean;
    sumSquares += static_cast<uint64_t>(centered * centered);
  }

  SignalStats stats = {};
  stats.min = static_cast<int32_t>(minValue);
  stats.max = static_cast<int32_t>(maxValue);
  stats.peak_to_peak = maxValue - minValue;
  stats.rms = integerSqrt(sumSquares / count);
  stats.active = stats.rms >= threshold || stats.peak_to_peak >= threshold;
  return stats;
}

static inline bool isRmsActive(const SignalStats &stats, uint32_t threshold) {
  return stats.rms >= threshold;
}

#endif
