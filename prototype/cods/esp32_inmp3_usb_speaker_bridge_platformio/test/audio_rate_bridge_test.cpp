#include "../src/audio_rate_bridge.h"

#include <assert.h>
#include <stdint.h>

int main() {
  int16_t input16k[6] = {100, 300, -100, -300, 32767, 32767};
  int16_t transport8k[3] = {};
  safira::downsample2x(input16k, transport8k, 3);
  assert(transport8k[0] == 200);
  assert(transport8k[1] == -200);
  assert(transport8k[2] == 32767);

  int16_t speaker16k[6] = {};
  safira::duplicate2x(transport8k, speaker16k, 3);
  assert(speaker16k[0] == 200 && speaker16k[1] == 200);
  assert(speaker16k[2] == -200 && speaker16k[3] == -200);
  assert(speaker16k[4] == 32767 && speaker16k[5] == 32767);
  return 0;
}
