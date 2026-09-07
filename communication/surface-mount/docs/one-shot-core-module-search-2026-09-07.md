# 재제작 없는 코어 통신 모듈 1차 재탐색 — 2026-09-07

> 상태: **조사 완료 / 부품 확정 전 / 발주 금지**
>
> 확인 시점: 2026-09-07 KST. JLCPCB 재고·가격·조립 옵션은 실시간 검색 화면 기준이며 주문 직전에 다시 확인해야 한다.
>
> 추가 제약: 별도 개발보드로 PCB 동결 전에 시험할 여유가 없다. 따라서 첫 PCB가 개발보드 역할을 하면 안 되며, 공개 근거가 없는 연결·국가설정·부품값을 회로에서 시험하는 접근은 불합격이다.
>
> **후속 정정:** 국내 Raspberry Pi + LG U+ exact 접속 기록과 WHM110A host interface 비교를 반영한 최신 단일 조합은 [LTE·로컬 통신 원 케이스 2차 재조사](one-case-lte-local-combination-pass2-2026-09-07.md)를 따른다. 이 문서의 `SIM7600E` 단독 선두와 `SPI-only` 판단은 최신 결론이 아니다. native SPI는 첫 조사안일 뿐이며 USB-SPI·UART 대안과 비교 후 결정한다.

## 결론

- LTE는 새 후보 `SIM7600E / C2995536`가 가장 강하다. JLC 실재고, exact MPN, SIMCom의 KC 파일 목록, Linux USB·ECM·RNDIS와 국내 USIM 접속 사례가 같은 모델명에 모인다. 그러나 같은 SIMCom 제품표의 `SIM7600E` 인증 열에는 KC가 없고 KC 원문은 로그인 없이는 내려받을 수 없었다. JLC lot의 hardware/firmware revision, 인증서 식별번호·적용 모델과 통신사 공식 attach 조건을 한 묶음으로 대조하지 못했으므로 **미확정인 1순위 조건부 후보**다.
- HaLow는 `JLC 공개 실재고 + 한국 정식 국가설정/KC + Raspberry Pi 5 host 근거`를 동시에 만족하는 exact MPN을 찾지 못했다.
- `FGH100MABMD / C23509203`은 단순히 근거가 조금 부족한 후보가 아니다. 제조사 지원 답변상 ABMD 기본 BCF가 AU이고, KR BCF는 별도 제공이 필요하며 인증을 통과하지 못해 MP에 사용할 수 없을 수 있다. 공개 Raspberry Pi 4 SPI 초기화 실패도 열려 있다. 한국 학교 시연용 one-shot PCB에 넣는 것은 **고위험 도박**이다.
- 한국 성공 가능성을 우선하면 `WHM110A`가 가장 낫지만 JLC 공개 부품이 아니다. 따라서 HaLow는 `모두 direct SMT`가 아니라 `WHM110A carrier/consign을 허용한 hybrid`가 현재 가장 낮은 위험 경로다.

## 1. one-shot 통과 기준

모든 코어 모듈은 다음 조건을 동시에 만족해야 `발주 검토 가능`이다.

1. JLC 공개 parts library에 exact MPN·C-code·실재고가 있고 5대+조립손실 수량을 SMT 조립할 수 있다.
2. 제조사 공식 land pattern·reference design·전원·부팅·reset·host interface 자료가 exact suffix까지 일치한다.
3. LTE는 exact model의 KC/한국 통신망 근거, SIM/APN/IMEI·TAC 조건과 Linux USB network mode가 확인된다.
4. HaLow는 exact model의 KC, 한국 channel/output/LBT를 담은 정식 BCF/board data, Raspberry Pi 5용 driver·Device Tree·SPI 성공 근거가 확인된다.
5. JLC lot의 top marking/revision과 사용한 공식 문서 revision을 주문 전에 고정할 수 있다.
6. 외부 R/L/C 값은 exact module의 공식 hardware/reference design 또는 regulator 제조사 공식 설계에서만 가져온다.

`Global Sourcing`, `Pre-order`, `Consign`, stock 0, placeholder 가격, 다른 suffix의 인증·footprint 상속은 1번 통과로 계산하지 않는다.

## 2. JLC 실시간 검색 결과

### 2.1 LTE

| exact 검색어·MPN | JLC C-code | 실시간 상태 | 한국·Linux 근거 | 판정 |
|---|---:|---|---|---|
| SIMCom `SIM7600E` | `C2995536` | stock 39, min 1, 1+ US$40.2113, SMD-87P, Extended, Standard only, assembly difficulty High, MSL 3 | SIMCom download 목록에 exact `SIM7600E_KC_Certificate_2020`이 있으나 제품 인증표에는 KC가 없고 원문은 로그인 필요. Linux USB, RNDIS, ECM, NDIS와 국내 SK7Mobile/KT 사용자 기록은 있음 | **LTE 1순위·미확정** |
| SIMCom `SIM7600E-H` | `C5338795` | stock 551, min 1, 1+ US$49.7675, 30 × 30 mm, Economic·Standard, MSL 3 | Linux 지원은 강함. 그러나 공식 인증표의 exact E-H에는 KC가 없고 `SIM7600E` KC를 상속할 수 없음 | 한국 gate 탈락 |
| SIMCom `A7670E-LASC` | `C46467016` | stock 56, min 1, 1+ US$7.2512, 24 × 24 mm, SMT | 공식 Linux USB와 reference 자료는 충분. exact KC·국내 attach 근거 없음 | **LTE 도박 2순위** |
| SIMCom `A7670E-LASE` | `C5362211` | stock 2,512, min 1, 1+ US$9.1485 | JLC의 3.0–3.6 V·2 mA 표기가 SIMCom의 3.4–4.2 V·2 A peak 자료와 충돌 | 자동 대체 금지 |
| Quectel `EC21KLFA-512-SKT` | `C6029645` | stock 0, Pre-order, min 1, 추정 US$44.2937 | EC21-KL 공식 사양은 South Korea, KC, KT/SKT/LGU+를 명시 | one-stop gate 탈락, 한국 기준품 |
| SIMCom `SIM7670E` | 없음 | exact 검색 0건 | SIMCom 공식 표에는 KC가 있으나 JLC exact public part가 없음 | one-stop gate 탈락 |
| SIMCom `SIM7600EK` | 없음 | exact 검색 0건 | SIMCom 공식 KC 파일은 있으나 JLC exact public part가 없음 | one-stop gate 탈락 |
| SIMCom `A7672E-FASE` / `A7672E (LASE)` | `C5370391` / `C6116733` | stock 710 / 1,776 | exact 한국 인증·망 접속 근거 미확인 | 한국 gate 탈락 |

주요 근거:

- [JLCPCB SIM7600E](https://jlcpcb.com/partdetail/SIMCom_WirelessSolutions-SIM7600E/C2995536)
- [SIMCom SIM7600X 공식 제품·기술문서](https://en.simcom.com/product/SIM7600X.html)
- [SIMCom 공식 기술문서 목록 — SIM7600E KC](https://www.simcom.com/technical_files-p7.html?filetype=0&pro_cat=0&pro_li=15&time=0)
- [Quectel EC21 공식 사양](https://quectel.com/content/uploads/2024/03/Quectel_EC21_Series_LTE_Standard_Specification_V2.4-1.pdf)
- [JLCPCB EC21KLFA-512-SKT](https://jlcpcb.com/partdetail/Quectel-EC21KLFA_512SKT/C6029645)
- [국내 SIM7600E USIM 접속 기록 — 보조 근거](https://shga.kr/archives/125)

`SIM7600E`의 국내 사용자 기록은 실제 접속 가능성을 높이는 보조 증거지만 제조사·통신사 보증은 아니다. SIMCom 공식 제품표와 다운로드 목록도 서로 일치하지 않는다. 따라서 certificate PDF 원문의 모델명·인증번호·허용 주파수와 JLC top marking/revision을 대조하고, 사용할 통신사에 IMEI/TAC·data USIM 등록 조건을 확인해야 최종 통과한다.

### 2.2 Wi-Fi HaLow

| exact 검색어·MPN | JLC C-code | 실시간 상태 | 한국·Pi 근거 | 판정 |
|---|---:|---|---|---|
| Quectel `FGH100MABMD` | `C23509203` | stock 39, min 1, 1+ US$13.0697, 13 × 13 mm, Extended SMT | 공식 사양의 ABMD 인증은 FCC. 제조사 지원 답변상 기본 BCF는 AU, KR BCF는 별도이며 인증/MP 불가 가능. Pi 4 SPI init 실패 이슈가 열려 있음 | **direct SMT 고위험 도박** |
| SJIT `WHM110A` | 없음 | exact 검색 0건 | exact KC `R-R-sJh-WHM110A`, 한국 KR1 자료, NRC7394 SPI·board data 경로 존재. 공식 host guide는 Pi 4 중심이고 Pi 5 성공 근거 없음 | 한국 1순위이나 one-stop 탈락 |
| Morse Micro `MM6108-MF08651-US` | `C36654285` | stock 0, Pre-order, MOQ 100 | US suffix이며 KC 없음 | 탈락 |
| Morse Micro `MM6108-MF03120` | `C9900006931` | stock 0, Consign, placeholder | exact 공급·한국 인증 근거 없음 | 탈락 |
| Newracom `NRC7394` raw chip | `C9900053210` | stock 0, Consign, min 439, placeholder | Newracom은 raw chip/module 설계에 초기화·RF calibration과 vendor board data가 필요하다고 명시 | 탈락 |
| Morse Micro `MM8108-MF15457` | `C51941506` | stock 0, Pre-order | 한국 지원은 향후 release/KC 일정 문의 단계, exact KC 없음 | 탈락 |
| `WIFIHaLow-3.3V-SMD--TX-AH-R900P` | `C9900158325` | stock 0, Consign, min 439 | 실제 제조사·공식 datasheet·KC·driver 식별 불가 | 탈락 |
| `IEEE802.11ahWirelessLANModule` | `C9900240086` | stock 0, Consign, min 439 | 실제 MPN·제조사·공식 근거 없음 | 탈락 |

주요 근거:

- [JLCPCB FGH100MABMD](https://jlcpcb.com/partdetail/Quectel-FGH100MABMD/C23509203)
- [Quectel FGH100M 공식 사양](https://www.quectel.com/content/uploads/2024/03/Quectel_FGH100M_Short-Range_Module_Specification_V1.0-1.pdf?wpId=114760)
- [Quectel 지원 답변 — ABMD AU BCF, KR BCF/인증 위험](https://forums.quectel.com/t/fgh100m-openwrt-23-05/53987)
- [MorseMicro 공개 Pi 4 SPI 초기화 실패](https://github.com/MorseMicro/morse_driver/issues/9)
- [SJIT WHM110A 자료·KC 저장소](https://github.com/Support-SJI/WiFi_Halow/tree/main/WHM110A)
- [Newracom NRC7394 Linux host package](https://github.com/newracom/nrc7394_sw_pkg)
- [Morse Micro 한국 규제 지원 논의](https://community.morsemicro.com/t/inquiry-regarding-lbt-support-for-mm6108/980)

## 3. 20 m 시흥 시연 관점

- LTE의 20 m는 두 기기 사이 RF 거리가 아니다. 각 Pi가 시흥 현장의 LTE 망에 attach하고 중앙 서버에 안정적으로 upload/download하는지가 핵심이다.
- HaLow 20 m 자체는 sub-GHz 링크에 과도한 거리가 아니다. 현재 실패 가능성을 지배하는 것은 거리보다 `한국 국가설정·KC·안테나 범위·Pi 5 driver·SPI 초기화`다.
- `32.5 Mbps`는 FGH100MABMD의 최대 PHY 수치다. 실제 32 KB 메시지 왕복 지연과 양방향 음성은 MAC overhead, retry, driver, queue와 reconnect를 포함해 별도로 판단해야 한다.
- 애플리케이션 전이중은 양쪽 IP packet을 번갈아 빠르게 전송해 동시에 말하고 듣는 경험을 만드는 것이다. 단일 HaLow radio의 RF 동시 송수신을 요구하지 않는다.

## 4. 도박 후보 순위

### LTE

1. `SIM7600E / C2995536`: 가장 비싸고 30 × 30 mm지만, JLC 재고·KC 파일 목록·Linux·국내 접속 사례의 교집합이 가장 크다. KC 원문과 제품표 불일치는 남는다.
2. `A7670E-LASC / C46467016`: 작고 싸며 회로 자료가 좋지만 한국 인증·attach 공백이 크다.
3. `SIM7600E-H / C5338795`: 재고와 Linux 근거는 좋지만 exact KC 공백이 있다. `SIM7600E`의 인증을 가져다 쓰지 않는다.

### HaLow

1. `WHM110A`: **direct SMT one-stop 조건을 완화할 때** 가장 낮은 기능·법규 위험이다. JLC 공개재고 대신 carrier 또는 consign이 필요하고 Pi 5 공식 성공 근거가 남는다.
2. `FGH100MABMD / C23509203`: **JLC one-stop을 끝까지 우선할 때** 가능한 유일한 실재고 도박이다. 그러나 KR BCF·KC·Pi SPI에 이미 부정적 근거가 있어 권장하지 않는다.
3. MM6108/MM8108/generic placeholder: wrong-region, stock 0, 식별불가가 겹쳐 도박 후보로도 채택하지 않는다.

## 5. 주문 전 반드시 닫아야 할 항목

### LTE `SIM7600E`

- SIMCom KC certificate PDF의 인증번호, exact model, 허용 band, 신청자·제조자와 변경 이력을 확인한다.
- JLC `C2995536`의 top marking, hardware/firmware revision, date/lot code와 공식 hardware design revision을 맞춘다.
- official recommended land pattern과 JLC/EasyEDA SMD-87P footprint를 pad 번호·paste·origin·rotation까지 대조한다.
- 사용할 SKT/KT/LGU+ 또는 MVNO에 data USIM, APN, IMEI/TAC 등록과 단말 등록 필요 여부를 서면 확인한다.
- SIM7600 exact reference design에서 3.4–4.2 V rail, peak current, bulk/decoupling, PWRKEY/reset, SIM, USB와 RF 값을 다시 추출한다. A7670 회로값을 그대로 복사하지 않는다.
- 30 × 30 mm module, 전원·SIM·RF keepout을 포함한 85 × 56 mm placement-only 검토를 한다.

### HaLow

- `WHM110A` 경로는 SJIT로부터 Pi 5 8 GB/Raspberry Pi OS 64-bit용 exact image·kernel·driver, SPI clock/mode/pin, reset/EIRQ sequence, board data, KR1 AP/STA와 승인 안테나 자료를 받는다.
- `FGH100MABMD` 경로는 Quectel로부터 exact KR BCF binary/version, MP 사용·KC/적합성평가 가능 여부, Pi 5에서 재현된 SPI schematic·Device Tree·driver를 받지 못하면 중단한다.
- JLC stock 화면이나 Morse Micro chip의 한국 band 표기는 한국에서 합법적으로 동작한다는 증거로 사용하지 않는다.

## 6. 현재 정지선

`SIM7600E`를 LTE 발주부품으로 확정하지 않는다. HaLow도 확정하지 않는다. 이번 결과로 허용되는 다음 단계는 공급사 서면 근거 수집, exact footprint/reference 문서 대조와 placement-only 면적 검토까지다.

회로도·PCB·Gerber·부품 주문으로 넘어가기 전에 사용자는 다음 중 하나를 선택해야 한다.

- HaLow 한국 성공 가능성 우선: `WHM110A` carrier/consign을 허용한 hybrid.
- JLC one-stop 우선: `FGH100MABMD`의 KR BCF·KC·Pi 5 공백을 감수하는 고위험 direct SMT.
