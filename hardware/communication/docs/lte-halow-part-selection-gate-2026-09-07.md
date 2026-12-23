# LTE·HaLow 부품 선정 게이트 — 2026-09-07

> 상태: 회로도 전 결정 패킷. 부품 주문, KiCad 수정, PCB 변경, Gerber 생성과 5대 발주는 승인하지 않는다.
>
> 우선순위: 숫자로 된 현장 합격선을 먼저 정하지 않는다. 한국 시흥 20 m, Raspberry Pi 5 두 대, 사용자 체감 전이중 IP 음성에 가장 적절한 radio와 구현 구조부터 좁힌다.

## 1. 고정된 선정 방식과 현재 결론

`LCSC/JLCPCB direct SMT`와 `국내 조달 carrier`를 동등한 두 분기로 유지한다. 가장 원하는 결과는 핵심 RF 모듈까지 JLC에서 한 번에 실장되어 오는 direct SMT다. PCB 동결 전 선행 EVB 시험은 하지 못하므로 어느 분기도 `나중에 시험`을 근거로 선택하지 않고, exact 조합의 공개·서면 증거로 첫 제작 성공 가능성을 판단한다.

| 통신 | Direct SMT 분기 선두 | Carrier 분기 선두 | 현재 상태 |
|---|---|---|---|
| LTE | SIMCom `SIM7600E`, LCSC/JLC `C2995536` | M2MNet `WM-300V`, 내장 Quectel `EC21-KL` | `SIM7600E`가 direct SMT 새 1순위, 발주 전 조건부 |
| HaLow | Quectel `FGH100MABMD`, LCSC `C23509203` | SJIT `WHM110A(WSWHM110A00) + WHMxx0A EVB` | **구조·부품 모두 미확정** |

### 분기별 우선순위

| 분기 | 높은 가중치를 둘 항목 | 탈락 또는 보류 조건 |
|---|---|---|
| Direct SMT | 주문 당일 LCSC/JLC 실제 재고와 assembly eligibility, exact MPN·리비전·package·footprint, 공식 reference design, 모든 외부 부품값의 출처, 한국 LTE 유심 attach 또는 한국 HaLow BCF·KC, Pi 5 driver·SPI, 5대 PCBA first-spin 성공 신뢰도 | 데이터시트/JLC 정보 불일치, 공식 회로·pin/strap 미확정, 한국 유심·RF 경로 미입증, 주문 재고 부족 중 하나라도 첫 제작 실패로 이어질 수 있음 |
| Carrier | 국내 구매처의 재고·가격·배송일, 동일 revision 두 세트의 빠른 확보, 완성 board에서 Pi 5·유심·RF 즉시 시험 가능, 통합 전원/SIM/ESD/RF 범위, 교체 가능성 | exact revision·pin map·안테나/KC 범위가 없거나 국내 배송이 늦어 PCB 동결 전에 실증할 수 없음 |

현재 `WM-300V`와 `WHM110A EVB`는 전체 1순위가 아니라 **carrier 분기의 선두**다. direct SMT는 LTE `SIM7600E`가 새 선두이고 `A7670E-LASC`는 2순위 도박 후보로 내려갔다. HaLow `FGH100MABMD`는 JLC 실재고가 있지만 한국 BCF/KC/Pi SPI에 부정적 근거가 있어 고위험 후보다. `BK-A7670E`와 `Wio-WM6108`도 exact 한국 옵션과 Pi 5 근거가 확보되면 carrier 분기에서 재평가한다.

다음 세 문장은 별개다.

1. `LCSC에 등록되어 있다.`
2. `JLCPCB가 주문 시점에 해당 exact 부품을 실제 조립할 수 있다.`
3. `조립된 제품이 한국에서 합법적으로 송신하고 국내 유심·망 또는 한국 HaLow 설정으로 작동한다.`

최종 선택에는 세 가지가 모두 필요하다. 20 m 링크 budget이나 이론 PHY 수치도 실제 양방향 Opus·driver 안정성을 대신하지 않는다.

## 2. 전이중 요구와 부품의 관계

제품이 요구하는 전이중은 RF 송신기와 수신기가 같은 순간에 같은 채널에서 물리적으로 동시에 동작하는 full-duplex radio가 아니다.

```text
버튼 1회 → 통화 세션 연결
연결 중  : A mic → A 송신 → B 수신 → B speaker
           B mic → B 송신 → A 수신 → A speaker
버튼 1회 → 통화 세션 종료
```

Wi-Fi HaLow는 일반 Wi-Fi처럼 무선 매체 시간을 나눠 쓰지만, AP와 STA 사이에서 양방향 IP packet을 빠르게 번갈아 전달하면 사용자는 동시에 말하고 들을 수 있다. LTE도 Pi의 두 modem이 중앙 relay server에 각각 연결해 uplink와 downlink media를 동시에 유지하면 된다. 이 구조에는 modem의 VoLTE 음성통화 기능이 필요하지 않다.

16~20 kbit/s급 Opus stream 두 방향과 packet overhead는 LTE Cat 1의 10/5 Mbps 규격이나 WHM110A의 최대 15 Mbps PHY 표기보다 훨씬 작다. 다만 PHY 숫자는 실효 처리량·지연·driver 안정성의 증거가 아니므로 실제 두 Pi 시험은 별도로 수행한다.

## 3. LTE 후보 판정

| 후보 | 한국·망 근거 | 통합 범위 | Pi 연결 | 기구 | 판정 |
|---|---|---|---|---|---|
| `SIM7600E`, LCSC/JLC `C2995536` | SIMCom download 목록에는 exact KC 파일이 있으나 같은 제품표에는 KC가 없고 원문은 로그인 필요. 국내 SK7Mobile/KT attach 보조사례는 있음 | raw SMD라 3.4–4.2 V 전원·SIM·USB·RF를 직접 설계 | USB 2.0, 공식 Linux ECM/RNDIS/NDIS | 30 × 30 mm SMD-87P | **direct SMT 1순위, 조건부·미확정** |
| M2MNet `WM-300V` | 제조사 페이지에 `EC21-KL`, SKT/KC, 개통 후 사용 명시 | 5 V 입력, Mini-SIM, USB/UART, MCX, modem 전원 포함 | USB 2.0 | 46 × 60 × 11 mm | **carrier 선두** |
| Quectel `EC21KLFA-MINIPCIE-SKT` | EC21-KL 공식 사양에 한국용, KT/SKT/LGU+와 KC 명시 | modem card만 제공. SIM·3.3 V·USB carrier는 별도 | Mini PCIe connector의 USB | 30 × 51 × 4.9 mm | 2순위. 얇지만 baseboard 위험 증가 |
| `BK-A7670E` carrier | 지원 band는 적합 가능. exact carrier의 국내 인증·통신사 근거 미확인 | 판매 board에 따라 5 V·SIM·USB 포함 가능 | USB | 판매 옵션별 미확정 | 비교 후보 |
| `A7670E-LASC`, LCSC `C46467016` | 한국용 KC·통신사 승인 및 실제 국내 SIM attach 미확인 | raw LGA라 3.8 V peak 전원·SIM·USB·RF를 모두 직접 설계 | USB | 24 × 24 mm LGA | **direct SMT 도박 2순위** |

`WM-300V`는 LCSC/JLC SMT 부품이 아니다. 별도 구매 후 baseboard에 수동 장착해야 한다. 대신 LTE burst 전원, SIM 보호, USB와 RF를 carrier 제조사 영역에 남긴다. 선행 실기 없이 비교하므로 WM-300V도 exact revision·USB pinout·SKT 개통 조건을 서면으로 닫아야 한다. 반대로 SIM7600E의 KC 원문이 제품표와 일치함을 확인하고 JLC lot·공식 회로·국내 SIM 조건이 닫히면 JLC 일괄조립과 면적 면에서 direct SMT가 이길 수 있다.

### LTE exact 후보 정보

| 항목 | 값 |
|---|---|
| carrier P/N | M2MNet `WM-300V` |
| 내장 modem | Quectel `EC21-KL` |
| 망 | LTE Cat 1, Band 1/3/5, 10 Mbps DL / 5 Mbps UL |
| host | USB 또는 3.3 V TTL UART, 30-pin 2.0 mm header |
| SIM | Mini-SIM 2FF, 1.8/3.0 V |
| 전원 | DC 5 V, 제조사 표기 최대 800 mA·idle 75 mA 이하 |
| RF | MCX antenna connector 1개 |
| 크기 | 46 × 60 × 11 mm |
| 인증 표기 | SKT / KC |
| LCSC/JLC | 없음. 별도 구매·수동 장착 |
| 주문 전 확인 | 현재 revision, mating connector P/N, USB pinout, SKT 개통·IMEI 조건, 공급가·재고 |

근거: [M2MNet WM-300V 제품 페이지](https://www.m2mnet.net/products/read.jsp?code=202103154e420758b7&no=12), [Quectel EC21 공식 제품 페이지](https://www.quectel.com/product/lte-ec21-series/), [Quectel EC21 series 공식 사양](https://quectel.com/content/uploads/2024/03/Quectel_EC21_Series_LTE_Standard_Specification_V2.4-1.pdf), [Quectel EC21 Mini PCIe 공식 페이지](https://www.quectel.com/product/lte-ec21-mini-pcie-series/)

## 4. HaLow 후보 판정

| 후보 | 한국 RF 근거 | Pi/Linux 근거 | carrier 상태 | 판정 |
|---|---|---|---|---|
| SJIT `WHM110A` + `WHMxx0A EVB` | exact module KC `R-R-sJh-WHM110A`, USN1, KR1 출력표 | NRC7394 SPI pin과 Pi 40-pin EVB가 공식 문서에 있음. Pi 5용 exact BDF/driver는 공급사 확인 필요 | 5 V 입력, reset/mode jumper, Pi connector, RF connector 포함 EVB | **carrier 선두, 조건부** |
| Newracom `NRC7394 EVK Host Mode` | 공개 host package에 한국 K1/K2 domain이 있으나 exact EVK KC는 공개 확인 못함 | 공식 Pi 4 절차·driver source. v1.3.2는 kernel 6.9 이상 호환 수정 | 완성 EVK, SMA, Pi 40-pin | software 비교 2순위 |
| Seeed `Wio-WM6108` / FGH100M-H | 판매 옵션 US915/EU868, 공식 tutorial은 US only | Pi 4 OpenWrt tutorial은 있으나 Pi 4 SPI init `-71` 공개 이슈 존재 | Mini PCIe, 별도 adapter 필요 | 3순위 |
| Quectel `FGH100MABMD`, LCSC `C23509203` | 한국용 exact BCF·KC 미확인 | SPI/SDIO 가능하나 target Pi 5 성공 증거 부족 | raw 13 × 13 mm LGA | **direct SMT 선두, 조건부** |
| SJIT `WHM300A` | 공급사 README에 한국 저전력 M.2라고만 표시 | 공개 datasheet·인증서·pinout 없음 | M.2라는 표기만 확인 | **미확정**, 문서 제공 시 재평가 |

### HaLow exact 후보 정보

| 항목 | 값 |
|---|---|
| module | SJIT `WHM110A` |
| 제조사 P/N | `WSWHM110A00` |
| module package | 14 × 17.5 × 2.5 mm SMD pad, 34 pad |
| SoC/software 계열 | 데이터시트 pin 설명과 EVB firmware가 `NRC7394`를 명시 |
| host | HSPI: nCS, MISO, MOSI, CLK, active-low EIRQ; reset; UART |
| I/O 전압 | VDD_IO 1.68~3.6 V, typ. 3.3 V. Pi 3.3 V logic 범위와 수치상 호환 |
| module 전원 | VBATT 2.7~3.6 V, typ. 3.3 V; 17 dBm 송신 peak 표기 250 mA |
| 한국 설정 | KR1/USN1. 데이터시트 표기: 921.5 MHz 1 MHz 10 dBm, 922.5 MHz 1 MHz 14 dBm |
| RF sensitivity | 1 MHz MCS10 typ. -105 dBm |
| 인증 | `R-R-sJh-WHM110A`, 2023-11-28, 기기부호 USN1 |
| carrier | 제조사 `WHMxx0A EVB`: 5 V/2 A input, Pi 40-pin, reset·mode·전원 jumper, RF connector |
| LCSC/JLC | module·EVB 모두 확인 안 됨. 공급사 견적·수동 장착 대상 |
| 주문 전 확인 | EVB 2개 공급, exact EVB revision·외곽, Pi 5/Raspberry Pi OS 지원, WHM110A용 host firmware/BDF, KC가 허용하는 antenna P/N·gain·케이블 |

### 20 m 적합성의 현재 판단

921.5 MHz에서 20 m 자유공간 손실은 약 57.8 dB다. 안테나 이득을 양쪽 0 dBi로 놓은 단순 계산에서 10 dBm 송신과 -105 dBm 수신감도 사이의 이상적 link margin은 약 57 dB다. 벽·사람·케이스·케이블 손실을 반영한 실측은 아니지만, **20 m 거리는 WHM110A를 탈락시킬 이유가 아니며 host software와 한국 인증 범위가 더 큰 선택 변수**라는 판단에는 충분하다.

근거: [SJIT WHM110A 제품 페이지](https://sjit.company/engproducts/en-smart_iot/), [SJIT 공개 데이터시트·KC 저장소](https://github.com/Support-SJI/WiFi_Halow/tree/main/WHM110A), [SJIT HaLow 저장소](https://github.com/Support-SJI/WiFi_Halow), [Newracom NRC7394 제품 페이지](https://newracom.com/ko/products/nrc7394), [Newracom NRC7394 host software](https://github.com/newracom/nrc7394_sw_pkg), [Seeed Wio-WM6108 제품 페이지](https://www.seeedstudio.com/Wio-WM6108-Wi-Fi-HaLow-mini-PCIe-Module-p-6394.html), [Seeed Pi 4 가이드](https://wiki.seeedstudio.com/getting_started_with_wifi_halow_mini_pcie_module/), [Wio/FGH SPI 초기화 이슈](https://github.com/MorseMicro/morse_driver/issues/9)

## 5. 두 Raspberry Pi 확보와 첫 PCB 수령 후 필요한 수량

Raspberry Pi 5 8 GB 두 대는 확보됐으므로 더 이상 준비물 위험이 아니다. 선행 EVB 구매는 하지 않지만 첫 PCB 수령 뒤 양단 구성을 만들려면 필요한 수량은 다음과 같다.

| 품목 | 필요한 시험 수량 | 이유 |
|---|---:|---|
| `WM-300V` | 2 | 단말 A와 B가 각각 LTE로 중앙 server에 접속해야 한다. |
| 활성 data SIM | 2 | 서로 독립된 LTE endpoint가 필요하다. 우선 WM-300V 인증 근거와 맞는 SKT 계열이 가장 단순하다. |
| `WHM110A + WHMxx0A EVB` | 2 | 한쪽 AP, 한쪽 STA로 local IP link를 만든다. |
| HaLow 안테나/케이블 | 동일 조합 2세트 | 모듈 KC 범위와 대칭 link 검증에 필요하다. |
| LTE MCX→panel SMA pigtail/안테나 | 동일 조합 2세트 | WM-300V connector와 케이스 외부 안테나를 연결한다. |

시제품 PCB는 5대 제작한다. 양단 기능시험에는 그중 2대와 동일 revision의 RF 부품·안테나·SIM 두 세트를 사용한다. 이 시험은 수령 후 검증이며 하드웨어 재설계를 전제로 하지 않는다.

## 6. Pi 연결 초안

```text
Raspberry Pi 5 A/B
├─ USB 2.0 cable ─ WM-300V ─ MCX pigtail ─ LTE antenna
└─ 짧은 40-pin ribbon/harness
    ├─ SPI0 SCLK/MOSI/MISO/CE
    ├─ GPIO interrupt/reset
    ├─ 3.3 V logic reference와 GND
    └─ WHMxx0A EVB ─ 검증된 RF connector/antenna

별도 5 V 분배
├─ WM-300V 5 V
└─ WHMxx0A EVB 5 V
```

Pi active cooler 때문에 EVB를 Pi 위에 직접 HAT처럼 끼우지 않는다. 40-pin에는 USB D+/D-가 없으므로 LTE는 GPIO가 아니라 별도 USB cable을 쓴다. SPI cable 길이와 GND interleave는 exact EVB pinout을 받은 뒤 정한다.

## 7. JLCPCB/LCSC와 기구 영향

### Direct SMT 분기

승인되면 SIM7600E와 exact HaLow module, 조립 가능한 전원·보호·SIM·USB·제어 SMD를 JLCPCB가 한 번에 실장하는 것이 목표다. 이 분기가 85 × 56 mm와 조립 공정에는 가장 유리하다. 다만 두 module의 exact footprint/rotation, MSL, RF keepout, LTE/3.3 V 전원과 공식 주변 부품값, 한국 동작 증거가 모두 닫혀야 한다. 주문 당일 재고·가격·Basic/Extended·feeder/fixture 비용을 다시 확인하고, 하나라도 데이터시트와 JLC 정보가 다르면 `미확정`으로 되돌린다.

### Carrier 분기

한국 인증과 재제작 위험을 우선해 완성 carrier를 별도 구매하고, JLCPCB에는 다음 baseboard SMD만 맡긴다.

- 5 V input 보호·분배
- carrier power switching이 필요할 경우의 검증된 회로
- USB·SPI·reset 시험점
- 확정된 mating connector
- 필요한 mounting과 cable strain relief

`WM-300V`의 60 × 46 mm 외곽을 85 × 56 mm에 놓으면 숫자상 들어가지만, 같은 면에 남는 명목 영역은 25 × 56 mm뿐이다. Mini-SIM 삽입, 30-pin connector, USB/MCX cable 굴곡까지 포함하면 HaLow EVB를 같은 면에 함께 배치하기 어렵다. carrier 조합을 선택하면 mezzanine 또는 side wing 가능성이 높다. exact carrier 실측 외곽을 받기 전에는 PCB 외곽·hole을 그리지 않는다.

## 8. 주문 전 공급사 확인 항목

### LCSC/JLCPCB·모듈 제조사

- `A7670E-LASC/C46467016`, `FGH100MABMD/C23509203`의 주문 시점 실제 재고·단가·조립 가능 수량·Economic/Standard·MSL·fixture 비용
- LCSC/JLC 판매 MPN·package·top marking과 제조사 최신 hardware revision·land pattern의 일치
- CPL rotation/pin 1, stencil/reflow 조건, RF keepout과 JLC DFM 수용 가능 여부
- A7670E 공식 5 V→3.8 V reference power, peak/bulk, SIM/ESD, USB, PWRKEY/reset, RF 회로의 exact revision
- FGH100M 공식 3.3 V 전원, SPI/SDIO strap, reset/wake/interrupt/power sequence와 Raspberry Pi 5 Linux package
- 한국에서 사용할 A7670E 유심/APN/IMEI/TAC 조건과 FGH100M 한국 BCF·channel/output/LBT·KC/최종기기 적합성평가 경로

### M2MNet

- `WM-300V` 2개 재고·단가·납기와 최신 PCB revision
- 30-pin 2.0 mm mating connector 제조사 P/N과 USB D+/D- pinout
- SKT data SIM 개통 절차, IMEI/TAC 등록 필요 여부
- KC 인증번호와 완제품 장착 시 표시·적합성평가 범위
- MCX→SMA pigtail 및 승인/권장 LTE antenna P/N

### SJIT

- `WHM110A(WSWHM110A00)`가 실장된 `WHMxx0A EVB` 2개 공급 가능 여부·단가·납기
- exact EVB model/revision, 외곽·hole·connector drawing
- Raspberry Pi 5 8 GB와 현재 Raspberry Pi OS 64-bit에서 host mode 지원 여부
- WHM110A exact board data/firmware와 NRC7394 driver version
- KR1 AP/STA 동작, 921.5/922.5 MHz 설정과 동시 양방향 IP traffic 지원
- KC `R-R-sJh-WHM110A`가 허용하는 external antenna P/N·gain·pigtail과 최종기기 적용 조건
- 공개자료가 없는 한국형 M.2 `WHM300A`의 datasheet·KC·pinout·구매 가능 여부

재고와 가격은 공급사가 회신한 시점 정보로 기록하고 주문 직전에 다시 확인한다.

## 9. 현재 정지선과 다음 사용자 결정

회로도·PCB·Gerber·부품 주문으로 넘어가지 않는다. one-shot 재탐색에서 LTE는 `SIM7600E/C2995536`가 새 1순위 조건부 후보가 됐지만 HaLow direct SMT 교집합은 없었다.

1. `Direct SMT`: JLC 실재고·조립성, exact footprint/reference circuit, 한국 유심 또는 BCF/KC, Pi 5 실기의 남은 위험과 5대 견적.
2. `Carrier`: 국내 재고·가격·배송일, 동일 revision 두 세트, 포함 회로, Pi 5·유심·안테나의 빠른 실기 가능성, 85 × 56 mm 기구 비용.

다음 사용자 결정은 HaLow에서 `WHM110A carrier/consign hybrid`와 `FGH100MABMD 고위험 direct SMT` 중 어느 위험을 감수할지다. LTE `SIM7600E`도 인증서·JLC lot·통신사 조건을 닫은 뒤에만 최종 선택을 요청한다. exact 부품 선택 전에는 5대 회로와 footprint를 고정하지 않는다.
