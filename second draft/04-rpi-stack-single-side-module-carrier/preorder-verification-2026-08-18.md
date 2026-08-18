# 04번 v4 주문 전 검증 기록

## 결론

v4는 현재 성공한 ESP32-WROOM-32D, INMP441 3개, PCM5102A, PAM8403 점퍼선 구조를 PCB carrier로 옮긴 MVP 주문 후보다. 2026-08-19 기준 Raspberry Pi stack 고정홀은 M2 screw용 2.2 mm NPTH로 수정했다. KiCad 검증에서는 DRC violation 0개, unconnected pad 0개, footprint error 0개가 나왔고 Gerber와 drill export도 완료했다.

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
| Raspberry Pi 고정홀 | 2.2 mm NPTH | M2 screw가 통과할 조립 여유를 둔다. |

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
Created: 2026-08-19 01:37 KST, M2 2.2 mm revision
DRC violations: 0
Unconnected pads: 0
Footprint errors: 0
Gerber export: success
Drill export: success
```

## 내일 실물 확인할 항목

1. A4 1:1 출력물에서 ESP32 DevKitC, PCM5102A, PAM8403의 모든 header hole 중심이 실제 module과 일치하는지 확인한다. Raspberry Pi stack의 M2 screw가 네 모서리 2.2 mm hole을 모두 통과하는지 확인한다.
2. PCM5102A `VIN GND LCK DIN BCK SCK`와 `1 2 3 4 5 G R G L`의 방향을 module 윗면 기준으로 재확인한다.
3. PAM8403의 top `L- L+ R+ R-`와 bottom `L G R 5V+ 5V-`의 위치, 특히 `R-`와 `5V-` 중심 거리가 약 18.6 mm인지 확인한다.
4. PCM module 후면에서 납땜할 `H1~H4L`과 `5`의 실제 기능을 확인한다. module 앞면의 `1~5`와 후면 pad를 사진으로 남기고, solder bridge가 필요한 조합만 표시한다. carrier board의 `1~5`는 아직 연결하지 않는다.
5. 조립 후 전원 인가 전 멀티미터 continuity mode로 `PAM L- -> GND`, `PAM R- -> GND`를 각각 측정한다. 둘 다 beep가 나면 안 된다. `PAM G -> GND`는 beep가 나야 한다.

### PCM5102A `1~5` 및 후면 `H1~H4L` 확인 절차

1. 전원, USB, 배터리를 모두 뺀 상태에서 module 앞면과 뒷면을 같은 방향으로 사진 촬영한다.
2. 멀티미터 continuity mode에서 앞면 `G` 또는 `GND`를 한 probe에 고정하고, `1~5`, `H1~H4L`의 각 pad를 차례로 잰다. 지속 beep가 나는 pad만 GND와 연결된 것으로 기록한다.
3. 같은 방법으로 `VIN`에 probe를 고정해 `1~5`, `H1~H4L`과의 연결 여부를 기록한다. continuity 결과만으로 VCC에 연결해야 한다고 판단하지 않는다.
4. `H1~H4L`에 이미 solder bridge가 있으면 사진과 위치를 기록하고, 현재 동작하던 bridge는 제거하지 않는다.
5. 기록과 사진을 기준으로 carrier의 floating `1~5`를 유지할지, 다음 revision에 연결할지 결정한다. 현재 v11은 `1~5`를 연결하지 않은 상태가 맞다.

### PAM8403 BTL output 확인 절차

1. 전원, USB, 배터리를 모두 분리한다. speaker도 분리하면 측정이 더 명확하다.
2. 멀티미터 continuity mode에서 `PAM G` 또는 `5V-`를 GND 기준 probe로 잡는다.
3. 반대 probe로 `L-`, `R-`, `L+`, `R+`를 각각 잰다. 어느 것도 지속 beep가 나면 안 된다.
4. meter 동작 확인으로 `PAM G -> 5V-`는 지속 beep가 나야 한다.
5. `L-` 또는 `R-`에서 GND로 지속 beep가 나면 PAM module, speaker cable, carrier board 중 하나가 잘못 연결된 것이므로 전원을 넣지 않는다.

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
