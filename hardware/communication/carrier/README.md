# 캐리어 방식 통신 보드

> **2026-09-07 상태:** LTE-only direct SMT가 v0.1 1순위가 되면서 carrier와 로컬 무선은 보류됐다. 이 폴더는 후보 조사 근거를 보존하며, 현재 KiCad나 발주 구조를 정의하지 않는다. 최신 작업 기준은 [LTE-only v0.1 설계 방향·작업 인계](../surface-mount/docs/lte-only-v0.1-direction-and-handoff-2026-09-07.md)다.

LTE·로컬 무선 완성 캐리어를 별도 구매하고, JLCPCB 조립 baseboard 또는 Raspberry Pi 외부 포트에 연결하는 경로다. 로컬 무선은 HaLow에 한정하지 않는다.

## 이 경로의 우선 기준

- 국내 구매·배송 가능 여부와 예상 도착일
- 동일 리비전 시험품 두 세트의 빠른 확보
- Raspberry Pi 5에서 PCB 동결 전 선행 시험 가능 여부
- LTE 전원·USIM·USB·RF와 로컬 carrier의 USB/Ethernet·전원·RF 통합 범위
- 정확한 리비전·핀맵·커넥터·안테나·KC 적용 범위
- 고장·호환 문제 발생 시 모듈 교체 가능성

2026-09-07 재조사에서 로컬 carrier의 새 1순위는 SystemBase `uHaLow` 2대다. 한국 921.5~922.5 MHz, KC `R-R-STB-uHaLowV10`, 공식 1:1 Peer-to-Peer·TCP/UDP, 최대 1.5 km LOS와 국내 구매 페이지가 한 제품에 겹친다. 25.1 × 89 × 11.5 mm라 85 mm board보다 4 mm 길지만 사용자가 소폭 돌출·별도 층을 허용했으므로 과거 기구 탈락 판정을 해제한다.

`uHaLow`는 Pi에 native network interface가 아니라 USB COM port로 연결된다. 동시 양방향 Opus 처리량과 Pi 5 exact 인식은 아직 확인 대상이다. 기능 예비안은 Ethernet bridge인 SystemBase `eHaLow/Br` 2대지만, 75.8 × 82.6 × 28.4 mm, 12~48 V와 높은 가격 때문에 compact stack에는 불리하다.

LTE는 기존 surface-mount 2차 조사 결론인 `SIM7600E-H/C5338795`를 유지한다. 따라서 현재 한 케이스는 `SIM7600E-H direct JLC SMT + uHaLow 국내 별도 구매·USB 장착`의 hybrid다. 어느 것도 아직 발주 확정부품은 아니다.

상세 근거와 국내 판매 상태는 [국내 조달 로컬 무선 캐리어 재조사](docs/compact-local-radio-carrier-research-2026-09-07.md)를 따른다.

85 × 56 mm 적층 구조로 좁힌 최신 기구·후보 판정은 [적층 통신 보드용 로컬 무선 후보 정정](../docs/compact-stacked-local-radio-correction-2026-09-07.md)을 우선한다.

현재는 direct SMT LTE와 국내 조달 local carrier를 결합한 hybrid를 우선 검증한다. 사용자 결정 전에는 carrier connector나 mounting hole을 KiCad에 고정하지 않는다.

LTE direct SMT의 근거는 [LTE·로컬 통신 원 케이스 2차 재조사](../surface-mount/docs/one-case-lte-local-combination-pass2-2026-09-07.md)를 함께 따른다.
