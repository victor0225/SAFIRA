# 2번 ESP32-S3-MINI full custom pin-to-pin 표

## 목적

이 문서는 2번 full custom board에서 ESP32-S3-MINI-1-N8을 직접 실장할 때의 1차 핀 연결 기준이다. 1번 carrier board가 MVP 우선안이고, 2번은 다음 단계 비교안이다.

## ESP32-S3-MINI GPIO 기준

| 기능 | ESP32-S3 GPIO | Net | 연결 대상 |
|---|---:|---|---|
| 주변음 BCLK | GPIO4 | `AMB_BCLK` | `J_AMB_L.3`, `J_AMB_R.3` |
| 주변음 WS/LRCLK | GPIO5 | `AMB_WS` | `J_AMB_L.4`, `J_AMB_R.4` |
| 주변음 shared SD | GPIO6 | `AMB_SD` | `J_AMB_L.5`, `J_AMB_R.5`, pulldown |
| 사용자 음성 BCLK | GPIO7 | `AUD_BCLK` | `J_VOICE.3`, `PCM5102A.BCK` |
| 사용자 음성 WS/LRCLK | GPIO8 | `AUD_WS` | `J_VOICE.4`, `PCM5102A.LRCK` |
| 사용자 음성 SD | GPIO9 | `VOICE_SD` | `J_VOICE.5`, pulldown |
| 스피커 I2S data | GPIO10 | `SPK_DOUT` | `PCM5102A.DIN` |
| USB D- | GPIO19 | `USB_D_N` | USBLC6, USB-C D- |
| USB D+ | GPIO20 | `USB_D_P` | USBLC6, USB-C D+ |

## 헤드셋 커넥터

| Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 | 현장 배선 기준 |
|---|---|---|---|---|---|---|
| `J_AMB_L` | `3V3` | `GND` | `AMB_BCLK` | `AMB_WS` | `AMB_SD` | INMP441 SEL은 마이크 쪽에서 GND 고정 |
| `J_AMB_R` | `3V3` | `GND` | `AMB_BCLK` | `AMB_WS` | `AMB_SD` | INMP441 SEL은 마이크 쪽에서 3V3 고정 |
| `J_VOICE` | `3V3` | `GND` | `AUD_BCLK` | `AUD_WS` | `VOICE_SD` | INMP441 SEL은 마이크 쪽에서 GND 고정 |
| `J_SPK` | `SPK_PLUS` | `SPK_MINUS_NOT_GND` | - | - | - | `SPK_MINUS_NOT_GND`는 GND에 연결 금지 |

## 보류 사항

- 2번은 ESP32-S3 native USB와 buck 전원부가 들어가므로 첫 제작 위험이 높다.
- 실제 제작 전에는 JLCPCB footprint, antenna keepout, USB D+/D- impedance, TLV62569 layout을 별도 검토해야 한다.
