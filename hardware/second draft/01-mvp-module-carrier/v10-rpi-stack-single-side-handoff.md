# V10 Raspberry Pi Stack Single-Side Carrier Handoff

## 핵심 결정

V10은 SAFIRA MVP에서 바로 확인할 수 있는 module carrier board다. ESP32-WROOM-32D 개발보드, PCM5102A DAC module, PAM8403 amplifier module은 모두 보드 앞면 socket/header에 꽂고, 헤드셋 내부로 들어가는 부품은 INMP441 마이크 3개와 스피커 2개만 남긴다.

보드 크기는 95 x 65 mm다. 라즈베리파이 mounting hole 패턴에 맞춰 적층하는 구조를 우선으로 잡았고, board corner에는 라즈베리파이와 같이 쓸 수 있는 3.2 mm NPTH mounting hole을 넣었다.

## 지원 기능

| 기능 | V10 반영 여부 | 비고 |
|---|---|---|
| 주변음 INMP441 2개 입력 | 반영 | GPIO26 BCLK, GPIO25 WS, GPIO34 shared SD |
| 사용자 음성 INMP441 1개 입력 | 반영 | GPIO27 BCLK, GPIO14 WS, GPIO35 SD |
| PCM5102A I2S 출력 | 반영 | GPIO27 BCK, GPIO14 LRCK/RCK, GPIO22 DIN |
| PAM8403 stereo speaker 출력 | 반영 | L speaker 2P, R speaker 2P 분리 |
| Raspberry Pi USB 데이터 통신 | 반영 | ESP32 개발보드 Micro USB 사용 |
| Raspberry Pi/UPS 5V output 입력 | 반영 | carrier 5V input 2P connector |
| SPK-와 GND 분리 | 반영 | net name과 silkscreen에 `SPK- NOT GND` 유지 |
| 1:1 출력물 위치 확인 | 반영 | A4 DOCX에 top/bottom 95 mm 폭 이미지 포함 |

## 주요 파일

| 용도 | 파일 |
|---|---|
| KiCad board | `safira_mvp_module_carrier_rpi_stack_single_side_v10_95x65_4layer.kicad_pcb` |
| KiCad project | `safira_mvp_module_carrier_rpi_stack_single_side_v10_95x65_4layer.kicad_pro` |
| DRC report | `pcb-drc-report-rpi-stack-single-side-v10-95x65-4layer.txt` |
| Gerber/Drill zip | `fabrication/v10-rpi-stack-single-side-95x65-4layer/safira-v10-rpi-stack-single-side-95x65-4layer-gerber-drill.zip` |
| 1:1 print DOCX | `print-check/v10-rpi-stack-single-side-95x65/SAFIRA_V10_1to1_module_fit_check_A4.docx` |
| Top 1:1 PDF | `print-check/v10-rpi-stack-single-side-95x65/v10-top-1to1.pdf` |
| Bottom mirrored 1:1 PDF | `print-check/v10-rpi-stack-single-side-95x65/v10-bottom-mirrored-1to1.pdf` |
| Generator script | `tools/build_rpi_stack_single_side_v10.py` |

## 제작 전 실물 확인

- DOCX 또는 PDF를 인쇄할 때 배율은 반드시 `100%` 또는 `Actual size`로 둔다.
- `Fit to page`, `Shrink oversized pages`, `맞춤 인쇄`를 끈다.
- ESP32-WROOM-32D 개발보드 socket 2열 위치를 먼저 올려 본다.
- PCM5102A module의 왼쪽 세로 6핀과 위쪽 가로 9핀 위치가 실제 module과 맞는지 확인한다.
- PAM8403 module의 top output 4핀, bottom input/5V 5핀 위치가 실제 module과 맞는지 확인한다.
- speaker connector는 `SPK+`, `SPK-`만 연결한다. `SPK-`는 GND가 아니다.
- Raspberry Pi standoff는 M2.5 계열을 우선 사용한다. 보드 hole은 3.2 mm clearance로 잡았다.

## 구매 또는 준비할 것

| 구분 | 품목 | 수량 | 비고 |
|---|---|---:|---|
| 주요 module | ESP32-WROOM-32D DevKitC | 1 | 보유품 사용 |
| 주요 module | PCM5102A DAC module | 1 | 보유품 사용 |
| 주요 module | PAM8403 amplifier module | 1 | 보유품 사용 |
| 주요 module | INMP441 I2S MEMS microphone module | 3 | 주변음 2개, 사용자 음성 1개 |
| 출력 | 8 ohm speaker | 2 | 좌우 2개 사용 |
| 전원 | Raspberry Pi UPS with 5V output harness | 1 | carrier 5V input으로 연결 |
| socket | 2.54 mm female socket header strip | 최소 2 strip | ESP32, PCM, PAM 장착용으로 절단 |
| pin header | 2.54 mm male pin header strip | 최소 1 strip | module에 pin이 없으면 필요 |
| connector | XH 2.50 mm 5P wafer | 3 | INMP441 3개용 |
| connector | XH 2.50 mm 2P wafer | 3 | speaker L, speaker R, 5V input |
| harness | XH 5P cable | 3 | INMP441 배선용 |
| harness | XH 2P cable | 3 | speaker 2개와 5V input용 |
| capacitor | 0.1 uF 0805 MLCC | 3 이상 | 각 INMP441 VDD-GND decoupling |
| capacitor | 1 uF 0805 MLCC | 2 이상 | mic rail, amp 5V rail 보조 decoupling |
| capacitor | 100 uF 16V electrolytic, 5 mm pitch | 1 이상 | PAM8403 5V bulk capacitor |
| resistor | 100 kOhm 0805 | 4 이상 | SD/input pull-down |
| jumper | 2.54 mm jumper shunt | 2 이상 | 3V3 source, DAC VIN 선택 |
| mechanical | Raspberry Pi M2.5 standoff set | 1 set | UPS, Pi, cooler, carrier 적층 고정용 |

구매 링크와 가격 참고는 `v10-parts-and-purchase-links.md`에 남겨 둔 후보를 우선 사용한다. 단, 실제 주문 전에는 connector pitch, body direction, stock, shipping time을 주문 화면에서 다시 확인한다.

## 검증 기록

- KiCad DRC: violation 0개
- KiCad unconnected pads: 0개
- KiCad footprint errors: 0개
- Gerber/Drill zip 생성 완료
- 1:1 print DOCX 내부 이미지 폭: top 95.00 mm, bottom 95.00 mm

## 남은 위험

- PCM5102A와 PAM8403은 판매처 module 기준 custom footprint다. 1:1 인쇄물 위에서 실제 pin hole 위치를 반드시 다시 맞춰 본다.
- XH connector body와 latch 방향은 generic footprint에 가까우므로 실제 선택한 wafer를 올려 body 간섭을 본다.
- Fabrication only로 주문하면 socket/header, capacitor, resistor, connector 납땜은 직접 해야 한다.
- Mixed assembly로 맡기려면 JLCPCB BOM/CPL 기준으로 부품을 다시 분류해야 한다. 이 V10 zip은 PCB fabrication upload 기준 산출물이다.
