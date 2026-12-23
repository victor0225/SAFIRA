# 04 제작 판단 메모

## 단면과 2-layer의 의미

이번 04번에서 말하는 단면은 부품을 한쪽 면에만 꽂고 납땜한다는 뜻이다. PCB 동박 layer 수와는 별개다.

- 부품 실장: 한쪽 면이면 충분하다.
- 동박 layer: 기능상 2-layer로도 충분한 종류의 회로다.
- 현재 주문 안전판: 4-layer DRC 0 파일이다.

2-layer가 안 된다는 뜻은 아니다. 다만 현재 85 x 56 mm 안에 ESP32 DevKitC, PCM5102A, PAM8403, INMP441 3개 커넥터, 스피커 2개, 5V 입력을 넣으면서 라우팅을 줄이면 GND pour와 미세 간격 검토가 필요하다. 지금 바로 주문할 파일은 DRC 0이 확인된 4-layer 안전판을 사용한다.

## 왜 4-layer 안전판을 남겼나

- 현재 선 연결 제품보다 성능이 떨어지거나 동작하지 않는 것을 피하는 것이 우선이다.
- 4-layer는 GND plane 여유가 커서 PCM/PAM 출력 노이즈와 5V transient에 더 관대하다.
- JLCPCB bare PCB에서는 이 크기에서 배송비가 가격의 큰 비중을 차지하므로, 첫 장 검증에서는 board 실패 리스크를 낮추는 것이 이득이다.

## 이후 2-layer로 줄이는 조건

- 2-layer board에서 KiCad DRC violation 0개
- unconnected pad 0개
- GND pour island 또는 zone false-positive 0개
- speaker output과 5V rail이 충분한 폭으로 지나감
- PCM/PAM analog input이 speaker output trace와 붙지 않음
- 1:1 출력에서 module pin hole 위치가 그대로 맞음

## 현재 결론

- 오늘 주문 안전판: `safira_04_rpi_stack_single_side_85x56_4layer_DRC0.kicad_pcb`
- 2-layer 전환: 다음 revision에서 가능하지만, 이번 주문 파일로는 보류
- mixed assembly: 이번 1장은 비추천. fabrication only로 PCB를 받고 socket/header와 THT connector를 직접 납땜하는 편이 빠르고 위험이 낮다.
