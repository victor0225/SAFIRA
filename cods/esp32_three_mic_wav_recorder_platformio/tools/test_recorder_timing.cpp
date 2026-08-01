#include <cassert>
#include <cstdint>

#include "../include/recorder_timing.h"

static void sample_due_times_follow_sample_rate() {
  assert(sampleDueAtUs(1000, 0, 8000) == 1000);
  assert(sampleDueAtUs(1000, 1, 8000) == 1125);
  assert(sampleDueAtUs(1000, 127, 8000) == 16875);
}

int main() {
  sample_due_times_follow_sample_rate();
  return 0;
}
