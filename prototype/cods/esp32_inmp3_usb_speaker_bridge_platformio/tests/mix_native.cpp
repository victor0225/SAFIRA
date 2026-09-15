#include "../src/local_mix.h"
#include "../src/dac_sample.h"
#include <cassert>
#include <iostream>

int main() {
  for (int value = -32768; value <= 32767; ++value) {
    for (bool alternate : {false, true}) {
      const int32_t baseline = value * 65536;
      assert(dacSample(value, alternate, false) == baseline);
      const int32_t encoded = dacSample(value, alternate, true);
      assert(encoded != 0);
      const int64_t difference = static_cast<int64_t>(encoded) - baseline;
      assert(difference == 256 || difference == -256);
    }
  }
  double previous = 0.0;
  int left, right, voice;
  while (std::cin >> left >> right >> voice) {
    double bypassState = 123.0;
    const int16_t expected = static_cast<int16_t>(std::floor((left + right + voice) / 3.0) * 0.01);
    assert(localMixSample(left, right, voice, bypassState) == expected);
    assert(bypassState == expected);
    std::cout << localMixSample(left, right, voice, previous, true) << '\n';
  }
}
