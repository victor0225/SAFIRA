# 1번 MVP module carrier 배선도

```text
                   USB data/power
Raspberry Pi or PC <-----------> ESP32-WROOM-32D dev board
                                  |  female socket on carrier
                                  |
        +-------------------------+-------------------------+
        | SAFIRA MVP module carrier PCB                    |
        |                                                   |
        |  INMP441 AMB L 5P  -> GPIO26/25/34                |
        |  INMP441 AMB R 5P  -> GPIO26/25/34 shared SD      |
        |  INMP441 VOICE 5P  -> GPIO27/14/35                |
        |                                                   |
        |  ESP32 GPIO27/14/22 -> PCM5102A module socket     |
        |  PCM5102A LOUT      -> PAM8403 LIN                |
        |  5V_IN              -> PAM8403 5V                 |
        |  PAM8403 SPK+/SPK-  -> speaker 2P harness         |
        |                                                   |
        |  100k pulldown, decoupling caps, 3V3 jumper       |
        +---------------------------------------------------+
```

## 외부로 나가는 선

헤드셋 쪽으로 길게 나가는 선은 아래만 허용한다.

- 주변음 왼쪽 INMP441: 5선
- 주변음 오른쪽 INMP441: 5선
- 사용자 음성 INMP441: 5선
- 스피커: 2선

INMP441의 `SEL`은 마이크 쪽에서 고정하고 carrier까지 끌고 오지 않는다.

## 보드 위에 남기는 것

- ESP32 개발보드 socket
- PCM5102A 모듈 socket
- PAM8403 모듈 socket
- 5V 입력 connector
- 3V3 선택 jumper
- 100k pulldown resistor
- 0.1uF, 1uF, 100uF 계열 capacitor
