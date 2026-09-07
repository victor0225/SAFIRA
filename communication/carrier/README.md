# 캐리어 방식 통신 보드

LTE·로컬 무선 완성 캐리어를 별도 구매하고, JLCPCB 조립 baseboard 또는 Raspberry Pi 외부 포트에 연결하는 경로다. 로컬 무선은 HaLow에 한정하지 않는다.

## 이 경로의 우선 기준

- 국내 구매·배송 가능 여부와 예상 도착일
- 동일 리비전 시험품 두 세트의 빠른 확보
- Raspberry Pi 5에서 PCB 동결 전 선행 시험 가능 여부
- LTE 전원·USIM·USB·RF와 HaLow 전원·SPI·RF의 캐리어 내 통합 범위
- 정확한 리비전·핀맵·커넥터·안테나·KC 적용 범위
- 고장·호환 문제 발생 시 모듈 교체 가능성

공유기급 외장 장비는 사용자가 요구한 SAFIRA 내장 크기에 맞지 않으므로 `EAP215-Bridge KIT`는 실제 후보에서 탈락했다. `uHaLow`도 25.1 × 89 × 11.5 mm라 85 mm 적층 보드 외곽을 넘는다. 소형 carrier 경로에서는 공개 저장소가 `KR Low Power M.2 Module`로 명명한 SJIT `WHM300A`의 exact 제품·KC·판매 여부를 먼저 문의한다. LTE `WM-300V/EC21-KL`, `BK-A7670E`와 HaLow `WHM110A + EVB`, `Wio-WM6108`도 확정부품은 아니다.

상세 비교와 부품 선택 전 결정은 [1~5 km 로컬 무선 후보 확장 조사](../docs/one-to-five-km-local-radio-broad-search-2026-09-07.md)를 따른다.

85 × 56 mm 적층 구조로 좁힌 최신 기구·후보 판정은 [적층 통신 보드용 로컬 무선 후보 정정](../docs/compact-stacked-local-radio-correction-2026-09-07.md)을 우선한다.

현재 작업 우선순위는 [`../surface-mount/`](../surface-mount/)에 있다. 캐리어 조사는 direct SMT와 비교할 때 필요한 최신 조달·시험 근거만 유지하고, 사용자 결정 전에는 carrier connector나 mounting hole을 KiCad에 고정하지 않는다.
