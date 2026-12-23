# 1번 MVP URL 상품 기준 PCB layout 메모

## 현재 파일

- PCB Editor 파일: `safira_mvp_module_carrier_url_layout.kicad_pcb`
- 현재 단계: placement 중심 compact V2 layout
- 현재 board outline: `138mm x 83mm` (`Edge.Cuts` 기준 x=3..141, y=3..86)
- 기준: ESP32 DevKitC WROOM-32D V4 개발보드, PCM5102A module, PAM8403 module을 carrier 위 socket/header에 꽂는 구조

## 왜 routing을 잠시 보류했는가

첫 자동 routing 시도에서는 미연결은 0개였지만, 실측 footprint가 확정되지 않은 상태에서 배선을 억지로 깔자 copper short가 많이 생겼다. 그래서 현재 파일은 안전하게 부품 배치와 net 지정까지 반영하고, routing은 실물 구멍 위치와 모듈 방향을 확인한 뒤 진행하는 기준으로 되돌렸다.

## 배치 의도

- 왼쪽: INMP441 5P 하네스 3개
- 중앙: ESP32 DevKitC V4 J2/J3 female socket과 USB 간섭 여유 영역
- 오른쪽: PCM5102A module socket, PAM8403 module socket, speaker/power 하네스
- 아래쪽: 3V3 선택 jumper, PCM VIN 선택 jumper, pulldown/decoupling 부품
- compact V2에서는 connector 조작 여유와 5V/speaker 굵은 배선 공간을 남기면서 기존 `150mm x 92mm` 배치를 `138mm x 83mm`로 축소했다.

## 보수 규칙

| 구분 | 적용 |
|---|---|
| I2S signal | routing 단계에서 0.25mm 이상 |
| 3V3/PCM VIN | routing 단계에서 0.40mm 이상 |
| GND | routing 단계에서 GND pour 또는 0.60mm 이상 |
| 5V/PAM/speaker | routing 단계에서 1.00mm 이상 |
| SPK minus | `SPK_L_MINUS_NOT_GND`, `SPK_R_MINUS_NOT_GND`로 GND와 분리 |

## 아직 실측이 필요한 부분

- ESP32 DevKitC 개발보드의 실제 J2/J3 간격, USB 방향, board edge
- Coupang PCM5102A module의 main 6P header와 back/output pad 실제 위치
- DeviceMart PAM8403 module의 L/G/R, 5V, speaker output pin 실제 위치
- 실제 사용할 XH2.54 5P/2P 커넥터의 몸체 방향과 latch 간섭

## 다음 단계

이 파일은 PCB Editor에서 여는 1차 placement layout이다. DRC가 copper short 없이 나오는지 확인한 뒤, 실물 측정값으로 footprint 위치를 보정하고 라우팅을 다시 진행한다.
