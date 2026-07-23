# ESP32-헤드셋 기본 오디오 입출력 경로 MVP 초안

작성일: 2026-07-23  
상태: 수락  
중요도: 높음  
담당: 조수현

## 1. 오늘 할 일

헤드셋의 외부(주변) 마이크, 붐 마이크, 내부 스피커를 ESP32 또는 유사 장치와 연결하고, Raspberry Pi 5와 오디오 데이터를 주고받는 기본 경로를 MVP 기준으로 정리한다.

완료 기준은 다음과 같다.

- 헤드셋 -> ESP32 -> Raspberry Pi -> ESP32 -> 헤드셋으로 이어지는 기본 오디오 입출력 경로가 문서 또는 다이어그램으로 정리됨.
- MVP에서 먼저 검증할 최소 구성과 필요한 부품/연결 방식이 식별됨.
- I2S, ADC/DAC, 앰프, SPI 같은 인터페이스의 역할과 선택 이유가 정리됨.

## 2. 결론 요약

MVP 1차 검증은 `ESP32-WROOM-32D 1개 + I2S MEMS 마이크 3개 + MAX98357A I2S amp 2개 + Raspberry Pi GPIO SPI` 구성을 우선한다.

```mermaid
flowchart LR
    L["주변음 L I2S MEMS Mic"] --> I2S0["ESP32 I2S0 RX"]
    R["주변음 R I2S MEMS Mic"] --> I2S0
    B["붐 I2S MEMS Mic"] --> I2S1RX["ESP32 I2S1 RX"]
    I2S0 --> ESP["ESP32-WROOM-32D"]
    I2S1RX --> ESP
    ESP <-->|"SPI 유선 오디오 프레임"| PI["Raspberry Pi 5 / AI 처리"]
    PI --> ESP
    ESP --> I2S1TX["ESP32 I2S1 TX"]
    I2S1TX --> A1["MAX98357A L amp"]
    I2S1TX --> A2["MAX98357A R amp"]
    A1 --> SL["왼쪽 내부 스피커"]
    A2 --> SR["오른쪽 내부 스피커"]
```

핵심 판단:

- `I2S`는 마이크와 스피커 쪽 오디오 데이터 통신용이다.
- `SPI`는 ESP32와 Raspberry Pi 사이의 유선 데이터 송수신용이다.
- ESP32 개발보드의 Micro-USB는 전원, 업로드, UART 디버그용으로 남기고, 본 오디오 통신은 GPIO SPI로 검토한다.
- 시중 아날로그 붐 마이크는 바로 ESP32 I2S에 연결하기 어렵기 때문에, 1차 MVP에서는 I2S MEMS 마이크를 붐 위치에 달아 검증한다.

## 3. MVP 최소 구성

| 구분 | MVP 부품 | 수량 | 연결 인터페이스 | 목적 |
|---|---|---:|---|---|
| 제어/브릿지 | ESP32-WROOM-32D 개발보드 | 보유 1개 | I2S, SPI | 헤드셋 오디오 허브 |
| AI 처리 | Raspberry Pi 5 8GB | 보유/팀 장비 | SPI | AI 모델 처리 및 오디오 프레임 송수신 |
| 주변음 입력 | I2S MEMS 마이크 | 2개 | I2S0 RX | 좌/우 외부 소리 수집 |
| 사용자 음성 입력 | I2S MEMS 마이크 | 1개 | I2S1 RX | 붐 마이크 역할 |
| 내부 출력 | MAX98357A I2S mono amp | 2개 | I2S1 TX | 좌/우 스피커 출력 |
| 출력 확인 | 4-8Ω 소형 스피커 | 2개 | amp OUT+/- | 헤드폰 유닛 전 출력 검증 |
| 배선 | 점퍼선, 브레드보드/만능기판 | 필요 수량 | GPIO | SPI/I2S 임시 배선 |
| 전원 | 5V 전원 | 1개 | 5V/GND | ESP32와 앰프 전원 안정화 |

## 4. 연결 구조

### 4.1 주변음 L/R 마이크

주변음은 방향감을 보기 위해 좌/우 2채널로 잡는다. I2S MEMS 마이크 2개를 같은 I2S 버스에 묶고 `SEL` 핀만 다르게 연결한다.

| ESP32 / 전원 | 왼쪽 마이크 | 오른쪽 마이크 | 설명 |
|---|---|---|---|
| `BCLK0` | `BCLK` | `BCLK` | bit clock 공유 |
| `WS0` / `LRCLK0` | `LRCLK` | `LRCLK` | left/right clock 공유 |
| `DIN0` | `DOUT` | `DOUT` | 두 마이크 데이터 라인 공유 |
| `3V3` | `3V` | `3V` | 마이크 전원 |
| `GND` | `GND`, `SEL` | `GND` | 왼쪽 채널 선택 |
| `3V3` | - | `SEL` | 오른쪽 채널 선택 |

### 4.2 붐 마이크

1차 MVP에서는 시중 붐 마이크 대신 I2S MEMS 마이크 1개를 붐 위치에 달아 사용자 음성 입력 경로를 먼저 검증한다.

| ESP32 / 전원 | 붐 마이크 | 설명 |
|---|---|---|
| `BCLK1` | `BCLK` | I2S1 clock |
| `WS1` / `LRCLK1` | `LRCLK` | I2S1 word select |
| `DIN1` | `DOUT` | 붐 마이크 오디오 입력 |
| `3V3` | `3V` | 마이크 전원 |
| `GND` | `GND`, `SEL` | mono left slot으로 사용 |

시중 붐 마이크를 쓰는 경우에는 출력 방식이 analog인지, USB인지, Bluetooth인지, I2S인지 먼저 확인해야 한다. 특히 analog electret 붐 마이크라면 mic bias, preamp, ADC 또는 I2S audio codec이 필요하다.

### 4.3 내부 스피커 출력

MVP에서는 MAX98357A I2S mono amp 2개로 좌/우 소형 스피커를 먼저 울린다.

| ESP32 / 전원 | 왼쪽 amp | 오른쪽 amp | 설명 |
|---|---|---|---|
| `BCLK1` | `BCLK` | `BCLK` | 붐 마이크와 clock 공유 가능 |
| `WS1` / `LRCLK1` | `LRC` | `LRC` | 좌/우 clock 공유 |
| `DOUT1` | `DIN` | `DIN` | stereo 오디오 데이터 |
| `5V` 또는 `3V3` | `VIN` | `VIN` | amp 전원 |
| `GND` | `GND` | `GND` | 공통 GND |
| speaker | `OUT+/-` | `OUT+/-` | 각 소형 스피커 연결 |

MAX98357A는 스피커 구동용 I2S class-D amp이므로, 실제 헤드폰 유닛을 직접 연결하기 전에는 4-8Ω 소형 스피커로 출력 경로를 먼저 검증한다.

### 4.4 Raspberry Pi 5와 ESP32 송수신

Raspberry Pi와 ESP32 사이의 본 통신은 GPIO SPI로 검토한다. Raspberry Pi는 SPI master, ESP32는 SPI slave가 되는 구성이 자연스럽다.

| Raspberry Pi SPI0 | ESP32 | 설명 |
|---|---|---|
| `MOSI` / GPIO10 / pin 19 | ESP32 SPI input | Pi -> ESP32 출력 프레임 |
| `MISO` / GPIO9 / pin 21 | ESP32 SPI output | ESP32 -> Pi 마이크 프레임 |
| `SCLK` / GPIO11 / pin 23 | ESP32 SPI clock | Pi가 clock 제공 |
| `CE0` / GPIO8 / pin 24 | ESP32 chip select | SPI 장치 선택 |
| `GND` | `GND` | 공통 기준 전압 |
| 선택 GPIO | `READY/IRQ` | ESP32 버퍼 준비 알림용 |

Micro-USB는 보통 USB-to-UART bridge를 거쳐 ESP32 UART에 연결된다. 따라서 Micro-USB는 본 오디오 스트리밍용 SPI가 아니라 전원, 펌웨어 업로드, 디버그 로그 확인용으로 분리한다.

## 5. 인터페이스 선택 이유

| 인터페이스 | 이번 MVP에서의 역할 | 선택 이유 | 주의점 |
|---|---|---|---|
| I2S | 마이크 입력, 스피커 출력 | 디지털 오디오용 표준 인터페이스이며 ESP32가 I2S peripheral 2개를 제공 | I2C와 혼동 금지 |
| SPI | ESP32-Pi 오디오 프레임 송수신 | UART보다 대역폭 여유가 있고 유선 안정성이 좋음 | Pi GPIO와 ESP32 GPIO를 별도 배선해야 함 |
| UART | 디버그/저속 실험 | Micro-USB로 바로 접근 가능 | 3ch 입력 + 2ch 출력 raw audio 본통신에는 부족할 수 있음 |
| ADC/audio codec | 시중 아날로그 붐 마이크 후속 후보 | analog mic를 I2S로 바꿔 ESP32에 입력 가능 | 1차 MVP보다 회로/설정 난도가 높음 |
| DAC/headphone amp | 실제 헤드폰 출력 후속 후보 | 헤드폰 유닛 구동에 적합 | MAX98357A는 작은 스피커 검증용으로 먼저 사용 |

## 6. 검증 순서

1. 주변음 L/R I2S MEMS 마이크 2개가 ESP32에서 stereo PCM으로 읽히는지 확인한다.
2. 붐 위치 I2S MEMS 마이크 1개가 별도 입력으로 읽히는지 확인한다.
3. MAX98357A 2개로 좌/우 소형 스피커 출력이 되는지 확인한다.
4. Raspberry Pi SPI master와 ESP32 SPI slave 사이에 dummy audio frame을 주고받는다.
5. ESP32 -> Pi 방향으로 마이크 frame을 보내고 Pi에서 저장/파형 확인을 한다.
6. Pi -> ESP32 방향으로 테스트 tone 또는 처리된 PCM frame을 보내 스피커로 출력한다.
7. 마지막으로 `마이크 입력 -> Pi 처리 -> 스피커 출력` 왕복 지연과 끊김을 측정한다.

## 7. 누락되면 안 되는 확인 항목

| 확인 항목 | 이유 | 담당/상태 |
|---|---|---|
| ESP32-WROOM-32D에서 I2S0 RX + I2S1 RX/TX 동시 운용 가능성 | 이 구성이 안 되면 ESP32 2개 또는 audio codec으로 구조 변경 필요 | 직접 확인 필요 |
| SPI 실효 대역폭 | raw PCM 3ch 입력 + 2ch 출력에 충분한지 확인 필요 | 직접 측정 필요 |
| Pi AI 모델 입력 형식 | sample rate, bit depth, mono/stereo 요구사항 확인 | 모델 담당과 협의 |
| AI 처리 결과 형식 | PCM 출력인지 gain/filter 명령인지에 따라 ESP32 출력 방식이 달라짐 | 모델 담당과 협의 |
| 실제 헤드폰 스피커 임피던스 | MAX98357A 또는 headphone amp 선택에 영향 | 하드웨어 확인 |
| 시중 붐 마이크 출력 방식 | analog mic라면 codec/ADC가 필요 | 구매 전 확인 |
| 전원/노이즈/GND | 마이크 잡음, amp 잡음, SPI 오류에 영향 | 실험 시 확인 |

## 8. MVP에서 먼저 검증할 최소 구성

가장 작은 데모 목표는 다음과 같다.

```text
I2S MEMS 마이크 1개
-> ESP32
-> SPI
-> Raspberry Pi
-> 테스트 처리 또는 그대로 반환
-> SPI
-> ESP32
-> MAX98357A 1개
-> 소형 스피커 1개
```

이 1ch 왕복 경로가 성립하면 다음 순서로 확장한다.

1. 주변음 L/R 2ch 입력으로 확장.
2. 붐 마이크 1ch 추가.
3. 출력 L/R 2ch 확장.
4. AI 모델 처리 결과를 실제 출력 경로에 연결.

## 9. Slack 공유용 정리

오늘 ESP32-헤드셋 기본 오디오 입출력 경로를 MVP 기준으로 정리했습니다. 1차 구조는 `ESP32-WROOM-32D 1개 + I2S MEMS 마이크 3개 + MAX98357A I2S amp 2개 + Raspberry Pi GPIO SPI`입니다. 주변음은 좌/우 I2S 마이크 2개로 stereo 입력, 붐 마이크는 우선 I2S MEMS 1개로 mono 입력, 출력은 MAX98357A 2개로 좌/우 소형 스피커를 울리는 방식입니다. Raspberry Pi와 ESP32 사이 본 통신은 Micro-USB가 아니라 GPIO SPI를 우선 검토합니다. Micro-USB는 전원/업로드/UART 디버그용으로 분리합니다. 먼저 1ch 마이크 입력 -> Pi 송수신 -> 1ch 스피커 출력 왕복 경로를 검증한 뒤, 주변음 2ch + 붐 1ch + 출력 2ch로 확장하는 순서가 현실적입니다.

## 10. 참고한 공식/제조사 자료

- Espressif ESP32 I2S 문서: ESP32는 I2S peripheral 2개를 제공하며, I2S는 디지털 오디오 장치 간 데이터 전송에 쓰이는 동기식 serial protocol이다.  
  https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/i2s.html
- Espressif ESP32-DevKitC 문서: Micro-USB와 USB-to-UART bridge, GPIO breakout, 내부 flash 관련 pin 주의 사항을 확인했다.  
  https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/index.html
- Raspberry Pi GPIO/SPI 문서: SPI0의 MOSI, MISO, SCLK, CE0 header pin 매핑을 확인했다.  
  https://www.raspberrypi.com/documentation/computers/raspberry-pi.html
- Adafruit I2S MEMS Microphone pinout: BCLK, DOUT, LRCLK, SEL 역할과 left/right channel 선택 방식을 확인했다.  
  https://learn.adafruit.com/adafruit-i2s-mems-microphone-breakout/pinouts
- Adafruit MAX98357A pinout: I2S amp의 LRC, BCLK, DIN 역할과 4Ω 이상 speaker 구동 조건을 확인했다.  
  https://learn.adafruit.com/adafruit-max98357-i2s-class-d-mono-amp/pinouts
