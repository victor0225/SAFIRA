# 01 MVP Module Carrier

현재 선 연결로 확인한 오디오 경로를 가장 낮은 위험으로 carrier PCB로 옮기는 설계안이다.

## 고정 구조

- ESP32-WROOM-32D DevKitC: 2열 socket에 장착, 라즈베리파이와 Micro USB 연결
- PCM5102A DAC module: socket에 장착
- PAM8403 amp module: socket에 장착
- INMP441 3개: 헤드셋 쪽에 두고 2.50mm-pitch 5P 하네스 3개로 연결
- speaker L/R 2개: 각각 독립 2P 커넥터로 연결
- carrier 5V: UPS의 별도 2P output에서 PCM/PAM으로만 공급

## 현재 제작 후보

- [V7 stereo carrier 기준 및 pin table](v7-stereo-carrier.md)
- [주변 부품 및 구매 링크](v7-parts-and-purchase-links.md)
- [V7 KiCad layout](safira_mvp_module_carrier_stereo_v7_49x68_4layer.kicad_pcb)
- [V7 DRC report](pcb-drc-report-stereo-v7-49x68-4layer.txt)
- [V7 layout generator](tools/build_compact_v7.py)

V7은 49 x 68 mm, 4-layer 기준이며 KiCad DRC는 violation 0개, unconnected pad 0개다. DRC 통과는 전기적 layout 검증이며, 주문 직전에는 보유 모듈을 socket footprint 위에 실제로 올려 기계 간섭을 재확인한다.

## 이전 파일

- `../archive-kicad-probes/`: 이전 URL-layout 보관본
- `legacy-numbering` 또는 별도 archive: 번호 재정의 전 자료
- `_...probe...`: KiCad API 탐색 파일. 주문 산출물에는 포함하지 않는다.
