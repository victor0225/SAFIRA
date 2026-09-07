# 캐리어 방식 통신 보드

LTE·로컬 무선 완성 캐리어를 별도 구매하고, JLCPCB 조립 baseboard 또는 Raspberry Pi 외부 포트에 연결하는 경로다. 로컬 무선은 HaLow에 한정하지 않는다.

## 이 경로의 우선 기준

- 국내 구매·배송 가능 여부와 예상 도착일
- 동일 리비전 시험품 두 세트의 빠른 확보
- Raspberry Pi 5에서 PCB 동결 전 선행 시험 가능 여부
- LTE 전원·USIM·USB·RF와 HaLow 전원·SPI·RF의 캐리어 내 통합 범위
- 정확한 리비전·핀맵·커넥터·안테나·KC 적용 범위
- 고장·호환 문제 발생 시 모듈 교체 가능성

로컬 링크 목표가 1~5 km로 확대되어 carrier 선두는 설치 방식에 따라 갈린다. 고정·가시선·지향성 설치라면 Ethernet 외장형 `EAP215-Bridge KIT`, 이동형이라면 공식 1.5 km LOS의 USB COM형 `uHaLow`가 현재 조건부 선두다. LTE `WM-300V/EC21-KL`, HaLow `WHM110A + WHMxx0A EVB`, `BK-A7670E`, `Wio-WM6108`도 확정부품은 아니다.

상세 비교와 부품 선택 전 결정은 [1~5 km 로컬 무선 후보 확장 조사](../docs/one-to-five-km-local-radio-broad-search-2026-09-07.md)를 따른다.

현재 작업 우선순위는 [`../surface-mount/`](../surface-mount/)에 있다. 캐리어 조사는 direct SMT와 비교할 때 필요한 최신 조달·시험 근거만 유지하고, 사용자 결정 전에는 carrier connector나 mounting hole을 KiCad에 고정하지 않는다.
