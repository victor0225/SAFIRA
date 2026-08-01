#ifndef SAFIRA_RECORDER_TIMING_H
#define SAFIRA_RECORDER_TIMING_H

#include <stddef.h>
#include <stdint.h>

static inline uint32_t samplePeriodUs(uint32_t sampleRateHz) {
  return 1000000UL / sampleRateHz;
}

static inline uint32_t sampleDueAtUs(uint32_t frameStartedAtUs, size_t sampleIndex, uint32_t sampleRateHz) {
  return frameStartedAtUs + static_cast<uint32_t>(sampleIndex * samplePeriodUs(sampleRateHz));
}

#endif
