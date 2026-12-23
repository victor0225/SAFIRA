# SAFIRA 1번 WROOM-32D Carrier KiCad 회로도

작성일: 2026-08-10

현재 선 연결로 테스트 성공한 `ESP32-WROOM-32D 개발보드 + INMP441 3개 + PCM5102A + PAM8403 + 스피커 1개` 구조를 carrier PCB 회로도와 PCB 초안으로 옮긴다.

## 파일

- `safira_wroom32d_carrier.kicad_pro`
- `safira_wroom32d_carrier.kicad_sch`
- `safira_wroom32d_carrier.kicad_pcb`
- `safira_wroom32d_carrier_drc0.kicad_pcb`
- `safira_symbols.kicad_sym`
- `erc-report.txt`
- `pcb-drc-report.txt`
- `pcb-drc-report-drc0.txt`
- `pcb-drc-report-drc0-errors-only.txt`
- `carrier-mvp-risk-review-2026-08-10.md`

## 현재 권장 제작 방향

1차 MVP 주문은 `safira_wroom32d_carrier_drc0.kicad_pcb` 기준의 module carrier 방식이 우선이다. 이 방식은 raw PCM5102A/PAM8403 IC를 직접 실장하지 않고, 현재 테스트에 사용한 PCM5102A/PAM8403 모듈을 connector로 연결하는 구조다.

이유는 현재 선 연결 성공품과 가장 가까워서 성능 저하, 노이즈 증가, 전원 문제, 납땜 실패 위험이 낮기 때문이다. raw IC 직접 실장안은 2차 제작 후보로 남긴다.

## 핵심 net

| 기능 | Net/GPIO |
|---|---|
| 주변음 INMP BCLK | GPIO26 / `MIC_BCLK` |
| 주변음 INMP WS | GPIO25 / `MIC_WS` |
| 주변음 INMP shared SD | GPIO34 / `AMB_SD` |
| 사용자 INMP BCLK | GPIO27 / `AUD_BCLK` |
| 사용자 INMP WS | GPIO14 / `AUD_WS` |
| 사용자 INMP SD | GPIO35 / `VOICE_SD` |
| PCM5102A BCK | GPIO27 / `AUD_BCLK` |
| PCM5102A LRCK/RCK | GPIO14 / `AUD_WS` |
| PCM5102A DIN | GPIO22 / `DAC_DIN` |
| Speaker | PAM8403 `SPK_PLUS`, `SPK_MINUS_NOT_GND` |

## 제작 주의

- INMP441 `SEL/LR`은 마이크 모듈 쪽에서 고정한다. carrier까지 끌고 오지 않는다.
- `SPK_MINUS_NOT_GND`는 GND가 아니다.
- 3V3는 `JP_DEV_3V3` 또는 optional `JP_CAR_3V3` 중 하나만 선택한다.
- 첫 MVP는 개발보드 micro USB가 라즈베리파이/PC와 데이터 및 ESP32 전원 연결을 담당한다.
- `safira_wroom32d_carrier.kicad_pcb` 초기 layout은 DRC violation이 많으므로 주문용으로 사용하지 않는다.
- `safira_wroom32d_carrier_drc0.kicad_pcb`는 DRC error 0, 미연결 0까지 정리한 layout 초안이다. 주문 직전에는 실제 커넥터 footprint로 교체한 뒤 all-severity DRC를 다시 확인한다.
