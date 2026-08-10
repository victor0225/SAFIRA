# 1번 WROOM-32D Carrier JLCPCB 제작 체크리스트

## 현재 산출물 상태

- [x] 사람이 보는 배선도
- [x] pin-to-pin 표
- [x] KiCad PCB layout/routing 초안
- [x] BOM/CPL 초안
- [x] Gerber/drill export 흐름 확인
- [ ] ESP32 개발보드 실제 header 간격 실측 후 footprint 확인
- [ ] PCM5102A/PAM8403 raw IC 직접 실장 여부 또는 모듈 footprint 사용 여부 최종 결정
- [ ] JLCPCB BOM 업로드 화면에서 SMT 가능 여부 확인

## 주문 전 필수 확인

- [ ] `SPK_MINUS_NOT_GND`가 GND plane과 연결되지 않았는지 확인한다.
- [ ] `J_AMB_L/R/VOICE` pin 1 방향이 하네스와 일치하는지 확인한다.
- [ ] `JP_DEV_3V3`와 optional 외부 3V3가 동시에 short되지 않는지 확인한다.
- [ ] 스피커/앰프 5V trace 폭이 충분한지 확인한다.
- [ ] DRC error가 0인지 확인한다.

## 현재 주문 금지 상태

- [ ] `pcb-drc-report.txt`의 DRC error가 0이 될 때까지 JLCPCB 주문 금지.
- [ ] `*_DRAFT_DO_NOT_ORDER.zip` 이름이 붙은 Gerber zip은 업로드 연습/검토용이며 주문용이 아니다.
