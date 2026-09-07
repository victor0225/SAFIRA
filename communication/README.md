# SAFIRA 통신 보드

Raspberry Pi 5 기반 LTE 주 통신과 로컬 무선 폴백을 담당하는 통신 보드 작업 폴더다. 로컬 무선은 HaLow를 우선 조사했지만, 제품 확장 가능성 자료를 위해 1~5 km 장거리 Wi-Fi bridge, Wi-SUN, sub-GHz/2.4 GHz FSK와 전용 음성 radio까지 비교한다.

현재는 부품 구조 조사와 의사결정 단계다. KiCad 회로도·PCB 레이아웃·Gerber·발주 BOM은 아직 확정하거나 생성하지 않는다.

조사와 향후 하드웨어 산출물은 [`carrier/`](carrier/)와 [`surface-mount/`](surface-mount/) 두 경로로 분리한다. 공통 제품 조건과 비교 결론은 `docs/`에 유지한다. 현재 우선 작업 경로는 `surface-mount/`다.

## 현재 판단 기준

- **P0는 시흥 학교 실제 시연 성공**이다. LTE 중앙 서버 경로와 로컬 폴백 경로가 학교 동선에서 사용자 체감 양방향 음성을 제공해야 한다.
- 로컬 무선 1~5 km는 제품화 잠재력을 설명하는 P1 조사 목표다. 시제품 부품 선정의 P0 합격조건으로 올리지 않는다. `고정·지향성 5 km`와 `이동·무지향성 1~5 km`도 같은 부품 문제로 취급하지 않는다.
- 공유기급 외장 Ethernet bridge `EAP215-Bridge KIT`는 사용자가 요구한 SAFIRA 내장 크기에 맞지 않아 실제 후보에서 탈락했다. 최대 5 km 거리 비교 기준으로만 남긴다.
- 새 기구 우선안은 SAFIRA 기존 보드 위에 약 85 × 56 mm 통신 PCB 한 층을 스탠드오프로 추가하고, 두 안테나만 케이스 양옆으로 빼는 구조다. Pi 5 active cooler 때문에 GPIO HAT 직결은 사용하지 않고 별도 harness를 유지한다.
- 한국형 `WHM110A` SMD 모듈은 14 × 17.5 mm라 compact local RF의 새 1순위 조사 후보다. exact KC와 한국형 자료는 있지만 JLC 공개재고 0, Pi 5와 1~5 km 양방향 goodput은 미확정이다.
- 국내 `uHaLow`는 공식 최대 1.5 km LOS와 KC가 있지만 길이 89 mm라 현재 85 mm 적층 보드 외곽을 넘어 기구 후보에서 제외한다.
- direct SMT 경로에서는 거리, 한국 RF 근거, Pi 5 software와 JLC 공개 assembly 재고를 모두 만족하는 로컬 RF 부품을 아직 찾지 못했다. E51 Wi-SUN, E35 FSK와 SA618F30 voice module은 조사 후보일 뿐 발주 후보가 아니다. `nRF9151` DECT NR+는 이동형 음성에 가장 가까운 차세대 후보지만 한국 Band 4 양산 리비전·인증·Pi bridge·JLC 재고가 없어 이번 one-shot에서는 제외한다.
- 현재 우선순위는 한국 시흥 학교에서 **사용자 체감 전이중 음성**과 32 KB 이하 메시지를 전달할 LTE·로컬 무선 부품을 먼저 좁히는 것이다. 1~5 km는 로컬 무선의 후속 제품 가능성 자료다. 버튼은 PTT가 아니라 통화 세션 시작·종료에 사용한다.
- LTE는 중앙 relay server를 거치는 동시 양방향 음성 경로, 로컬 무선은 인터넷 없는 직접 양방향 경로로 각각 검증한다. 로컬 무선이 native IP가 아니면 Pi application에서의 투명 직렬·UDP 변환 근거까지 필요하다.
- Raspberry Pi 5 8 GB 두 대는 확보됐다. 양단 시험용 RF 부품은 각각 두 세트가 필요하다.
- **핵심 RF 부품 구조는 아직 미정**이다. `LCSC/JLCPCB direct SMT`와 `국내 조달 carrier`를 동등한 두 분기로 끝까지 비교한다.
- direct SMT는 JLC에서 핵심 모듈까지 한 번에 실장되어 오는 이상적인 결과다. 단, 주문 시점의 실제 재고·조립 가능성, exact MPN/리비전/풋프린트, 공식 reference design, 국내 LTE 유심 attach, 한국 HaLow 설정·KC 경로, Pi 5 driver와 SPI 실기까지 확인되어 **첫 제작 성공 근거가 충분할 때만** 선택한다.
- PCB 동결 전 별도 개발보드 시험은 하지 못한다. 따라서 `PCB가 오면 확인`해야 하는 module·국가설정·SPI 연결은 채택 근거가 아니며, 첫 PCB는 이미 공개·서면으로 검증된 exact 조합을 구현해야 한다.
- direct SMT 핵심 RF module은 `JLC 공개 C-code·실재고·SMT 가능`과 `한국 정식 지원·KC 또는 국내 실사용 근거`를 동시에 통과해야 한다. Global Sourcing·consign은 사용자가 원하는 one-stop 공개재고로 계산하지 않는다.
- carrier는 국내 공급·완성 회로·인증·vendor 지원과 교체 가능성을 우선 평가한다. PCB 전 선행 실기를 전제로 하지 않고, exact carrier의 공개 성공 근거가 direct SMT의 미해결 위험보다 작을 때 선택한다.
- 2차 재조사의 단일 조건부 RF 모듈 선두는 LTE `SIM7600E-H/C5338795 + LG U+ 모뎀 회선`과 로컬 `WHM110A/WSWHM110A00`이다. LTE는 JLC 공개재고로 직접 SMT하고, WHM110A는 SJIT 국내 조달 후 JLC consign으로 같은 PCB에 SMT하는 hybrid다. WHM110A host interface는 확정하지 않았으며 native SPI부터 조사한 뒤 FT232H USB-SPI, USB-UART와 필요 시 온보드 2-port hub를 비교한다. 이 조합도 SJIT·JLC·LG U+의 세 서면 gate 전에는 발주 부품이 아니다.
- `BK-A7670E`와 `Wio-WM6108`도 exact 판매 옵션·국내 설정·배송·실기 근거가 확보되면 carrier 비교표에서 재평가할 수 있다.
- HaLow EVB를 Raspberry Pi 5의 40-pin GPIO 위에 HAT처럼 직접 꽂지 않는다. Pi에 active cooler가 장착되어 있으므로 GPIO/SPI는 별도 header·ribbon·harness로 연결한다.
- 선정 게이트를 통과한 LTE·HaLow 조합을 약 85 × 56 mm의 통신 PCB 한 장에 함께 수용하는 구성을 기구 1순위로 검토한다. direct SMT이면 두 RF 모듈과 주변 회로를 한 장에 실장하고, carrier이면 한 baseboard가 두 carrier를 지지한다.
- 한 장에서 기구·배선 여유가 나오지 않을 때만 mezzanine으로 한 층을 추가하거나 side wing/별도 보드로 빼는 구성을 2순위로 검토한다.
- LTE와 HaLow는 각각 독립 안테나를 사용한다. carrier 분기는 carrier RF connector에 맞는 pigtail을, direct SMT 분기는 검증된 50 Ω 경로와 U.FL을 사용해 panel SMA로 연결한다.

상세 맥락과 다음 검증 항목은 [2026-09-07 통신 보드 조사·결정 인계](docs/communication-board-context-2026-09-07.md)에 정리한다.

부품 선정 결론과 남은 확인사항은 [LTE·HaLow 부품 선정 게이트](docs/lte-halow-part-selection-gate-2026-09-07.md), 후속 시험 항목은 [시흥 20 m 전이중 음성 통신 검증 방법론](docs/siheung-20m-full-duplex-validation-method-2026-09-07.md)을 따른다.

direct SMT의 최신 1차 판정은 [표면실장 부품 1차 조사·결정 패킷](surface-mount/docs/direct-smt-first-pass-decision-packet-2026-09-07.md)에 있다.

선행 EVB 시험 없이 첫 PCB가 작동해야 한다는 조건의 최신 exact MPN 검색 결과는 [재제작 없는 코어 통신 모듈 1차 재탐색](surface-mount/docs/one-shot-core-module-search-2026-09-07.md)에 있다.

HaLow에 한정하지 않고 1~5 km 전체를 다시 비교한 최신 결론은 [1~5 km 로컬 무선 후보 확장 조사](docs/one-to-five-km-local-radio-broad-search-2026-09-07.md)에 있다. 이 문서가 로컬 무선 거리·구조 판단에서는 앞선 HaLow 전용 결론보다 우선한다.

공유기급 외장 장비를 제외하고 85 × 56 mm 적층 보드로 다시 좁힌 최신 판정은 [85 × 56 mm 적층 통신 보드용 로컬 무선 후보 정정](docs/compact-stacked-local-radio-correction-2026-09-07.md)이 우선한다.

시흥 학교 성공을 P0로 고정하고 LTE를 다시 비교한 최신 결론은 [시흥 학교 성공 우선 LTE 재조사](docs/siheung-school-first-lte-research-2026-09-07.md)를 따른다. 이 문서가 LTE 후보 순위에서는 앞선 `SIM7600E` 단독 선두 결론보다 우선한다.

JLC 선주문 약관, 국내 exact LTE 접속 사례와 WHM110A SPI/UART 이중 경로까지 반영해 조합 하나로 좁힌 최신 결론은 [LTE·로컬 통신 원 케이스 2차 재조사](surface-mount/docs/one-case-lte-local-combination-pass2-2026-09-07.md)를 따른다. 이 문서가 원 케이스 부품 조합에서는 앞선 후보 순위를 대체한다.

## 폴더 구조

| 경로 | 용도 | 현재 상태 |
|---|---|---|
| `docs/` | 조사, 결정 기록, 검증 결과, 회의·작업 인계 | 사용 중 |
| `carrier/` | 국내 조달 carrier 후보·시험·향후 baseboard 산출물 | 분기 생성, 조사 대기 |
| `surface-mount/` | LCSC/JLCPCB direct SMT 후보·근거·향후 하드웨어 산출물 | **현재 우선 조사** |
| `hardware/` | 분기 결정 전 공통 하드웨어 staging 설명 | KiCad 없음 |
| `fabrication/` | 분기 결정 전 공통 제작 산출물 설명 | 발주 파일 없음 |

## 기존 기준 문서

- [통신 기능 개요](../prototype/docs/rpi-communication-function-overview-2026-09-07.md)
- [통신 부품 결정 기준](../prototype/docs/rpi-communication-parts-decision-2026-09-07.md)
- [LCSC/JLCPCB 부품 조사·결정 패킷](../prototype/docs/rpi-communication-bom-research-decision-packet-2026-09-07.md)

기존 문서는 조사 근거의 원본으로 유지한다. 이 폴더에 같은 문서를 복사해 별도 버전으로 만들지 않는다.
