# 04번 v4 주문 전 검증 기록

## 결론

v4는 현재 성공한 ESP32-WROOM-32D, INMP441 3개, PCM5102A, PAM8403 점퍼선 구조를 PCB carrier로 옮긴 MVP 주문 후보다. 2026-08-18 KiCad 검증에서는 DRC violation 0개, unconnected pad 0개, footprint error 0개가 나왔고 Gerber와 drill export도 완료했다.

이 결과는 KiCad net과 제조 파일이 일관된다는 뜻이다. 실제 module hole 위치와 module 상단/후면 설정 pad 기능은 전기적 DRC가 대신 확인해 주지 못하므로, 1:1 출력물 확인과 단계별 bring-up은 주문 전후 반드시 수행한다.

## 이번 반영 사항

| 항목 | v4 반영 | 이유 |
|---|---|---|
| USB PCM16 transport | 8 kHz, 160 samples, mono speaker return | 현재 ESP32-라즈베리 live serial protocol을 유지한다. |
| PCM5102A/voice I2S1 | 16 kHz, 320 samples | PCM5102A 3-wire clock 조건을 맞추면서 transport 규격을 바꾸지 않는다. |
| PCM `SCK` | GND | external system clock 없이 3-wire mode로 사용한다. |
| PCM `1~5` | floating | 실물 module 기준 핀 기능을 확정하기 전 VCC/GND에 임의 연결하지 않는다. |
| PAM 5V bulk | 100uF 16V | 출력 변화 시 5V rail 흔들림을 줄인다. |
| PAM 5V decoupling | 1uF 10V X7R 0805 | PAM 가까이의 고주파 전원 잡음을 낮춘다. |
| speaker negative | GND와 분리 | PAM8403 BTL 출력의 `L-`, `R-`는 증폭 출력이다. |

## 검증된 net 기준

| 경로 | net / 연결 |
|---|---|
| 주변음 L/R | GPIO26 `MIC_BCLK`, GPIO25 `MIC_WS`, GPIO34 `AMB_SD` |
| 사용자 음성 | GPIO27 `AUD_BCLK`, GPIO14 `AUD_WS`, GPIO35 `VOICE_SD` |
| PCM5102A digital input | GPIO27 `BCK`, GPIO14 `LCK`, GPIO22 `DIN`, `SCK -> GND` |
| PCM5102A analog output | `L -> PAM L input`, `R -> PAM R input`, GND 공통 |
| PAM8403 output | `L+/L- -> left speaker`, `R+/R- -> right speaker` |
| ESP32 power/data | Raspberry Pi Micro USB serial |
| PCM/PAM power | Raspberry Pi UPS의 별도 5V output, ESP32와 GND 공통 |

## DRC 및 제조 검증

```text
KiCad 10.0.3
Board: safira_04_rpi_stack_single_side_85x56_4layer_DRC0.kicad_pcb
Created: 2026-08-18 20:07 KST
DRC violations: 0
Unconnected pads: 0
Footprint errors: 0
Gerber export: success
Drill export: success
```

## 내일 실물 확인할 항목

1. A4 1:1 출력물에서 ESP32 DevKitC, PCM5102A, PAM8403의 모든 header hole 중심이 실제 module과 일치하는지 확인한다.
2. PCM5102A `VIN GND LCK DIN BCK SCK`와 `1 2 3 4 5 G R G L`의 방향을 module 윗면 기준으로 재확인한다.
3. PAM8403의 top `L- L+ R+ R-`와 bottom `L G R 5V+ 5V-`의 위치, 특히 `R-`와 `5V-` 중심 거리가 약 18.6 mm인지 확인한다.
4. PCM module 후면에서 납땜할 `H1~H4L`과 `5`의 실제 기능을 확인한다. carrier board의 `1~5`는 아직 연결하지 않는다.
5. 조립 후 전원 인가 전 멀티미터로 `PAM L-/R-`와 GND가 도통되지 않는지 확인한다.

## 조립 뒤 bring-up 순서

1. ESP32, PCM5102A, PAM8403을 소켓에 꽂기 전 5V input과 GND의 short가 없는지 확인한다.
2. 5V만 인가하고 PCM/PAM socket의 5V와 GND를 측정한다.
3. ESP32를 Micro USB로 Raspberry Pi 또는 PC에 연결하고, 3V3와 GND를 측정한다.
4. INMP441 3개를 연결해 PCM16 capture만 실행한다.
5. PCM5102A/PAM8403에 tone을 낮은 volume으로 출력한다.
6. `raspi_pcm16_stream.py --speaker voice --volume 0.01`로 live PCM16 round-trip을 시험한다.
7. 마지막에 좌/우 speaker와 INMP441 3채널 mapping을 확인한다.

## 주문 판단 기준

다음 두 조건이 모두 충족되면 fabrication-only 1차 주문을 진행할 수 있다.

- 1:1 출력물에서 세 module의 pin hole 위치가 맞는다.
- PCM `1~5`를 연결하지 않은 현재 계획이 module 후면 납땜과 충돌하지 않는다.

그 뒤 첫 board는 제품 완성품이 아니라 footprint, 전원, 소켓 조립, 노이즈 경로를 검증하는 MVP carrier 1차 제작으로 다룬다.
