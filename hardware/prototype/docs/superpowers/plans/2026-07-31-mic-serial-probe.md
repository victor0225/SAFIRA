# ESP32 Mic Serial Probe Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a minimal ESP32 Arduino sketch that prints ambient L/R I2S mic levels and MAX9814 voice mic levels to USB serial.

**Architecture:** Keep the existing SPI audio bridge code unchanged. Add a separate Arduino IDE sketch folder for hardware bring-up, plus one small header with host-testable level calculations.

**Tech Stack:** Arduino ESP32, legacy ESP-IDF I2S driver, C++17 assert-based host test.

## Global Constraints

- Do not require Raspberry Pi, SPI, PCM5102A, or PAM8403 for this probe.
- Print human-readable serial lines at `115200` baud.
- Use INMP441 stereo I2S on `GPIO26` BCLK, `GPIO25` WS, `GPIO34` DIN.
- Use MAX9814 analog output on ESP32 `ADC1`, default `GPIO35`.
- Keep the existing bridge MVP code unchanged.

---

### Task 1: Level Calculation Helper

**Files:**
- Create: `cods/esp32_mic_serial_probe/mic_level_stats.h`
- Test: `cods/esp32_mic_serial_probe/tests/mic_level_stats_test.cpp`

**Interfaces:**
- Produces: `SignalStats computeSignedStats(const int16_t *samples, size_t count, uint32_t threshold)`
- Produces: `SignalStats computeInterleavedChannelStats(const int16_t *samples, size_t frameCount, size_t channelCount, size_t channelIndex, uint32_t threshold)`
- Produces: `SignalStats computeAdcStats(const uint16_t *samples, size_t count, uint32_t threshold)`

- [x] Write failing tests for left/right separation and voice threshold.
- [x] Run the tests and verify failure because the helper does not exist.
- [x] Implement the helper.
- [x] Run the tests and verify pass.

### Task 2: Arduino Probe Sketch

**Files:**
- Create: `cods/esp32_mic_serial_probe/esp32_mic_serial_probe.ino`
- Create: `cods/esp32_mic_serial_probe/README.md`
- Modify: `cods/README.md`

**Interfaces:**
- Consumes: `mic_level_stats.h`
- Produces serial lines: `ambL_rms=... ambR_rms=... voice_pp=... voice=0|1`

- [x] Configure I2S0 stereo RX for two INMP441 microphones.
- [x] Read MAX9814 analog output through ADC1.
- [x] Print one compact status line every 200ms.
- [x] Document wiring and serial monitor usage.
