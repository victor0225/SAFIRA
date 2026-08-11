# 01 MVP Module Carrier

현재 선 연결로 확인한 오디오 경로를 가장 낮은 위험으로 carrier PCB로 옮기는 설계안이다. 이 폴더의 제작 우선안은 `V10 Raspberry Pi stack single-side 95x65 4-layer`다.

## 고정 구조

- ESP32-WROOM-32D DevKitC: 2열 socket에 장착, 라즈베리파이와 Micro USB 연결
- PCM5102A DAC module: socket에 장착
- PAM8403 amp module: socket에 장착
- INMP441 3개: 헤드셋 쪽에 두고 2.50mm-pitch 5P 하네스 3개로 연결
- speaker L/R 2개: 각각 독립 2P 커넥터로 연결
- carrier 5V: Raspberry Pi UPS의 별도 5V output에서 PCM/PAM과 carrier 주변부품으로 공급
- ESP32 전원과 데이터: 라즈베리파이 USB to Micro USB로 공급 및 통신

## 현재 제작 후보

- [V10 제작 핸드오프 문서](v10-rpi-stack-single-side-handoff.md)
- [V10 KiCad board](safira_mvp_module_carrier_rpi_stack_single_side_v10_95x65_4layer.kicad_pcb)
- [V10 DRC report](pcb-drc-report-rpi-stack-single-side-v10-95x65-4layer.txt)
- [V10 Gerber/Drill zip](fabrication/v10-rpi-stack-single-side-95x65-4layer/safira-v10-rpi-stack-single-side-95x65-4layer-gerber-drill.zip)
- [V10 1:1 print check DOCX](print-check/v10-rpi-stack-single-side-95x65/SAFIRA_V10_1to1_module_fit_check_A4.docx)
- [V10 layout generator](tools/build_rpi_stack_single_side_v10.py)

V10은 95 x 65 mm, 4-layer 기준이며 KiCad DRC는 violation 0개, unconnected pad 0개다. DRC 통과는 전기적 layout 검증이며, 주문 전에는 1:1 출력물 위에 보유한 ESP32, PCM5102A, PAM8403 module과 header socket을 올려 기계 간섭을 재확인한다.

## 이전 후보

- V7/V8/V9 파일은 footprint와 stack 배치 검토 과정의 중간 후보로 보관한다.
- `../archive-kicad-probes/`: 이전 URL-layout 보관본
- `_...probe...`: KiCad API 탐색 파일. 주문 산출물에는 포함하지 않는다.
