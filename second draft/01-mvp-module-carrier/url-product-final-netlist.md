# 1번 MVP module carrier URL 상품 기준 final netlist

## 기준 제품

| 구분 | URL 상품 | 회로도 반영 |
|---|---|---|
| ESP32 | DeviceMart `15313999`, ESP32 DevKitC WROOM-32D V4 CP2102 | J2/J3 19핀 female socket 전체 |
| DAC | Coupang `7206616240`, PCM5102A I2S module | 6P main header와 back/control/output pin socket |
| AMP | DeviceMart `1326893`, PAM8403 module | L/G/R, 5V+/5V-, L+/L-/R+/R- socket |

## 고정 net

| Net | 연결 |
|---|---|
| `MIC_BCLK` | ESP32 J2 pin 10 GPIO26, 주변음 INMP441 L/R BCLK |
| `MIC_WS` | ESP32 J2 pin 9 GPIO25, 주변음 INMP441 L/R WS |
| `AMB_SD` | ESP32 J2 pin 5 GPIO34, 주변음 INMP441 L/R SD, `R_AMB_SD_PD` |
| `AUD_BCLK` | ESP32 J2 pin 11 GPIO27, 사용자 INMP441 BCLK, PCM BCK |
| `AUD_WS` | ESP32 J2 pin 12 GPIO14, 사용자 INMP441 WS, PCM LCK/RCK |
| `VOICE_SD` | ESP32 J2 pin 6 GPIO35, 사용자 INMP441 SD, `R_VOICE_SD_PD` |
| `DAC_DIN` | ESP32 J3 pin 3 GPIO22, PCM DIN |
| `AMP_INL` | PCM LOUT/LROUT, PAM L input, `R_AMP_INL_PD` |
| `AMP_INR` | PCM ROUT optional, PAM R input, `R_AMP_INR_PD` |
| `SPK_L_PLUS` | PAM L+ to speaker harness pin 1 |
| `SPK_L_MINUS_NOT_GND` | PAM L- to speaker harness pin 2 |
| `5V_IN` | external 5V input, PAM 5V+, optional PCM VIN |
| `3V3_AUDIO` | 선택된 3.3V rail, INMP441 modules와 PCM control pull-up에 사용 |

## 기본 점퍼 상태

| Jumper | 기본 선택 | 이유 |
|---|---|---|
| `JP_3V3_SRC` | `DEV_3V3` to `3V3_AUDIO` | 현재 테스트 성공 구조 유지 |
| `JP_DAC_VIN` | `5V_IN` to `PCM_VIN` | URL 상품의 정격전압 표기가 5V |

## carrier 실장 보조 부품

| Ref | 값 | 연결 | 목적 |
|---|---|---|---|
| `R_AMB_SD_PD` | 100k | `AMB_SD` to `GND` | shared SD idle 안정화 |
| `R_VOICE_SD_PD` | 100k | `VOICE_SD` to `GND` | 사용자 SD idle 안정화 |
| `R_AMP_INL_PD` | 100k | `AMP_INL` to `GND` | amp input floating 방지 |
| `R_AMP_INR_PD` | 100k | `AMP_INR` to `GND` | unused/optional right input floating 방지 |
| `R_PCM_XSMT_PU` | 100k | `PCM_XSMT` to `3V3_AUDIO` | DAC mute 방지 |
| `C_MIC_3V3_0U1` | 0.1uF | `3V3_AUDIO` to `GND` | mic rail 고주파 decoupling |
| `C_MIC_3V3_1U` | 1uF | `3V3_AUDIO` to `GND` | mic rail local bulk |
| `C_AMP_5V_0U1` | 0.1uF | `5V_IN` to `GND` | amp rail 고주파 decoupling |
| `C_AMP_5V_BULK` | 100uF 이상 | `5V_IN` to `GND` | speaker transient current 완충 |
| `C_PCM_VIN_0U1` | 0.1uF | `PCM_VIN` to `GND` | DAC module VIN decoupling |
| `C_PCM_VIN_10U` | 10uF | `PCM_VIN` to `GND` | DAC module VIN bulk |

## 제작 전 반드시 볼 것

- ESP32 DevKitC는 micro USB로 라즈베리파이와 전원/데이터를 연결한다. J2 pin 19 `5V`는 external `5V_IN`과 기본 직결하지 않는다.
- `SPK_L_MINUS_NOT_GND`, `SPK_R_MINUS_NOT_GND`는 GND가 아니라 PAM8403 bridge speaker 출력이다.
- PCM5102A module back side의 `FLT`, `DEMP`, `XSMT`, `FMT` solder 상태를 주문 전 실물과 대조한다.
- PCB footprint는 URL 사진만으로 구멍 위치가 애매하면 실물 치수 측정 또는 상단/하단 사진을 기준으로 마지막 확정한다.
