# 1번 MVP module carrier pin-to-pin 표

## 핵심 변경

PCM5102A와 PAM8403은 일부 pin만 사용하는 것이 아니라, 실제 모듈의 노출 pin 전체를 header/socket으로 받아 carrier 위에 고정한다.

## ESP32 DevKitC WROOM-32D V4

| ESP32 header | Pin | 이름 | Carrier net | 용도 |
|---|---:|---|---|---|
| J2 | 1 | 3V3 | `DEV_3V3` | 3V3 source 후보 |
| J2 | 5 | IO34 | `AMB_SD` | 주변음 L/R shared SD |
| J2 | 6 | IO35 | `VOICE_SD` | 사용자 음성 SD |
| J2 | 9 | IO25 | `MIC_WS` | 주변음 WS |
| J2 | 10 | IO26 | `MIC_BCLK` | 주변음 BCLK |
| J2 | 11 | IO27 | `AUD_BCLK` | 사용자 mic BCLK, PCM BCK |
| J2 | 12 | IO14 | `AUD_WS` | 사용자 mic WS, PCM LRCK |
| J2 | 14 | GND | `GND` | ground |
| J2 | 19 | 5V | NC 기본 | USB 5V와 external 5V 충돌 방지 |
| J3 | 1 | GND | `GND` | ground |
| J3 | 3 | IO22 | `DAC_DIN` | PCM DIN |
| J3 | 7 | GND | `GND` | ground |

## INMP441 5P 하네스

| Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 |
|---|---|---|---|---|---|
| `J_AMB_L` | `3V3_AUDIO` | `GND` | `MIC_BCLK` | `MIC_WS` | `AMB_SD` |
| `J_AMB_R` | `3V3_AUDIO` | `GND` | `MIC_BCLK` | `MIC_WS` | `AMB_SD` |
| `J_VOICE` | `3V3_AUDIO` | `GND` | `AUD_BCLK` | `AUD_WS` | `VOICE_SD` |

## PCM5102A module socket

기준 상품은 Coupang `7206616240`의 PCM5102A I2S module이다. 회로도 net은 아래 기능 pin으로 확정하고, footprint의 실제 구멍 위치는 주문 전 실물 치수로 대조한다.

| Pin label | Carrier net | 처리 |
|---|---|---|
| `VIN`, `VCC` | `PCM_VIN` | `JP_DAC_VIN` 기본 5V, 3V3 option |
| `GND` | `GND` | 연결 |
| `SCK` | `PCM_SCK` | NC 또는 GND option |
| `BCK` | `AUD_BCLK` | 연결 |
| `DIN` | `DAC_DIN` | 연결 |
| `LCK`, `LRCK`, `RCK` | `AUD_WS` | 연결 |
| `FLT` | `PCM_FLT` | GND option |
| `DEMP`, `DMP` | `PCM_DEMP` | GND option |
| `XSMT`, `XMT` | `PCM_XSMT` | 3V3 pull-up option |
| `FMT` | `PCM_FMT` | GND option |
| `A3V3` | `PCM_A3V3_TP` | test pad 또는 socket-only |
| `AGND` | `GND` 또는 `PCM_AGND` | analog ground |
| `ROUT` | `AMP_INR` | optional |
| `LOUT`, `LROUT` | `AMP_INL` | 기본 사용 |

## PAM8403 module socket

기준 상품은 DeviceMart `1326893`의 SZH-AMBO-003 PAM8403 module이다. 실제 module을 안정적으로 고정하기 위해 입력, 전원, speaker 출력 pin을 모두 socket으로 받는다.

| Pin label | Carrier net | 처리 |
|---|---|---|
| `L`, `INL` | `AMP_INL` | 기본 입력 |
| `G`, `GND` | `GND` | 입력 ground |
| `R`, `INR` | `AMP_INR` | optional, pulldown |
| `5V+`, `VCC` | `5V_IN` | 외부 5V 입력 |
| `5V-`, `GND` | `GND` | power ground |
| `L+` | `SPK_L_PLUS` | speaker 2P pin 1 |
| `L-` | `SPK_L_MINUS_NOT_GND` | speaker 2P pin 2, GND 금지 |
| `R+` | `SPK_R_PLUS` | optional |
| `R-` | `SPK_R_MINUS_NOT_GND` | optional, GND 금지 |

## Speaker 하네스

| Connector | Pin 1 | Pin 2 | 설명 |
|---|---|---|---|
| `J_SPK_L` | `SPK_L_PLUS` | `SPK_L_MINUS_NOT_GND` | MVP 기본 speaker |
| `J_SPK_R_OPT` | `SPK_R_PLUS` | `SPK_R_MINUS_NOT_GND` | 오른쪽 speaker 확장용 |
