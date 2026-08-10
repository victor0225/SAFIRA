# V7 Stereo Fabrication Output

이 폴더의 Gerber와 drill 파일은 `safira_mvp_module_carrier_stereo_v7_49x68_4layer.kicad_pcb`에서 KiCad 10 CLI로 생성한 제작 검토용 출력이다. JLCPCB 업로드용 묶음은 `v7-stereo-gerbers-draft.zip`이다.

## 현재 검증

- 4-layer, 49 x 68 mm
- DRC: 0 violations, 0 unconnected items
- 좌우 스피커용 독립 2P 소켓 2개 포함
- `SPK-`는 GND가 아니며, PAM8403의 BTL 출력이다.

## 주문 전 필수 대조

1. 실제 ESP32-WROOM-32D 개발보드, PCM5102A 모듈, PAM8403 모듈의 핀 헤더 간격과 방향을 인쇄물 위에서 대조한다.
2. 외부 XH 하네스는 2.50 mm pitch의 mating housing/crimp 조합인지 확인한다.
3. UPS의 별도 5V OUT XH 2P 하네스를 `J_5V_IN`에 연결한다. 포고 핀은 사용하지 않는다.
4. 좌우 스피커 각각을 `J_SPK_L`, `J_SPK_R`에 한 개씩 연결하고, 어느 쪽의 minus도 GND에 연결하지 않는다.

이 네 항목이 확인되기 전에는 이 출력으로 주문하지 않는다.
