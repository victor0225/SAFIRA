# 01 MVP Module Carrier

01번은 기존 양면/중간 후보를 보관하는 폴더다. 현재 제작 우선안은 `../04-rpi-stack-single-side-module-carrier`로 분리했다.

## 이 폴더의 현재 의미

- V7/V8: compact double-side/stereo 배치 검토 후보
- V9: Raspberry Pi hole 기반 85 x 56 mm stack 배치 검토 후보
- V10 legacy copy: 04번으로 분리되기 전의 stack single-side 작업 파일

## 주의

- 01번의 V8/V9는 PAM8403 실측 row spacing 18.6 mm 기준을 반영했지만, 최신 DRC 리포트상 주문 안전판이 아니다.
- 지금 바로 주문할 파일은 04번의 DRC 0 Gerber/Drill zip을 사용한다.
- `SPK-`는 모든 후보에서 GND가 아니다.

## 04번 제작 우선안

- [04 README](../04-rpi-stack-single-side-module-carrier/README.md)
- [04 Gerber/Drill zip](../04-rpi-stack-single-side-module-carrier/fabrication/v10-85x56-4layer-drc0/safira-04-v10-85x56-4layer-drc0-gerber-drill.zip)
- [04 구매/기간 문서](../04-rpi-stack-single-side-module-carrier/parts-order-time-estimate-2026-08-11.md)
