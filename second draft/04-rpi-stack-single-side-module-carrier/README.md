# 04 Raspberry Pi Stack Single-Side Module Carrier

## 역할

04번은 현재 제작 우선안이다. ESP32-WROOM-32D DevKitC, PCM5102A DAC module, PAM8403 amplifier module은 모두 carrier PCB의 한쪽 면 socket/header에 꽂는다. 헤드셋 내부에는 INMP441 마이크 3개와 스피커 2개만 넣고, carrier와는 하네스로 연결한다.

## 핵심 결정

- 보드 외형: 85 x 56 mm
- 고정 구멍: Raspberry Pi mounting hole 패턴 58 x 49 mm, M2 clearance 2.2 mm NPTH
- 실장 방향: ESP32, PCM, PAM, 저항, 커패시터, 커넥터는 모두 front 한 면 기준
- 현재 주문 안전판: 4-layer DRC 0 파일. 2026-08-19 M2 2.2 mm 고정홀 및 PCM 설정 pin 고정 후 DRC와 Gerber/Drill export를 다시 확인했다.
- 2-layer 판단: 기능상 4층이 필수는 아니다. 다만 현재 85 x 56 mm 배치에서 2-layer route는 충돌은 정리됐지만 KiCad zone/unconnected 검토가 남아 있어 주문 파일로는 보류한다.
- `SPK-`는 GND가 아니다. `SPK_L_MINUS_NOT_GND`, `SPK_R_MINUS_NOT_GND` net으로 분리한다.

## 주요 파일

| 용도 | 파일 |
|---|---|
| KiCad board, 주문 안전판 | `safira_04_rpi_stack_single_side_85x56_4layer_DRC0.kicad_pcb` |
| KiCad project | `safira_04_rpi_stack_single_side_85x56_4layer_DRC0.kicad_pro` |
| DRC report, PCM 설정/M2 수정본 | `pcb-drc-report-04-v12-pcm-config-85x56-4layer.txt` |
| Gerber/Drill zip, PCM 설정/M2 수정본 | `fabrication/v12-pcm-config-m2-85x56-4layer-drc0-2026-08-19/safira-04-v12-pcm-config-m2-85x56-4layer-drc0-2026-08-19-gerber-drill.zip` |
| 1:1 print DOCX, M2 수정본 | `print-check/v11-m2-85x56/SAFIRA_04_V11_85x56_M2_1to1_module_fit_check_A4.docx` |
| 구매/기간 문서 | `parts-order-time-estimate-2026-08-11.md` |
| 제작 판단 메모 | `fabrication-decision-notes.md` |
| generator | `tools/build_04_rpi_stack_single_side_85x56_4layer.py` |

## 현재 검증

- KiCad DRC: violation 0개
- Unconnected pads: 0개
- Footprint errors: 0개
- Gerber/Drill zip 생성 완료

## 제작 전 확인

- [ ] A4 1:1 출력에서 ESP32 DevKitC 양쪽 header 위치가 맞는다.
- [ ] Raspberry Pi stack 고정 나사가 네 모서리 2.2 mm PCB hole을 무리 없이 통과한다.
- [x] PCM5102A module top-view 기준 `VIN GND LCK DIN BCK SCK` 세로열과 `1 2 3 4 5 G R G L` 가로열은 1:1 출력물과 실물 header로 확인했다.
- [x] PCM5102A의 `SCK` socket pad는 GND에 연결된다. 설정 pad는 `1=GND`, `2=GND`, `3=5(A3V3)`, `4=GND`로 고정한다. `5`는 module 내부 A3V3 pad이므로 carrier의 외부 5V와 연결하지 않는다.
- [ ] PAM8403 module top row `L- L+ R+ R-`, bottom row `L G R 5V+ 5V-` 위치가 맞는다.
- [ ] PAM8403의 `5V-`와 `R-` pin 중심 간 세로 거리는 실측 기준 약 18.6 mm다.
- [ ] speaker connector의 `SPK-`를 GND로 연결하지 않는다.
- [ ] Raspberry Pi UPS의 별도 5V output을 carrier 5V input으로 연결한다.
- [ ] ESP32 DevKitC 전원/데이터는 라즈베리파이와 연결한 Micro USB를 쓴다.

## 2026-08-18 전원 및 DAC 보강

- `C_AMP_5V_100U`: PAM8403 가까이의 100uF 16V bulk capacitor다. PAM 출력 변동으로 5V가 흔들리는 것을 줄인다.
- `C_AMP_5V_1U`: 실제 값이 `1uF 10V X7R 0805`인 고주파 decoupling capacitor다. 이전 파일의 이름과 값이 어긋난 문제를 정정했다.
- PCM5102A `SCK`: GND에 묶었다. 이 상태에서 PCM5102A와 사용자 INMP441을 공유하는 I2S1은 16 kHz로 운용한다.
- `PCM 1~5`: module 실물 header와 module 회로 기준을 확인해 고정했다. `1/2/4`는 GND, `3`은 `5`번 A3V3로 연결한다. 이것은 PCM module 뒷면의 `1-L, 2-L, 3-H, 4-L`과 같은 설정이며, carrier를 쓸 때 rear solder bridge가 필요하지 않다.

상세 주문 판단과 실물 bring-up 순서는 [preorder-verification-2026-08-18.md](preorder-verification-2026-08-18.md)에 있다.
