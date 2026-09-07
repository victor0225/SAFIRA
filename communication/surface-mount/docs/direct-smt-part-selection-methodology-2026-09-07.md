# 표면실장 부품 확정 조사 방법론 — 2026-09-07

> 상태: 사용자 승인 후 1차 조사 실행 완료. 2026-09-07에 `선행 개발보드 시험 불가·첫 PCB one-shot` 조건을 추가했다.
>
> 정지선: 이 방법론이 승인되어도 조사·비교까지만 수행한다. KiCad 수정, 회로도·PCB 작성, Gerber 생성, 부품 주문과 5대 발주는 별도 승인 전까지 하지 않는다.

## 내가 이해한 요청

- 약 85 × 56 mm 통신 PCB에 LTE와 HaLow 핵심 모듈을 직접 표면실장하는 경로부터 조사한다.
- 가장 원하는 결과는 LCSC 부품을 사용해 JLCPCB에서 주변 SMD까지 한 번에 조립되어 오는 것이다.
- 단 한 번의 PCB 제작에서 작동할 가능성을 높이기 위해 조달 등록뿐 아니라 공식 회로, 국내 동작, Pi 5 software와 조립 정보를 함께 검증한다.
- 별도 EVB 시험을 PCB 동결 전에 할 수 없으므로 `나중에 실기하면 알 수 있음`은 통과 근거가 아니다. exact module·revision·host 조합의 공개 성공 근거 또는 제조사 서면 보증이 없으면 조건부나 탈락으로 남긴다.
- carrier 경로는 폐기하지 않고 direct SMT의 일정·재제작 위험을 비교하는 기준으로 남긴다.

## 목표와 완료 조건

기존 LTE·HaLow 후보에 머물지 않고 JLC 공개재고와 한국 지원의 교집합을 exact MPN 단위로 재탐색해 다음 세 상태 중 하나로 판정한다.

- `채택 가능`: 공식 회로·조달·한국 동작·Pi 5 연결·JLC 조립 근거가 서로 일치한다.
- `조건부`: 해결 가능한 확인 또는 공급사 답변이 남아 있다.
- `탈락`: 한국 사용, Pi 5 연결, JLC 조립 또는 first-spin 신뢰도를 만족할 현실적 경로가 없다.

완료 산출물은 exact MPN별 근거표, 출처가 연결된 회로도 입력용 BOM 후보, 전원·신호·RF 요구사항, 85 × 56 mm 배치 위험, 미확정 목록과 carrier 대비 결정표다. 이는 발주 BOM이 아니다.

## 포함·제외 범위

포함 범위:

- LCSC/JLCPCB 실제 등록·재고·가격·조립 옵션·package·MSL·fixture 정보
- 제조사 최신 hardware design, reference design, datasheet, EVB schematic과 Linux guide
- LTE 3.8 V peak 전원, bulk/decoupling, SIM·ESD, USB 2.0, PWRKEY/reset와 RF
- HaLow 전용 3.3 V, SPI, reset/wake/interrupt/busy, power sequence, RF와 한국 설정
- Raspberry Pi 5 8 GB의 USB/SPI I/O·driver·Device Tree·부팅/재연결 경로
- 국내 LTE data SIM attach/APN/IMEI/TAC와 한국 HaLow BCF·KC·안테나·최종기기 적합성평가 위험
- JLC 조립 5대와 85 × 56 mm 기구·열·RF 배치 가능성

제외 범위:

- KiCad symbol·footprint 작성 또는 수정
- 회로도·PCB layout·Gerber·BOM/CPL 발주 파일 생성
- 부품·시험보드·유심 주문
- 오디오 DAC, GPS, LoRa, USB hub, 단일 안테나 RF switch
- LTE와 HaLow 성능시험의 최종 합격 수치 확정

## 판단과 근거 기준

1. `제조사 공식 문서 → JLCPCB/LCSC live 정보 → 공인 인증·통신사 문서 → 국내 공식 공급사 답변 → 판매처 정보` 순으로 증거를 사용한다.
2. 외부 R/L/C 값, pin strap과 power sequence는 해당 exact module의 공식 reference design 또는 hardware design guide에서만 가져온다. 출처가 없으면 `데이터시트 확인 필요`로 남긴다.
3. LCSC 번호, 제조사 P/N, package, land pattern과 JLC footprint를 교차 대조한다. 하나라도 다르면 `미확정`이다.
4. 재고·가격·JLC 조립 등급은 확인 시점 snapshot으로 표시하며 최종 결정 직전에 다시 확인한다.
5. LTE band 중첩은 국내 유심 attach의 증거가 아니다. exact module·firmware에서 국내 data SIM, APN과 IMEI/TAC 조건을 별도로 확인한다.
6. HaLow 이론 PHY와 20 m link budget은 실제 양방향 Opus의 증거가 아니다. exact 한국 BCF·channel/output/LBT·안테나와 Pi 5 SPI driver가 확인되어야 한다.
7. 공개자료가 부족하면 임의 보완하지 않고 제조사·JLC·국내 공급사에 보낼 질문 목록과 회신 필요 항목으로 전환한다.
8. 선행 실기 불가 조건에서는 첫 PCB가 module의 개발보드가 되면 안 된다. 공개 실패사례나 공식 국가설정 부재가 있으면 단순 `미확인`보다 높은 위험으로 판정한다.

## 진행 단계

1. **정체성·조달 게이트:** 두 RF 모듈의 exact suffix, 공식 도면, LCSC/JLC package·footprint·재고·조립 조건을 같은 revision으로 묶는다.
2. **회로 근거 추출:** LTE와 HaLow 공식 문서에서 필수 전원·수동소자·SIM/USB/제어/RF 회로를 pin 단위로 추출하고 출처 페이지를 연결한다.
3. **한국 동작 게이트:** A7670E 국내 유심·망 등록 경로와 FGH100M 한국 BCF·KC·안테나/최종기기 조건을 확인한다.
4. **Pi 5 software·신호 게이트:** LTE USB enumerate/network mode와 HaLow SPI I/O 전압, mode strap, reset/interrupt/power sequence, Linux driver·Device Tree 경로를 확인한다.
5. **전원·기구·조립 게이트:** Pi/AI와 활성 radio의 전류 예산, LTE peak와 bulk, 85 × 56 mm 배치·열·안테나 격리, JLC 5대 조립 위험을 평가한다.
6. **통합 판정:** 근거 추적표와 open-risk ledger를 작성하고 direct SMT 채택, 공급사 답변 대기 또는 carrier 전환 중 하나를 사용자 결정안으로 제시한다.

## 검증과 종료 조건

- 모든 필수 BOM 행에 제조사 P/N, LCSC 번호 또는 미조달 표시, package, 역할, 값의 공식 출처, JLC 조립 상태와 근거 링크가 있다.
- A7670E peak 전류·bulk와 FGH100M I/O 전압·SPI/reset/interrupt/power sequence가 공식 문서까지 추적된다.
- `LCSC 등록`, `JLC 주문 시점 조립`, `한국 합법 사용`, `국내 실제 동작`을 각각 별도 판정한다.
- 근거 충돌과 미확정 값이 숨겨지지 않고 최종 위험 목록과 공급사 질문으로 남는다.
- direct SMT와 carrier의 first-spin 성공 가능성, 국내 시험 속도, 공간과 비용의 차이를 같은 표에서 비교한다.
- 별도 개발보드 시험을 완료조건으로 두지 않는다. 대신 exact revision, 공식 국가설정, 인증, Pi 5 host 성공 로그와 JLC lot 정체성이 문서로 닫혀야 한다.
- 최종 BOM·회로도 확정 직전에 멈추고 사용자에게 구조·부품 선택을 요청한다.

## 방법론 승인 후 첫 조사 순서

1. `A7670E-LASC/C46467016` 정체성·JLC 조립·공식 hardware design 자료 고정
2. `FGH100MABMD/C23509203` 정체성·JLC 조립·공식 reference/Linux 자료 고정
3. 두 후보의 한국 사용과 Raspberry Pi 5 실현 가능성을 병행 대조
4. 회로 블록별 필수 부품 후보와 미확정 값을 분리한 1차 판정 패킷 작성

1차 조사 결과: [표면실장 부품 1차 조사·결정 패킷](direct-smt-first-pass-decision-packet-2026-09-07.md)

one-shot 조건을 적용한 재탐색 결과: [재제작 없는 코어 통신 모듈 1차 재탐색](one-shot-core-module-search-2026-09-07.md)
