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

MVP 1차 검증은 `3M PELTOR Optime 105 / H10A + ESP32-WROOM-32D 1개 + 주변 I2S MEMS 마이크 2개 + analog 붐 마이크/MAX9814 + PCM5102A DAC + 보유 PAM8403 amp/8Ω 3W 스피커 2개 + Raspberry Pi GPIO SPI` 구성을 우선한다.

```mermaid
flowchart LR
    L["주변음 L I2S MEMS Mic"] --> I2S0["ESP32 I2S0 RX"]
    R["주변음 R I2S MEMS Mic"] --> I2S0
    B["시중 analog boom mic"] --> P["MAX9814 preamp"]
    P --> ADC["ESP32 ADC1"]
    I2S0 --> ESP["ESP32-WROOM-32D"]
    ADC --> ESP
    ESP <-->|"SPI 유선 오디오 프레임"| PI["Raspberry Pi 5 / AI 처리"]
    PI --> ESP
    ESP --> I2S1TX["ESP32 I2S1 TX"]
    I2S1TX --> DAC["PCM5102A stereo DAC"]
    DAC --> AMP["보유 PAM8403 stereo amp"]
    AMP --> SL["왼쪽 8Ω 3W 스피커"]
    AMP --> SR["오른쪽 8Ω 3W 스피커"]
```

핵심 판단:

- `I2S`는 마이크와 스피커 쪽 오디오 데이터 통신용이다.
- `SPI`는 ESP32와 Raspberry Pi 사이의 유선 데이터 송수신용이다.
- ESP32 개발보드의 Micro-USB는 전원, 업로드, UART 디버그용으로 남기고, 본 오디오 통신은 GPIO SPI로 검토한다.
- 시중 analog 붐 마이크는 바로 ESP32 I2S에 연결하지 않고, MAX9814 preamp를 거쳐 ESP32 ADC1로 입력한다.
- 출력은 이미 보유한 PAM8403 stereo amp와 8Ω 3W 스피커 2개를 쓰며, ESP32 I2S와 PAM8403 사이에 PCM5102A stereo DAC가 필요하다.
- PCM5102A와 PAM8403은 stereo 기준 각각 1개씩만 필요하다. PCM5102A가 L/R analog 출력을 만들고, PAM8403 1개가 스피커 2개를 구동한다.
- 전원은 5V 2A 보조배터리 하나에서 쓰되, PAM8403은 ESP32 5V 핀을 거치지 않고 배터리 5V에서 직접 분기한다.

## 3. MVP 최소 구성

| 구분 | MVP 부품 | 수량 | 연결 인터페이스 | 목적 |
|---|---|---:|---|---|
| 제어/브릿지 | ESP32-WROOM-32D 개발보드 | 보유 1개 | I2S, SPI | 헤드셋 오디오 허브 |
| AI 처리 | Raspberry Pi 5 8GB | 보유/팀 장비 | SPI | AI 모델 처리 및 오디오 프레임 송수신 |
| 기구 베이스 | 3M PELTOR Optime 105 / H10A | 1개 | 물리 장착 | NRR 30dB 방음, 스피커/마이크 장착 베이스 |
| 주변음 입력 | I2S MEMS 마이크 | 2개 | I2S0 RX | 좌/우 외부 소리 수집 |
| 사용자 음성 입력 | 시중 analog electret boom mic | 1개 | MAX9814 -> ADC1 | 실제 제품형 붐 마이크 역할 |
| 붐 마이크 preamp | MAX9814 mic amplifier | 1개 | analog -> ADC1 | mic bias/증폭/AGC |
| 출력 DAC | PCM5102A I2S stereo DAC | 1개 | I2S1 TX -> analog L/R | ESP32 I2S 출력을 PAM8403 입력으로 변환 |
| 내부 출력 amp | PAM8403 stereo amp | 보유 2개, 1개 사용 | analog L/R | 좌/우 스피커 출력 |
| 출력 확인 | 8Ω 3W 스피커 | 보유 2개 | amp OUT+/- | 헤드셋 내부 출력 검증 |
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

1차 MVP에서는 시중 analog electret boom mic를 사용하되, ESP32에 직접 넣지 않고 MAX9814 mic preamp를 거쳐 ADC1로 입력한다.

| ESP32 / 전원 | MAX9814 / 붐 마이크 | 설명 |
|---|---|---|
| `3V3` 또는 `5V` | `VIN` | MAX9814 전원 |
| `GND` | `GND` | 공통 GND |
| `ADC1` | `OUT` | 증폭된 analog 음성 입력 |
| MAX9814 mic input | analog boom mic | electret mic 신호 입력 |

시중 붐 마이크 구매 시에는 USB/Bluetooth 제품보다 3.5mm 또는 납땜 가능한 analog electret 제품을 우선한다. TRS/TRRS 핀맵, mic bias 필요 여부, 지향성, 감도, 임피던스, 분해 가능 여부를 확인한다.

직접 구현하는 경우에는 electret mic capsule을 구부러지는 붐대나 튜브 끝에 고정하고, 케이블을 MAX9814 mic input으로 넣는다. 시중 3.5mm 붐마이크를 쓰는 경우에는 선을 바로 자르기보다 3.5mm 암잭 breakout 또는 연장선을 이용해 MIC/GND를 확인한 뒤 MAX9814에 연결하는 편이 안전하다.

### 4.3 내부 스피커 출력

MVP에서는 보유 중인 PAM8403 stereo amp와 8Ω 3W 스피커 2개를 사용한다. PAM8403은 analog 입력이므로 ESP32 I2S 출력과 PAM8403 사이에 PCM5102A stereo DAC를 둔다.

`ESP32 I2S -> PAM8403` 직접 연결은 불가능하다. ESP32 I2S 출력은 `BCLK`, `LRCLK`, `DATA` 디지털 신호이고, PAM8403 입력은 analog `L`, `R`, `GND` 신호이기 때문이다.

| ESP32 / 전원 | PCM5102A / PAM8403 | 설명 |
|---|---|---|
| `BCLK1` | PCM5102A `BCLK` | I2S bit clock |
| `WS1` / `LRCLK1` | PCM5102A `LRCLK/WSEL` | left/right clock |
| `DOUT1` | PCM5102A `DIN` | stereo digital audio |
| PCM5102A `L/R OUT` | PAM8403 `L/R IN` | analog stereo 입력 |
| PAM8403 `OUT L/R` | 8Ω 3W 스피커 2개 | 각 소형 스피커 연결 |

PAM8403은 스피커 구동용 class-D amp이므로 귀컵 내부에 보유 스피커를 장착하는 방식이 현재 시연 목표와 맞다.

### 4.4 전원 분배

5V 2A 보조배터리 하나를 쓰되, 전류가 큰 PAM8403은 ESP32 보드의 5V 핀에서 따지 않고 배터리 5V에서 직접 분기한다.

```text
5V 2A 보조배터리
├─ ESP32 Micro-USB
├─ PAM8403 VCC
├─ PCM5102A VIN
└─ MAX9814 VIN

모든 GND 공통
```

PAM8403을 ESP32 5V/VIN 핀 뒤에 매달면 볼륨이 커질 때 ESP32 리셋, 전압 강하, 오디오 잡음이 생길 수 있다.

### 4.5 Raspberry Pi 5와 ESP32 송수신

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
| ADC | 시중 analog 붐 마이크 입력 | MAX9814 출력 analog 신호를 ESP32 ADC1로 읽음 | 노이즈/샘플링 품질 확인 필요 |
| DAC | ESP32 출력 -> PAM8403 입력 | I2S digital audio를 analog L/R로 변환 | PCM5102A 같은 stereo I2S DAC 구매 필요 |

## 6. 검증 순서

1. 주변음 L/R I2S MEMS 마이크 2개가 ESP32에서 stereo PCM으로 읽히는지 확인한다.
2. 시중 analog 붐 마이크 + MAX9814 출력이 ESP32 ADC1에서 안정적으로 읽히는지 확인한다.
3. PCM5102A + PAM8403으로 좌/우 8Ω 3W 스피커 출력이 되는지 확인한다.
4. Raspberry Pi SPI master와 ESP32 SPI slave 사이에 dummy audio frame을 주고받는다.
5. ESP32 -> Pi 방향으로 마이크 frame을 보내고 Pi에서 저장/파형 확인을 한다.
6. Pi -> ESP32 방향으로 테스트 tone 또는 처리된 PCM frame을 보내 스피커로 출력한다.
7. 마지막으로 `마이크 입력 -> Pi 처리 -> 스피커 출력` 왕복 지연과 끊김을 측정한다.

## 7. 누락되면 안 되는 확인 항목

| 확인 항목 | 이유 | 담당/상태 |
|---|---|---|
| ESP32-WROOM-32D에서 I2S0 RX + I2S1 TX + ADC1 동시 운용 가능성 | 이 구성이 안 되면 ESP32 2개 또는 audio codec으로 구조 변경 필요 | 직접 확인 필요 |
| SPI 실효 대역폭 | raw PCM 3ch 입력 + 2ch 출력에 충분한지 확인 필요 | 직접 측정 필요 |
| Pi AI 모델 입력 형식 | sample rate, bit depth, mono/stereo 요구사항 확인 | 모델 담당과 협의 |
| AI 처리 결과 형식 | PCM 출력인지 gain/filter 명령인지에 따라 ESP32 출력 방식이 달라짐 | 모델 담당과 협의 |
| 보유 스피커 장착 가능성 | 3M 귀마개형 헤드셋 귀컵 내부에 8Ω 3W 스피커를 넣을 수 있는지 확인 | 하드웨어 확인 |
| H10A 내부 공간 | H10A 귀컵 내부에 스피커, 주변 마이크, 배선을 넣을 수 있는지 확인 | 하드웨어 확인 |
| 전원 분배 | 5V 2A 배터리에서 ESP32와 PAM8403을 병렬 분기했을 때 리셋/잡음이 없는지 확인 | 실험 시 확인 |
| 시중 붐 마이크 출력 방식 | analog electret 제품이면 MAX9814와 조합 가능 | 구매 전 확인 |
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
-> PCM5102A DAC
-> PAM8403
-> 8Ω 3W 스피커 1개
```

이 1ch 왕복 경로가 성립하면 다음 순서로 확장한다.

1. 주변음 L/R 2ch 입력으로 확장.
2. analog 붐 마이크 + MAX9814 + ADC1 입력 추가.
3. 출력 L/R 2ch 확장.
4. AI 모델 처리 결과를 실제 출력 경로에 연결.

## 9. Slack 공유용 정리

오늘 ESP32-헤드셋 기본 오디오 입출력 경로를 MVP 기준으로 갱신했습니다. 1차 구조는 `3M PELTOR Optime 105 / H10A + ESP32-WROOM-32D 1개 + 주변 I2S MEMS 마이크 2개 + analog 붐 마이크/MAX9814 + PCM5102A DAC + 보유 PAM8403 amp/8Ω 3W 스피커 2개 + Raspberry Pi GPIO SPI`입니다. 주변음은 좌/우 I2S 마이크 2개로 stereo 입력, 사용자 음성은 시중 analog electret boom mic 또는 직접 구현한 electret 붐마이크를 MAX9814 preamp와 ESP32 ADC1로 입력합니다. 출력은 ESP32 I2S -> PCM5102A -> PAM8403 -> 내부 스피커 순서이며, PCM5102A와 PAM8403은 stereo 기준 각각 1개씩만 필요합니다. Raspberry Pi와 ESP32 사이 본 통신은 Micro-USB가 아니라 GPIO SPI를 우선 검토합니다.

## 10. 참고한 공식/제조사 자료

- Espressif ESP32 I2S 문서: ESP32는 I2S peripheral 2개를 제공하며, I2S는 디지털 오디오 장치 간 데이터 전송에 쓰이는 동기식 serial protocol이다.  
  https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/i2s.html
- Espressif ESP32-DevKitC 문서: Micro-USB와 USB-to-UART bridge, GPIO breakout, 내부 flash 관련 pin 주의 사항을 확인했다.  
  https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/index.html
- Raspberry Pi GPIO/SPI 문서: SPI0의 MOSI, MISO, SCLK, CE0 header pin 매핑을 확인했다.  
  https://www.raspberrypi.com/documentation/computers/raspberry-pi.html
- Adafruit I2S MEMS Microphone pinout: BCLK, DOUT, LRCLK, SEL 역할과 left/right channel 선택 방식을 확인했다.  
  https://learn.adafruit.com/adafruit-i2s-mems-microphone-breakout/pinouts
- Adafruit MAX9814 제품 설명: electret mic용 bias, preamp, AGC와 ADC 입력용 analog output 구성을 확인했다.  
  https://www.adafruit.com/product/1713
- Adafruit PCM5102A 제품 설명: ESP32 I2S stereo output을 analog line output으로 변환하는 DAC 후보로 확인했다.  
  https://www.adafruit.com/product/6250
