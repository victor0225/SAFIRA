# 통신 보드 표면실장 부품 1차 조사·결정 패킷 — 2026-09-07

> 상태: **부품 확정 전 / 발주 금지**
>
> 확인 시점: 2026-09-07 KST. 재고·가격·JLCPCB 조립 옵션은 이 시점의 화면 정보이며 주문 직전에 다시 확인해야 한다.
>
> 정지선: 이 문서는 회로도 입력용 후보와 차단조건을 정리한 것이다. KiCad 수정, 회로도·PCB 작성, Gerber 생성, 부품 주문 및 5대 PCBA 발주는 수행하지 않는다.
>
> 최신 보정: 선행 EVB 시험 없이 첫 PCB가 작동해야 한다는 조건의 exact MPN 재탐색은 [재제작 없는 코어 통신 모듈 1차 재탐색](one-shot-core-module-search-2026-09-07.md)을 우선 적용한다.

## 결론 먼저

현재 direct SMT 조합은 **그대로 발주할 수 없다**.

- LTE는 재탐색에서 `SIM7600E / C2995536`가 **direct SMT 1순위 조건부 후보**로 올라왔다. JLC stock 39, exact SIM7600E KC 파일 목록, Linux USB·ECM·RNDIS와 국내 USIM 접속 보조근거가 확인됐다. 다만 같은 SIMCom 제품표에는 KC가 없고 원문 다운로드에는 로그인이 필요했다. KC 인증번호·적용모델, JLC lot revision, exact footprint와 통신사 IMEI/TAC 조건을 묶어 확인하기 전에는 미확정이다.
- `A7670E-LASC / C46467016`은 JLC stock 56, 작은 크기와 낮은 가격은 좋지만 exact KC·국내 attach 공백 때문에 LTE 2순위 도박 후보로 내린다.
- HaLow `FGH100MABMD / C23509203`은 JLCPCB 재고·SMT 조립성은 좋지만 **한국용 기본 BCF가 아니고 KC 근거가 없으며 Raspberry Pi 5 SPI 성공 근거도 없다**. 따라서 한국 양산 후보로는 보류하고, 서면 KR BCF와 합법적인 시험 근거를 확보한 검증용 후보로만 둔다.
- 한국용 direct SMT 대안 `WHM110A`은 KC 인증(`R-R-sJh-WHM110A`)과 한국 대역용 자료가 확인되지만 LCSC/JLC 공개재고부품이 아니다. 공급사 직구매·해외 consign은 사용자가 원하는 JLC one-stop 조달과 다르므로 **표면실장 확정부품 후보에서는 제외**하고 한국 지원 수준을 비교하는 기준품으로만 둔다.
- RF 모듈이 바뀌면 SPI pin, 주변수동소자, footprint와 Linux stack이 모두 바뀐다. 그러므로 지금 exact HaLow BOM이나 회로를 고정하면 재제작 위험이 높다.

사용자가 추가한 hard gate는 다음 두 조건의 동시 충족이다.

1. 주문 시점 JLC 공개 parts library에 exact MPN·C-code·실재고가 있고 SMT 조립이 가능할 것. Global Sourcing·consign·placeholder entry는 불합격이다.
2. 한국 대역과 국가설정/BCF가 제조사에서 정식 지원되고, KC 또는 국내 적합성·실사용 근거가 있을 것. 단순 band overlap은 불합격이다.

LTE에는 두 조건의 교집합에 가장 가까운 `SIM7600E`가 생겼다. HaLow는 두 조건을 동시에 통과한 exact MPN이 없으므로 **전체 direct SMT 조합은 아직 없다**.

## 1. 권장 아키텍처 한 장 요약

```text
X1200/Pi 계통 5 V 후보 입력
        │
        ├─ 입력 보호·전류경로 — exact 부품 미정
        │
        ├─ LTE 전용 3.4–4.2 V rail — exact reference로 재산출
        │      └─ LTE module TBD ─ USB 2.0 ─ Pi 5 외부 USB 포트
        │             ├─ Nano-SIM
        │             └─ U.FL ─ pigtail ─ 케이스 LTE SMA
        │
        └─ 3.3 V HaLow 전용 rail
               └─ HaLow module TBD
                      ├─ SPI + RESET/IRQ/WAKE ─ 원격 2×20 GPIO harness ─ Pi 5
                      └─ U.FL ─ pigtail ─ 케이스 HaLow SMA
```

- Raspberry Pi 5의 active cooler 때문에 통신 PCB를 GPIO 위에 직접 적층하는 HAT 방식은 쓰지 않는다. 40-pin 신호는 짧은 원격 harness/board-to-board cable로 연결한다.
- LTE는 Pi의 USB 2.0 peripheral 연결을 우선한다. HaLow는 사용자 결정대로 SPI를 우선하되, exact module과 Linux driver가 확인되기 전 pin을 고정하지 않는다.
- 두 RF는 독립 안테나를 사용한다. 현재 기구 방향은 보드의 U.FL 두 개에서 케이스 양옆 panel SMA로 빼는 방식이다.
- 접지는 쪼개지 않은 연속 GND plane을 사용하고, 전원변환기·LTE peak current·RF return을 배치와 귀환경로로 분리한다. 임의의 split ground는 쓰지 않는다.
- USB hub는 현재 회로에 필요하지 않다. LTE는 USB, HaLow는 SPI이므로 hub를 넣어도 HaLow 검증 문제는 해결되지 않는다.

## 2. 핵심 RF 모듈 판정

### 2.1 exact MPN·LCSC·JLCPCB 현황

| 역할 | 제조사 P/N | LCSC/JLC 번호 | package | 확인 시점 재고·가격 | JLC 조립성 | 한국/Pi 5 판정 | 1차 결론 |
|---|---|---:|---|---|---|---|---|
| LTE 새 선두 | SIMCom `SIM7600E` | `C2995536` | SMD-87P, 30 × 30 mm | JLC stock 39, min 1, 1+ US$40.2113 | Extended, SMT, Standard only, difficulty High, MSL 3 | exact KC 파일 목록은 있으나 제품표에는 KC가 없고 원문은 로그인 필요. Linux USB/ECM/RNDIS와 국내 attach 보조근거 확인 | **1순위 조건부·미확정** |
| LTE 소형 대안 | SIMCom `A7670E-LASC` | `C46467016` | 24 × 24 mm, 124-pin LCC/LGA 혼합 | JLC stock 56, min 1, 1+ US$7.2512 | Extended, SMT, Economic·Standard 등록 | 한국 band 중첩은 있으나 국내 SIM attach와 KC는 미확정. USB Linux 기능은 공식 지원 | **도박 2순위** |
| LTE 재고 대안 | SIMCom `A7670E-LASE` | `C5362211` | LCC-124, 24 × 24 mm | LCSC 2,395개, 1+ US$9.2388. JLC 2,512개/주문가능 2,446개, 1+ US$9.1485 | Extended, Standard, X-ray required | LCSC/JLC의 3.0–3.6 V·2 mA 표기가 SIMCom 공식 3.4–4.2 V·2 A peak 자료와 충돌 | **자동 대체 금지** |
| HaLow JLC 선두 | Quectel `FGH100MABMD` | `C23509203` | SMD/LGA-40, 13 × 13 × 2.2 mm | LCSC 44개, 1+ US$13.1475. JLC 39개/주문가능 38개, 1+ US$13.0697 | Extended, SMT, Economic·Standard, MSL 3 | ABMD 기본 BCF가 AU이며 KR BCF는 별도. KC 없음. Pi 5 SPI 성공 근거 없음 | **검증용 조건부 / 한국 양산 보류** |
| HaLow 한국 기준품 | SJIT `WHM110A` | 없음 | SMD module, 14 × 17.5 × 2.5 mm | 공급사 견적·MOQ·납기 확인 필요 | JLC 공개 library·재고 없음. consign 필요 | KC `R-R-sJh-WHM110A`, 한국형 자료 있음. NRC7394 Pi 5·board data 검증 필요 | **one-stop 후보 탈락** |

근거:

- [JLCPCB SIM7600E](https://jlcpcb.com/partdetail/SIMCom_WirelessSolutions-SIM7600E/C2995536), [SIMCom SIM7600X 공식 제품·기술문서](https://en.simcom.com/product/SIM7600X.html), [SIM7600E KC 파일이 있는 공식 기술문서 목록](https://www.simcom.com/technical_files-p7.html?filetype=0&pro_cat=0&pro_li=15&time=0)
- [LCSC A7670E-LASC](https://www.lcsc.com/product-detail/C46467016.html), [JLCPCB A7670E-LASC](https://jlcpcb.com/partdetail/48581775-A7670ELASC/C46467016)
- [LCSC A7670E-LASE](https://www.lcsc.com/product-detail/C5362211.html), [JLCPCB A7670E-LASE](https://jlcpcb.com/partdetail/SIMComWirelessSolutions-A7670ELASE/C5362211)
- [LCSC FGH100MABMD](https://www.lcsc.com/product-detail/C23509203.html), [JLCPCB FGH100MABMD](https://jlcpcb.com/partdetail/Quectel-FGH100MABMD/C23509203)
- [Quectel FGH100M 공식 제품 페이지](https://www.quectel.com/product/wi-fi-halow-fgh100m/), [공식 short specification](https://quectel.com/content/uploads/2024/03/Quectel_FGH100M_Short-Range_Module_Specification_V1.0-1.pdf?wpId=114760)
- [SJIT WHM110A 자료 저장소](https://github.com/Support-SJI/WiFi_Halow/tree/main/WHM110A), [WHM110A KC 인증서](https://github.com/Support-SJI/WiFi_Halow/blob/main/WHM110A/2.Certification/%EC%9D%B8%EC%A6%9D%EC%84%9C_WHM110A.PDF)

### 2.2 footprint 불일치 게이트

- SIM7600E는 JLC에서 SMD-87P와 EasyEDA footprint를 제공하지만 Standard only, difficulty High, MSL 3다. SIMCom official recommended land pattern과 JLC footprint의 pad·paste·origin·rotation을 대조하고 JLC lot top marking/revision을 확인하기 전에는 **미확정**이다.
- A7670E-LASC 공식 hardware guide는 124 pins(외곽 LCC 80 + 내부 LGA 44)를 확인한다. JLC의 `C46467016`도 24 × 24 mm SMD로 등록되어 있으나 EasyEDA API에서 component를 찾지 못한 이력이 있다. 공식 recommended land pattern을 직접 대조하기 전 footprint는 **미확정**이다.
- JLC `C9900220931`은 제조사를 `JLCPCB Assembly`로 표시하고 package 이름에 `A7670C-LASS`가 들어가며 현재 stock 0·consign only다. `C46467016`과 합치거나 US$0.0391 placeholder 가격을 모듈 가격으로 사용하면 안 된다.
- FGH100MABMD용 JLC library의 footprint 이름은 `FGH100MAAMD`를 포함한다. 40 pad라는 큰 구조는 맞지만 exact ABMD official land pattern과 대조 전에는 **미확정**이다.

## 3. 필수 / 선택 / 불필요 부품

| 분류 | 블록 | 부품 또는 기능 | 판정 이유 |
|---|---|---|---|
| 필수 | LTE | exact LTE module, 전용 3.4–4.2 V regulator, 외부 L/C/R, module 공식 bulk와 local decoupling | LTE TX peak와 공식 droop 조건을 만족해야 함. A7670 값을 SIM7600E에 상속하지 않음 |
| 필수 | LTE | Nano-SIM socket, SIM ESD, 22 Ω series, VDD decoupling | 국내 data SIM을 실제 장착하고 SIM I/O를 보호해야 함 |
| 필수 | LTE | USB 2.0 ESD·series option, PWRKEY·RESET low-side driver | Pi enumerate와 cold boot/recovery에 필요 |
| 필수 | LTE | 50 Ω RF path, π matching footprint, U.FL | 외부 LTE 안테나 연결과 tuning에 필요 |
| 필수 | HaLow | exact 한국 사용 가능 module, 전용 3.3 V regulator·decoupling | LTE rail과 분리된 안정적 공급 및 모듈 sequence 필요 |
| 필수 | HaLow | SPI, RESET, IRQ, 필요한 경우 WAKE/BUSY와 공식 pull | Pi 5 host 제어와 recovery에 필요 |
| 필수 | HaLow | 50 Ω RF path, π matching footprint, U.FL | 한국 대역 안테나·tuning에 필요 |
| 필수 | 공통 | 원격 Pi 40-pin harness connector, 5 V 입력 보호, rail별 enable/test point, 연속 GND plane | active cooler 회피, 조립 후 bring-up과 fault isolation에 필요 |
| 선택 | 공통 | UART debug header/test pads | LTE AT debug에는 유용하지만 양산 connector까지는 불필요 |
| 선택 | 공통 | rail/radio 상태 LED와 series resistor | 디버그에는 유용하나 전기적 필수 아님. DNP 가능 |
| 선택 | 공통 | eFuse/load switch, separate 5 V input connector | 최종 5 V 공급방식과 source capability에 따라 결정 |
| 선택 | RF | low-capacitance RF TVS | connector ESD 환경과 RF insertion loss를 함께 판단 |
| 불필요 | 기능 | audio DAC, GPS/GNSS, LoRa | v0.1 store-and-forward 음성 통신 범위 밖 |
| 불필요 | 네트워크 | NAT traversal, WebRTC, IPv6 direct P2P | 중앙 서버 store-and-forward 구조와 맞지 않음 |
| 불필요 | 인터페이스 | USB hub | 현재 LTE USB + HaLow SPI 구조에는 필요 없음 |
| 불필요 | RF | single-antenna RF switch | 초기 보드는 LTE·HaLow 독립 안테나 두 개 사용 |

## 4. 회로도 입력용 필수 BOM 후보

아래 표는 발주 BOM이 아니다. `미정` 또는 `확인 필요`가 하나라도 있는 블록은 회로도에 고정하지 않는다. `조립 등록`은 주문 시점 재고 확보를 뜻하지 않는다.

### 4.1 LTE와 3.8 V rail

이 절은 최초 후보 A7670E-LASC용 회로 근거다. 새 1순위 SIM7600E에는 아래 capacitor·제어값을 복사하지 않는다. SIM7600E exact hardware/reference design에서 전원·SIM·USB·PWRKEY/reset·RF 값을 다시 추출하기 전까지 SIM7600E 주변 BOM은 `데이터시트 확인 필요`다.

| 회로 블록 | 제조사 P/N | LCSC | package | 역할·공식값 | 조립성 / 상태 | 근거 |
|---|---|---:|---|---|---|---|
| LTE module | SIMCom `A7670E-LASC` | `C46467016` | 24 × 24 mm, 124 pins | LTE Cat-1, USB/UART/SIM, VBAT 3.4–4.2 V typ. 3.8 V | JLC SMT 등록, **조건부** | [SIMCom A7670E](https://www.simcom.com/product/A7670E.html), [JLC](https://jlcpcb.com/partdetail/48581775-A7670ELASC/C46467016) |
| 3.8 V buck IC 후보 | TI `TPS54308DDCR` | `C168839` | SOT-23-6 | 5 V → 3.8 V, 3 A 후보 | JLC Extended SMT, Economic·Standard. **exact L/C/FB/compensation 미확정** | [JLC](https://jlcpcb.com/partdetail/TexasInstruments-TPS54308DDCR/C168839), [TI datasheet](https://www.ti.com/lit/ds/symlink/tps54308.pdf) |
| LTE bulk | KEMET `T598D337M006ATE025` | `C561882` | CASE-D 7343 | 330 µF, 6.3 V, 25 mΩ polymer. SIMCom의 ≥300 µF 조건을 한 개로 충족하는 후보 | JLC 등록, 주문 전 재고·polarity footprint 확인 | [KEMET](https://content.kemet.com/datasheets/KEM_T2077_T598.pdf), [LCSC](https://www.lcsc.com/product-detail/C561882.html) |
| VBAT local MLCC | Samsung `CL10A105KA8NNNC` | `C5673` | 0603 | 1 µF | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C5673.html) |
| VBAT local MLCC | Samsung `CL10B104KB8NNNC` | `C1591` | 0603 | 100 nF | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C1591.html) |
| VBAT HF MLCC | Samsung `CL10C330JB8NNNC` | `C1663` | 0603 | 33 pF | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C1663.html) |
| VBAT HF MLCC | Samsung `CL10C100JB8NNNC` | `C1634` | 0603 | 10 pF | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C1634.html) |
| VBAT TVS 후보 | WILL `ESD56151W05-2/TR` | `C915918` | DFN1006-2 | 5 V standoff 계열, module VBAT surge clamp 후보 | JLC 등록. exact pulse/clamp 대조 필요 | [LCSC](https://www.lcsc.com/product-detail/C915918.html) |
| optional ferrite | Murata `BLM21PG300SN1D` | `C16903` | 0805 | 공식 guide 제시 후보, 필요 시 VBAT noise isolation | 조립 등록, current/derating 확인 | [Murata](https://www.murata.com/en-us/products/productdetail?partno=BLM21PG300SN1%23) |
| buck external L/C/R | **미선정** | — | — | TPS54308의 5 V → 3.8 V, peak 2 A 조건을 TI WEBENCH/EVM 또는 공식 설계식으로 산출 후 고정 | **데이터시트·열 검증 필요** | [TI TPS54308](https://www.ti.com/product/TPS54308) |

SIMCom hardware guide가 요구하는 핵심값:

- VBAT source capability: **2 A 이상**, 순간 전압강하 **300 mV 이하**.
- source가 2 A를 공급할 수 있어도 external total capacitance **300 µF 이상**. 부족하면 **600 µF 이상**. EVB 검증치는 330 µF다.
- module 근처에 10 pF, 33 pF, 100 nF, 1 µF를 둔다.
- VBAT 주전류 trace는 guide 기준 **3 mm 이상**을 출발점으로 삼는다.
- SIMCom reference의 LM2596-ADJ 회로는 값이 완전히 공개되어 있지만 크기와 효율 측면에서 85 × 56 mm 보드의 기본안으로 바로 채택하지 않는다. TPS54308은 소형 후보일 뿐이며 external network가 닫힐 때까지 regulator BOM은 미확정이다.

공식 회로 근거: [SIMCom A7670X hardware design V1.03 mirror](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf). SIMCom 공식 download page에 같은 문서명과 후속 hardware revision들이 있으므로 주문 lot의 revision을 다시 맞춰야 한다.

### 4.2 LTE SIM·USB·제어·RF

| 회로 블록 | 제조사 P/N | LCSC | package | 역할·공식값 | 조립성 / 상태 | 근거 |
|---|---|---:|---|---|---|---|
| Nano-SIM socket 후보 | MUP `C7802-02` | `C20624830` | Nano-SIM SMD, 약 1.4 mm | user-accessible SIM 장착 | Extended 후보. card detect·삽입방향·keepout 도면 확인 필요 | [LCSC](https://www.lcsc.com/product-detail/C20624830.html) |
| SIM ESD | ST `ESDA6V1W5` | `C48677` | SOT-323-5 | SIM RST/CLK/DATA/VDD 보호 | JLC SMT 등록 후보 | [ST](https://www.st.com/en/protection-devices/esda6v1w5.html), [LCSC](https://www.lcsc.com/product-detail/C48677.html) |
| SIM series R ×3 | UNI-ROYAL `0603WAF220JT5E` | `C23345` | 0603 | RST/CLK/DATA 각 22 Ω | JLC SMT 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C23345.html) |
| SIM shunt C ×3 | Samsung `CL10C220JB8NNNC` | `C1653` | 0603 | 22 pF, 공식 reference에서 optional/DNP | 조립 등록, 기본 DNP | [LCSC](https://www.lcsc.com/product-detail/C1653.html) |
| SIM VDD C | `CL10B104KB8NNNC` + `CL10C330JB8NNNC` | `C1591`, `C1663` | 0603 | 100 nF + 33 pF | 조립 등록 후보 | 위 링크 |
| USB ESD ×2 | WILL `ESD73011N-2/TR` | `C506104` | DFN0603-2 | D+/D- 각각 1 channel, typ. 0.4 pF | JLC SMT 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C506104.html) |
| USB series R ×2 | UNI-ROYAL `0603WAF0000T5E` | `C21189` | 0603 | D+/D- 0 Ω option | JLC SMT 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C21189.html) |
| PWRKEY/RESET switch ×2 | JSCJ `MMBT3904` | `C20526` | SOT-23 | Pi GPIO가 module pin을 low로 당기는 NPN | JLC basic/SMT 후보 | [LCSC](https://www.lcsc.com/product-detail/C20526.html) |
| NPN base R ×2 | UNI-ROYAL `0603WAF4701T5E` | `C23162` | 0603 | 4.7 kΩ | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C23162.html) |
| NPN base-emitter R ×2 | UNI-ROYAL `0603WAF4702T5E` | `C25819` | 0603 | 47 kΩ | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C25819.html) |
| PWRKEY series R | UNI-ROYAL `0603WAF1001T5E` | `C21190` | 0603 | 1 kΩ | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C21190.html) |
| RESET series R | UNI-ROYAL `0603WAF0000T5E` | `C21189` | 0603 | 0 Ω | 조립 등록 후보 | 위 링크 |
| LTE U.FL | Hirose `U.FL-R-SMT(01)` | `C434812` | U.FL SMD | 50 Ω antenna connector | JLC SMT 등록 후보 | [Hirose](https://www.hirose.com/product/p/CL0331-0471-0-01), [LCSC](https://www.lcsc.com/product-detail/C434812.html) |
| LTE RF π network | exact 0201/0402 P/N 미선정 | — | 0201/0402 | series 0 Ω, shunt DNP footprints. VNA tune 후 값 변경 | footprint는 필수, 값은 미확정 | SIMCom hardware guide |
| LTE RF TVS | `CE0201S05G01R` 또는 `PESD0402-03` | **LCSC 대조 필요** | 0201/0402 | bidirectional low-C RF ESD | 정확한 JLC item 미확정 | SIMCom hardware guide |

제어 timing은 공식 guide 값을 따른다.

- PWRKEY: active-low, power-on low pulse 최소 50 ms. 정상 power-off는 약 2.5 s low.
- RESET: emergency recovery용 active-low, 최소 2 s, typ. 2.5 s. PWRKEY와 동시에 low로 만들지 않는다.
- PWRKEY/RESET에 100 nF보다 큰 capacitor를 임의로 추가하지 않는다.
- USB는 peripheral USB 2.0이며 90 Ω ±10% differential routing, connector/test point 인접 ESD, 1 pF 미만 ESD capacitance가 요구된다.

### 4.3 HaLow — FGH100MABMD를 사용할 경우

| 회로 블록 | 제조사 P/N | LCSC | package | 역할·공식값 | 조립성 / 상태 | 근거 |
|---|---|---:|---|---|---|---|
| HaLow module | Quectel `FGH100MABMD` | `C23509203` | LGA-40, 13 × 13 × 2.2 mm | 850–950 MHz, max PHY 32.5 Mbps, ABMD/FCC 계열 | JLC Extended SMT, Economic·Standard, MSL 3. **한국용 확정 금지** | [Quectel](https://www.quectel.com/product/wi-fi-halow-fgh100m/), [JLC](https://jlcpcb.com/partdetail/Quectel-FGH100MABMD/C23509203) |
| 3.3 V buck | Diodes `AP63203WU-7` | `C780769` | TSOT26 | fixed 3.3 V, 2 A | JLC SMT 등록 후보 | [Diodes](https://www.diodes.com/part/view/AP63203), [LCSC](https://www.lcsc.com/product-detail/C780769.html) |
| buck L | Changjiang `FNR5040S3R9NT` | `C167962` | 5.0 × 5.0 mm | 3.9 µH, rated 3.7 A / saturation 4 A | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C167962.html) |
| buck Cin | Samsung `CL21A106KAYNNNE` | `C15850` | 0805 | 10 µF, 25 V, X5R | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C15850.html) |
| buck Cout ×2 | CCTC `TCC0805X5R226K100FT` | `C380336` | 0805 | 22 µF, 10 V, X5R ×2 | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C380336.html) |
| buck bootstrap | Samsung `CL10B104KB8NNNC` | `C1591` | 0603 | 100 nF | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C1591.html) |
| VBAT/VDD_FEM bulk ×2 | Samsung `CL21A476MQYNNNE` | `C16780` | 0805 | 47 µF, 각 rail module 근처 | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C16780.html) |
| VBAT/VDD_FEM decoupling | `CL10A105KA8NNNC`, `CL10B104KB8NNNC` | `C5673`, `C1591` | 0603 | 각 rail 1 µF + 100 nF | 조립 등록 후보 | 위 링크 |
| rail series option ×2 | `0603WAF0000T5E` | `C21189` | 0603 | reference circuit의 0 Ω | 조립 등록 후보 | [LCSC](https://www.lcsc.com/product-detail/C21189.html) |
| JTAG pull-down ×5 | exact 10 kΩ 0603 P/N 주문 전 고정 | 미정 | 0603 | TDO/TMS/TDI/JTAG_TRST/TCK 10 kΩ pull-down | **필수, exact LCSC 재선정** | [FGH100M hardware design](https://fccid.io/XMR2023FGH100M/User-Manual/User-Manual-6979051.pdf) |
| SDIO pull reserve | exact 10 kΩ 0603 P/N 주문 전 고정 | 미정 | 0603 | CMD/DATA lines 10–100 kΩ, 공식 권장 10 kΩ. SPI mode에서는 exact population 확인 필요 | footprint/pin mode 미확정 | 같은 guide |
| FGH U.FL | Hirose `U.FL-R-SMT(01)` | `C434812` | U.FL SMD | 850–950 MHz 50 Ω antenna | JLC SMT 등록 후보 | [Hirose](https://www.hirose.com/product/p/CL0331-0471-0-01) |
| FGH RF π network | exact P/N 미선정 | — | 0201/0402 | series 0 Ω, shunt DNP, VNA tune | footprint 필수, 값 미확정 | FGH hardware design |

AP63203의 3.3 V application table에서 가져온 시작값은 3.9 µH, 10 µF input, 2 × 22 µF output, 100 nF bootstrap이다. layout·derating·실제 JLC lot을 확인한 뒤에만 고정한다.

FGH100M 공식 전기 조건:

- VBAT·VDD_FEM: 3.0–3.6 V, typ. 3.3 V. VDDIO: 1.8–3.6 V, typ. 3.3 V이며 VDDIO가 VBAT보다 높으면 안 된다.
- 전원 source capability는 최대 1.5 A를 요구한다. 공식 915 MHz current table의 높은 typ. 합계는 1 MHz MCS0에서 VDD_FEM 120 mA + VBAT 58 mA = 178 mA지만, rail 설계능력 1.5 A를 typ. 소비전류와 혼동하면 안 된다.
- WAKEUP_IN pin 6, RESET_N pin 8, GPIO0/BUSY pin 10, ANT_WIFI pin 40이 공개 guide에서 확인된다.
- Pi 5 3.3 V GPIO와 VDDIO=3.3 V의 정적 VIH/VIL 범위는 맞는다. 그러나 부팅 중 back-power, reset 이전 host drive, ringing/overshoot를 EVB에서 확인해야 한다.
- 공개 공식 SPI 근거는 `SDIO_CMD=MOSI`, `SDIO_DATA3=CS`까지다. SCLK/MISO/IRQ 및 boot strap의 exact population은 Quectel 최신 reference/서면회신 전까지 고정하지 않는다.

중요한 수정: 공개 hardware design은 JTAG_TRST를 포함한 JTAG pins에 **외부 10 kΩ pull-down**을 요구한다. 이를 internal pull-down으로 보고 생략하면 안 된다.

### 4.4 HaLow — WHM110A를 사용할 경우

| 회로 블록 | 제조사 P/N | LCSC | package | 역할·공식값 | 조립성 / 상태 | 근거 |
|---|---|---:|---|---|---|---|
| HaLow module | SJIT `WHM110A` | 없음 | SMD, 14 × 17.5 × 2.5 mm | 한국형 NRC7394 module, SPI/UART | JLC consign/global sourcing 확인 필요 | [제품 자료](https://github.com/Support-SJI/WiFi_Halow/tree/main/WHM110A), [datasheet](https://github.com/Support-SJI/WiFi_Halow/blob/main/WHM110A/1.DataSheet/DS_WHM110A_HaLow_KOR_Low_Power_R04_240119.pdf) |
| 3.3 V supply | AP63203 path 재사용 가능성 | `C780769` 외 | 위와 같음 | VBATT 2.7–3.6 V typ. 3.3 V, VDD_IO 1.68–3.6 V typ. 3.3 V | **WHM official reference design과 대조 필요** | WHM datasheet |
| module decoupling | **미선정** | — | — | WHM official reference schematic에서 추출해야 함 | **데이터시트/공급사 확인 필요** | 공급사 요청사항 |
| SPI interface | module pins 19–23 | — | module pins | CS 19, MISO 20, MOSI 21, CLK 22, nEIRQ 23 | official datasheet로 pin 확인. Pi 5 overlay·driver 미검증 | WHM datasheet |
| reset | module pin 17 | — | module pin | active-low, internal pull-up | external RC/pull은 reference design 전 미정 | WHM datasheet |
| RF network/U.FL | **미선정** | — | — | 한국 대역 50 Ω path | antenna 조건과 reference design 필요 | 공급사 요청사항 |

WHM110A datasheet의 전기적 peak 예시는 TX 17 dBm에서 VBATT 250 mA + VDD_IO 2 mA 수준으로, FGH의 1.5 A source-capability 요구보다 작다. 이것은 한국에서 17 dBm 송신을 허용한다는 뜻이 아니다. 같은 문서의 `KOR1` 표는 921.5 MHz에서 10 dBm, 922.5 MHz에서 14 dBm을 제시한다. 이 수치만으로 regulator·decoupling을 정하지 않는다.

`NRC7394` 공개 Linux package는 2026-03-27의 v1.3.2가 있으나, 모든 module은 system initialization과 RF calibration용 vendor board data가 필요하다고 명시한다. 공개 Raspberry Pi 절차도 Pi 4 기준이므로 Pi 5 지원으로 간주하지 않는다: [Newracom nrc7394_sw_pkg](https://github.com/newracom/nrc7394_sw_pkg).

### 4.5 공통부품과 아직 고정하면 안 되는 항목

| 회로 블록 | 제조사 P/N / LCSC | 상태 | 이유와 다음 근거 |
|---|---|---|---|
| Pi 40-pin remote harness connector | **미정 / 미정** | 필수·미확정 | 2.54 mm 2×20 신호는 유지하되 active cooler와 cable height, keying, current pin 수를 기구 mock-up으로 결정 |
| 5 V input connector | X1200 pogo/harness 또는 별도 입력, exact connector 미정 | 필수·미확정 | Pi 5 V 공유와 전용 입력 결정이 먼저 |
| input fuse/eFuse/reverse/TVS | **미정** | 필수·미확정 | 최대 source current, cable length, backfeed 허용 여부와 hot-plug transient가 먼저 |
| rail enable/load switch | **미정** | 권장·미확정 | LTE/HaLow 독립 hard-reset과 peak scheduling에 유용. exact enable polarity 확인 필요 |
| test points | custom EN/VBAT/3V3/GND/USB/SPI/RESET/IRQ | 필수 | 조립불량과 software 문제를 분리하기 위한 bring-up용 |
| status LEDs | exact P/N 미정 | 선택/DNP | Pi software 상태로 대체 가능. 공간보다 bring-up 가치가 클 때만 1–2개 |
| GND | 연속 plane | 필수 | digital/RF ground split 금지. return path와 converter placement로 격리 |

## 5. 전원 레일별 전류 예산 초안

배터리·X1200·Pi 5·ESP32의 전체 시스템 runtime 평가는 사용자의 요청대로 이번 판정에서 제외한다. 아래는 **통신 PCB 자체**의 rail sizing 초안이다. 메시지가 간헐적이어도 attach/retry/boot bug 중 두 radio가 겹칠 수 있으므로 software scheduling만 믿고 전원 정격을 줄이지 않는다.

| rail | 부하 | 공식/설계 기준 | 5 V 입력 환산 예시 | 판정 |
|---|---|---:|---:|---|
| LTE rail | SIM7600E | 3.4–4.2 V는 공식 확인. peak·bulk·droop와 5 V 환산은 exact hardware design 재추출 전 미산출 | 미산출 | A7670 수치를 상속하지 않고 별도 설계 |
| 3.8 V | A7670E-LASC | peak 2.0 A = 7.6 W; TX typ. 약 0.52–0.60 A 범위 | 90% 효율 가정 시 peak 약 1.69 A | 3 A buck 후보와 ≥300 µF bulk 필요 |
| 3.3 V | FGH100MABMD | source capability 1.5 A = 4.95 W; 공개 typ. 높은 합계 178 mA | 90% 효율 가정 시 capability 약 1.10 A | AP63203 2 A 후보 가능, transient 검증 필요 |
| 3.3 V | WHM110A 대안 | datasheet TX example 약 252 mA = 0.83 W | 90% 효율 가정 시 약 0.19 A | 최종 reference circuit 전까지 sizing 확정 금지 |
| 5 V input | LTE + FGH 최악 capability 동시 | 위 두 rail 합계만 약 2.79 A | connector·fuse·source에는 margin 추가 필요 | Pi/ESP32까지 합친 전체 source 평가는 별도 |
| 5 V input | LTE + WHM example 동시 | 약 1.88 A + 제어/손실 margin | 실제 RF/boot transient 추가 | FGH 대비 전원 부담은 낮아질 가능성 |

`90%`는 regulator를 확정한 값이 아니라 입력 전류 규모를 보기 위한 가정이다. 최종 회로에서는 측정 효율과 worst-case tolerance로 다시 계산한다.

## 6. Raspberry Pi 5 ↔ LTE ↔ HaLow 신호 초안

### 6.1 Raspberry Pi 5 ↔ LTE

| Pi 5 쪽 | 통신 PCB / A7670E 쪽 | 상태 |
|---|---|---|
| 외부 USB 2.0 port D+/D− | USB ESD → 0 Ω option → A7670 USB_DP/DM | 우선안. USB cable/connector exact 형상 미정 |
| USB ground | 통신 PCB 공통 GND | 필수 |
| GPIO output 1 | NPN → PWRKEY | exact GPIO 번호 미정 |
| GPIO output 2 | NPN → RESET | exact GPIO 번호 미정 |
| UART TX/RX test point | A7670 UART | 선택. production host path는 USB 우선 |

USB VBUS는 module 본체 3.8 V 전원이 아니다. VBUS detect/ESD와 backfeed 조건을 latest hardware revision에서 다시 확인한다.

### 6.2 Raspberry Pi 5 ↔ HaLow SPI

Pi standard 40-pin header의 SPI0 물리핀은 MOSI 19/GPIO10, MISO 21/GPIO9, SCLK 23/GPIO11, CE0 24/GPIO8, CE1 26/GPIO7이며 GPIO logic은 3.3 V다: [Raspberry Pi GPIO/SPI documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html).

| host signal | FGH100MABMD | WHM110A | 상태 |
|---|---|---|---|
| MOSI | SDIO_CMD pin 23로 SPI mode라는 공식 forum 근거 | MOSI pin 21 | FGH는 vendor confirmation 필요 |
| MISO | exact public official mapping 미확정 | MISO pin 20 | FGH 미확정 |
| SCLK | exact public official SPI mapping 미확정 | CLK pin 22 | FGH 미확정 |
| CS | SDIO_DATA3 pin 20라는 공식 forum 근거 | CS pin 19 | FGH boot strap/population 미확정 |
| IRQ | exact public official mapping 미확정 | nEIRQ pin 23 | Pi GPIO 번호 미정 |
| RESET | RESET_N pin 8 | RESET_N pin 17 | power sequence/host drive 검증 필요 |
| WAKE | WAKEUP_IN pin 6 | datasheet상 exact 기능 재확인 | 선택 여부 미정 |
| BUSY | GPIO0/BUSY pin 10 | 별도 BUSY 필요성 미확정 | driver requirement 확인 필요 |

FGH의 `CONFIG_MORSE_SPI=y` 설정 근거: [Quectel SPI mode forum](https://forums.quectel.com/t/inquiries-about-fgh100m-j/52305). 공개 Pi 4 사례는 firmware와 BCF를 읽은 뒤 `cmd53_write`/`EPROTO`로 init에 실패했다: [MorseMicro/morse_driver issue #9](https://github.com/MorseMicro/morse_driver/issues/9). Pi 5는 이보다 더 강한 성공 근거가 필요하다.

## 7. 20 m 시흥 시연과 “전이중” 해석

- LTE는 중앙 서버 store-and-forward로 송신과 수신이 독립 진행되는 **양방향 사용자 경험**을 만든다.
- HaLow는 두 Pi가 local IP로 연결되고 각 방향의 queue·playback가 독립하는 방식이다. 사용자가 말한 `A가 전이중`은 이 application-level 양방향 동작을 뜻한다.
- 단일 HaLow radio가 같은 채널에서 물리적으로 동시에 송신·수신하는 RF full-duplex라는 뜻은 아니다. 802.11 계열 medium은 기본적으로 half-duplex이지만, 짧은 Opus packet을 번갈아 운반해 양쪽 사용자가 겹쳐 말하는 경험을 만들 수 있다.
- `32.5 Mbps`는 FGH100MABMD의 최대 이론 PHY다. 32 KB payload 자체는 2 Mbps에서도 단순 나눗셈상 약 131 ms지만, 실제 지연은 driver, MAC overhead, contention, retry, encryption, queue와 reconnect가 지배한다.
- 20 m는 RF 거리 자체로는 과도한 요구가 아니지만, 시흥 현장의 벽/금속/간섭, 한국 channel/BCF, 출력, LBT, antenna placement와 Linux 안정성이 닫혀야 “가능”을 주장할 수 있다.

## 8. 85 × 56 mm 배치 위험

| 위험 | 영향 | 완화안 |
|---|---|---|
| 24 × 24 mm LTE + 13 × 13 또는 14 × 17.5 mm HaLow | 모듈 면적 자체는 들어가지만 주변 keepout이 큼 | RF modules를 서로 반대쪽 가장자리에 두고 U.FL을 바로 인접 배치 |
| LTE 330 µF polymer + 3 A buck + 넓은 VBAT | 전원 블록이 생각보다 큼 | LTE 전원과 module을 붙이고 VBAT loop를 짧고 넓게 구성 |
| Nano-SIM 삽입 공간 | board outline 안에 socket이 들어가도 case 접근이 막힐 수 있음 | card insertion edge를 케이스 개구 방향으로 고정한 뒤 layout |
| 두 안테나와 isolation | cable과 SMA가 겹치거나 LTE TX가 HaLow 수신을 방해 | 케이스 양옆 panel SMA, module·RF trace 간 거리 최대화, 동시 RF 시험 |
| active cooler와 40-pin | HAT 적층 불가, cable 높이·꺾임이 변수가 됨 | 원격 harness connector 위치를 case mock-up으로 먼저 고정 |
| USB cable/connector | board edge와 Pi port 접근성 필요 | board-to-Pi short USB cable을 기구항목으로 먼저 배치 |
| LGA rework와 MSL 3 | 5대 중 한 대라도 solder void/warpage 시 현장수리 어려움 | 4-layer 우선, JLC paste/land pattern review, X-ray 옵션과 spare PCBA 검토 |

기하학적으로는 85 × 56 mm 안에 가능성이 있다. 그러나 `모듈 두 개가 들어간다`와 `전원·SIM·connector·RF keepout까지 first-spin으로 작동한다`는 다른 문제다. 실제 board outline과 case datum을 받은 placement-only 검토 전에는 적합 판정을 내리지 않는다.

## 9. 아직 확정할 수 없는 위험 목록

| ID | 위험 | 현재 근거 | 발주 차단조건 |
|---|---|---|---|
| R1 | FGH 한국 BCF | Quectel support는 ABMD default가 AU이고 KR은 special BCF이며 인증 통과를 보장하지 않는다고 답변 | exact KR BCF binary, channel/power/LBT 표, 배포권한의 서면 확보 |
| R2 | 한국 HaLow 합법성 | 국내 USN 기술기준은 917–923.5 MHz와 점유대역·hopping/LBT 조건을 요구 | module KC 또는 합법적 시험/적합성평가 경로 확인 |
| R3 | FGH KC 부재 | 공개 specification은 ABMD/FCC, AAMD/CE만 제시 | 한국 최종제품 사용 근거 없으면 production 탈락 |
| R4 | WHM JLC 조달 | KC는 있으나 LCSC/JLC library가 없음 | 5대+spare 수량의 견적, MOQ, lead time, reel/tray, JLC consign 승인 |
| R5 | HaLow Pi 5 SPI | FGH 공개 실패 사례, WHM 공개 Pi 4 중심 | exact Pi 5 image에서 24 h 양방향 traffic·reboot·power-cycle 성공 |
| R6 | board data/firmware | NRC7394는 vendor board data와 RF calibration 필요 | exact module firmware/board data/driver license와 recovery image 확보 |
| R7 | LTE 국내 attach | SIM7600E 국내 사용자 기록은 있으나 통신사 공식 보증은 아님. A7670E는 attach 근거 없음 | 사용할 통신사의 data SIM·APN·IMEI/TAC·단말등록 조건을 exact module 기준으로 서면 확인 |
| R8 | LTE KC/IMEI/TAC | SIMCom download 목록에는 SIM7600E KC 파일이 있지만 같은 제품표에는 KC가 없고 원문은 로그인 필요. 인증번호·적용모델·JLC lot 대조 전. A7670E KC는 확인 안 됨 | SIM7600E certificate 원문과 JLC top marking/revision을 대조하고 시제품·최종제품 적합성 범위를 별도 확인 |
| R9 | A7670 hardware revision | SIMCom이 여러 2025–2026 hardware guide revision을 게시, JLC listing은 lot revision 미표시 | 주문 lot top marking/firmware/hardware revision과 해당 guide 고정 |
| R10 | A7670 footprint | 124-pin 구조는 확인되나 EasyEDA library 접근 불일치 | official land pattern과 JLC/CPL origin을 pin-by-pin 대조 |
| R11 | FGH footprint | JLC library name이 AAMD, 주문 MPN은 ABMD | official ABMD drawing과 pad/courtyard/origin 대조 |
| R12 | 5 V source | 통신 PCB capability만 LTE+FGH 약 2.79 A 수준, Pi/ESP32 제외 | X1200/pogo/contact/cable의 continuous·transient·backfeed 측정 |

한국 USN 기술기준: [국가법령정보센터 — 신고하지 아니하고 개설할 수 있는 무선국용 무선설비의 기술기준](https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2100000274462). LCSC/JLC 등록은 이 적합성의 증거가 아니다.

## 10. 부품 주문 전에 필요한 검증

### 공급사·제조사 서면자료

- SIMCom/JLC: `C2995536`의 exact hardware/firmware revision, top marking, 87-pad land pattern, KC certificate 식별번호와 5대 조립 가능 여부. A7670E 2순위 유지 시 `C46467016`도 같은 항목을 확인한다.
- 국내 통신사 또는 SIMCom 한국 지원: SIM7600E의 국내 attach, APN, IMEI/TAC, 단말등록·시제품 시험 조건. A7670E-LASC는 별도 exact 답변 없이는 대체하지 않는다.
- Quectel: FGH100MABMD용 KR BCF binary와 version, legal/certification status, complete SPI pin/strap schematic, Pi 5 tested kernel/driver/DT overlay.
- SJIT/Newracom: WHM110A 10개 내외 견적·납기·포장, official reference schematic·land pattern·board data·firmware, Pi 5 support status, JLC consign 허용.
- JLCPCB: WHM110A customer-supplied parts 수령/검수/MSL bake/placement/X-ray 조건과 5대 PCBA의 spare requirement.

### 선행 개발보드 시험 불가에 따른 증거 대체

- 별도 EVB를 사서 PCB 동결 전에 확인하는 단계는 이번 일정에 넣지 않는다.
- 위 시험을 생략하는 대신 exact module·revision·Pi 5·한국 설정 조합의 제조사 성공 로그, 회로도, image/kernel/driver와 국가설정 파일을 확보해야 한다.
- `PCB가 오면 확인`해야 하는 SPI strap, reset/IRQ, BCF, SIM attach와 전원 transient는 발주 차단항목이다.
- 첫 PCB 수령 뒤 20 m 양방향 packet, cold boot, radio reset, LTE attach와 rail droop를 확인하는 절차는 유지하되, 그 결과를 하드웨어 수정의 전제로 삼지 않는다.

### JLC 사전검증

- 주문 직전 exact LCSC stock/가격/assembly type snapshot 저장.
- official recommended land pattern 대 JLC/EasyEDA footprint를 pad 번호, exposed pad, paste aperture, origin, rotation까지 대조.
- 5대 BOM/CPL dry-run으로 `No stock`, `consign`, minimum/full reel, Extended fee, X-ray/fixture 여부를 확인.
- LGA modules의 MSL, bake, 최대 reflow 횟수와 stencil 조건을 JLC에 확인.
- RF trace stackup·50 Ω impedance coupon, 4-layer stack과 via fence를 fabrication rule에 맞춰 사전검토.

## 11. direct SMT 대 carrier 비교

| 기준 | direct SMT SIM7600E + FGH | direct SMT SIM7600E + WHM | carrier modules |
|---|---|---|---|
| JLC 한 번 조립 | 가장 좋음 | WHM consign 때문에 중간 | 낮음, 수작업 연결 필요 |
| 한국 HaLow 근거 | 낮음 | 가장 좋음(KC 확인) | 국내 구매 가능한 KC carrier면 좋음 |
| Pi 5 first-spin | FGH SPI 실패사례·Pi 5 미검증 | WHM Pi 5 driver/board data 미검증 | carrier도 exact Pi 5 성공 근거가 필요 |
| 85 × 56 mm | SIM7600E 30 × 30 mm로 A7670보다 불리 | WHM까지 넣으면 더 빡빡함 | 가장 불리함 |
| 고장 교체 | 어려움 | 어려움 | 쉬움 |
| 현재 판정 | HaLow 한국 조건 미달 | WHM JLC 공개재고 조건 미달 | HaLow 교집합 미발견 시 낮은 위험 fallback |

## 12. 확정 전 정지점

현재 이미 결정된 방향은 다음과 같다.

- Pi 5 active cooler 때문에 direct HAT 적층은 하지 않는다.
- HaLow host interface는 SPI 우선이다.
- 두 안테나는 U.FL pigtail + 케이스 양옆 panel SMA 우선이다.
- LTE와 HaLow를 한 PCB에 직접 SMT하는 경로를 먼저 조사한다.

아직 결정하면 안 되는 것은 exact LTE·HaLow module, Pi harness connector, 5 V 전원 경로, LTE 3.8 V buck external network다. 특히 두 RF module이 새 hard gate를 통과해야 나머지 회로도 입력이 의미가 있다.

exact MPN 재탐색 결과 LTE는 `SIM7600E/C2995536`가 새 1순위 조건부 후보가 됐고 HaLow 교집합은 없었다. 다음 정지점은 사용자가 `WHM110A carrier/consign hybrid`와 `FGH100MABMD 고위험 direct SMT` 중 HaLow 방향을 고르는 것이다. 그 전에는 exact BOM·회로도·PCB를 확정하지 않는다.
