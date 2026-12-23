#pragma once
#include <cmath>
#include <cstdint>

inline int16_t localMixSample(int16_t left, int16_t right, int16_t voice,
                             double &previous, bool filterEnabled = false) {
  constexpr double volume = 0.01;
  constexpr double dt = 1.0 / 16000.0;
  constexpr double rc = 1.0 / (2.0 * 3.141592653589793 * 2400.0);
  constexpr double alpha = dt / (rc + dt);
  const int32_t sum = static_cast<int32_t>(left) + right + voice;
  // Python uses floor division before truncating volume and filter output.
  const int32_t mixed = static_cast<int32_t>(std::floor(sum / 3.0));
  const int16_t scaled = static_cast<int16_t>(mixed * volume);
  if (!filterEnabled) {
    previous = scaled;
    return scaled;
  }
  previous += alpha * (scaled - previous);
  return static_cast<int16_t>(previous);
}
