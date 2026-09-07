# LTE-only v0.1 설계 방향·작업 인계 — 2026-09-07

## 문서 상태

이 문서는 2026-09-07 통신 보드 조사 세션의 최신 방향을 정리한다. 앞선 LTE+HaLow 통합안과 로컬 무선 후보 조사는 삭제하지 않고 후속 연구 자료로 유지하지만, **다음 회로도 준비의 중심은 LTE-only v0.1**이다.

아직 확정 BOM, KiCad symbol·footprint, 회로도, PCB layout, Gerber, BOM/CPL과 부품 주문은 만들거나 수행하지 않았다. 다음 작업에서는 이 문서를 시작점으로 사용하고, 회로도 입력값을 확정하기 직전에 사용자 승인을 다시 받는다.

## 한 장 요약

```text
Coms LB200 18650 ×2
          │
          ▼
Geekworm/SupTronics X1200 v1.2
          ├─ pogo pin ───────────────► Raspberry Pi 5 8 GB
          │
          └─ 남는 5V OUT XH2.54-2P ─► LTE PCB J_5V_IN
                                         │
                                         ├─ 입력 보호
                                         ├─ 5V → 3.8V 전원
                                         ├─ SIM7600E-H + Nano-SIM
Raspberry Pi 5 USB 2.0 ◄───────────────► USB D+/D−
                                         │
                                         └─ MAIN_ANT → 50Ω/매칭 → U.FL
                                                                  │
                                                    U.FL-SMA 피그테일
                                                                  │
                                                        케이스 측면 LTE 안테나
```

### 현재 권장 조합

| 항목 | 현재 방향 | 상태 |
|---|---|---|
| v0.1 무선 | LTE만 탑재 | **현재 1순위 방향**. HaLow·기타 로컬 무선은 후속 보드로 연기 |
| LTE 모듈 | SIMCom `SIM7600E-H` | **회로도 전 조건부 선두**. 최종 BOM 승인 전 |
| JLCPCB 부품 | `C5338795`, Extended, SMD 30 × 30 mm | 2026-09-07 확인 시 JLC 주문 가능 수량 203, 단가 `$33.0277`부터. 주문 직전 재확인 |
| Pi 연결 | USB 2.0 | 권장. Pi 5가 modem network interface와 AT port를 사용 |
| 전원 연결 | X1200의 남는 `5V OUT XH2.54-2P` | **사용자 지정**. Pi 40-pin에서 LTE 전원을 가져오지 않음 |
| LTE 전원 rail | 5V 입력에서 약 3.8V 생성 | buck P/N과 외부 부품값은 아직 미정 |
| SIM | 보드 가장자리 Nano-SIM socket | exact P/N·footprint 미정 |
| 안테나 | MAIN 한 개, PCB U.FL → pigtail → panel SMA → 외장 LTE antenna | 현재 권장. AUX diversity와 GNSS는 v0.1 제외 |
| 보드 크기 | 약 85 × 56 mm | SIM7600E-H 30 × 30 mm 기준 배치 가능성이 높으나 1:1 placement 전 미확정 |
| 수량 | bare PCB 5장, 최초 실장 2장 권장 | 기존 목표는 5대였으나 비용 절감을 위해 `2장 실장 / 5장 실장` 최종 선택 필요 |

## 이번 방향 전환의 이유

로컬 무선은 한국 주파수 설정, KC 범위, Pi 5 host driver, SPI/SDIO, 실제 거리와 국내 조달을 한 부품에서 동시에 닫지 못했다. 첫 PCB를 다시 만들 여유가 없다는 조건에서는 이 미확정 항목이 너무 많다.

LTE-only는 다음 이유로 첫 시연 성공 가능성이 더 높다.

- LTE 중앙 relay server 경로만 구현하면 되므로 로컬 RF와 두 번째 안테나, SPI/SDIO driver와 3.3V radio rail이 사라진다.
- SIM7600E-H는 JLCPCB가 현재 직접 실장 가능한 공개 부품으로 표시한다.
- 동일한 SIM7600E-H HAT과 Raspberry Pi, LG U+ USIM으로 RNDIS·APN·DHCP·ping에 성공한 국내 기록이 있다.
- LTE Cat 4 처리량은 짧은 Opus 음성의 동시 uplink/downlink와 32KB 이하 보조 메시지에 충분한 여유가 있다. 실제 통화 품질은 modem PHY 최고속도가 아니라 server, carrier network, jitter buffer와 application 시험으로 판단한다.
- 30 × 30 mm LTE module 하나와 전원·SIM·USB·RF 회로는 85 × 56 mm에서 dual-radio보다 배치 여유가 크다.

국내 성공 사례는 **동작 가능성 근거**이지 현재 통신사 개통·IMEI 정책이나 최종 제품의 KC 적합성을 자동 보장하는 근거는 아니다. 사용자가 LTE KC 조사는 당장 우선하지 않도록 했으므로 법규·최종 제품 인증은 별도 위험으로 유지한다.

## 전원 결정

### 물리 연결

이번 LTE PCB는 Raspberry Pi 40-pin의 5V pin이 아니라, X1200에 남아 있는 `5V Power output connector XH2.54-2P`에 연결한다. 이전 ESP32 전용 PCB에서 `J_5V_IN`을 사용한 것과 같은 분기 방식이다.

X1200의 pogo pin은 계속 Raspberry Pi 5 전원 공급에만 사용한다. XH 출력과 pogo 출력은 물리적으로 나뉘지만 X1200의 같은 시스템 전력 예산을 공유한다. 공식 표기는 `UPS output: 5.1V ±5%, Max 5A`이며 각 출력이 독립적으로 5A를 제공한다는 뜻은 아니다.

### LTE rail 설계 조건

SIM7600 하드웨어 설계서는 다음 조건을 제시한다.

- VBAT 범위: 3.4~4.2V, typ. 3.8V
- 정상 동작 peak current: 2A
- 송신 burst 중 VBAT가 3.4V 아래로 떨어지지 않아야 함
- 전원 공급이 2A를 지지할 때 300µF 초과의 근접 bulk를 권장하고, 그렇지 않으면 통상 총 1000µF를 권장
- 0.1µF와 1µF 저 ESR MLCC를 VBAT 가까이에 배치
- VBAT PCB trace 폭 2mm 초과 권장

정확한 buck IC, inductor, feedback resistor와 입력·출력 capacitor P/N은 해당 regulator 공식 reference design과 SIMCom 공식 회로를 함께 대조한 뒤 선택한다. 이 문서에서는 임의 값을 BOM으로 확정하지 않는다.

### 배터리 정보와 보류 위험

- UPS: Geekworm/SupTronics `X1200 v1.2`, 2-cell 18650 holder, 85 × 56 mm
- 현재 셀: Coms `LB200`, 3.7V 2000mAh, 보호회로 내장, 2개
- X1200 공식 지침은 보호회로 내장 18650이 방전전류를 제한할 수 있어 사용하지 말라고 한다.

이 셀 지침 충돌은 이전 사용자 결정에 따라 현재 LTE 부품 선정과 KiCad 준비의 차단 조건으로 올리지 않는다. 다만 완성 보드의 battery-mode 시험과 안전 검토 전에는 해결해야 한다.

## USB와 역급전 조건

Raspberry Pi 5와 LTE board는 USB 2.0으로 통신한다. LTE board 자체 전원은 X1200 XH 5V에서 받으므로 USB connector의 VBUS를 주전원으로 사용하지 않는다.

회로도에서는 다음을 공식 reference design으로 확인해야 한다.

- SIM7600E-H의 USB_VBUS 감지 요구 전압과 연결 회로
- USB D+/D− ESD와 series component 조건
- Pi USB VBUS와 X1200 XH 5V 사이 backfeed·중복 전류 경로 차단
- modem power-off 상태에서 USB pin을 통한 phantom power 방지
- PWRKEY와 RESET의 전원 sequence

## 안테나 구성과 별도 구매품

SIMCom은 MAIN_ANT에서 안테나까지 50Ω RF trace를 요구하며, tuning과 인증을 위해 RF connector와 matching circuit을 권장한다. v0.1은 MAIN 안테나 한 개만 사용한다. AUX diversity와 GNSS antenna는 넣지 않는다.

JLCPCB에는 PCB 위의 U.FL receptacle과 RF matching footprint까지만 실장시키는 안을 권장한다. 다음 부품은 국내 별도 구매·수동 조립으로 분류한다.

- U.FL/I-PEX 계열 receptacle과 정확히 맞는 pigtail
- `U.FL female ↔ SMA bulkhead female` 등 케이스 구조에 맞춘 panel pigtail
- 국내 LTE 주요 대역을 포함하는 50Ω 외장 안테나
- SMA nut·washer와 strain relief
- 데이터 USIM

안테나와 pigtail은 JLC가 자동으로 제품 케이스에 조립해 주는 품목으로 가정하지 않는다. board-edge SMA보다 U.FL과 panel SMA를 분리하면 케이스 홀 위치 조정과 PCB 기계응력 관리가 쉽다.

## 85 × 56 mm 배치 위험

SIM7600E-H 본체가 30 × 30 mm이므로 LTE-only 회로는 85 × 56 mm에 들어갈 가능성이 높다. 다만 다음 envelope를 실제 footprint와 함께 놓기 전에는 배치 완료로 판정하지 않는다.

- module courtyard와 LCC soldering·rework 여유
- 3.8V buck, inductor, TVS와 bulk capacitor의 근접 배치
- Nano-SIM 삽입·제거 방향
- U.FL mating과 pigtail 굴곡 반경
- USB cable과 XH2.54 cable 출구
- Pi 5 active cooler의 높이와 공기 흐름
- standoff·case screw와 keepout

권장 기구는 LTE PCB를 Pi와 같은 85 × 56 mm 외곽의 별도 층으로 두고, U.FL pigtail만 한쪽 케이스 측면의 panel SMA로 빼는 구조다.

## 제작 수량과 예상 비용

JLCPCB의 현재 Economic/Standard PCBA 최소 수량은 2장이다. PCB fabrication은 5장부터 시작하지만 PCBA 수량은 PCB 수량보다 적게 지정할 수 있다. Raspberry Pi 5 두 대가 확보되어 있으므로 두 LTE 단말의 양방향 시험에는 **5 bare PCB 중 2장만 실장**하는 안이 가장 작은 실용 수량이다.

아래는 회로와 BOM이 없는 상태의 예산 범위다. 환율은 계산 편의를 위해 `$1 ≈ 1,450원`, PCB는 LTE 전원·RF return path를 고려한 4-layer 후보를 가정했다. 실제 금액은 Gerber·BOM·CPL을 JLCPCB 견적기에 올린 뒤에만 확정된다.

| 항목 | 5장 모두 실장 | 2장만 실장 | 근거·변동 요인 |
|---|---:|---:|---|
| SIM7600E-H | 약 24만원 | 약 9.6만원 | `$33.0277 × 실장 수량`; 주문 시점 재고·단가 변동 |
| 나머지 PCB 부품 | 약 4만~8만원 | 약 2만~5만원 | buck·inductor·bulk·SIM socket·USB·ESD·U.FL·connector 후보 미확정 |
| 4-layer bare PCB 5장 | 약 2만~5만원 | 약 2만~5만원 | bare PCB는 두 안 모두 5장 |
| SMT setup·stencil·feeder·검사 | 약 5만~10만원 | 약 5만~10만원 | 고정비 비중이 커 실장 수량에 정비례하지 않음 |
| 국제 배송·부가세·결제 환율 여유 | 약 7만~13만원 | 약 5만~9만원 | 부품가·배송 방법에 따라 변동 |
| **JLCPCB 제작·실장 예상 합계** | **약 45만~60만원** | **약 25만~35만원** | 2장안 여유 상한은 약 40만원 권장 |
| 안테나·pigtail | 5세트 추가 약 4만~12만원 | 2세트 추가 약 1.5만~5만원 | 국내 판매처·안테나 형식·케이블 길이에 따라 변동 |
| USIM·요금제 | 별도 | 별도 | 통신사 가입·IMEI 등록 정책에 따라 변동 |

이전 ESP32 PCB의 실제 결제액 약 39,000원과 달리, LTE module 한 개가 약 4.8만원이므로 같은 가격대로 주문할 수 없다. 현재 비용·시험 균형의 권장은 `JLCPCB bare PCB 5장 + 2장만 assembly`다. 이는 기존 `시제품 5대` 조건을 바꾸므로 주문 전 사용자에게 최종 승인을 받는다.

### 다른 제작사 비교

| 제작사 | 최소 PCBA | 예상 속도 | 이번 보드 판단 |
|---|---:|---|---|
| JLCPCB | 2장 | 공식 prototype 설명상 PCB 2~3일 + assembly 24~48시간, 배송 별도 | `C5338795` 공개재고를 바로 사용할 수 있어 **현재 권장** |
| Seeed Fusion | 1장 실장 가능, bare PCB 5장 | OPL 부품만이면 생산 약 7영업일, non-OPL 조달이면 약 20영업일 | SIM7600E-H exact 재고·MOQ를 견적 전 알 수 없어 1장이어도 더 싸거나 빠르다고 보장할 수 없음 |
| PCBWay | 공식 assembly capability상 최소 5장 | 견적·부품 조달 후 확정 | 수량 절감 목적에는 맞지 않음 |
| 국내 prototype PCBA | 업체별 1장 또는 소량 견적 | 자료 검토·부품 조달에 따라 변동 | 배송은 빠를 수 있지만 stencil·setup·SIM7600E-H 조달 고정비 때문에 비용 절감 근거가 없음 |

정말 한 장만 필요한 경우 Seeed Fusion 견적을 비교할 수 있다. 그러나 두 Pi로 양단 LTE 시험을 하려면 결국 LTE board 두 장이 필요하므로 JLCPCB의 2장 최소 수량이 프로젝트 최소 시험 수량과 맞는다.

## 다음 작업에서 확인할 항목

### 회로도 진입 전

- [ ] 사용자가 LTE-only v0.1과 exact module `SIM7600E-H/C5338795`를 최종 승인
- [ ] 주문 시점 JLC 재고·단가·assembly type 재확인
- [ ] JLC symbol/footprint를 SIMCom 87-pin recommended land pattern과 pin-by-pin 대조
- [ ] JLC 재고 lot의 SIMCom 내부 P/N·top marking과 PA 변경 PCN 확인
- [ ] exact 5V→3.8V regulator와 공식 계산값 선정
- [ ] Nano-SIM socket, U.FL receptacle, XH2.54-2P header, USB connector exact P/N 선정
- [ ] USB VBUS sensing과 backfeed 차단 방법 확정
- [ ] PWRKEY/RESET 자동·수동 제어 방법 확정
- [ ] MAIN RF matching footprint와 4-layer 50Ω stack-up 초안 확정

### 주문 전

- [ ] LG U+ 또는 다른 국내 데이터 회선의 현재 APN·IMEI/TAC 등록 절차 확인
- [ ] 외장 LTE antenna의 지원 band, connector 성별과 pigtail 조합 확인
- [ ] JLC DFM, ERC/DRC, BOM/CPL rotation, unplaced part와 3D placement 확인
- [ ] `bare PCB 5장 + 2장 실장`과 `5장 모두 실장` live quote를 나란히 제시하고 사용자 승인 받기
- [ ] X1200 XH output cable의 극성·wire gauge·connector mating 확인
- [ ] Pi+ESP32+LTE 공유부하에서 adapter mode와 battery mode의 5V/3.8V 최저 전압 측정 계획 확정

## 다음 세션 시작점

다음 세션은 로컬 무선 재조사로 돌아가지 않고 다음 순서로 진행한다.

1. 이 문서와 기존 기능·부품 기준 문서를 읽는다.
2. LTE-only v0.1 및 `SIM7600E-H/C5338795` 최종 승인 여부를 확인한다.
3. 공식 SIMCom reference design 기준으로 회로도 입력 표와 근거 있는 BOM 후보를 완성한다.
4. 전원·USB·SIM·PWRKEY/RESET·MAIN antenna의 exact P/N과 값에 대해 하드웨어 결정 게이트에서 사용자 승인을 받는다.
5. 승인 후에만 `communication/surface-mount/hardware/`에 새 KiCad project를 만든다.
6. layout과 Gerber·주문은 각각 별도 검증·승인 뒤 진행한다.

## 근거 링크

- [JLCPCB SIM7600E-H / C5338795](https://jlcpcb.com/partdetail/SIM7600E-H/C5338795)
- [LCSC SIM7600E-H / C5338795](https://www.lcsc.com/product-detail/RF-Modules_SIMCom-Wireless-Solutions-SIM7600E-H_C5338795.html)
- [SIMCom SIM7600 technical files](https://www.simcom.com/technical_files-p76.html)
- [SIM7600 Series Hardware Design V1.03](https://simcom.ee/documents/SIM7600E/SIM7600%20Series%20Hardware%20Design_V1.03.pdf)
- [Raspberry Pi + SIM7600E-H + LG U+ 국내 접속 기록](https://blog.dailylime.kr/raspberry-pi-x-lte-hat-raspberry-pi-4-model-b%EC%97%90-lte-hat-sim7600e-h-4g-hat%EC%9D%84-%EC%B6%94%EA%B0%80%ED%95%B4%EC%84%9C-lte%EB%A5%BC-%EC%8D%A8%EB%B3%B4%EC%9E%90/)
- [Geekworm X1200 공식 Wiki](https://wiki.geekworm.com/X1200)
- [DeviceMart X1200 v1.2](https://www.devicemart.co.kr/goods/view?no=15379132)
- [DeviceMart Coms LB200](https://www.devicemart.co.kr/goods/view?no=10889448)
- [JLCPCB assembly price](https://jlcpcb.com/help/article/pcb-assembly-price)
- [JLCPCB prototype PCBA 최소 2장](https://jlcpcb.com/solutions/pcb-prototype-assembly)
- [JLCPCB PCB 수량과 PCBA 수량 분리 근거](https://jlcpcb.com/help/article/shortage-preference-guide)
- [Seeed Fusion 한 장 PCBA와 조달기간](https://support.seeed.cc/portal/en/kb/articles/seeed-fusion-pcb-assembly-service-quick-questions)
- [PCBWay assembly capability](https://m.pcbway.com/assembly-capabilities.html)
- [JLCPCB assembly terms](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service)
