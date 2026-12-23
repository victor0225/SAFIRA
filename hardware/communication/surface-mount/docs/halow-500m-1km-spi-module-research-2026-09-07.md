# HaLow 500 m~1 km SPI 모듈 재조사 — 2026-09-07

## 한 장 요약

이번 재조사의 로컬 무선 기준은 다음처럼 두 단계다.

- **시연 목표:** 한국 시흥 학교의 실제 동선 약 20 m에서 두 Raspberry Pi 5가 사용자 체감 전이중 음성을 전달한다.
- **제품 잠재력 목표:** 일반 2.4 GHz Wi-Fi가 아니라 Sub-1 GHz HaLow를 사용해, 옥외 가시거리 기준 500 m~1 km까지 확장할 수 있다는 기술 근거가 있어야 한다.
- `500 m~1 km`는 첫 학교 시연의 보장 거리도, 건물 내부 NLOS 보장 거리도 아니다. 부품을 고르는 장거리 잠재력 기준이다.
- RF 한 채널에서 물리적으로 동시에 송수신하는 full-duplex를 요구하지 않는다. 짧은 Opus packet을 양방향으로 번갈아 전송해 양쪽 사용자가 동시에 말하고 들을 수 있는 application-level 전이중을 요구한다.

현재 결론은 **SJIT `WHM110A`를 로컬 RF 1순위로 유지**하는 것이다. `WHM110A`는 14 × 17.5 × 2.5 mm SMD 모듈, 한국 `KOR1` 설정, KC 등록 `R-R-sJh-WHM110A`, SPI/UART와 충분한 수신 감도 근거가 함께 있다. 이상적 자유공간 link budget도 1 km 잠재력을 지지한다.

그러나 `WHM110A`는 LCSC/JLC 공개재고 부품이 아니다. 따라서 가장 현실적인 조립 경로는 **국내 공급처에서 exact 한국형 모듈을 확보해 JLCPCB customer-supplied/consign으로 넣는 hybrid SMT**다. SJIT가 소량 공급, reel/cut-tape 포장, exact board data/firmware와 Raspberry Pi 5 절차를 서면으로 제공하고 JLC가 5대 조립을 수락할 때만 채택한다.

`FGH100MABMD/C23509203`은 JLC/LCSC 조달성은 가장 좋지만, 기본 BCF가 호주용이고 한국 BCF가 양산·인증에 사용 가능하다는 근거가 없다. 공개 Raspberry Pi SPI 초기화 실패도 남아 있다. 따라서 지금 주문하면 안 된다.

## 후보 판정

| 순위 | 후보 | 500 m~1 km 잠재력 | 한국 사용 근거 | Pi 5 SPI 근거 | JLC 조달 | 판정 |
|---|---|---|---|---|---|---|
| 1 | SJIT `WHM110A` | **예비 통과** | **KC와 KOR1 자료 일치** | NRC7394 계열 Pi 5 사례는 있으나 exact WHM 자료 미공개 | LCSC/JLC 공개재고 없음 | **공급사·consign 서면 gate로 진행** |
| 2 | Quectel `FGH100MABMD`, `C23509203` | 제조사/LCSC가 1 km 주장 | **불통과**: ABMD 기본 BCF는 AU, KR 양산 BCF 미확인 | Pi 4 공개 실패 이슈가 열려 있음 | **공개재고·SMT 가능** | 한국 BCF와 Pi fix 없으면 탈락 |
| 제외 | Newracom `NRC7394` bare SoC, `C9900053210` | chip 성능상 가능 | 최종 RF 설계가 별도 대상 | host package 존재 | JLC의 `New Arrivals` 조립 항목 | RF 교정·flash·board data가 필요한 칩 직접설계라 이번 one-shot에 부적합 |
| 보류 | EDWORKS `EDH0900C-NR` | 제조사군이 300 m~1 km를 설명 | exact KC 자료 미공개 | 공용 EVB 회로에서 SPI 확인 | LCSC/JLC code 없음 | 공개 제품 페이지가 다른 Wi-SUN 제품 자료와 섞여 있어 vendor inquiry 전 비교 불가 |

## WHM110A가 거리 기준을 통과하는 이유

### 공식 RF 수치

WHM110A 공식 데이터시트의 한국 기술기준 표는 다음 값을 제시한다.

| 항목 | 공식 값 |
|---|---|
| 한국 1 MHz, 921.5 MHz | 최대 10 dBm |
| 한국 1 MHz, 922.5 MHz | 최대 14 dBm |
| 1 MHz MCS10 수신 감도 | typ. -105 dBm |
| 1 MHz MCS0 수신 감도 | typ. -102 dBm |
| module capability | 최대 17 dBm 표가 있으나 한국 운용값으로 사용하지 않음 |
| RF port | 50 Ω |

SJIT 제품 페이지는 `KOR USN1 Low Power Module (+14 dBm)`, 14 × 17.5 × 2.5 mm, 최대 15 Mbps를 명시한다. KC 필증은 모델 `WHM110A`, 등록번호 `R-R-sJh-WHM110A`, 기기부호 `USN1`, 등록일 2023-11-28을 서로 일치시킨다.

근거: [SJIT 제품 페이지](https://sjit.company/product/iot-smart_iot-wifi_modules/), [WHM110A 공식 자료 저장소](https://github.com/Support-SJI/WiFi_Halow/tree/main/WHM110A), [공식 데이터시트](https://github.com/Support-SJI/WiFi_Halow/blob/main/WHM110A/1.DataSheet/DS_WHM110A_HaLow_KOR_Low_Power_R04_240119.pdf), [KC 필증](https://github.com/Support-SJI/WiFi_Halow/blob/main/WHM110A/2.Certification/%EC%9D%B8%EC%A6%9D%EC%84%9C_WHM110A.PDF)

### 500 m와 1 km link budget 예비 계산

922 MHz 자유공간 손실은 다음과 같다.

```text
FSPL(dB) = 32.44 + 20 log10(주파수 MHz) + 20 log10(거리 km)

500 m: 약 85.7 dB
1 km : 약 91.7 dB
```

안테나 이득을 0 dBi로 두고 cable/connector 손실을 아직 반영하지 않은 1차 module-port 계산은 다음과 같다.

```text
1 km 예상 수신전력 = 14 dBm - 91.7 dB = 약 -77.7 dBm
MCS10 typ. 감도 대비 이상적 여유 = -77.7 - (-105) = 약 27.3 dB

500 m 예상 수신전력 = 14 dBm - 85.7 dB = 약 -71.7 dBm
MCS10 typ. 감도 대비 이상적 여유 = 약 33.3 dB
```

이 계산은 `WHM110A가 1 km에서 반드시 작동한다`는 보증이 아니다. 실제 여유에서는 케이스, U.FL/pigtail, 안테나 mismatch, 인체 차폐, Fresnel zone, 지면 반사, 같은 대역 간섭, 재전송과 구현 손실을 빼야 한다. 그래도 20 m 전용 부품이 아니라 **가시거리 500 m~1 km를 목표로 검증할 기술적 여유가 있는 후보**라는 예비 근거는 된다.

### 인접 계열 실증 근거

한국통신학회 2020 자료는 Newracom `NRC7292A` 계열을 922.5 MHz, 2 MHz, TX 18 dBm으로 두고 300 m·450 m·500 m 배전설비 환경을 시험했다. 별도 Newracom 소개 자료에는 같은 계열의 business district 500 m 시험에서 평균 1.79 Mbps가 제시된다. 이는 WHM110A/NRC7394 exact 조합의 성적이 아니며, 출력도 WHM110A 한국 14 dBm보다 4 dB 높다. 따라서 **HaLow 계열의 국내 500 m 가능성에 대한 보조 근거**로만 사용한다.

근거: [한국통신학회 실증 논문](https://journal-home.s3.ap-northeast-2.amazonaws.com/site/2020kics/presentation/0449.pdf), [Newracom 500 m field-test 자료](https://qtxasset.com/quartz/qcloud4/2023-06/HaLow%20in%20Sensor%20Networks%20-%20King.pdf?VersionId=Un_e2rE2X3lQM1Vfj3nHsI4sj2ofkWk3)

## WHM110A 회로 입력에 쓸 수 있는 공식 정보

| 구분 | 공식 자료에서 확인한 값 | 현재 처리 |
|---|---|---|
| 전원 | `VBATT` 2.7~3.6 V, `VDD_IO` 1.68~3.6 V, typ. 3.3 V | Pi 3.3 V 논리와 전압 범위상 호환 가능. 전용 3.3 V rail 유지 |
| peak 예시 | TX 17 dBm에서 `VBATT` 250 mA + `VDD_IO` 2 mA | regulator를 이 값만으로 확정하지 않음. 한국 출력과 transient를 공급사에 재확인 |
| host SPI | nCS pin 19, MISO 20, MOSI 21, CLK 22, active-low nEIRQ 23 | SPI 우선안의 확정 후보 pin |
| reset | pin 17, active low | Pi가 독립적으로 제어 가능한 GPIO 후보 필요 |
| boot mode | GP19 mode pin, XIP/ROM boot 선택 | firmware 업로드와 양산 boot 절차를 공급사 자료로 고정 |
| typical schematic | mode 33 kΩ, nEIRQ 33 kΩ pull-down, VBATT/VDD_IO 각 1 µF | official schematic와 exact revision 대조 후에만 BOM에 입력 |
| RF matching | C-L-C 자리만 있고 값은 없음 | 값 추측 금지. 0 Ω/NC 기본안도 공급사 승인 없이는 확정 금지 |

`VDD_IO` 최대 3.6 V이므로 Raspberry Pi 5의 3.3 V SPI I/O와 전압 범위는 맞는다. 하지만 전압 범위 일치가 Pi 5 driver·timing·boot sequence 성공을 보장하지는 않는다.

## Raspberry Pi 5 SPI 위험의 정확한 범위

Newracom 공식 `nrc7394_sw_pkg`는 CSPI를 기본 host path로 제공하며 K1/K2 한국 country option도 포함한다. 2026-03-27의 v1.3.2는 Linux kernel 6.9 이상 호환 수정과 hardware reset GPIO의 Device Tree 지원을 추가했다. 다만 공식 준비 절차는 아직 Raspberry Pi 4 중심이고, 공식 repository는 EVK용 board data를 제3자 NRC7394 모듈에 사용하지 말고 module vendor의 board data를 쓰라고 명시한다.

BeatCraft는 NRC7394 기반 `BC-11AH-A/A2`를 Raspberry Pi 5의 kernel 6.12 계열에서 SPI로 동작시키는 절차와 driver fork를 공개했다. 이 자료로 `NRC7394 + Pi 5 + SPI가 원천적으로 불가능하다`는 우려는 낮아졌다. 그러나 이 보드는 일본형 ASKEY module이고, NetworkManager 중지와 dhcpcd/iptables 조정이 필요하다. **WHM110A exact KOR board data와 stock Raspberry Pi OS에서의 동일 성공 증거는 아니다.**

근거: [Newracom 공식 host package](https://github.com/newracom/nrc7394_sw_pkg), [v1.3.2 release](https://github.com/newracom/nrc7394_sw_pkg/releases/tag/v1.3.2), [BeatCraft Raspberry Pi 5 절차](https://www.beatcraft.com/labs/2025/12/bc-11ah-aa2-raspberry-pi-os-13-trixie.html)

따라서 WHM110A 채택 전 공급사에서 아래 네 가지를 받아야 한다.

1. `WHM110A` exact KOR1 firmware와 board-data 파일, 각 version/hash.
2. Raspberry Pi 5 8 GB와 지원 Raspberry Pi OS/kernel 조합의 설치 절차 또는 검증 결과.
3. SPI clock, mode, CS, active-low IRQ, reset, boot-mode와 power sequence를 포함한 reference schematic.
4. AP 1대와 STA 1대가 동시에 uplink/downlink UDP를 흘린 장시간 결과 또는 동일 환경 지원 확인.

## JLCPCB 조달 판단

### WHM110A

- 현재 공개 검색에서 LCSC code와 JLC public part page를 찾지 못했다.
- SJIT는 한국 공급 파트너로 DAEJIN SEMICONDUCTOR와 TNBTECH를 공개하고 있으며 자체 제품 문의 창구와 전화번호를 제공한다.
- 공개 쇼핑몰 재고·소량 가격·납기는 확인되지 않았다.
- 데이터시트 packing은 reel당 480개로 적혀 있어 5대 시제품은 cut tape 또는 sample 공급과 JLC 잔여부품 정책을 별도로 합의해야 한다.
- 따라서 `JLC one-stop 공개재고`는 아니며, `국내 구매 → JLC customer-supplied/consign`이 가능한지 서면 확인해야 한다.

근거: [SJIT 문의·한국 공급 파트너](https://sjit.company/engsupport/engcontact-us/)

### FGH100MABMD

- exact MPN `FGH100MABMD`, LCSC `C23509203`, SMD 13 × 13 mm는 서로 일치한다.
- 2026-09-07에 열어 본 LCSC page의 최근 crawl 정보는 **44개 재고**, 1개 이상 **US$13.1475**, 10개 이상 **US$12.4547**이다. 가격과 수량은 확인 시점 정보이며 주문 직전 다시 확인한다.
- 공개 페이지는 1 km, 최대 32.5 Mbps PHY를 설명하지만 이는 한국 실장품의 실제 goodput 보증이 아니다.
- Quectel 지원 답변은 `FGH100MABMD`의 default BCF가 AU이고, KR 특수 BCF는 R&D 제공이 필요하며 인증을 통과하지 못해 validation 전용일 수도 있다고 설명한다.
- Raspberry Pi 4와 Wio-WM6108의 공개 issue는 firmware/BCF와 reset/Device Tree가 올라온 뒤에도 SPI write가 `EPROTO`로 실패했다고 기록한다.

근거: [LCSC C23509203](https://www.lcsc.com/product-detail/C23509203.html), [Quectel KR BCF 답변](https://forums.quectel.com/t/fgh100m-openwrt-23-05/53987), [Raspberry Pi SPI issue](https://github.com/MorseMicro/morse_driver/issues/9)

현재 판정은 **재고가 있다고 한국 시제품에 쓰지 않는다**이다. Quectel이 생산용 KR BCF, 한국 주파수·출력·LBT와 Pi 5용 수정본을 서면으로 주지 않는 한 direct SMT 장점보다 first-spin 실패 위험이 크다.

### NRC7394 bare SoC

JLC는 `NRC7394/C9900053210`을 QFN-48 6 × 6 mm, Extended, Economic/Standard SMT 가능한 `New Arrivals`로 등록했다. 그러나 제조사 표기가 `JLCPCB Assembly`이고 공개 수량·가격이 없으며 pre-order 절차를 안내한다. 일반 창고 실재고와 같은 의미로 보지 않는다.

더 중요한 문제는 bare SoC 설계다. Newracom은 NRC7394 기반 module은 동작 전에 system initialization과 RF calibration이 필요하고, 제3자 module은 vendor board data를 사용해야 한다고 명시한다. RF matching, flash, clock, shielding, 양산 calibration까지 새로 책임져야 하므로 **크기가 작아도 재제작 없는 v0.1의 후보가 아니다.**

근거: [JLC NRC7394 C9900053210](https://jlcpcb.com/partdetail/JLCPCBAssembly-NRC7394/C9900053210), [Newracom NRC7394](https://newracom.com/ko/products/nrc7394), [Newracom host package 주의사항](https://github.com/newracom/nrc7394_sw_pkg)

## KC의 의미

`WHM110A`의 KC 필증은 exact 모듈이 한국의 등록 절차를 거쳤다는 강한 장점이다. 그러나 다음 세 문장은 서로 같지 않다.

1. 모듈이 KC 등록돼 있다.
2. 사용자가 고른 안테나·출력·firmware가 그 등록 조건과 같다.
3. 그 모듈을 넣은 SAFIRA 완제품이 별도 절차 없이 제조·판매·수입될 수 있다.

국가법령정보센터의 현행 고시는 무선 송수신용 부품과 완제품을 구분하고, 제조·판매·수입하려는 기자재에 해당 적합성평가를 요구한다. 따라서 학교 시제품 시연과 향후 제품 유통의 절차를 같다고 가정하지 않는다. SJIT 또는 시험기관에 `WHM110A KC 적용 안테나 목록`, RF 경로 변경 허용범위와 `완제품 적합성평가 필요 범위`를 확인한다.

근거: [방송통신기자재등의 적합성평가에 관한 고시](https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2100000233792&chrClsCd=), [과학기술정보통신부 제도 설명](https://www.law.go.kr/LSW/cgmExpcInfoP.do?cgmExpcDatSeq=383534&mode=2&ofiClsCd=350110)

## 공급사에 보낼 확인 문안

### SJIT 또는 국내 공급 파트너

```text
WHM110A(KOR low-power, KC R-R-sJh-WHM110A)를 Raspberry Pi 5 8GB와
SPI host mode로 사용해 5대 PCBA 시제품을 제작하려 합니다.

1) WHM110A 10개 내외 즉시 공급 가능 수량, 가격, 납기, cut-tape/reel 포장
2) exact 주문 P/N과 현재 hardware revision/top marking
3) KOR1 firmware와 module-specific board-data file의 version/hash
4) Raspberry Pi 5 및 지원 Raspberry Pi OS/kernel의 검증 여부와 설치 자료
5) SPI mode/clock/CS/IRQ/reset/boot-mode/power sequence가 포함된 최신 reference schematic
6) KC 적용 안테나 P/N·최대 gain·connector/cable 조건과 완제품 적용 주의사항
7) JLCPCB customer-supplied 부품으로 SMT하기 위한 MSL, bake, stencil, placement 조건
을 서면으로 부탁드립니다.
```

### JLCPCB

```text
Customer-supplied SJIT WHM110A SMD modules를 사용해 5대 PCBA를 조립하려 합니다.
모듈 크기는 14 x 17.5 x 2.5 mm이며 제조사 reel 포장은 480 pcs/reel입니다.

1) 10개 내외 cut tape/sample 수령 가능 여부와 최소 공급 수량
2) MSL 검사, bake, feeder/setup, 잔여부품, 실장 손실 허용 수량
3) 신규 footprint/rotation/첫품 확인 절차
4) X-ray 또는 AOI 가능 범위
5) 부품 도착 후 5대 PCBA 예상 lead time
을 확인 부탁드립니다.
```

## 현재 정지선

- 로컬 RF의 기술 1순위는 `WHM110A + native SPI`다.
- 조달 경로의 1순위는 `국내 exact 모듈 확보 + JLC consign hybrid`다.
- `FGH100MABMD`는 생산용 KR BCF와 Pi SPI 수정 근거가 생길 때만 재승격한다.
- `NRC7394` bare SoC는 이번 보드에서 사용하지 않는다.
- `EDH0900C-NR`은 정확한 데이터시트·KC·재고·Pi 5 자료를 받기 전에는 순위에 넣지 않는다.
- 위 공급사 서면 자료가 오기 전에는 WHM110A의 RF matching 값, boot strap, 전원 BOM, footprint와 Raspberry Pi pin map을 최종 확정하지 않는다.
- KiCad, 회로도, PCB layout, Gerber, 구매 BOM과 주문은 계속 보류한다.
