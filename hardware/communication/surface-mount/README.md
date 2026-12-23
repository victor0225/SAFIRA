# 표면실장 방식 통신 보드

> **현재 작업 경로:** LTE-only v0.1. 다음 작업은 [LTE-only v0.1 설계 방향·작업 인계](docs/lte-only-v0.1-direction-and-handoff-2026-09-07.md)를 기준으로 한다. 로컬 RF 관련 내용은 조사 기록이며 이번 PCB의 active BOM이 아니다.

LTE module과 주변 SMD를 LCSC/JLCPCB 생태계에서 조달하고 JLCPCB에서 한 번에 실장하는 경로다. v0.1은 LTE-only로 좁혔고, HaLow·Wi-SUN·FSK 조사는 후속 제품 자료로 유지한다.

## LTE-only 현재 구성

| 항목 | 현재 방향 | 상태 |
|---|---|---|
| LTE | SIMCom `SIM7600E-H`, JLCPCB `C5338795` | 조건부 선두, 주문 직전 재고·footprint·lot 확인 |
| 전원 입력 | X1200 남는 `5V OUT XH2.54-2P` | 사용자 지정 |
| modem rail | 약 3.8V, 2A peak 대응 | regulator와 부품값 미확정 |
| Pi 연결 | USB 2.0 | 권장, VBUS backfeed 검토 필요 |
| SIM | Nano-SIM | exact P/N 미확정 |
| RF | MAIN U.FL → pigtail → panel SMA → 외장 LTE antenna | exact connector·antenna 미확정 |
| PCB | 약 85 × 56 mm, bare 5장 + 최초 실장 2장 권장 | 수량 최종 선택 전, KiCad 미착수 |

## 이전 LTE·로컬 RF 후보 조사 — 참고

| 역할 | 후보 | LCSC | 상태 |
|---|---|---|---|
| LTE/원 케이스 선두 | SIMCom `SIM7600E-H` | `C5338795` | JLC stock 147, SMT, exact Raspberry Pi + LG U+ 국내 접속 기록. EOL·KC·Pi 5 자체 PCB 전환 위험은 남음 |
| LTE/JLC·소형 선두 | Quectel `EG916QGLLC-N03-SNNSA` | `C22461901` | JLC stock 62, SMT, 26.5 × 22.5 mm, Linux·KC가 강함. 국내 3사 attach와 로그인 제한 reference design은 미확정 |
| LTE/공개 Pi 근거 선두 | SIMCom `SIM7600E` | `C2995536` | JLC stock 39. exact Pi HAT 보조근거가 있으나 KC 파일 원문·국내 통신사 승인·단일 LTE 안테나 조건 대조 전 미확정 |
| LTE/한국망 기준품 | Quectel `EC21KLFA-512-SKT` | `C6029645` | 국내 통신사 근거는 가장 강하지만 JLC stock 0이며 package·전압·Wave Soldering 표기가 공식 자료와 충돌해 one-stop 탈락 |
| LTE 도박 후보 | SIMCom `A7670E-LASC` | `C46467016` | JLC stock 56, 작고 저렴하지만 exact KC·국내 유심 attach 근거가 없어 도박 후보로 유지 |
| HaLow/JLC 재고 | Quectel `FGH100MABMD` | `C23509203` | 2026-09-07 LCSC 최근 표시 44개. ABMD 기본 BCF가 AU이고 생산용 KR BCF·Pi SPI fix가 없어 확정 후보 탈락 |
| HaLow/원 케이스 선두 | SJIT `WHM110A`, `WSWHM110A00` | 없음 | exact 한국형·KC·KOR1, 500 m~1 km link-budget 잠재력. 국내 조달 후 JLC consign hybrid 1순위이며 native SPI의 exact Pi 5 자료 필요 |
| HaLow/bare SoC 제외 | Newracom `NRC7394` | JLC `C9900053210` | JLC New Arrivals에 있으나 RF 교정·flash·board data와 새 RF 설계가 필요한 칩이므로 재제작 없는 v0.1에서 제외 |
| 차세대 local 연구 | Nordic `nRF9151-LACA-R` | `C42236596` | DECT NR+는 음성·저지연·km급 거리에 유망하지만 JLC 재고 0, 한국 Band 4 양산 리비전·인증·Pi bridge 미확정으로 이번 발주 제외 |
| HaLow 교집합 후보 | **재탐색 필요** | — | JLC 공개재고·SMT와 한국 지원을 동시에 만족하는 exact MPN 미발견 |

## 작업 원칙

- LCSC 등록과 JLCPCB 실제 조립 가능성을 구분한다.
- JLCPCB 조립 가능성과 한국에서의 합법 사용·실제 동작을 구분한다.
- 제조사 최신 공식 문서에 없는 외부 부품값은 BOM 후보로 확정하지 않는다.
- 재고·가격·조립 옵션은 확인 날짜를 기록하고 주문 직전에 다시 확인한다.
- 데이터시트, LCSC/JLC 정보와 footprint가 다르면 `미확정`으로 판정한다.
- 핵심 RF module은 `JLC 공개 C-code·실재고·SMT 가능`과 `한국 대역·공식 설정·KC 또는 국내 실사용 근거`를 동시에 만족해야 한다. Global Sourcing·consign은 공개재고로 보지 않는다.
- 회로도·PCB·Gerber·부품 주문은 별도 사용자 결정 전까지 진행하지 않는다.

조사 진행 순서는 [표면실장 부품 확정 조사 방법론](docs/direct-smt-part-selection-methodology-2026-09-07.md)을 따른다.

1차 조사 결과와 회로도 입력 차단조건은 [표면실장 부품 1차 조사·결정 패킷](docs/direct-smt-first-pass-decision-packet-2026-09-07.md)에 정리했다.

선행 개발보드 시험 없이 첫 PCB가 작동해야 한다는 추가 조건으로 수행한 exact MPN 재탐색은 [재제작 없는 코어 통신 모듈 1차 재탐색](docs/one-shot-core-module-search-2026-09-07.md)에 정리했다.

로컬 링크 목표가 1~5 km로 확대된 뒤 HaLow, Wi-SUN, proprietary FSK와 전용 full-duplex voice module을 함께 재검색한 결과는 [1~5 km 로컬 무선 후보 확장 조사](../docs/one-to-five-km-local-radio-broad-search-2026-09-07.md)를 따른다. 현재 이 거리·한국 사용·Pi 5·JLC 공개재고를 동시에 통과한 direct SMT 로컬 RF 부품은 없다.

공유기급 외장 장비를 제외하고 85 × 56 mm 적층 보드로 좁힌 결과, 기구상 선두는 14 × 17.5 mm `WHM110A`의 consign hybrid다. [적층 통신 보드용 로컬 무선 후보 정정](../docs/compact-stacked-local-radio-correction-2026-09-07.md)에 따라 Pi 5·거리 goodput·SJIT 소량 공급과 JLC consign이 닫힐 때만 채택한다.

시흥 학교에서의 실제 성공을 먼저 두고 LTE를 재평가한 결과는 [시흥 학교 성공 우선 LTE 재조사](../docs/siheung-school-first-lte-research-2026-09-07.md)를 따른다. 현재 `EG916Q-GL`과 `SIM7600E`는 서로 다른 조건의 선두일 뿐 발주부품이 아니다.

2차 재조사에서 국내 exact LTE 접속 사례와 한국형 로컬 모듈을 한 조합으로 좁힌 최신 결론은 [LTE·로컬 통신 원 케이스 2차 재조사](docs/one-case-lte-local-combination-pass2-2026-09-07.md)를 따른다. 현재 RF 모듈 선두는 `SIM7600E-H direct JLC SMT + LG U+ 모뎀 회선`과 `WHM110A 국내 조달 후 JLC consign`의 hybrid다. WHM110A host interface는 native SPI부터 조사하되 FT232H USB-SPI·UART와 온보드 hub 필요성을 비교하며, 아직 최종 BOM 승인이 아니다.

20 m 시연과 500 m~1 km 제품 잠재력을 분리한 최신 compact HaLow 판정은 [HaLow 500 m~1 km SPI 모듈 재조사](docs/halow-500m-1km-spi-module-research-2026-09-07.md)를 따른다. `WHM110A + native SPI`는 기술 1순위지만 SJIT 소량 공급·module-specific board data와 JLC consign 수락 전에는 발주 후보가 아니다.
