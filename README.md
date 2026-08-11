# SAFIRA

방음 헤드셋용 ESP32 오디오 브릿지의 프로토타입과 PCB 설계 자료를 정리한 저장소입니다.

## 현재 선택안

`second draft/01-mvp-module-carrier`의 V10 Raspberry Pi stack single-side carrier가 현재 제작 우선안입니다.

- ESP32-WROOM-32D 개발보드, PCM5102A 모듈, PAM8403 모듈은 모두 앞면 소켓에 꽂아 사용
- INMP441 3개는 헤드셋 쪽에 두고 5P 하네스 3개로 연결
- PAM8403의 L/R을 각각 스피커 2개에 연결
- 라즈베리파이와 ESP32는 개발보드의 Micro USB로 전원 및 USB serial audio를 연결
- carrier 5V는 Raspberry Pi UPS의 별도 5V output에서 받아 PCM/PAM과 carrier 주변부품에 공급
- `SPK-`는 GND가 아니며 speaker connector에서만 사용

## 폴더

| 폴더 | 내용 |
|---|---|
| [prototype](prototype/README.md) | 기존 선 연결, ESP32 firmware, WAV 및 live loopback 실험 자료 |
| [second draft](second%20draft/README.md) | PCB 제작을 위한 세 가지 설계안 |

## 설계안

| 번호 | 폴더 | 역할 |
|---|---|---|
| 01 | [MVP module carrier](second%20draft/01-mvp-module-carrier/README.md) | 현재 테스트 성공한 모듈 배선을 가장 낮은 위험으로 PCB화 |
| 02 | [WROOM-32D raw audio carrier](second%20draft/02-wroom32d-raw-audio-carrier/README.md) | ESP 개발보드는 소켓, PCM/PAM은 raw IC 직접 실장 |
| 03 | [ESP32-S3 full custom](second%20draft/03-esp32s3-full-custom/README.md) | ESP32-S3, USB-C, 전원부, PCM/PAM까지 직접 실장 |

## V10 빠른 확인

- [이번 주 진행과 PCB 주문 계획](weekly-progress-and-order-plan-2026-08-11.md)
- [V10 제작 핸드오프](second%20draft/01-mvp-module-carrier/v10-rpi-stack-single-side-handoff.md)
- [V10 KiCad PCB](second%20draft/01-mvp-module-carrier/safira_mvp_module_carrier_rpi_stack_single_side_v10_95x65_4layer.kicad_pcb)
- [V10 DRC report](second%20draft/01-mvp-module-carrier/pcb-drc-report-rpi-stack-single-side-v10-95x65-4layer.txt)
- [V10 Gerber/Drill zip](second%20draft/01-mvp-module-carrier/fabrication/v10-rpi-stack-single-side-95x65-4layer/safira-v10-rpi-stack-single-side-95x65-4layer-gerber-drill.zip)
- [V10 1:1 print check DOCX](second%20draft/01-mvp-module-carrier/print-check/v10-rpi-stack-single-side-95x65/SAFIRA_V10_1to1_module_fit_check_A4.docx)
- [주변 부품 및 구매 링크](second%20draft/01-mvp-module-carrier/v10-parts-and-purchase-links.md)
