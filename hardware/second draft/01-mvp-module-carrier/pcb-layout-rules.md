# 1번 MVP carrier PCB layout rules

## 기준

이 문서는 JLCPCB 2-layer FR4, 1oz copper, 1.6mm 두께를 기본 제작 조건으로 둔다.

JLCPCB 공식 capability 기준 1oz 1-2 layer 보드는 최소 trace/space가 0.10mm/0.10mm까지 가능하다. 하지만 SAFIRA 1번 보드는 오디오, 스피커 전류, 손납땜 header/socket, 하네스 connector가 섞여 있으므로 최소치가 아니라 보수적인 규칙을 쓴다.

## Net class

| Class | 적용 net | Trace width | Clearance | 이유 |
|---|---|---:|---:|---|
| `SIGNAL_I2S` | `MIC_BCLK`, `MIC_WS`, `AMB_SD`, `AUD_BCLK`, `AUD_WS`, `VOICE_SD`, `DAC_DIN` | 0.25mm | 0.25mm | I2S 신호, 여유 있는 제작성 |
| `AUDIO_ANALOG` | `PCM_LOUT`, `PCM_ROUT`, `AMP_INL`, `AMP_INR` | 0.30mm | 0.30mm | DAC 출력 노이즈 여유 |
| `POWER_3V3` | `DEV_3V3`, `3V3_AUDIO`, `REG_3V3` | 0.40mm | 0.30mm | INMP441 3개와 PCM module 전원 |
| `POWER_5V` | `5V_IN`, `PAM_5V` | 1.00mm | 0.35mm | PAM8403 전원 순간 전류 여유 |
| `SPEAKER` | `SPK_L_PLUS`, `SPK_L_MINUS_NOT_GND`, `SPK_R_PLUS`, `SPK_R_MINUS_NOT_GND` | 1.00mm | 0.50mm | Class-D speaker 출력, 오해 방지 |
| `GND` | `GND`, `AGND` | 0.60mm 이상 또는 zone | 0.30mm | 공통 기준점 안정화 |

## 전류 기준

PAM8403은 5V에서 4ohm speaker 기준 3W급 출력을 낼 수 있는 Class-D amp다. 실제 MVP는 작은 볼륨으로 쓰더라도 스피커 출력 순간 전류가 커질 수 있으므로 `5V_IN`과 speaker 출력은 신호선처럼 얇게 라우팅하지 않는다.

보수 기준:

- `5V_IN` main trace: 1.00mm 이상
- PAM module 근처 5V/GND: 1.00mm 이상, 가능하면 copper pour
- speaker 출력: 1.00mm 이상, plus/minus를 나란히 짧게 배치
- 긴 speaker 출력은 mic/I2S 입력선과 멀리 배치

## 배치 규칙

- ESP32 DevKitC V4는 두 줄 female socket으로 고정한다.
- PCM5102A module은 노출 pin 전체를 socket으로 받는다.
- PAM8403 module은 입력, 전원, 좌우 speaker 출력 pin 전체를 socket으로 받는다.
- INMP441 3개와 speaker는 외부 하네스 connector로만 나간다.
- `SPK_MINUS_NOT_GND` 계열 net은 GND zone과 절대 연결하지 않는다.
- Micro USB 쪽 공간은 손가락과 케이블 간섭을 피해서 비워둔다.
- ESP32 DevKitC board 아래에는 높이 큰 부품을 두지 않는다.

## routing 규칙

- I2S clock은 가능한 짧고 직접 연결한다.
- BCLK/WS는 여러 INMP441로 갈라지는 지점이 ESP32 근처가 되도록 한다.
- I2S 선과 speaker 출력선을 평행하게 길게 붙이지 않는다.
- DAC analog output은 PAM input까지 짧게 간다.
- PAM input에는 100k pulldown footprint를 둔다.
- 5V bulk capacitor는 PAM module 5V/GND socket 근처에 둔다.
- 마이크 3V3 decoupling capacitor는 INMP441 하네스 connector 근처에 둔다.

## JLCPCB DRC 시작값

KiCad board setup 기본값:

- minimum clearance: 0.20mm 이상
- minimum track width: 0.20mm 이상
- via diameter: 0.80mm
- via drill: 0.40mm
- PTH pad to track clearance: 0.35mm 목표
- edge copper clearance: 0.30mm 이상

JLCPCB 최소치보다 여유 있게 잡는 이유는 1차 제작에서 수율과 디버깅 편의성이 더 중요하기 때문이다.

## 근거 링크

- JLCPCB PCB capabilities: https://jlcpcb.com/capabilities/Capabilities
- JLCPCB copper weight guide: https://jlcpcb.com/help/article/jlcpcb-copper-weight
- KiCad track width calculator 설명: https://docs.kicad.org/doxygen/tracks__width__versus__current__formula_8h_source.html
- PAM8403 datasheet reference: https://www.digikey.com/htmldatasheets/production/1282043/0/0/1/pam8403.html
