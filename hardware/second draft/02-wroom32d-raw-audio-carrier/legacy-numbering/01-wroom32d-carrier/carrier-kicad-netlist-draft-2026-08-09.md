# KiCad 회로도 작성용 Net List 초안

작성일: 2026-08-09

이 문서는 KiCad 회로도 작성 전에 net 이름과 연결 의도를 고정하기 위한 초안이다.

## Power nets

| Net | 연결 |
|---|---|
| `GND` | 전체 공통 ground |
| `5V_IN` | 외부 5V 입력 |
| `DEV_3V3` | ESP32 개발보드 3V3 pin |
| `CARRIER_3V3` | optional carrier regulator output |
| `3V3_AUDIO` | INMP441/PCM5102A용 선택된 3V3 |

## 3V3 selection

| 부품 | 연결 |
|---|---|
| `JP_DEV_3V3` | `DEV_3V3` -> `3V3_AUDIO` |
| `JP_CAR_3V3` | `CARRIER_3V3` -> `3V3_AUDIO` |

규칙: `JP_DEV_3V3`와 `JP_CAR_3V3`는 동시에 short하지 않는다.

## ESP32 dev board socket nets

| ESP32 pin | Net |
|---|---|
| 3V3 | `DEV_3V3` |
| GND | `GND` |
| GPIO26 | `MIC_BCLK` |
| GPIO25 | `MIC_WS` |
| GPIO34 | `AMB_SD` |
| GPIO35 | `VOICE_SD` |
| GPIO27 | `AUD_BCLK_RAW` |
| GPIO14 | `AUD_WS_RAW` |
| GPIO22 | `DAC_DIN_RAW` |

## INMP441 connector nets

### `J_AMB_L`

| Pin | Net |
|---:|---|
| 1 | `3V3_AUDIO` |
| 2 | `GND` |
| 3 | `MIC_BCLK` |
| 4 | `MIC_WS` |
| 5 | `AMB_SD` |

### `J_AMB_R`

| Pin | Net |
|---:|---|
| 1 | `3V3_AUDIO` |
| 2 | `GND` |
| 3 | `MIC_BCLK` |
| 4 | `MIC_WS` |
| 5 | `AMB_SD` |

### `J_VOICE`

| Pin | Net |
|---:|---|
| 1 | `3V3_AUDIO` |
| 2 | `GND` |
| 3 | `AUD_BCLK` |
| 4 | `AUD_WS` |
| 5 | `VOICE_SD` |

## Audio I2S series resistor nets

| 부품 | From | To | 값 |
|---|---|---|---|
| `R_AUD_BCLK` | `AUD_BCLK_RAW` | `AUD_BCLK` | 22R, optional |
| `R_AUD_WS` | `AUD_WS_RAW` | `AUD_WS` | 22R, optional |
| `R_DAC_DIN` | `DAC_DIN_RAW` | `DAC_DIN` | 22R, optional |

`AUD_BCLK`, `AUD_WS`는 사용자 INMP441과 PCM5102A가 공유한다. 이 net은 I2S1 full-duplex 후보 clock domain이다.

## PCM5102A nets

| PCM5102A pin/function | Net/처리 |
|---|---|
| VDD/AVDD/CPVDD | `3V3_AUDIO` |
| GND/AGND/DGND | `GND` |
| BCK | `AUD_BCLK` |
| LRCK | `AUD_WS` |
| DIN | `DAC_DIN` |
| SCK | `GND` |
| FMT | `GND` 기준 I2S mode |
| FLT | `GND` 기준 normal filter |
| DEMP | `GND` 기준 de-emphasis off |
| XSMT | `3V3_AUDIO` pull-up |
| LOUT | `DAC_LOUT` |
| ROUT | `DAC_ROUT` 또는 NC/test pad |

## PCM5102A to PAM8403

| 부품 | From | To | 값/비고 |
|---|---|---|---|
| `R_LOUT_SER` | `DAC_LOUT` | `AMP_INL_PRE` | 470R 후보 |
| `C_LOUT_LPF` | `AMP_INL_PRE` | `GND` | 2.2nF 후보 |
| `C_AMP_INL` | `AMP_INL_PRE` | `AMP_INL` | 0.47uF~1uF AC coupling |
| `R_INL_PD` | `AMP_INL` | `GND` | 10k~100k 후보 |
| `AMP_INR` | `GND` via capacitor/resistor | 스피커 1개만 쓰면 입력 정리 |

## PAM8403 nets

| PAM8403 pin/function | Net/처리 |
|---|---|
| VDD/PVDD | `5V_IN` |
| GND/PGND | `GND` |
| INL | `AMP_INL` |
| INR | unused 정리 |
| SHDN/MUTE | pull-up to `5V_IN` |
| VREF | datasheet 권장 capacitor to GND |
| LOUT+ | `SPK+` |
| LOUT- | `SPK-` |

주의: `SPK-`는 `GND`에 연결하지 않는다.

## Speaker connector

| Connector | Pin | Net | Silk |
|---|---:|---|---|
| `J_SPK` | 1 | `SPK+` | `SPK+` |
| `J_SPK` | 2 | `SPK-` | `SPK- NOT GND` |

## Test pads

| Test pad | Net |
|---|---|
| `TP_5V_IN` | `5V_IN` |
| `TP_3V3_AUDIO` | `3V3_AUDIO` |
| `TP_GND` | `GND` |
| `TP_MIC_BCLK` | `MIC_BCLK` |
| `TP_MIC_WS` | `MIC_WS` |
| `TP_AMB_SD` | `AMB_SD` |
| `TP_AUD_BCLK` | `AUD_BCLK` |
| `TP_AUD_WS` | `AUD_WS` |
| `TP_VOICE_SD` | `VOICE_SD` |
| `TP_DAC_DIN` | `DAC_DIN` |
| `TP_AMP_INL` | `AMP_INL` |
| `TP_SPK_PLUS` | `SPK+` |
| `TP_SPK_MINUS` | `SPK-` |

## Risk item

`VOICE_SD`는 하드웨어 net으로 확정한다. 단, WROOM-32D firmware에서 I2S0 ambient RX와 I2S1 voice RX + DAC TX full-duplex를 동시에 안정적으로 구동하는 것은 아직 검증되지 않았다.
