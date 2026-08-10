# 2026-07-24 구매 및 구현 결정 정리

## 1. 현재 구매 방향

방음 성능이 명시된 산업용 방음 헤드셋을 베이스로 삼고, 내부 스피커와 주변 마이크, 사용자 붐 마이크를 직접 추가한다. 전술 통신 헤드셋 완제품은 붐마이크와 스피커가 이미 들어 있는 장점은 있지만, 커넥터와 내부 회로가 전용 규격일 가능성이 커서 ESP32 개조 난도가 높다.

현재 우선 구매 후보는 `3M PELTOR Optime 105 / H10A`다. `Optime 105`는 제품 라인명이고, `H10A`는 over-the-head 헤드밴드형 모델명이다.

## 2. 3M Optime / H 계열 비교

| 모델 | 제품 라인 | 차음 성능 | 특징 | 판단 |
|---|---|---:|---|---|
| `H10A` | Optime 105 | NRR 30dB | 이중 쉘 구조, 큰 하우징, 고차음 | 우선 구매 후보 |
| `H9A` | Optime 98 | NRR 25dB | H10A보다 얇고 중간급 차음 | 가능하지만 개조 공간이 줄 수 있음 |
| `H7A` | Optime 101 | NRR 25dB | 중간급 차음, 보편적 형태 | 가능하지만 H10A보다 우선도 낮음 |
| `H6A` | Optime 95 | NRR 21dB | 가볍고 얇음 | 방음/내부 공간 모두 아쉬움 |
| `H8A` | 별도 headgear | 해당 없음 | 귀덮개가 아니라 안면보호구용 헤드기어로 확인됨 | 구매 대상 아님 |

정리하면, `Optime 105 = H10A 계열`로 이해하면 된다. 이번 시연에서는 방음 성능과 내부 장착 공간을 우선하므로 H10A가 가장 적합하다.

## 3. 사용자 붐 마이크 방향

붐 마이크는 I2S MEMS 마이크가 아니라 `analog electret` 방식으로 간다. 방법은 두 가지다.

| 방식 | 구성 | 장점 | 주의점 |
|---|---|---|---|
| 시중 analog 붐마이크 활용 | 3.5mm analog boom mic + 3.5mm 암잭 breakout + MAX9814 | 외형이 깔끔하고 실제 헤드셋 형태에 가까움 | TRS/TRRS 핀맵 확인 필요 |
| 직접 구현 | electret mic capsule + 구부러지는 붐대 + MAX9814 | 구조를 완전히 통제 가능 | 기구 고정과 바람막이 처리가 필요 |

권장 구조는 다음과 같다.

```text
analog electret boom mic
-> 3.5mm 암잭 breakout 또는 직접 납땜
-> MAX9814 mic preamp
-> ESP32 ADC1
-> SPI
-> Raspberry Pi
```

MAX9814는 INMP441처럼 디지털 I2S를 출력하는 모듈이 아니다. MAX9814는 마이크 바이어스, 증폭, 자동 gain control을 제공하고, 출력은 analog 신호다. 따라서 ESP32에서는 I2S가 아니라 `ADC1` 핀으로 읽는다.

## 4. 출력 구조

PAM8403은 analog stereo amp라서 ESP32 I2S 출력을 바로 받을 수 없다. ESP32 I2S는 `BCLK`, `LRCLK`, `DATA`로 이루어진 디지털 오디오이고, PAM8403 입력은 `L`, `R`, `GND` analog 오디오다.

따라서 중간에 `PCM5102A` 같은 stereo I2S DAC가 필요하다.

```text
ESP32 I2S stereo
-> PCM5102A stereo DAC 1개
-> analog L/R
-> PAM8403 stereo amp 1개
-> 8Ω 3W 스피커 2개
```

스테레오 출력 기준으로 `PCM5102A`와 `PAM8403`을 2개씩 살 필요는 없다. `PCM5102A` 1개가 L/R analog 출력을 만들고, `PAM8403` 1개가 L/R 스피커 2개를 구동한다. PAM8403은 이미 2개 보유 중이므로 추가 구매하지 않는다.

## 5. 전원 계획

5V 2A 보조배터리 하나를 전원 원천으로 쓰는 것은 가능하다. 다만 PAM8403의 스피커 전류가 ESP32 보드를 통과하지 않게 분기하는 것이 좋다.

권장 배선은 다음과 같다.

```text
5V 2A 보조배터리
├─ ESP32 Micro-USB
├─ PAM8403 VCC
├─ PCM5102A VIN
└─ MAX9814 VIN

GND는 ESP32, PAM8403, PCM5102A, MAX9814, Raspberry Pi 사이에서 공통 연결
```

가능하지만 비추천인 구조는 다음과 같다.

```text
5V 2A 보조배터리
-> ESP32 Micro-USB
-> ESP32 5V/VIN 핀
-> PAM8403 VCC
```

PAM8403은 볼륨이 커질 때 전류가 순간적으로 커질 수 있어 ESP32 리셋, 전압 강하, 오디오 잡음을 만들 수 있다. INMP441, MAX9814, PCM5102A처럼 전류가 작은 부품은 ESP32 보드에서 전원을 따도 되지만, PAM8403은 배터리 5V에서 직접 분기하는 쪽이 안정적이다.

## 6. 현재 구매/보유 목록

| 구분 | 상태 | 수량 | 비고 |
|---|---|---:|---|
| ESP32-WROOM-32D | 보유 | 1개 사용 | Micro-USB 전원/업로드 |
| Raspberry Pi 5 8GB | 보유/팀 장비 | 1개 사용 | AI 처리 |
| 3M PELTOR Optime 105 / H10A | 구매 예정 | 1개 | 방음/기구 베이스 |
| I2S MEMS 마이크, INMP441 계열 | 구매 필요 | 2개 | 주변음 L/R |
| analog electret boom mic | 구매 또는 직접 제작 | 1개 | 사용자 음성 |
| 3.5mm 암잭 breakout 또는 연장선 | 구매 권장 | 1-2개 | 붐마이크 핀맵 확인/납땜 |
| MAX9814 mic preamp | 구매 필요 | 1-2개 | 1개 테스트, 1개 개조 여유 |
| PCM5102A stereo I2S DAC | 구매 필요 | 1개 | ESP32 I2S -> PAM8403 analog 변환 |
| PAM8403 stereo amp | 보유 | 1개 사용 | L/R 스피커 구동 |
| 8Ω 3W 스피커 | 보유 | 2개 | 좌/우 내부 스피커 |
| 5V 2A 보조배터리 | 보유/구매 | 1개 | ESP32/오디오 전원 |

## 7. 다음 실험 순서

1. H10A 귀컵 내부 공간을 확인한다.
2. 보유 8Ω 3W 스피커 2개가 귀컵 내부에 들어가는지 확인한다.
3. INMP441 1개로 ESP32 I2S 입력을 먼저 확인한다.
4. PCM5102A -> PAM8403 -> 스피커 출력 경로를 확인한다.
5. analog 붐마이크 -> MAX9814 -> ESP32 ADC1 입력을 확인한다.
6. Raspberry Pi SPI 송수신을 붙여 전체 왕복 경로를 확인한다.

## 8. 참고 자료

- 3M Korea Optime 105 / H10A: https://www.3m.co.kr/3M/ko_KR/p/dc/v000062870/
- 3M Optime 101 / H7A: https://www.3mcanada.ca/3M/en_CA/p/d/v000062874/
- 3M Optime 95 / H6A: https://www.3m.com/3M/en_US/p/d/v000062872/
- 3M H8A headgear: https://www.3m.com/3M/en_US/p/dc/v000057689/
- Adafruit MAX9814: https://www.adafruit.com/product/1713
- Adafruit PCM5102A: https://www.adafruit.com/product/6250
