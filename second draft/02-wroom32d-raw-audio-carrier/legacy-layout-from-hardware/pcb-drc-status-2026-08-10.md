# 1번 WROOM-32D carrier PCB DRC 상태

## 현재 파일 구분

| 파일 | 용도 | 상태 |
|---|---|---|
| `safira_wroom32d_carrier.kicad_pcb` | raw PCM5102A/PAM8403까지 넣은 초기 제작 초안 | DRC violation 다수, 주문 금지 |
| `safira_wroom32d_carrier_drc0.kicad_pcb` | MVP 1차용 module carrier layout | DRC error 0, 미연결 0 |

## DRC 확인 결과

`safira_wroom32d_carrier_drc0.kicad_pcb`에 대해 KiCad CLI 검사를 실행했다.

- Error-only DRC: violation 0개
- Unconnected pads: 0개
- All-severity DRC: `lib_footprint_mismatch` warning 9개

남은 warning은 전기적 short, clearance, 미연결 문제가 아니다. 현재 파일이 KiCad 공식 pin header footprint를 그대로 embedded한 것이 아니라, 같은 pitch의 간이 footprint를 코드로 만든 상태라서 발생한 library mismatch warning이다.

## 판단

1번 carrier의 전기적 배선 라우팅은 DRC error 기준으로 정리되었다. 다만 JLCPCB 주문 직전에는 connector footprint를 실제 사용할 XH2.54 또는 pin socket footprint로 교체하고, 그 상태에서 all-severity DRC를 다시 0으로 맞춰야 한다.

## 제작 주의

- `SPK_MINUS_NOT_GND`는 GND가 아니다.
- 1차 주문 추천 구조는 PCM5102A/PAM8403 raw IC 직접 실장이 아니라 모듈 connector carrier 방식이다.
- 현재 성공한 선 연결 구조와 가장 가까운 방식이므로, 기능 저하 위험이 낮다.
- 실제 ESP32 개발보드 socket의 pin 위치는 사용 중인 개발보드 실측 치수와 대조해야 한다.
