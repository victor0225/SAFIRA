# ESP32 오디오 브릿지 조사 및 배선안

작성일: 2026-07-13  
담당: 조수현  
프로젝트: SAFIRA 전술 헤드셋

## 1. 완료 기준

ESP32를 활용하여 헤드셋의 주변 마이크와 붐 마이크에서 들어오는 소리를 Raspberry Pi 5 8GB로 보내고, AI 처리 후 Raspberry Pi에서 다시 ESP32를 통해 헤드폰 내부 스피커로 출력하는 전체 방안을 조사하고 정리한다.

## 2. 회의 맥락 요약

- 제품 목표는 전술 헤드셋이다.
- 방음 자체는 헤드셋 물리 구조에 맡기고, 전자적으로는 총소리 같은 위험음을 작게 들리게 하거나 필요한 소리를 다시 재생하는 방향이다.
- 주변 목소리와 위험음은 주변 마이크로 입력받는다.
- 사용자 음성은 붐 마이크로 입력받는다.
- ESP32는 헤드셋 쪽 마이크/스피커와 Raspberry Pi 사이의 중간 오디오 통로 역할을 한다.
- Raspberry Pi 5 8GB 2대는 팀 전체 시스템에서 고정 장비로 사용한다.
- 장거리 통신 방식과 AI 모델 학습/정확도 조사는 다른 팀원이 맡는다.

## 3. 선택한 구조

최종 조사 방향은 `ESP32-WROOM-32D 1개 + I2S 오디오 + Raspberry Pi GPIO SPI 연결`이다.

```text
주변음 L I2S 마이크 ┐
주변음 R I2S 마이크 ├─ I2S0 RX ┐
붐 I2S 마이크 ────── I2S1 RX ├─ ESP32-WROOM-32D ─ SPI ─ Raspberry Pi 5 ─ AI 처리
스피커 L/R 출력  <──── I2S1 TX ┘
```

Micro-USB는 ESP32의 본 오디오 통신용 SPI 포트가 아니다. 일반 ESP32-WROOM-32D 개발보드의 Micro-USB는 USB-to-UART bridge를 거쳐 ESP32 UART에 연결된다. 따라서 Micro-USB는 전원, 펌웨어 업로드, UART 디버그/저속 실험용으로 두고, 안정적인 오디오 스트리밍 본 통신은 Raspberry Pi GPIO와 ESP32 GPIO를 직접 연결하는 SPI 방식을 우선 검토한다.

## 4. 무선 대신 유선을 우선하는 이유

Bluetooth나 Wi-Fi는 페어링 이후에도 데이터를 주고받는 동안 전파를 방사한다. 암호화, 비공개 페어링, 낮은 송신 출력은 가능하지만 RF 탐지 장비가 "무언가 송신 중"이라는 사실을 감지할 가능성은 남는다.

전술 환경에서는 다음 이유로 유선 구성이 더 설명하기 쉽다.

- RF 방출이 없어 탐지 가능성을 낮출 수 있다.
- 지연시간과 끊김을 예측하기 쉽다.
- 배터리 부담이 줄어든다.
- 재밍과 간섭에 강하다.
- 프로토타입 디버깅이 쉽다.

## 5. I2S 핀 역할

| 핀 이름 | 의미 | 역할 |
|---|---|---|
| `BCLK` | Bit Clock | 오디오 데이터의 각 bit를 읽거나 쓰는 박자 신호 |
| `WS`, `LRCLK`, `LRC` | Word Select, Left/Right Clock | 현재 데이터가 Left 채널인지 Right 채널인지 구분 |
| `DATA_IN`, `DIN` | ESP32 기준 입력 | 마이크의 `DOUT`에서 나온 오디오 데이터가 ESP32로 들어오는 선 |
| `DATA_OUT`, `DOUT` | ESP32 기준 출력 | ESP32가 DAC/앰프의 `DIN`으로 내보내는 오디오 데이터 선 |
| `SEL` | Channel Select | I2S 마이크가 Left slot에 실릴지 Right slot에 실릴지 선택 |

주의: `I2S`는 오디오 데이터용이고, `I2C`는 센서 설정 같은 저속 제어용이다. 이번 오디오 경로에는 `I2S`를 사용한다.

## 6. 마이크 구성

### 6.1 주변음 마이크

주변음은 좌우 방향감이 중요하므로 2개를 쓴다.

- 왼쪽 귀컵: I2S MEMS 마이크 1개
- 오른쪽 귀컵: I2S MEMS 마이크 1개
- 두 마이크는 같은 I2S 버스의 `BCLK`, `WS`, `DATA`를 공유한다.
- 왼쪽 마이크 `SEL`은 `GND`, 오른쪽 마이크 `SEL`은 `3V3`에 묶어 Left/Right slot을 나눈다.

```text
ESP32 I2S0 BCLK  ->  왼쪽 마이크 BCLK + 오른쪽 마이크 BCLK
ESP32 I2S0 WS    ->  왼쪽 마이크 LRCLK + 오른쪽 마이크 LRCLK
ESP32 I2S0 DIN   <-  왼쪽 마이크 DOUT + 오른쪽 마이크 DOUT
ESP32 3V3        ->  두 마이크 3V
ESP32 GND        ->  두 마이크 GND

왼쪽 마이크 SEL  ->  GND
오른쪽 마이크 SEL ->  3V3
```

ESP32 GPIO 사용량은 `BCLK0`, `WS0`, `DIN0` 총 3개다. 전원까지 포함하면 마이크 묶음으로 가는 주요 선은 `3V3`, `GND`, `BCLK0`, `WS0`, `DIN0` 5가닥이다.

### 6.2 붐 마이크

붐 마이크는 사용자 음성용이므로 mono 1개로 시작한다. 프로토타입 단계에서는 주변음 마이크와 같은 I2S MEMS 마이크를 붐 끝에 배치하는 것이 가장 단순하다.

```text
ESP32 I2S1 BCLK  ->  붐 마이크 BCLK
ESP32 I2S1 WS    ->  붐 마이크 LRCLK
ESP32 I2S1 DIN   <-  붐 마이크 DOUT
ESP32 3V3        ->  붐 마이크 3V
ESP32 GND        ->  붐 마이크 GND
붐 마이크 SEL    ->  GND
```

ESP32 GPIO 사용량은 `BCLK1`, `WS1`, `DIN1` 총 3개다. 단, `BCLK1`과 `WS1`은 출력 앰프/DAC와 공유할 수 있다.

## 7. 출력 구성

초기 실험은 두 가지 후보가 있다.

### 후보 A: MAX98357A I2S mono amp 2개

- 장점: 작은 스피커를 바로 울릴 수 있어 시연이 쉽다.
- 단점: 헤드폰 드라이버라기보다 스피커 앰프에 가깝다.
- 구성: 왼쪽용 1개, 오른쪽용 1개.

```text
ESP32 I2S1 BCLK  ->  왼쪽 앰프 BCLK + 오른쪽 앰프 BCLK
ESP32 I2S1 WS    ->  왼쪽 앰프 LRC + 오른쪽 앰프 LRC
ESP32 I2S1 DOUT  ->  왼쪽 앰프 DIN + 오른쪽 앰프 DIN
5V or 3V3        ->  앰프 VIN
GND              ->  앰프 GND
앰프 OUT+/-       ->  각 스피커
```

### 후보 B: PCM5102 계열 stereo I2S DAC

- 장점: stereo line output이 깔끔하고 헤드폰/오디오 회로 확장성이 좋다.
- 단점: DAC 출력만으로는 일반적으로 헤드폰을 직접 강하게 구동하기 어렵고, 별도 headphone amp가 필요할 수 있다.

## 8. Raspberry Pi 5와 ESP32 SPI 연결

SPI는 Micro-USB가 아니라 GPIO 핀끼리 연결해야 한다.

```text
Raspberry Pi SPI0 MOSI  ->  ESP32 SPI input
Raspberry Pi SPI0 MISO  <-  ESP32 SPI output
Raspberry Pi SPI0 SCLK  ->  ESP32 SPI clock
Raspberry Pi SPI0 CE0   ->  ESP32 chip select
Raspberry Pi GND        --- ESP32 GND
선택: ESP32 READY/IRQ   ->  Raspberry Pi GPIO 1개
```

SPI 통신에서는 Raspberry Pi를 master, ESP32를 slave로 두는 구성이 자연스럽다. Raspberry Pi가 일정 주기로 ESP32에서 마이크 프레임을 읽고, 동시에 처리된 출력 프레임을 ESP32에 보내는 방식으로 설계한다.

## 9. 예상 GPIO 사용량

| 용도 | ESP32 GPIO 수 | 설명 |
|---|---:|---|
| I2S0 주변음 stereo 입력 | 3 | `BCLK0`, `WS0`, `DIN0` |
| I2S1 붐 입력 + stereo 출력 | 4 | `BCLK1`, `WS1`, `DIN1`, `DOUT1` |
| SPI 통신 | 4 | `SCLK`, `MOSI`, `MISO`, `CS` |
| READY/IRQ 선택선 | 1 | 버퍼 준비 상태 알림용, 선택 |
| 합계 | 11-12 | WROOM-32D 1개로 핀 수는 가능 범위 |

주의해야 할 핀:

- `GPIO6~GPIO11`은 일반적으로 ESP32 내부 flash와 연결되어 있어 사용을 피한다.
- 부팅 strap 핀인 `GPIO0`, `GPIO2`, `GPIO12`, `GPIO15`는 회로 구성에 따라 부팅 문제를 만들 수 있으므로 가능하면 신중하게 쓴다.

## 10. 후보 부품

### 10.1 ESP32-DevKitC / ESP32-WROOM-32D 계열

<img src="https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/_images/esp32-devkitc-v4-functional-overview.png" alt="ESP32-DevKitC functional overview" width="520">

- 역할: 헤드셋 내부 오디오 허브.
- 사용 이유: 현재 WROOM-32D 보드를 보유하고 있고, I2S/SPI/GPIO를 사용할 수 있다.
- Micro-USB: 전원, 펌웨어 업로드, UART 디버그용.
- 본 오디오 통신: Raspberry Pi GPIO와 직접 연결한 SPI.
- 출처: [Espressif ESP32-DevKitC User Guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html)

### 10.2 Raspberry Pi 5 8GB

<img src="https://assets.raspberrypi.com/static/8f6eca535dbb23a21eb41a748050e3a0/b0461/16gb.png" alt="Raspberry Pi 5" width="420">

- 역할: AI 모델 처리 장치.
- 사용 이유: 회의에서 Raspberry Pi 5 8GB 2대 사용이 고정되었다.
- 관련 사양: 40-pin header, USB, Wi-Fi/Bluetooth, 8GB RAM 모델 지원.
- 출처: [Raspberry Pi 5 product page](https://www.raspberrypi.com/products/raspberry-pi-5/)

### 10.3 I2S MEMS 마이크: SPH0645LM4H / ICS-43434 계열

<img src="https://cdn-shop.adafruit.com/970x728/3421-03.jpg" alt="Adafruit I2S MEMS microphone breakout" width="320">

- 역할: 주변음 L/R 마이크, 붐 마이크 프로토타입.
- 필요 수량: 총 3개.
- 주요 핀: `3V`, `GND`, `BCLK`, `DOUT`, `LRCLK`, `SEL`.
- 주변음 stereo 구성: 2개 마이크가 `BCLK`, `LRCLK`, `DOUT`를 공유하고 `SEL`만 다르게 묶는다.
- 출처: [Adafruit I2S MEMS Microphone Breakout](https://www.adafruit.com/product/3421), [Pinout Guide](https://learn.adafruit.com/adafruit-i2s-mems-microphone-breakout/pinouts)

### 10.4 MAX98357A I2S Class-D Mono Amp

<img src="https://cdn-shop.adafruit.com/970x728/3006-04.jpg" alt="Adafruit MAX98357A I2S amp" width="320">

- 역할: 초기 시연용 왼쪽/오른쪽 스피커 출력.
- 필요 수량: stereo 출력이면 2개.
- 주요 핀: `LRC`, `BCLK`, `DIN`, `VIN`, `GND`, `GAIN`, `SD/MODE`.
- 장점: I2S 입력을 바로 speaker output으로 증폭한다.
- 주의: 헤드폰 직접 구동용보다는 작은 스피커 구동용에 가깝다.
- 출처: [Adafruit MAX98357A Product Page](https://www.adafruit.com/product/3006), [Pinout Guide](https://learn.adafruit.com/adafruit-max98357-i2s-class-d-mono-amp/pinouts)

### 10.5 PCM5102 I2S Stereo DAC

<img src="https://cdn-shop.adafruit.com/970x728/6250-00.jpg" alt="Adafruit PCM5102 I2S DAC" width="320">

- 역할: stereo line output 후보.
- 주요 핀: `BCLK`, `WSEL/LRCLK`, `DIN`, `VIN`, `GND`.
- 장점: stereo DAC 출력이 깔끔하고 헤드폰 앰프와 조합하기 좋다.
- 주의: line-level 출력이므로 헤드폰을 직접 강하게 구동하는 용도로는 별도 headphone amp가 필요할 수 있다.
- 출처: [Adafruit PCM5102 I2S DAC](https://www.adafruit.com/product/6250)

## 11. 1차 구매/준비 목록

| 구분 | 추천 수량 | 이유 |
|---|---:|---|
| ESP32-WROOM-32D 개발보드 | 보유 1개 | 오디오 허브 |
| Raspberry Pi 5 8GB | 보유/팀 장비 | AI 처리 |
| I2S MEMS 마이크 | 3개 | 주변음 L/R + 붐 마이크 |
| MAX98357A I2S amp | 2개 | 좌/우 스피커 출력 시연 |
| 4-8Ω 소형 스피커 | 2개 | MAX98357A 테스트용 |
| 점퍼선 | 충분히 | I2S/SPI 배선 |
| 브레드보드 또는 만능기판 | 1개 | 초기 배선 |
| 5V 전원 | 1개 | ESP32/앰프 전원 안정화 |

헤드폰 실제 유닛을 바로 연결하기 전에는 작은 스피커로 출력 경로를 먼저 검증한다.

## 12. 다음 확인 항목

- ESP32-WROOM-32D에서 I2S0 RX와 I2S1 full-duplex 구성이 동시에 안정적으로 동작하는지 확인한다.
- Raspberry Pi와 ESP32 사이 SPI 통신에서 필요한 실효 대역폭을 측정한다.
- AI 모델이 입력으로 요구하는 샘플레이트와 bit depth를 확인한다.
- AI 처리 결과가 PCM 오디오인지, gain/filter 명령인지 확인한다.
- 주변음 stereo 방향감이 필요한지, 단순 탐지만 필요한지 팀과 합의한다.
- 붐 마이크는 I2S MEMS로 충분한지, 실제로는 지향성 마이크 + codec이 필요한지 후속 검토한다.

## 13. Slack 공유용 요약

오늘 ESP32 오디오 브릿지 구조를 정리했습니다. 보유 중인 ESP32-WROOM-32D 1개로 `주변음 L/R I2S 마이크 2개 + 붐 I2S 마이크 1개 + stereo 출력` 구성이 핀 수상 가능하다고 판단했습니다. Raspberry Pi와 ESP32 사이의 본 오디오 통신은 Micro-USB가 아니라 GPIO SPI로 연결하는 방향이 안정적입니다. Micro-USB는 전원/업로드/UART 디버그용으로 사용합니다. 초기 출력은 MAX98357A I2S amp 2개로 소형 스피커 좌/우를 울려보고, 실제 헤드폰 출력은 stereo DAC + headphone amp 후보를 후속 검토하는 방향이 좋겠습니다.

