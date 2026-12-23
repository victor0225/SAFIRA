# SAFIRA

방음 헤드셋용 ESP32 오디오 브릿지의 프로토타입과 PCB 설계 자료를 정리한 저장소입니다.

## AI 작업 종료 기록 (2026-10-13)

대회 AI의 [최종 기능·성능, 작업 족적, Pi 삭제 로그](AI%20stem/final-records/README.md)를 문서로 보관합니다. 대여 Pi의 우리 실행 묶음과 추가 모델은 반납 정리에서 제거했습니다. 아래 하드웨어 자료와 `AI stem`의 초기 코드가 최종 Pi 배포본을 뜻하지는 않습니다.

## 현재 선택안

### 오디오 실물 시험 기준 (2026-09-16)

- [ESP32 실행 코드와 README](prototype/cods/esp32_inmp3_usb_speaker_bridge_platformio/README.md): 16 kHz, 3채널 PCM16, **1,000,000 baud**, 전원 투입 시 자체 루프백을 실행합니다.
- [팀원 인계서](for%20teammate/joeun/esp32-audio-1m-handoff.md): Pi 담당자가 맞출 통신 규격, 1Mbaud를 선택한 이유, 실행 절차와 검증 한계를 정리했습니다.
- [클릭음 개선 및 검증 기록](prototype/cods/esp32_inmp3_usb_speaker_bridge_platformio/docs/validation-20260916.md): 클릭음 개선을 사용자가 수용했습니다. 지연 및 작은 소리의 끊김은 해결 판정을 내리지 않고 보류했습니다.

아래 PCB 링크들은 기존 설계 자료입니다. 이번 오디오 코드 갱신은 PCB 제작 파일의 최신성 재검증이나 변경을 포함하지 않습니다.

`second draft/04-rpi-stack-single-side-module-carrier`가 현재 제작 우선안입니다.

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
| [second draft](second%20draft/README.md) | PCB 제작을 위한 설계안 |

## 설계안

| 번호 | 폴더 | 역할 |
|---|---|---|
| 01 | [MVP module carrier](second%20draft/01-mvp-module-carrier/README.md) | 기존 양면/중간 후보 보관 |
| 02 | [WROOM-32D raw audio carrier](second%20draft/02-wroom32d-raw-audio-carrier/README.md) | ESP 개발보드는 소켓, PCM/PAM은 raw IC 직접 실장 |
| 03 | [ESP32-S3 full custom](second%20draft/03-esp32s3-full-custom/README.md) | ESP32-S3, USB-C, 전원부, PCM/PAM까지 직접 실장 |
| 04 | [Raspberry Pi stack single-side module carrier](second%20draft/04-rpi-stack-single-side-module-carrier/README.md) | 현재 제작 우선안 |

## 04번 빠른 확인

- [04 제작 판단 메모](second%20draft/04-rpi-stack-single-side-module-carrier/fabrication-decision-notes.md)
- [04 KiCad PCB](second%20draft/04-rpi-stack-single-side-module-carrier/safira_04_rpi_stack_single_side_85x56_4layer_DRC0.kicad_pcb)
- [04 DRC report](second%20draft/04-rpi-stack-single-side-module-carrier/pcb-drc-report-04-v10-85x56-4layer-drc0.txt)
- [04 Gerber/Drill zip](second%20draft/04-rpi-stack-single-side-module-carrier/fabrication/v10-85x56-4layer-drc0/safira-04-v10-85x56-4layer-drc0-gerber-drill.zip)
- [04 1:1 print check DOCX](second%20draft/04-rpi-stack-single-side-module-carrier/print-check/v10-85x56/SAFIRA_04_V10_85x56_18p6_1to1_module_fit_check_A4.docx)
- [04 필요 물품, 예상 가격, 도착 기간](second%20draft/04-rpi-stack-single-side-module-carrier/parts-order-time-estimate-2026-08-11.md)
