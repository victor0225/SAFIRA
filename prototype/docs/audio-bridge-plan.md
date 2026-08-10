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

최종 조사 방향은 `ESP32-WROOM-32D 1개 + 주변 I2S MEMS 마이크 + analog 붐 마이크 + Raspberry Pi GPIO SPI 연결`이다. 베이스 헤드셋은 `3M PELTOR Optime 105 / H10A`를 우선 구매 후보로 두고, 출력은 보유 중인 PAM8403 stereo amp와 8Ω 3W 스피커 2개를 활용한다.

```text
주변음 L I2S 마이크 ┐
주변음 R I2S 마이크 ├─ I2S0 RX ┐
analog 붐 마이크 ─ MAX9814 ─ ADC1 ├─ ESP32-WROOM-32D ─ SPI ─ Raspberry Pi 5 ─ AI 처리
스피커 L/R 출력  <─ PCM5102A DAC <- I2S1 TX ┘
                         └─ PAM8403 stereo amp ─ 8Ω 3W 스피커 2개
```

Micro-USB는 ESP32의 본 오디오 통신용 SPI 포트가 아니다. 일반 ESP32-WROOM-32D 개발보드의 Micro-USB는 USB-to-UART bridge를 거쳐 ESP32 UART에 연결된다. 따라서 Micro-USB는 전원, 펌웨어 업로드, UART 디버그/저속 실험용으로 두고, 안정적인 오디오 스트리밍 본 통신은 Raspberry Pi GPIO와 ESP32 GPIO를 직접 연결하는 SPI 방식을 우선 검토한다.

### 3.1 방음 헤드셋 선택

`Optime 105`는 제품 라인명이고 `H10A`는 헤드밴드형 모델명이다. H10A는 3M 공식 자료 기준 차음률 `NRR 30dB`이며, H6/H7/H9보다 하우징이 크고 차음 성능이 높아 내부 스피커와 마이크를 장착하는 개조 베이스로 적합하다.

| 모델 | 제품 라인 | 차음 성능 | 판단 |
|---|---|---:|---|
| `H10A` | Optime 105 | NRR 30dB | 우선 구매 후보 |
| `H9A` | Optime 98 | NRR 25dB | 가능하지만 H10A보다 공간/차음이 아쉬움 |
| `H7A` | Optime 101 | NRR 25dB | 가능하지만 H10A보다 우선도 낮음 |
| `H6A` | Optime 95 | NRR 21dB | 얇고 차음이 낮아 비추천 |
| `H8A` | headgear | 해당 없음 | 귀덮개가 아니라 안면보호구용 헤드기어 |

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

붐 마이크는 사용자 음성용이므로 mono 1개로 시작한다. 실제 시연 목표에서는 시중에서 구매 가능한 analog electret boom mic를 사용하는 쪽이 제품 형태에 더 가깝다. 이 경우 ESP32 I2S에 직접 연결하지 않고, mic bias와 증폭을 제공하는 MAX9814 같은 preamp 모듈을 거쳐 ESP32 `ADC1` 핀으로 입력한다.

```text
시중 analog electret boom mic
-> MAX9814 mic preamp input
-> MAX9814 OUT
-> ESP32 ADC1 입력 핀

ESP32 3V3 or 5V  ->  MAX9814 VIN
ESP32 GND        ->  MAX9814 GND
MAX9814 OUT      ->  ESP32 ADC1
```

ESP32 GPIO 사용량은 analog 붐 입력 기준 `ADC1` 1개다. Wi-Fi 사용 여부와 충돌을 줄이기 위해 ADC2보다 ADC1 핀을 우선 사용한다. 이 경로는 I2S MEMS보다 노이즈와 샘플링 품질 확인이 더 중요하므로, MVP에서는 음성이 들어오는지와 AI 모델 입력 품질이 충분한지를 반드시 측정한다.

### 6.3 I2S MEMS 마이크 모듈에서 실제로 소리를 모으는 부분

I2S MEMS 마이크 모듈에서 실제로 소리를 감지하는 부품은 보드 위의 작은 MEMS 마이크 칩이다. 이 칩의 작은 음향 구멍으로 공기 압력 변화가 들어가고, 칩 내부 MEMS 구조와 회로가 이를 전기 신호로 바꾼 뒤 I2S 디지털 오디오 데이터로 출력한다.

브레이크아웃 보드에 함께 달린 나머지 부품들은 보통 다음 역할을 한다.

- 전원 안정화용 캐패시터
- 풀업/풀다운 저항
- 핀 헤더와 납땜 패드
- 보드 종류에 따라 전압 레귤레이터 또는 레벨 관련 부품

즉 "소리를 모으는 부품"은 MEMS 마이크 칩이고, 브레이크아웃 보드는 ESP32에 쉽게 연결하기 위한 어댑터 역할을 한다.

### 6.4 시중 붐 마이크를 구매할 경우

시중 붐 마이크는 대부분 I2S 디지털 마이크가 아니라 아날로그 마이크일 가능성이 높다. 이 경우 ESP32의 I2S 입력에 바로 연결할 수 없고, 마이크 바이어스, 증폭, ADC 또는 I2S audio codec이 필요하다.

```text
I2S MEMS 마이크:
마이크 칩 내부에서 디지털 변환 완료
-> ESP32 I2S DIN에 직접 연결 가능

시중 아날로그 붐 마이크:
아날로그 음성 신호 출력
-> mic bias + preamp + ADC/audio codec 필요
-> codec의 I2S 출력이 ESP32 I2S DIN으로 들어감
```

시중 붐 마이크 구매 시 확인할 정보는 다음과 같다.

| 확인 항목 | 확인 이유 |
|---|---|
| 마이크 타입 | Electret condenser, dynamic, MEMS 중 무엇인지 확인 |
| 출력 방식 | Analog, USB, Bluetooth, I2S 중 무엇인지 확인 |
| 커넥터 | 3.5mm TRS/TRRS, 2핀, 3핀, XLR, 전용 커넥터 등 확인 |
| 핀 배열 | TRRS는 CTIA/OMTP 차이로 GND와 MIC 위치가 다를 수 있음 |
| 바이어스 전압 | Electret mic는 plug-in power 또는 mic bias가 필요할 수 있음 |
| 감도 | 사용자 목소리가 충분한 크기로 들어오는지 확인 |
| 지향성 | 입 방향 소리를 잘 받고 주변 소음을 덜 받는지 확인 |
| 임피던스 | 프리앰프 또는 codec 입력과 맞는지 확인 |
| 주파수 응답 | 음성 통신용으로 대략 100Hz~8kHz 이상이면 1차 검토 가능 |
| 장착 방식 | 헤드셋에 고정 가능한 길이, 각도, 내구성인지 확인 |
| 분해/납땜 가능성 | 완제품 케이블을 자르거나 3.5mm 암잭 breakout으로 MIC/GND를 빼낼 수 있는지 확인 |

정리하면 주변음은 I2S MEMS 마이크 2개가 가장 단순하고, 사용자 붐 마이크는 시중 analog electret 제품을 MAX9814 같은 preamp와 조합해 제품형에 가깝게 검증한다. 음질이 부족하면 후속으로 WM8960, ES8388 같은 I2S audio codec을 검토한다.

## 7. 출력 구성

현재 보유한 PAM8403 stereo amp 2개와 8Ω 3W 스피커 2개를 활용한다. PAM8403은 analog audio 입력 앰프이므로 ESP32의 I2S 디지털 출력을 바로 연결할 수 없고, 중간에 PCM5102A 같은 stereo I2S DAC가 필요하다.

PAM8403에는 `BCLK`, `LRCLK`, `DATA`를 해석하는 I2S 수신 회로가 없다. 따라서 `ESP32 I2S -> PAM8403` 직접 연결은 불가능하고, `ESP32 I2S -> PCM5102A -> PAM8403` 순서로 디지털 오디오를 analog L/R 신호로 바꿔야 한다.

```text
ESP32 I2S1 BCLK  ->  PCM5102A BCLK
ESP32 I2S1 WS    ->  PCM5102A LRCLK/WSEL
ESP32 I2S1 DOUT  ->  PCM5102A DIN
PCM5102A L/R OUT ->  PAM8403 L/R IN
PAM8403 L/R OUT  ->  8Ω 3W 스피커 2개
```

이 구조는 stereo 출력 검증이 쉽고 보유 부품을 재사용할 수 있다는 장점이 있다. 단, PAM8403은 스피커 앰프이므로 실제 헤드폰 드라이버를 그대로 구동할지, 귀컵 내부에 보유 스피커를 장착할지는 기구 설계에서 확인해야 한다.

스테레오 출력 기준으로 PCM5102A와 PAM8403을 각각 2개씩 살 필요는 없다. PCM5102A 1개가 L/R analog 출력을 만들고, PAM8403 1개가 L/R 스피커 2개를 구동한다.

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
| I2S1 stereo 출력 | 3 | `BCLK1`, `WS1`, `DOUT1` |
| analog 붐 입력 | 1 | `ADC1` |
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

### 10.3 I2S MEMS 마이크: INMP441 / SPH0645LM4H / ICS-43434 계열

<img src="https://cdn-shop.adafruit.com/970x728/3421-03.jpg" alt="Adafruit I2S MEMS microphone breakout" width="320">

- 역할: 주변음 L/R 마이크.
- 필요 수량: 총 2개.
- 주요 핀: `3V`, `GND`, `BCLK`, `DOUT`, `LRCLK`, `SEL`.
- 주변음 stereo 구성: 2개 마이크가 `BCLK`, `LRCLK`, `DOUT`를 공유하고 `SEL`만 다르게 묶는다.
- 출처: [Adafruit I2S MEMS Microphone Breakout](https://www.adafruit.com/product/3421), [Pinout Guide](https://learn.adafruit.com/adafruit-i2s-mems-microphone-breakout/pinouts)

### 10.4 MAX9814 Electret Mic Preamp

<img src="https://cdn-shop.adafruit.com/970x728/1713-00.jpg" alt="Adafruit MAX9814 microphone amplifier" width="320">

- 역할: 시중 analog electret boom mic를 ESP32 ADC1에 넣기 위한 mic bias/preamp.
- 필요 수량: 1개.
- 주요 핀: `VIN`, `GND`, `OUT`, `GAIN`, `AR`.
- 장점: electret mic bias와 자동 gain control을 제공해 사용자 목소리 크기 변화에 대응하기 쉽다.
- 주의: ESP32 ADC 입력 품질과 노이즈를 실제로 측정해야 한다.
- 출처: [Adafruit MAX9814 Product Page](https://www.adafruit.com/product/1713), [Analog Devices MAX9814](https://www.analog.com/en/products/max9814.html)

### 10.5 PCM5102 I2S Stereo DAC

<img src="https://cdn-shop.adafruit.com/970x728/6250-00.jpg" alt="Adafruit PCM5102 I2S DAC" width="320">

- 역할: ESP32 I2S stereo 출력을 PAM8403 analog 입력으로 넘기기 위한 DAC.
- 주요 핀: `BCLK`, `WSEL/LRCLK`, `DIN`, `VIN`, `GND`.
- 장점: stereo DAC 출력이 깔끔하고 보유 중인 PAM8403 stereo amp와 조합하기 좋다.
- 주의: DAC 출력만으로 스피커를 구동하지 않고 PAM8403 입력으로 넣는다.
- 출처: [Adafruit PCM5102 I2S DAC](https://www.adafruit.com/product/6250)

### 10.6 I2S Audio Codec 보드

- 역할: MAX9814 + ESP32 ADC1 방식의 음질이 부족할 때, 시중 아날로그 붐 마이크 입력을 디지털 I2S 신호로 바꾸는 후속 후보.
- 예시 계열: WM8960, ES8388, TLV320 계열 codec 보드.
- 장점: 아날로그 마이크 입력, ADC, DAC, headphone amp 기능을 한 보드에서 처리할 수 있는 제품이 있다.
- 주의: I2S MEMS 마이크보다 회로와 설정이 복잡하므로 1차 프로토타입보다는 2차 제품형 검토에 적합하다.

## 11. 1차 구매/준비 목록

| 구분 | 추천 수량 | 이유 |
|---|---:|---|
| ESP32-WROOM-32D 개발보드 | 보유 1개 | 오디오 허브 |
| Raspberry Pi 5 8GB | 보유/팀 장비 | AI 처리 |
| 3M PELTOR Optime 105 / H10A | 1개 | 개조 베이스, NRR 30dB 물리 방음 담당 |
| I2S MEMS 마이크 | 2개 | 주변음 L/R |
| 시중 analog electret boom mic 또는 직접 구현 붐마이크 | 1개 | 사용자 음성 입력 |
| 3.5mm 암잭 breakout 또는 연장선 | 1-2개 | 시중 붐마이크 MIC/GND 확인 및 납땜 |
| MAX9814 mic preamp | 1-2개 | analog 붐 마이크 bias/증폭, 개조 실패 대비 |
| PCM5102A I2S stereo DAC | 1개 | ESP32 I2S 출력 -> PAM8403 analog 입력 변환 |
| PAM8403 stereo amp | 보유 2개, 1개 사용 | 좌/우 스피커 출력 시연 |
| 8Ω 3W 스피커 | 보유 2개 | 헤드셋 내부 출력 테스트 |
| 점퍼선 | 충분히 | I2S/SPI 배선 |
| 브레드보드 또는 만능기판 | 1개 | 초기 배선 |
| 5V 전원 | 1개 | ESP32/앰프 전원 안정화 |
| I2S audio codec 보드 | 후속 후보 | MAX9814 + ADC1 음질이 부족할 때 검토 |

출력 쪽은 이미 보유한 스피커와 PAM8403을 쓰되, ESP32 I2S 출력과 PAM8403 사이의 PCM5102A DAC는 새로 구매해야 한다. 헤드셋 본체는 3M Optime 105 / H10A를 구매해 귀컵 내부에 스피커와 마이크를 장착할 공간을 확인한다.

## 11.1 전원 계획

5V 2A 보조배터리 하나를 전원 원천으로 쓰되, PAM8403의 큰 스피커 전류가 ESP32 보드를 통과하지 않게 분기한다.

```text
5V 2A 보조배터리
├─ ESP32 Micro-USB
├─ PAM8403 VCC
├─ PCM5102A VIN
└─ MAX9814 VIN

GND는 ESP32, PAM8403, PCM5102A, MAX9814, Raspberry Pi 사이에서 공통 연결
```

INMP441, MAX9814, PCM5102A처럼 전류가 작은 부품은 ESP32 보드에서 전원을 따도 되지만, PAM8403은 볼륨이 커질 때 전류가 튈 수 있으므로 배터리 5V에서 직접 분기하는 것이 안정적이다.

## 12. 다음 확인 항목

- ESP32-WROOM-32D에서 I2S0 RX, I2S1 TX, ADC1 샘플링이 동시에 안정적으로 동작하는지 확인한다.
- H10A 귀컵 내부에 보유 8Ω 3W 스피커와 주변 마이크를 넣을 수 있는지 확인한다.
- 5V 2A 보조배터리에서 ESP32와 PAM8403을 병렬 분기했을 때 전압 강하와 잡음이 없는지 확인한다.
- Raspberry Pi와 ESP32 사이 SPI 통신에서 필요한 실효 대역폭을 측정한다.
- AI 모델이 입력으로 요구하는 샘플레이트와 bit depth를 확인한다.
- AI 처리 결과가 PCM 오디오인지, gain/filter 명령인지 확인한다.
- 주변음 stereo 방향감이 필요한지, 단순 탐지만 필요한지 팀과 합의한다.
- analog 붐 마이크 + MAX9814 + ESP32 ADC1 음질이 AI 입력에 충분한지 확인한다.
- 시중 붐 마이크를 구매한다면 analog electret인지, 3.5mm TRS/TRRS 핀맵이 무엇인지, 분해/납땜이 가능한지 먼저 확인한다.

## 13. Slack 공유용 요약

오늘 ESP32 오디오 브릿지 구조를 실제 시연 목표에 맞춰 갱신했습니다. 베이스는 3M Optime 105 / H10A 방음 귀덮개를 구매해 개조하고, 보유 중인 ESP32-WROOM-32D 1개가 헤드셋 오디오 허브 역할을 맡습니다. 주변음은 좌/우 I2S MEMS 마이크 2개로 받고, 사용자 음성은 시중 analog electret boom mic 또는 직접 구현한 electret 붐마이크를 MAX9814 preamp와 ESP32 ADC1로 받습니다. 출력은 PCM5102A 1개, 보유 PAM8403 stereo amp 1개, 보유 8Ω 3W 스피커 2개를 활용합니다. 전원은 5V 2A 보조배터리에서 ESP32와 PAM8403을 병렬 분기하고, Raspberry Pi와 ESP32 사이 본 통신은 Micro-USB가 아니라 GPIO SPI로 연결합니다.
