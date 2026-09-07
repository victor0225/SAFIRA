# 통신 보드 조사·결정 인계 — 2026-09-07

> **최신 방향 전환:** 이 문서 아래의 LTE+HaLow 통합안은 조사 이력으로 유지한다. 현재 v0.1은 local radio를 제외한 LTE-only 보드이며, 다음 작업은 [LTE-only v0.1 설계 방향·작업 인계](../surface-mount/docs/lte-only-v0.1-direction-and-handoff-2026-09-07.md)를 따른다. 전원은 X1200의 남는 `5V OUT XH2.54-2P`, Pi 연결은 USB 2.0, RF는 MAIN U.FL→panel SMA 한 경로다. KiCad는 아직 시작하지 않았다.

## 2026-09-07 후속 요구 정정

- `BK-A7670E`와 `Wio-WM6108`은 확정부품이 아니며 현재 1순위에서도 내렸다.
- 최우선 과제는 현장 합격 수치를 미리 고정하는 것이 아니라, 한국 시흥의 실제 시연 동선 20 m에서 사용자 체감 전이중 음성을 구현할 가능성이 가장 높은 LTE·HaLow 부품을 먼저 고르는 것이다.
- 버튼은 누르는 동안만 말하는 PTT가 아니라 통화 세션 시작·종료에 사용한다. 연결 중에는 양쪽이 동시에 말하고 듣는다.
- LTE는 중앙 relay server 경로, HaLow는 local IP 경로를 각각 동시 양방향으로 시험한다.
- 기존 최대 10초·32 KB 이하 store-and-forward 메시지는 별도 보조 기능으로 유지할 수 있지만 전이중 합격 증거로 사용하지 않는다.
- 20 m는 시흥 학교 시연 거리다. 로컬 무선의 제품 잠재력 기준은 옥외 가시거리 500 m~1 km이며, HaLow 후보는 공식 RF 수치·link budget·인접 계열 실증으로 이를 설명할 수 있어야 한다.
- Raspberry Pi 5 8 GB 두 대는 확보됐다.
- 핵심 모듈 구조는 아직 확정하지 않는다. `LCSC/JLCPCB direct SMT`와 `국내 조달 carrier`를 동등한 두 분기로 조사한다.

현재 부품 판정은 [LTE·HaLow 부품 선정 게이트](lte-halow-part-selection-gate-2026-09-07.md)가 우선하며, 후속 실행은 [시흥 20 m 전이중 음성 통신 검증 방법론](siheung-20m-full-duplex-validation-method-2026-09-07.md)을 따른다.

compact HaLow 후보의 거리·한국 설정·Pi 5 SPI·JLC 조달 최신 판정은 [HaLow 500 m~1 km SPI 모듈 재조사](../surface-mount/docs/halow-500m-1km-spi-module-research-2026-09-07.md)를 따른다. 로컬 RF 후보 순위에서는 이 문서가 이전 표현보다 우선한다.

> **carrier 최신 정정:** 사용자가 local carrier의 소폭 돌출·별도 층과 국내 별도 구매를 허용했다. 이에 따라 [국내 조달 로컬 무선 캐리어 재조사](../carrier/docs/compact-local-radio-carrier-research-2026-09-07.md)의 SystemBase `uHaLow` 2대가 carrier 분기 새 1순위다. 이 최신 문서가 아래 WHM110A EVB 선두 표현과 `uHaLow 89 mm 기구 탈락` 표현보다 우선한다. LTE는 `SIM7600E-H/C5338795` direct SMT 결론을 유지한다.

## 목표

Raspberry Pi 5 8 GB와 함께 사용할 약 85 × 56 mm 통신 보드를 준비한다. LTE를 중앙 relay server 기반 전이중 음성의 주 통신망으로 사용하고, LTE 장애 시 Wi-Fi HaLow를 로컬 IP 전이중 폴백으로 사용한다.

이 문서는 다음 작업자가 오늘의 판단을 다시 조사하지 않고 direct SMT와 carrier의 증거 비교, 실물 검증과 기구 검토부터 이어갈 수 있도록 만든 인계 문서다.

## 고정된 두 분기 선정 규칙

구조 자체를 먼저 정하지 않는다. LTE와 HaLow 각각에 대해 아래 두 분기를 동시에 유지하고, 같은 기능 단위로 증거를 비교한다.

| 분기 | 가장 중요한 장점 | 우선 확인할 것 | 채택 조건 |
|---|---|---|---|
| `D — LCSC/JLCPCB direct SMT` | 핵심 모듈과 주변 SMD가 JLC에서 한 번에 조립되어 도착 | 주문 시점 live stock·JLC assembly eligibility, exact MPN/리비전/패키지/footprint, 공식 reference design, 한국 유심 attach 또는 한국 HaLow BCF·KC, Pi 5 driver·SPI | 모든 치명 위험의 근거가 일치하고 첫 제작에서 바로 작동할 신뢰도가 carrier보다 높을 때 |
| `C — 국내 조달 carrier` | 완성 보드를 빨리 받아 두 Pi에서 먼저 시험하고 불량·호환 문제 시 교체 가능 | 국내 재고·가격·배송일, 두 세트 조달, carrier exact revision/pin map, 포함 전원·SIM·RF, 국내 SIM/KC, Pi 5 software | direct SMT에 미확정 항목이 남고 carrier를 PCB 동결 전에 국내에서 확보·실증할 수 있을 때 |

`LCSC에 등록됨`, `JLC에서 부품 검색됨`, `지원 band가 한국과 겹침`은 각각 조립 성공·국내 합법 사용·국내 유심 개통의 증거가 아니다. direct SMT의 최종 게이트에는 이 세 항목을 분리해서 넣는다. 반대로 carrier도 국내 판매만으로 Pi 5 driver, 양방향 음성, exact 안테나와 최종기기 적합성까지 통과한 것으로 보지 않는다.

## 유지되는 제품 조건

- AI 필터가 만든 사용자 음성만 실시간 Opus frame으로 양방향 전송한다.
- 버튼은 통화 세션을 시작·종료하며, 통화 중에는 양쪽 capture·송신·수신·재생이 동시에 유지된다.
- 최대 10초·전체 32 KB 이하 비동기 음성 메시지는 연결 실패 시 보조 기능 후보로 분리한다.
- LTE가 정상일 때 HaLow 송신은 하지 않는다.
- LTE와 HaLow는 독립 안테나 두 개를 사용한다.
- LoRa 음성, NAT traversal, WebRTC, IPv6 직접 P2P와 단일 안테나 RF switch는 v0.1 범위 밖이다.
- 시제품은 5대 제작한다. direct SMT 분기라면 승인된 RF 모듈과 주변 SMD까지 JLCPCB에 맡기고, carrier 분기라면 baseboard SMD만 맡기며 carrier·header·pigtail·panel SMA 등은 별도 구매·수동 조립 대상으로 본다.
- X1200의 남은 XH 5 V 출력을 통신 보드의 1순위 전원으로 시험한다. 포고핀을 별도 출력으로 간주하지 않는다.
- 배터리 적합성 문제는 별도 운용 시험으로 남기며 현재 통신 부품 조사를 막지 않는다.

## 분기별 현재 부품 후보

### 1. Direct SMT 분기

LTE 후보는 SIMCom `A7670E-LASC`, LCSC `C46467016`이다. 2026-09-07 확인 시점에 LCSC/JLC 등록과 JLC 조립 항목이 확인됐지만, 이는 재고가 계속 유지되거나 한국 유심이 실제 attach된다는 보장이 아니다. exact 판매 suffix·top marking·hardware revision, JLC footprint/rotation, 3.8 V peak 전원·bulk, SIM/ESD, USB 2.0, PWRKEY/reset, RF reference design을 하나의 revision 기준으로 닫아야 한다. 그 뒤 한국에서 실제 data SIM attach·APN·IMEI와 장시간 양방향 경로를 확인해야 한다.

HaLow 후보는 Quectel `FGH100MABMD`, LCSC `C23509203`이다. 2026-09-07 확인 시점에 LCSC/JLC 등록, JLC 조립 항목, Extended/Economic·Standard와 MSL3가 확인됐다. 그러나 한국용 exact BCF·channel/output/LBT, KC 또는 최종기기 적합성평가 경로, Raspberry Pi 5 target OS에서의 SPI driver·reset/interrupt/power sequence, 최신 official reference design과 JLC land pattern 일치는 아직 미확정이다.

두 direct SMT 후보는 면적과 JLC 일괄조립 측면의 선두지만, 위 미확정 항목이 하나라도 첫 제작 실패로 이어질 수 있으면 전체 1순위가 아니다. 재고·단가·feeder/fixture 비용은 주문 후보를 잠그는 날 다시 캡처한다.

### 2. LTE carrier

LTE carrier 분기의 선두 후보는 M2MNet `WM-300V`다. 이 carrier는 한국용 Quectel `EC21-KL`, 5 V 입력, USB/UART, Mini-SIM, MCX 안테나 커넥터를 포함하고 제조사 페이지에 SKT/KC가 명시된다. `46 × 60 × 11 mm`라 60 mm 방향을 85 mm 축에 놓으면 baseboard 외곽 안에는 들어가지만 HaLow를 같은 면에 함께 놓을 여유는 매우 작다.

carrier를 쓰는 목표는 다음 회로를 한 번에 검증된 보드에 맡기는 것이다.

- LTE module 전원과 burst 대응 bulk
- USB 2.0
- USIM socket과 ESD/filter
- PWRKEY/SLEEP 또는 자동부팅 회로
- LTE MCX

USIM socket만 별도 daughterboard로 분리하지 않는다. carrier에 포함된 socket을 그대로 쓰는 편이 전원·접촉·ESD 고장 지점이 적다.

`WM-300V` 주문 전에는 국내 재고·가격·배송일과 두 세트 즉시 조달 가능성, exact PCB revision, 30-pin mating connector, USB 배선 방식, SKT 개통 절차와 MCX pigtail 규격을 판매처 서면으로 확인한다. `BK-A7670E`는 같은 국내 조달·빠른 실기 기준으로 비교한다. `A7670E-LASC/C46467016`은 direct SMT 분기에서 별도로 판정한다.

더 얇은 대안은 `EC21KLFA-MINIPCIE-SKT`지만, 이 카드는 SIM socket과 3.3 V/USB carrier 회로를 baseboard에 다시 남긴다. 한 번만 제작한다는 조건에서는 `WM-300V`보다 후순위다.

### 3. HaLow carrier

HaLow carrier 분기의 선두 후보는 SJIT `WHM110A`(`WSWHM110A00`)와 제조사 `WHMxx0A EVB` 조합이다. 모듈 데이터시트와 KC 필증은 한국 저전력형, KR1/USN1, SPI host interface와 `R-R-sJh-WHM110A`를 서로 일치시킨다. EVB에는 Pi 40-pin connector, 5 V 입력, 전원 선택, reset, host-mode jumper와 RF connector가 있다.

다음 조건을 지킨다.

- Raspberry Pi 5의 40-pin GPIO 위에 HAT처럼 직접 꽂지 않는다.
- Raspberry Pi 5에는 active cooler가 이미 장착되어 있다.
- SPI와 control 신호는 별도 GPIO header, ribbon 또는 짧은 harness로 연결한다.
- exact WHM110A와 EVB revision, SJIT가 제공하는 host-mode firmware/BDF와 pin map을 기준으로 배선한다.
- Raspberry Pi 5 8 GB의 실제 배포 OS image에서 NRC7394 driver load, firmware/BDF, interface 생성과 동시 양방향 IP packet 전달을 먼저 검증한다.

WHM110A가 사용하는 NRC7394의 공개 host package는 Raspberry Pi 4 절차를 제공하고 2026년 v1.3.2에서 Linux kernel 6.9 이상 호환 수정을 추가했다. 그러나 SJIT EVB의 Pi 5 성공 자료와 exact BDF는 공개 문서만으로 확정되지 않으므로 주문 전 제조사 확인이 필요하다.

Newracom `NRC7394 EVK Host Mode`는 carrier software 비교 후보다. `Wio-WM6108/FGH100M-H`는 공개 판매 설정이 US/EU 중심이고 Pi 4 SPI 초기화 오류가 공개 이슈로 남아 있어 exact 한국 옵션·배송·수정 상태가 확인될 때 재평가한다. `FGH100MABMD` direct SMT는 별도 분기이므로 carrier 실패의 자동 대체도, 자동 탈락도 아니다.

### 4. 한 장의 통신 PCB

기구 1순위는 선정 게이트를 통과한 LTE와 HaLow를 하나의 약 85 × 56 mm 통신 PCB에 모으는 것이다. direct SMT 분기가 이기면 두 RF LGA와 주변 회로를 직접 실장하고, carrier 분기가 이기면 검증된 두 carrier를 한 baseboard가 지지하고 전원·Pi 연결을 제공한다. LTE와 HaLow가 서로 다른 분기를 선택하는 혼합 구성도 허용한다.

baseboard의 예상 역할은 다음과 같다.

- X1200 XH의 5 V 입력, 보호와 전원 분배
- `WM-300V` carrier 고정·5 V·USB·필요 control 연결
- `WHMxx0A EVB` 고정 또는 검증된 한국형 HaLow carrier 연결
- Raspberry Pi 5로 가는 별도 SPI/control harness
- LTE USB cable 경로
- 전원·reset·USB·SPI 시험점
- 두 안테나 pigtail의 strain relief와 출구 방향

`WM-300V`만 `60 × 46 mm`를 사용하므로 85 × 56 mm 같은 면의 남는 띠는 명목상 25 × 56 mm뿐이다. connector, SIM 삽입, MCX plug와 pigtail 굴곡 공간까지 포함하면 WHMxx0A EVB를 같은 면에 놓는 안은 성립 가능성이 낮다. exact EVB 외곽 치수를 받기 전에는 단일 평면 배치를 확정하지 않는다.

한 장에서 공간이 나오지 않을 때의 2순위는 다음 순서다.

1. HaLow 또는 LTE carrier를 baseboard 위 mezzanine으로 한 층 올린다.
2. 냉각과 높이가 허용되지 않으면 한 carrier를 side wing 또는 별도 소형 보드로 빼고 짧은 harness로 연결한다.
3. 공간만을 이유로 direct SMT를 선택하지 않는다. direct SMT는 독립된 전기·소프트웨어·국내 사용·JLC 조립 게이트를 모두 통과했을 때만 선택한다.

## 안테나와 기구

- LTE는 `WM-300V MCX → pigtail → panel SMA`를 사용한다. HaLow는 WHM110A KC 적용 범위에 포함되는 exact EVB RF connector·pigtail·안테나를 공급사 확인 뒤 사용한다.
- 두 panel SMA는 케이스의 반대 측면으로 빼는 방향을 유지한다.
- 케이스 홀은 사용자가 조정할 수 있지만 PCB에서는 pigtail 굴곡 반경, strain relief, carrier 제거 공간을 확보해야 한다.
- Pi active cooler의 높이와 공기 흐름을 가리지 않아야 한다.
- exact carrier 실물을 확보한 뒤 1:1 외곽·connector·SIM insertion envelope를 재어야 한다.

## 아직 확정하지 않은 것

- 시흥 20 m 실제 시연 동선의 벽·문·사람·단말 높이와 안테나 방향
- LTE와 HaLow의 기본 기능 게이트와 추후 승인할 성능 기준을 만족할 exact 전체 조합
- `WM-300V`의 현재 PCB revision·30-pin mating connector·USB pinout과 SKT 개통 조건
- 사용자 제시 AliExpress 상품 `1005008708241205`의 상품명·옵션·실장 module·앞뒷면·핀맵
- `WHMxx0A EVB`의 exact 외곽·revision·Pi 5 harness connector
- Raspberry Pi 5 target OS image, kernel, driver commit, firmware와 WHM110A board data hash
- WHM110A KC 범위에 포함되는 한국 HaLow 설정·안테나와 최종기기 적합성평가 경로
- 국내 LTE data SIM의 APN·IMEI/TAC 등록과 실제 attach
- X1200 공유 5 V에서 Pi·ESP32·오디오·LTE/HaLow 순차 동작의 최저 전압과 열
- 85 × 56 mm 단일 baseboard의 실제 성립 여부와 전체 stack 높이

## 다음 작업 시작 순서

1. LTE와 HaLow 각각에 대해 direct SMT와 carrier의 exact 후보, 국내 동작성, 조달 일정과 첫 제작 실패 위험을 같은 표에서 비교한다.
2. direct SMT는 LCSC/JLC 주문 시점 stock·assembly·package와 공식 reference design을, carrier는 국내 재고·배송일·exact revision·포함 회로를 확인한다.
3. LTE는 국내 data SIM attach/APN/IMEI 경로, HaLow는 한국 BCF/KC·안테나 범위와 Pi 5 SPI host package를 분기별로 확인한다.
4. carrier가 먼저 조달 가능하면 두 세트로 선행 실기하되, 그 사실만으로 최종 PCB 구조를 자동 확정하지 않는다. direct SMT와 동일한 modem/module 계열이면 software·망·RF 위험을 줄이는 증거로 사용한다.
5. 증거 비교표를 사용자에게 제시하고 LTE와 HaLow 각각 `direct SMT / carrier` 구조 결정을 요청한다.
6. 선택된 조합의 active cooler, GPIO harness, SIM과 pigtail을 포함해 85 × 56 mm 1:1 배치안을 만든다.
7. 같은 면 배치와 mezzanine/side-wing 대안을 비교한 뒤 사용자에게 기구 결정을 요청한다.
8. 그 결정 뒤에만 회로도용 BOM과 connector footprint를 확정한다.

## 정지선

현재 KiCad symbol·footprint, 회로도, PCB layout, Gerber, BOM/CPL과 부품 주문은 승인되지 않았다. LTE·HaLow 각각의 `direct SMT / carrier` 비교가 끝나기 전에는 전체 1순위를 확정하지 않는다. direct SMT는 JLC 조립·공식 회로·국내 동작 증거가, carrier는 국내 조달·exact revision·Pi 5 실기가 닫히기 전에는 주문 후보로 고정하지 않는다.

## 상세 조사 원본

- [통신 기능 개요](../../prototype/docs/rpi-communication-function-overview-2026-09-07.md)
- [통신 부품 결정 기준](../../prototype/docs/rpi-communication-parts-decision-2026-09-07.md)
- [LCSC/JLCPCB 부품 조사·결정 패킷](../../prototype/docs/rpi-communication-bom-research-decision-packet-2026-09-07.md)
