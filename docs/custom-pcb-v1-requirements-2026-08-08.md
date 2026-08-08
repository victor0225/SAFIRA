# 2026-08-08 커스텀 PCB v1 요구사항

## 목표

헤드셋 밖에 두는 1차 커스텀 보드를 설계한다.

v1의 목적은 최종 초소형화가 아니라 다음 기능 검증이다.

- ESP32-S3-MINI-1-N8 모듈 기반
- 헤드셋 안에는 INMP441 3개와 스피커만 넣는다.
- 커스텀 보드는 헤드셋 밖에 두고, 마이크/스피커 선을 보드 커넥터로 연결한다.
- PCM5102A DAC와 PAM8403 amp는 PCB 안에 포함
- ESP32의 모든 GPIO를 빼지 않고, 필요한 IO만 사용
- Raspberry Pi 5용 X1200 UPS의 5V OUT으로 전원 공급
- USB-C로 펌웨어 업로드, 디버그 가능
- 커스텀 보드는 Raspberry Pi와 연결되는 외부 오디오 인터페이스 역할을 한다.

## 주요 결론

MVP에서는 보드를 헤드셋 안에 넣지 않는다.

헤드셋 안에 넣는 것은 다음으로 제한한다.

- 주변음 INMP441 L
- 주변음 INMP441 R
- 사용자 음성 INMP441
- 내부 스피커

커스텀 보드는 헤드셋 밖에 둔다.

이유:

- 헤드셋 안에 마이크와 스피커를 물리적으로 고정하는 것만으로도 작업 난이도가 높다.
- 보드까지 헤드셋 안에 넣으면 배선, 전원, 디버깅, 발열, 공간 문제가 동시에 생긴다.
- MVP에서는 기능 검증이 우선이므로 외부 보드 방식이 더 안전하다.
- 보드가 외부에 있으면 USB, test pad, BOOT/RESET, 멀티미터 접근이 쉽다.

칩 단독 설계가 아니라 `ESP32-S3-MINI-1-N8` 모듈을 쓰므로 WROOM 개발보드 전체 회로를 복제할 필요는 없다.

PCB에 반드시 넣어야 하는 것은 다음이다.

- ESP32-S3-MINI-1-N8 모듈
- X1200 UPS 5V OUT 입력과 3.3V regulator
- USB-C 회로
- BOOT / RESET 회로
- INMP441 3개용 커넥터
- PCM5102A DAC 회로
- PAM8403 amp 회로
- 스피커 커넥터
- 전원/신호 test pad

PCB에 넣지 않아도 되는 것은 다음이다.

- ESP32의 모든 GPIO header
- USB-UART chip
- WROOM 개발보드의 모든 LED/header 회로
- 사용하지 않는 GPIO breakout
- MAX9814 ADC 회로

## 시스템 블록

```text
┌──────────────────────────────┐
│           헤드셋 내부          │
│                              │
│  주변음 INMP441 L             │
│  주변음 INMP441 R             │
│  사용자 INMP441               │
│  내부 스피커                  │
└──────────────┬───────────────┘
               │ 마이크/스피커 선
               │
┌──────────────▼───────────────┐
│        외부 커스텀 PCB         │
│                              │
│  ESP32-S3-MINI-1-N8           │
│  PCM5102A DAC                 │
│  PAM8403 AMP                  │
│  USB-C / power / test pads    │
└──────────────┬───────────────┘
               │ USB 또는 이후 SPI
               ▼
        PC / Raspberry Pi
```

## 보드 내부 부품

| 구분 | 부품 | 비고 |
|---|---|---|
| MCU | ESP32-S3-MINI-1-N8 | JLCPCB 후보 Part `C2913206` |
| DAC | PCM5102A 또는 동급 I2S DAC | L/R 중 1채널만 써도 됨 |
| AMP | PAM8403 또는 동급 class-D amp | 5V 전원 사용 |
| 전원 | 3.3V 1A급 regulator | ESP32-S3, INMP441, DAC용 |
| 전원 입력 | XH2.54-2P 또는 동급 5V 입력 커넥터 | X1200 UPS 5V OUT 연결 |
| 커넥터 | USB-C | native USB 업로드/디버그 |
| 커넥터 | 헤드셋 harness 입력 | INMP441 3개와 스피커 선 연결용 |
| 버튼 | BOOT, RESET | 수동 펌웨어 업로드용 |
| 보호 | USB ESD diode 권장 | v1에서도 권장 |

## ESP32-S3 필수 회로

### 전원

```text
X1200 UPS 5V OUT
  ├─ PAM8403 VCC
  └─ 3.3V 1A급 regulator
        ├─ ESP32-S3-MINI-1-N8 3V3
        ├─ INMP441 3개 VDD
        └─ PCM5102A VCC
```

PAM8403은 ESP32 3.3V에서 공급하지 않는다. 5V rail에서 직접 공급한다.

ESP32-S3-MINI-1-N8 모듈은 개발보드가 아니므로 5V를 직접 넣지 않는다. X1200에서 받은 5V를 보드 안의 3.3V regulator로 낮춘 뒤 ESP32-S3-MINI의 3V3 핀에 공급한다. 현재 쓰는 ESP32 WROOM 개발보드는 micro USB 입력 뒤에 3.3V regulator가 이미 들어 있어서 USB만 꽂아도 동작했던 것이다.

v1에서는 3.3V regulator를 최소 500mA 이상, 권장 1A급으로 잡는다. ESP32-S3, INMP441 3개, PCM5102A가 같은 3.3V rail을 사용하므로 전원 흔들림이 오디오 잡음, USB 끊김, ESP32 리셋으로 나타날 수 있다.

X1200 v1.2 기준으로 전체 UPS output은 `5.1V ±5%, Max 5A`이고, 별도 `5V Power output connector x2 - XH2.54 2-pin`이 있다. 따라서 v1에서는 X1200의 XH2.54 5V OUT 한 개를 커스텀 PCB의 5V 입력으로 사용한다.

주의할 점:

- 5A는 Raspberry Pi 5와 외부 보드가 공유하는 전체 전류 예산으로 본다.
- XH2.54 커넥터 1개당 허용 전류가 별도로 명확히 적힌 자료는 확인되지 않았다.
- 커스텀 PCB 입력부에는 fuse 또는 polyfuse, 전류 측정용 jumper/test pad를 둔다.
- ESP32-S3 근처에는 10uF + 0.1uF decoupling capacitor를 둔다.
- INMP441 각 마이크 전원 근처에는 0.1uF, 가능하면 1uF decoupling capacitor를 둔다.
- PCM5102A 근처에는 10uF + 0.1uF decoupling capacitor를 둔다.
- PAM8403 근처에는 220uF~470uF bulk capacitor와 0.1uF decoupling capacitor를 둔다.
- USB-C VBUS와 X1200 5V OUT을 보드 5V rail에 동시에 직결하지 않는다.

### USB-C

```text
USB-C VBUS -> 전원 감지 또는 보호 회로 optional
USB-C GND  -> GND
USB-C D-   -> 22R -> ESP32-S3 GPIO19
USB-C D+   -> 22R -> ESP32-S3 GPIO20
USB-C CC1  -> 5.1k -> GND
USB-C CC2  -> 5.1k -> GND
```

ESP32-S3는 native USB Serial/JTAG를 사용할 수 있으므로 USB-UART chip은 v1에서 제외한다.

X1200 5V OUT으로 보드를 구동하는 경우 USB-C는 기본적으로 데이터/업로드용이다. USB VBUS를 보드 5V rail에 직접 묶으면 X1200과 USB 포트 사이 역전류 문제가 생길 수 있으므로, v1 PCB에서는 USB VBUS를 분리하거나 보호 회로를 거쳐야 한다.

### BOOT / RESET

```text
3V3
 │
10k
 │
EN / CHIP_PU ── RESET 버튼 ── GND
```

```text
3V3
 │
10k
 │
GPIO0 ── BOOT 버튼 ── GND
```

권장 사용법:

```text
일반 부팅: 버튼 누르지 않음
다운로드 모드: BOOT 누른 상태에서 RESET
```

### Strapping pin 주의

ESP32-S3의 boot 관련 strapping pin은 `GPIO0`, `GPIO3`, `GPIO45`, `GPIO46`이다.

v1에서는 다음 원칙을 둔다.

- `GPIO0`은 BOOT 버튼 외에는 사용하지 않는다.
- `GPIO45`, `GPIO46`은 오디오 신호로 사용하지 않는다.
- `GPIO3`도 가능하면 v1 주요 오디오 신호에서 제외한다.

## 필요한 IO 핀맵 초안

### 주변음 INMP441 2개

```text
ESP32 GPIO4  -> AMB_BCLK -> 주변 L/R INMP441 SCK 공통
ESP32 GPIO5  -> AMB_WS   -> 주변 L/R INMP441 WS 공통
ESP32 GPIO6  <- AMB_SD   <- 주변 L/R INMP441 SD 공통
```

주변음 마이크 선택:

```text
주변 L INMP441 SEL -> GND
주변 R INMP441 SEL -> 3V3
```

### 사용자 INMP441 1개 + PCM5102A 출력

사용자 마이크와 DAC는 I2S clock을 공유한다.

```text
ESP32 GPIO7  -> AUD_BCLK -> 사용자 INMP441 SCK + PCM5102A BCK
ESP32 GPIO8  -> AUD_WS   -> 사용자 INMP441 WS  + PCM5102A LRCK
ESP32 GPIO9  <- VOICE_SD <- 사용자 INMP441 SD
ESP32 GPIO10 -> SPK_DOUT -> PCM5102A DIN
```

사용자 마이크 선택:

```text
사용자 INMP441 SEL -> GND
```

### 라즈베리/PC 연결

v1에서는 USB-C native USB를 기본 통신으로 둔다.

```text
ESP32 GPIO19 -> USB D-
ESP32 GPIO20 -> USB D+
```

SPI는 v1 PCB에서 필수로 넣지 않는다. 다만 다음 버전을 위해 test pad 후보를 남길 수 있다.

```text
SPI SCK / MOSI / MISO / CS: test pad optional
```

## 외부 커넥터 구성

MVP에서는 헤드셋과 보드 사이 선이 길어질 수 있다. 따라서 커넥터는 개별 Dupont 점퍼보다 잠금이 있거나 쉽게 빠지지 않는 형태를 우선 검토한다.

후보:

- JST-GH
- JST-PH
- Molex PicoBlade
- 2.54 mm pin header는 1차 수작업 테스트용으로만 사용

1차 제작에서는 커넥터를 하나로 합친 headset harness 방식도 가능하다.

```text
헤드셋 harness
├─ 주변음 INMP441 L
├─ 주변음 INMP441 R
├─ 사용자 INMP441
└─ 스피커
```

INMP441의 `SEL` / `L/R` 핀은 PCB까지 끌고 오지 않는다. 각 마이크 근처에서 고정한다.

```text
주변음 L INMP441 SEL -> GND
주변음 R INMP441 SEL -> 3V3
사용자 INMP441 SEL  -> GND
```

따라서 각 INMP441 커넥터는 5선 기준으로 잡는다.

### 주변음 INMP441 L 커넥터

```text
1  3V3
2  GND
3  AMB_BCLK
4  AMB_WS
5  AMB_SD
```

`SEL`은 헤드셋 내부의 마이크 쪽에서 GND에 고정한다.

### 주변음 INMP441 R 커넥터

```text
1  3V3
2  GND
3  AMB_BCLK
4  AMB_WS
5  AMB_SD
```

`SEL`은 헤드셋 내부의 마이크 쪽에서 3V3에 고정한다.

### 사용자 INMP441 커넥터

```text
1  3V3
2  GND
3  AUD_BCLK
4  AUD_WS
5  VOICE_SD
```

`SEL`은 헤드셋 내부의 마이크 쪽에서 GND에 고정한다.

### 스피커 커넥터

PAM8403의 bridge output은 GND 기준 출력이 아니다.

```text
1  SPK+
2  SPK-
```

스피커 `SPK-`를 GND에 연결하지 않는다.

## PCM5102A 회로 요구사항

모듈이 아니라 IC 또는 소형 회로를 보드에 넣을 경우 다음 핀 처리가 필요하다.

```text
BCK   <- AUD_BCLK
LRCK  <- AUD_WS
DIN   <- SPK_DOUT
VCC   <- 3V3 또는 5V, 사용 IC/모듈 회로 기준 확인
GND   <- GND
LOUT  -> PAM8403 L input
ROUT  -> optional
```

기본 설정 핀은 모듈 실험 때와 같은 정책을 따른다.

```text
SCK  -> GND
FMT  -> GND
FLT  -> GND
DEMP -> GND
XSMT -> 3V3
```

PCM5102A를 IC로 직접 쓸 경우 데이터시트 기반 decoupling, charge pump capacitor, analog output capacitor 구성이 필요하다.

v1에서 회로 리스크를 줄이려면 PCM5102A breakout 회로를 그대로 참고해 보드에 이식한다.

## PAM8403 회로 요구사항

```text
VCC   <- 5V rail
GND   <- GND
L_IN  <- PCM5102A LOUT
R_IN  <- optional, mono면 L만 사용 가능
L_OUT+ -> speaker+
L_OUT- -> speaker-
```

입력에는 필요 시 coupling capacitor와 volume/gain 조정 저항을 둔다.

v1에서는 mono speaker 1개 기준으로 L channel만 사용한다.

## 테스트 패드

v1에서는 디버깅을 위해 다음 test pad를 둔다.

```text
3V3
5V
GND
EN
GPIO0
USB D+
USB D-
AMB_BCLK
AMB_WS
AMB_SD
AUD_BCLK
AUD_WS
VOICE_SD
SPK_DOUT
PCM5102A LOUT
PAM8403 L_IN
SPK+
SPK-
```

모든 GPIO를 header로 빼지는 않지만, 오디오 경로의 핵심 신호는 test pad로 남긴다.

## v1에서 제외할 것

- MAX9814 analog mic 회로
- ESP32 모든 GPIO header
- 배터리 충전 회로
- 무선 통신 회로 추가
- 자동 BOOT/RESET transistor 회로
- SPI 라즈베리 연결 본구현
- 3채널 정밀 동기화를 위한 TDM codec

## 남은 결정 사항

1. PCM5102A를 IC로 직접 넣을지, 검증된 모듈 회로를 복제할지 결정.
2. PAM8403을 IC로 직접 넣을지, 모듈 회로를 복제할지 결정.
3. v1에서 SPI test pad를 남길지 결정.
4. 보드 크기 목표를 정해야 한다. 외부 보드이므로 1차는 `40 mm x 60 mm` 이하를 우선 목표로 둔다.

## 1차 제작 방침

v1은 작동 검증용이다.

따라서 우선순위는 다음이다.

1. 부팅/업로드 안정성
2. INMP441 3개 입력 확인
3. PCM5102A/PAM8403 출력 확인
4. 오디오 지터/노이즈 확인
5. 헤드셋-외부 보드 사이 배선 안정성 확인
6. 소형화

최종 초소형화는 v2에서 진행한다.

제작 전 회로 리뷰와 보드 수령 후 bring-up 순서는 [2026-08-09 커스텀 PCB v1 제작 전 체크리스트](custom-pcb-v1-bringup-checklist-2026-08-09.md)를 따른다.

KiCad 회로도 초안 작성은 [2026-08-09 커스텀 PCB v1 회로도 작성 계획](custom-pcb-v1-schematic-plan-2026-08-09.md)을 따른다.
