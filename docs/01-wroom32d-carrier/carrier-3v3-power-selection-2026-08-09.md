# Carrier PCB 3V3 전원 선택 기준

작성일: 2026-08-09

## 왜 3V3 선택이 필요한가

현재 breadboard 테스트에서는 ESP32 개발보드의 `3V3` 핀에서 INMP441 등에 전원을 공급했다.

carrier PCB에서는 두 가지 선택지가 있다.

| 선택지 | 설명 |
|---|---|
| DEV_3V3 | ESP32 개발보드의 3V3 regulator 출력 사용 |
| CARRIER_3V3 | carrier PCB의 5V 입력에서 별도 3V3 regulator 생성 |

두 출력을 직접 묶으면 안 된다. regulator 출력끼리 싸우거나, 한쪽 전원이 꺼졌을 때 다른 쪽으로 역전류가 들어갈 수 있다.

## 권장 jumper 구조

```text
DEV_3V3 -----[JP_DEV_3V3]-----+
                              +---- 3V3_AUDIO
CARRIER_3V3 --[JP_CAR_3V3]---+
```

규칙:

- `JP_DEV_3V3`와 `JP_CAR_3V3`는 동시에 닫지 않는다.
- 초기 bring-up은 `DEV_3V3`로 시작한다.
- 잡음, 전압 강하, 발열 문제가 있으면 `CARRIER_3V3`로 전환해 비교한다.

## DEV_3V3 사용 기준

장점:

- 현재 성공한 breadboard 방식과 가장 가깝다.
- 회로가 단순하다.
- ESP32 개발보드와 오디오 부품의 logic level 기준이 자연스럽게 맞는다.

주의:

- 개발보드 regulator 여유 전류를 확인해야 한다.
- PAM8403은 절대 개발보드 3V3에서 먹이지 않는다.
- 스피커 출력 잡음이 심하면 carrier 3V3를 검토한다.

## CARRIER_3V3 사용 기준

장점:

- 오디오 부품 전원을 carrier에서 더 안정적으로 만들 수 있다.
- 개발보드 regulator 부하를 줄인다.

주의:

- ESP32 개발보드가 꺼져 있는데 carrier 3V3만 켜진 상태에서 GPIO를 통해 역전류가 들어갈 수 있다.
- 공통 GND는 반드시 연결한다.
- `DEV_3V3`와 `CARRIER_3V3`는 jumper로 분리한다.

## capacitor 기준

| 위치 | 권장 capacitor |
|---|---|
| 5V 입력 바로 뒤 | 10uF 이상 + 0.1uF |
| 3V3_AUDIO rail | 10uF + 1uF + 0.1uF |
| 각 INMP441 connector 근처 | 0.1uF, 가능하면 1uF 추가 |
| PCM5102A 전원 핀 근처 | 0.1uF + 1uF |
| PAM8403 5V 근처 | 0.1uF + 1uF + 220uF~470uF |

capacitor는 전압을 낮추는 부품이 아니라, 순간 전류 변화와 노이즈를 줄이는 안정화 부품이다.

## test pad

| Test pad | 용도 |
|---|---|
| `TP_5V_IN` | 외부 5V 입력 확인 |
| `TP_DEV_3V3` | 개발보드 3V3 확인 |
| `TP_CARRIER_3V3` | carrier regulator 출력 확인 |
| `TP_3V3_AUDIO` | 실제 오디오 부품 공급 전압 확인 |
| `TP_GND` | 측정 기준 GND |

## 최종 추천

carrier v1에는 carrier 3V3 regulator footprint와 jumper를 넣되, 첫 테스트는 `DEV_3V3`로 시작한다. 이렇게 하면 현재 성공한 배선과 가장 비슷하게 출발하고, 문제가 있으면 보드를 새로 만들지 않고 3V3 source만 바꿔 비교할 수 있다.

