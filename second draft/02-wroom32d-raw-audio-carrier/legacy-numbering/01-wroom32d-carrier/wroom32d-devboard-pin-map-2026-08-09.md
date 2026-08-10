# ESP32-WROOM-32D 개발보드 핀 매핑표

작성일: 2026-08-09

## 기본 원칙

- 기존 테스트 성공 GPIO를 우선 유지한다.
- 개발보드의 Micro USB는 PC/Raspberry Pi와의 데이터 통신 및 개발보드 전원 공급에 사용한다.
- carrier PCB의 5V 입력은 PAM8403 amp와 optional carrier 3V3 regulator에 사용한다.
- 개발보드 3V3와 carrier regulator 3V3는 jumper로 하나만 선택한다.

## 필수 핀 매핑

| ESP32 개발보드 핀 | carrier net | 방향 | 연결 대상 | 상태 |
|---|---|---|---|---|
| 3V3 | `DEV_3V3` | power out | 3V3 source jumper 입력 | 선택형 |
| GND | `GND` | power | 전체 공통 GND | 필수 |
| GPIO26 | `MIC_BCLK` | ESP32 -> mic | 주변음 INMP441 2개 BCLK | 기존 유지 |
| GPIO25 | `MIC_WS` | ESP32 -> mic | 주변음 INMP441 2개 WS/LRCLK | 기존 유지 |
| GPIO34 | `AMB_SD` | mic -> ESP32 | 주변음 L/R INMP441 shared SD | 기존 유지 |
| GPIO35 | `VOICE_SD` | mic -> ESP32 | 사용자 INMP441 SD | 펌웨어 검증 필요 |
| GPIO27 | `AUD_BCLK` | ESP32 -> voice mic/DAC | 사용자 INMP441 BCLK + PCM5102A BCK | full-duplex 후보 |
| GPIO14 | `AUD_WS` | ESP32 -> voice mic/DAC | 사용자 INMP441 WS + PCM5102A LRCK | full-duplex 후보 |
| GPIO22 | `DAC_DIN` | ESP32 -> DAC | PCM5102A DIN | 기존 유지 |

## 커넥터별 mapping

### J_AMB_L_INMP441

| Pin | Net | 설명 |
|---:|---|---|
| 1 | `3V3_AUDIO` | INMP441 VDD |
| 2 | `GND` | INMP441 GND |
| 3 | `MIC_BCLK` | shared BCLK |
| 4 | `MIC_WS` | shared WS/LRCLK |
| 5 | `AMB_SD` | shared ambient SD |

`SEL`은 헤드셋 내부 또는 마이크 보드 쪽에서 L slot으로 고정한다.

### J_AMB_R_INMP441

| Pin | Net | 설명 |
|---:|---|---|
| 1 | `3V3_AUDIO` | INMP441 VDD |
| 2 | `GND` | INMP441 GND |
| 3 | `MIC_BCLK` | shared BCLK |
| 4 | `MIC_WS` | shared WS/LRCLK |
| 5 | `AMB_SD` | shared ambient SD |

`SEL`은 헤드셋 내부 또는 마이크 보드 쪽에서 R slot으로 고정한다.

### J_VOICE_INMP441

| Pin | Net | 설명 |
|---:|---|---|
| 1 | `3V3_AUDIO` | INMP441 VDD |
| 2 | `GND` | INMP441 GND |
| 3 | `AUD_BCLK` | voice/DAC shared BCLK |
| 4 | `AUD_WS` | voice/DAC shared WS/LRCLK |
| 5 | `VOICE_SD` | 사용자 음성 SD |

사용자 INMP441은 주변음 `MIC_BCLK/MIC_WS`가 아니라 출력 DAC와 같은 `AUD_BCLK/AUD_WS`를 쓴다. ESP32 I2S1을 TX+RX full-duplex로 쓰면 DAC 출력과 voice 입력이 같은 clock domain에 놓인다. 현재 firmware는 I2S1 TX만 사용하므로, `VOICE_SD` 수신은 펌웨어 검증 항목이다.

### J_SPK

| Pin | Net | 설명 |
|---:|---|---|
| 1 | `SPK+` | PAM8403 bridge output + |
| 2 | `SPK-` | PAM8403 bridge output - |

주의: `SPK-`는 GND가 아니다.

## 사용하지 않는 핀

| 핀 | carrier v1 처리 | 이유 |
|---|---|---|
| GPIO6~GPIO11 | NC | ESP32 flash 연결 영역으로 취급 |
| GPIO0 | NC | boot strap 영향 방지 |
| GPIO2, GPIO12, GPIO15 | NC 또는 test pad only | boot strap/부팅 영향 가능성 관리 |
| TX0/RX0 | NC | Micro USB serial 사용 |
| 5V/VIN | 기본 NC | 개발보드는 Micro USB로 전원 공급 |

## 확인 필요 항목

- 보유한 WROOM-32D 개발보드의 실제 header pin 순서와 silk가 이 표와 일치하는지 회로도 작성 전에 실물로 재확인한다.
- GPIO35를 `VOICE_SD`로 쓰는 것은 하드웨어 기준으로 확정한다. GPIO35는 입력 전용이라 I2S data input 후보로 적합하지만, 기존 코드의 ADC voice 입력과는 호환되지 않으므로 firmware 변경이 필요하다.
