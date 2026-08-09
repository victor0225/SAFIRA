# 2026-08-09 커스텀 PCB v1 부품 후보

## 목적

이 문서는 JLCPCB/JLC Assembly로 v1 보드를 만들기 전, 실제 회로도에 넣을 부품 후보를 1차로 좁히기 위한 자료다.

기준:

- LCSC에서 현재 검색되는 부품 우선
- 재고가 있고, 데이터시트/EDA footprint 확인 가능성이 높은 부품 우선
- 전원, MCU, DAC, AMP는 저가 clone보다 검증된 제조사 우선
- 커넥터는 조립성, 배선 실수 가능성, 손납땜 가능성을 같이 판단
- LCSC 재고와 JLCPCB SMT assembly 가능 여부는 다를 수 있으므로 주문 직전 JLCPCB BOM 화면에서 최종 확인

## 1차 추천 요약

| 블록 | 1차 추천 | 상태 |
|---|---|---|
| MCU | ESPRESSIF `ESP32-S3-MINI-1-N8`, LCSC `C2913206` | 승인 |
| 3.3V 전원 | TI `TLV62569PDDCR`, LCSC `C398365` | 승인 |
| USB-C | Hroparts `TYPE-C-31-M-31`, LCSC `C2760486` 또는 동급 16P | 1차 승인 |
| DAC | TI `PCM5102APWR`, LCSC `C107671` | 승인 |
| AMP | DIODES `PAM8403DR-H`, LCSC `C17337` | v1 승인 |
| USB ESD | ST `USBLC6-2SC6`, LCSC `C7519` | 승인 |
| X1200 전원 입력 | XH2.54 2P through-hole header | 승인 |
| 헤드셋 마이크 커넥터 | XH2.54 5P through-hole | 승인 |

TLV62569 3.3V 전원부 주변 부품은 [2026-08-09 TLV62569 3.3V 전원부 주변 부품 검토](custom-pcb-v1-tlv62569-power-rail-2026-08-09.md)를 따른다.

ESP32-S3-MINI의 USB/BOOT/RESET 주변 부품은 [2026-08-09 ESP32-S3-MINI USB/BOOT 주변 부품 검토](custom-pcb-v1-esp32-usb-boot-2026-08-09.md)를 따른다.

PCM5102A DAC 주변 부품은 [2026-08-09 PCM5102A DAC 주변 부품 검토](custom-pcb-v1-pcm5102a-dac-2026-08-09.md)를 따른다.

PAM8403 amp 주변 부품은 [2026-08-09 PAM8403 amp 주변 부품 검토](custom-pcb-v1-pam8403-amp-2026-08-09.md)를 따른다.

PAM8403은 Diodes 공식 페이지 기준 `NRND` 표시가 있으므로 장기 양산용으로는 v2에서 대안을 다시 본다. 다만 v1 1장 MVP 검증에서는 LCSC `C17337` 재고가 있고 이미 모듈 실험으로 출력이 확인되어 승인한다.

INMP441 3마이크/헤드셋 커넥터 주변 부품은 [2026-08-09 INMP441 3마이크/헤드셋 커넥터 주변 회로 검토](custom-pcb-v1-inmp441-headset-connectors-2026-08-09.md)를 따른다.

INMP441도 TDK 공식 페이지 기준 `Production (NRND)` 표시가 있으므로 장기 양산용으로는 v2에서 대안을 다시 본다. 다만 v1은 INMP441 raw IC를 PCB에 올리는 것이 아니라 구매한 INMP441 모듈을 하네스로 연결하는 구조이므로, 현재 테스트 성공 구조를 유지한다.

회로도 작성 직전 전체 점검은 [2026-08-09 커스텀 PCB v1 회로도 전 점검](custom-pcb-v1-pre-schematic-audit-2026-08-09.md)을 따른다.

주요 IC/커넥터의 symbol/footprint pin 대조는 [2026-08-09 커스텀 PCB v1 symbol/footprint pin 대조표](custom-pcb-v1-symbol-footprint-pin-check-2026-08-09.md)를 따른다.

## 부품 이미지 요약

이미지는 부품 식별과 패키지 감 잡기용이다. 실제 회로도/PCB footprint는 반드시 제조사 데이터시트와 JLCPCB EDA footprint 기준으로 다시 확인한다.

| 블록 | 이미지 | 후보 | 출처 |
|---|---|---|---|
| MCU | <img src="assets/parts-candidates/esp32-s3-mini-1-n8.jpg" width="160"> | `ESP32-S3-MINI-1-N8` | [Evelta](https://evelta.com/esp32-s3fn8-2-4ghz-wifi-bluetooth-5/) |
| 3.3V buck | <img src="assets/parts-candidates/tlv62569pddcr.jpg" width="160"> | `TLV62569PDDCR` | [DigiKey](https://www.digikey.ca/en/products/detail/texas-instruments/TLV62569PDDCR/8106072) |
| USB-C | <img src="assets/parts-candidates/type-c-31-m-12.jpg" width="160"> | `TYPE-C-31-M-31` / `TYPE-C-31-M-12` 계열 | [Core Electronics](https://core-electronics.com.au/usb-c-female-connector-16-pins-power-and-data.html) |
| DAC | <img src="assets/parts-candidates/pcm5102a.jpg" width="160"> | `PCM5102APWR` | [SIQMA](https://store.siqma.com/32bit-Pcm5102a-audio-digital-analog-converter.html) |
| AMP | <img src="assets/parts-candidates/pam8403.jpg" width="160"> | `PAM8403DR-H` 계열 | [Shopee](https://shopee.co.th/) |
| USB ESD | <img src="assets/parts-candidates/usblc6-2sc6.jpg" width="160"> | `USBLC6-2SC6` | [eBay](https://www.ebay.com/itm/364026941703) |
| 5V 입력 | <img src="assets/parts-candidates/xh254-2p.jpg" width="160"> | XH2.54 2P 계열 | [Probots](https://probots.co.in/2-pin-kk-254-polarised-connector-male-female-with-wire.html) |
| 마이크 커넥터 후보 | <img src="assets/parts-candidates/xh254-5p.jpg" width="160"> | XH2.54 5P 계열 | [Rapid Electronics](https://www.rapidonline.com/jst-800624-xh-pin-strip-5-pins-2-50mm-spacing-pre-tin-coated-pcb-use-04-4824) |
| 마이크 커넥터 후보 | <img src="assets/parts-candidates/jst-gh-5p.jpg" width="160"> | JST-GH 5P 계열 | [SnapEDA](https://www.snapeda.com/parts/BM05B-GHS-TBT%28LF%29%28SN%29/JST/view-part/) |
| 헤드셋 마이크 | <img src="assets/parts-candidates/inmp441-module.jpg" width="160"> | INMP441 I2S MEMS mic module | [Probots](https://probots.co.in/inmp441-mems-high-precision-omnidirectional-microphone-module-i2s.html) |

## MCU

### 추천: ESPRESSIF ESP32-S3-MINI-1-N8

| 항목 | 내용 |
|---|---|
| MPN | `ESP32-S3-MINI-1-N8` |
| LCSC | `C2913206` |
| 제조사 | ESPRESSIF |
| 전원 | 3.0V~3.6V |
| 인터페이스 | USB, I2S, SPI, UART, I2C |
| 확인한 재고 | LCSC 검색 기준 3천 개 이상 |
| 근거 | [LCSC C2913206](https://www.lcsc.com/product-detail/WiFi-Modules_Espressif-Systems-ESP32-S3-MINI-1-N8_C2913206.html) |

판단:

- 현재 설계와 맞다.
- USB native, I2S, 충분한 GPIO가 있다.
- 5V 직접 입력은 불가하므로 3.3V regulator가 필수다.
- 안테나 keepout을 지켜야 한다.

결정:

`ESP32-S3-MINI-1-N8` 승인.

## 3.3V regulator

이 항목은 가장 예민하게 봐야 한다.

v1의 3.3V rail은 다음 부품을 같이 먹인다.

- ESP32-S3-MINI
- INMP441 3개
- PCM5102A

### 후보 A: TI TLV62569PDDCR

| 항목 | 내용 |
|---|---|
| MPN | `TLV62569PDDCR` |
| LCSC | `C398365` |
| 제조사 | TI |
| 종류 | synchronous buck converter |
| 입력 | 2.5V~5.5V |
| 출력 | adjustable |
| 전류 | 2A |
| 장점 | 발열 적음, 전류 여유 큼 |
| 단점 | inductor, feedback resistor 등 주변 부품 필요 |
| 근거 | [LCSC C398365](https://www.lcsc.com/product-detail/C398365.html) |

판단:

- 5V에서 3.3V로 내릴 때 LDO보다 열이 훨씬 유리하다.
- ESP32 전류 피크와 오디오 주변 회로를 고려하면 v1에서 가장 안정적인 선택이다.
- 대신 layout이 LDO보다 중요하다. inductor와 switching node를 작게 배치해야 한다.

### 후보 B: Silergy SY8089AAAC

| 항목 | 내용 |
|---|---|
| MPN | `SY8089AAAC` |
| LCSC | `C78988` |
| 제조사 | Silergy |
| 종류 | synchronous buck converter |
| 입력 | 2.7V~5.5V |
| 전류 | 2A |
| 장점 | 재고 많음, 저렴함 |
| 단점 | TI보다 레퍼런스/검증 신뢰도는 낮게 봄 |
| 근거 | [LCSC C78988](https://www.lcsc.com/product-detail/C78988.html) |

### 후보 C: AMS1117-3.3

| 항목 | 내용 |
|---|---|
| MPN | `AMS1117-3.3` |
| LCSC | `C6186` |
| 제조사 | Advanced Monolithic Systems |
| 종류 | LDO |
| 전류 | 1A |
| 장점 | 회로가 매우 단순함 |
| 단점 | 발열 큼 |
| 근거 | [LCSC C6186](https://www.lcsc.com/product-detail/Low-Dropout-Regulators-LDO_Advanced-Monolithic-Systems-AMS1117-3-3_C6186.html) |

판단:

- 단순하지만 5V -> 3.3V에서 전류가 커지면 열이 난다.
- 예를 들어 500mA를 쓰면 대략 `(5V - 3.3V) * 0.5A = 0.85W`가 열로 버려진다.
- v1 외부 보드라도 ESP32 근처 발열/리셋 리스크가 생길 수 있다.

추천:

`TLV62569PDDCR`을 1차 추천한다. 단, buck converter layout을 제대로 할 자신이 없으면 `AMS1117-3.3`으로 단순화하는 선택지도 있다.

승인:

3.3V 전원은 `TLV62569PDDCR` buck converter로 간다.

## USB-C connector

### 후보 A: Hroparts TYPE-C-31-M-31

| 항목 | 내용 |
|---|---|
| MPN | `TYPE-C-31-M-31` |
| LCSC | `C2760486` |
| 형태 | USB-C receptacle, 16P, right angle, SMD |
| 전류 정격 | 5A로 검색됨 |
| 장점 | LCSC 검색 기준 즉시 재고가 많고, 흔한 USB-C 16P 구조 |
| 단점 | SMD 커넥터라 footprint 확인 필수 |
| 근거 | [LCSC USB category](https://lcsc.com/products/USB-Connectors_369.html?brand=947) |

### 후보 B: Hroparts TYPE-C-31-M-12

| 항목 | 내용 |
|---|---|
| MPN | `TYPE-C-31-M-12` |
| LCSC | `C165948` |
| 형태 | USB-C receptacle, 16P, right angle, SMD |
| 장점 | 흔한 USB-C 16P 구조 |
| 단점 | LCSC 검색 기준 other supplier/lead time로 잡히는 경우가 있어 1순위에서는 제외 |
| 근거 | [LCSC USB category](https://lcsc.com/products/USB-Connectors_369.html?brand=947) |

판단:

- USB 2.0 data만 쓰므로 16P USB-C면 충분하다.
- USB VBUS는 보드 5V rail에 직결하지 않는다.
- `CC1`, `CC2` 5.1k pull-down은 필수다.
- D+/D-에는 22R series resistor를 둔다.

추천:

`TYPE-C-31-M-31 C2760486`을 1차 후보로 둔다. `TYPE-C-31-M-12 C165948`은 footprint가 맞고 JLCPCB BOM 매칭이 문제없을 때 대체 후보로 둔다.

승인:

**USB-C는 right-angle SMD 16P로 간다. 단, 주문 직전 JLCPCB BOM 화면에서 `C2760486` 재고와 footprint를 최종 확인한다.**

## DAC

### 추천: TI PCM5102APWR

| 항목 | 내용 |
|---|---|
| MPN | `PCM5102APWR` |
| LCSC | `C107671` |
| 제조사 | TI |
| 패키지 | TSSOP-20 |
| 인터페이스 | I2S |
| 장점 | 이미 모듈 실험에서 사용한 계열, SCK 없이 BCK/LRCK로 동작 가능 |
| 근거 | [LCSC C107671](https://www.lcsc.com/product-detail/Digital-To-Analog-Converters-DACs_Texas-Instruments-PCM5102APWR_C107671.html) |

판단:

- 현재 설계와 맞다.
- v1에서는 mono speaker 1개만 쓰더라도 stereo DAC를 그대로 사용해도 된다.
- PCM5102A는 주변 capacitor와 설정 핀 처리를 정확히 해야 한다.

결정:

`PCM5102APWR C107671` 승인.

## AMP

### 추천: DIODES PAM8403DR-H

| 항목 | 내용 |
|---|---|
| MPN | `PAM8403DR-H` |
| LCSC | `C17337` |
| 제조사 | DIODES |
| 패키지 | SOIC-16 |
| 전원 | 2.8V~5.5V |
| 출력 | 3W x 2 @ 4Ω, 5V 기준 |
| 장점 | 검증된 제조사, 재고 있음 |
| 근거 | [LCSC C17337](https://www.lcsc.com/product-detail/Audio-Power-OpAmps_Diodes-Incorporated_C17337.html) |

### 대안: Slkor PAM8403

| 항목 | 내용 |
|---|---|
| MPN | `PAM8403` |
| LCSC | `C5122557` |
| 제조사 | Slkor |
| 패키지 | SOP-16 |
| 전원 | 2.2V~5.5V |
| 출력 | 3W x 2 @ 4Ω |
| 장점 | 저렴, 재고 많음 |
| 근거 | [LCSC C5122557](https://www.lcsc.com/product-detail/Audio-Power-OpAmps_Slkor-SLKORMICRO-Elec-PAM8403_C5122557.html) |

판단:

- 오디오 출력은 이미 PAM8403 계열로 검증했다.
- v1에서는 가격보다 불확실성 감소가 중요하므로 DIODES를 우선한다.
- `SPK-`는 GND가 아니다. bridge output이다.

결정:

`PAM8403DR-H C17337` v1 승인.

## USB ESD protection

### 추천: ST USBLC6-2SC6

| 항목 | 내용 |
|---|---|
| MPN | `USBLC6-2SC6` |
| LCSC | `C7519` |
| 제조사 | ST |
| 패키지 | SOT-23-6L |
| 용도 | USB D+/D- ESD 보호 |
| 장점 | USB 2.0 보호용으로 흔함 |
| 근거 | [LCSC C7519](https://www.lcsc.com/product-detail/_STMicroelectronics-USBLC6-2SC6_C7519.html) |

대안:

- Slkor `USBLC6-2SC6`, LCSC `C48971164`

판단:

- 없어도 동작은 가능하지만, 외부 USB를 자주 꽂고 뺄 v1 보드에서는 넣는 편이 낫다.
- 비용과 면적이 작고 리스크를 줄인다.

결정:

`USBLC6-2SC6 C7519` 승인.

## X1200 5V 입력 커넥터

### 후보: XH2.54 2P through-hole header

| 항목 | 내용 |
|---|---|
| MPN | `XY-XH2.54-2PZZ` |
| LCSC | `C53201001` |
| 형태 | XH 2.54mm 2P through-hole |
| 전류 정격 | 2A |
| 근거 | [LCSC C53201001](https://www.lcsc.com/product-detail/C53201001.html) |

판단:

- X1200의 5V OUT이 XH2.54 계열이라 맞추기 쉽다.
- through-hole이라 기계적으로 강하고 손납땜이 쉽다.
- 다만 JLC SMT assembly에서 자동 실장 대상이 아닐 수 있다. 손납땜 전제로 보면 괜찮다.
- 2A 정격이므로 보드 전체를 매우 큰 스피커 볼륨으로 밀어붙이는 설계에는 여유가 크지 않다. 현재 MVP 볼륨에서는 충분할 가능성이 높다.

승인:

전원 입력 커넥터는 XH2.54 2P through-hole로 간다.

## 헤드셋 마이크 커넥터

여기는 선택이 필요하다.

### 후보 A: JST-GH 5P

| 항목 | 내용 |
|---|---|
| Board header | JST `BM05B-GHS-TBT(LF)(SN)(N)` |
| LCSC | `C189891` |
| pitch | 1.25mm |
| 전류 정격 | 1A |
| 장점 | locking, 작고 안정적 |
| 단점 | 크림핑/케이블 제작 난이도 높음 |
| 근거 | [LCSC C189891](https://www.lcsc.com/product-detail/C189891.html) |

### 후보 B: XH2.54 5P

| 항목 | 내용 |
|---|---|
| Board header | `XY-XH2.54-5PZZ` |
| LCSC | `C53201004` |
| pitch | 2.54mm |
| 전류 정격 | 2A |
| 장점 | 큼, 손납땜 쉬움, 배선 확인 쉬움 |
| 단점 | 보드 면적 큼, 헤드셋 배선이 투박해짐 |
| 근거 | [LCSC C53201004](https://www.lcsc.com/product-detail/C53201004.html) |

JLCPCB 조립 대체 후보:

| 항목 | 내용 |
|---|---|
| Board header | Megastar `ZX-XH2.54-5PZZ` |
| JLCPCB | `C7429635` |
| pitch | 2.5mm 계열 XH2.54 호환 후보 |
| 조립 | JLCPCB page 기준 wave soldering 지원 |
| 근거 | [JLCPCB C7429635](https://jlcpcb.com/partdetail/ZX-XH2.54-5PZZ/C7429635) |

`C53201004`를 우선으로 두되, JLCPCB BOM/CPL 업로드 화면에서 조립 대상으로 바로 잡히지 않으면 `C7429635` 같은 wave soldering 지원 5P XH 커넥터로 바꾼다. 이때 footprint 치수와 pin 1 방향은 반드시 preview로 확인한다.

판단:

- v1 외부 보드이고 직접 배선을 많이 만질 가능성이 높으면 XH2.54가 작업 난이도는 낮다.
- 헤드셋 착용 상태에서 선이 움직이면 JST-GH가 더 안정적이다.
- JST-GH는 케이블/크림프 작업이 어려울 수 있으므로, JLC custom cable 또는 이미 만들어진 cable assembly를 같이 봐야 한다.

승인:

v1에서는 `XH2.54 5P`, v2에서는 `JST-GH 5P` 축소를 검토한다.

## 주문 전 확인 항목

아래는 "부품 선택이 안 됨"이 아니라, JLCPCB 주문/BOM 업로드 화면에서 실제 assembly 가능 여부를 다시 확인해야 하는 항목이다.

- through-hole XH2.54 2P/5P connector가 조립 포함 가능한지
- `TYPE-C-31-M-31 / C2760486` footprint와 BOM 매칭
- `ESP32-S3-MINI-1-N8 / C2913206` footprint와 BOM 매칭
- `PAM8403DR-H / C17337` assembly 가능 여부
- `RT0603BRD07453KL / C861412` 453k feedback resistor assembly 가능 여부
- `RC0603FR-07499KL / C131054` 499k PG pull-up resistor assembly 가능 여부
- test pad footprint는 JLC assembly 부품이 아니라 PCB footprint로 처리

아래 항목은 별도 문서에서 v1 기준을 정했다.

- TLV62569 buck converter용 inductor/input/output capacitor/feedback resistor
- PCM5102A 주변 capacitor
- 5V fuse/polyfuse
- 0.1uF/10uF/22R/100k 등 반복 수동소자 기본값
- PAM8403 입력 capacitor/gain 저항: `R_AMP_ATT_TOP 10k`, `R_AMP_ATT_BOTTOM DNP`, `C_INL 0.47uF`
- speaker connector 2P: XH2.54 2P, `SPK- NOT GND` 실크 필수

## 2026-08-09 1차 승인 결과

주요 부품은 v1 기준을 만족하는 것으로 1차 승인한다.

이 승인은 "회로도에 넣을 주요 IC/커넥터 후보 승인"에서 시작했지만, 현재는 buck converter 주변 inductor, feedback resistor, capacitor, fuse, PCM5102A/PAM8403/INMP441 주변 부품도 블록별 문서에서 v1 기준으로 정리되어 있다. 남은 일은 주로 주문 직전 JLCPCB BOM 매칭과 KiCad symbol/footprint pin 대조다. pin 대조 기준은 별도 문서 `custom-pcb-v1-symbol-footprint-pin-check-2026-08-09.md`로 정리한다.

| 항목 | 결정 |
|---|---|
| MCU | `ESP32-S3-MINI-1-N8 / C2913206` 승인 |
| 3.3V regulator | `TLV62569PDDCR / C398365` buck converter 승인 |
| USB-C | `TYPE-C-31-M-31 / C2760486` 승인 |
| DAC | `PCM5102APWR / C107671` 승인 |
| AMP | `PAM8403DR-H / C17337` 승인 |
| USB ESD | `USBLC6-2SC6 / C7519` 승인 |
| 5V input connector | XH2.54 2P through-hole 승인. JLC 조립 가능 여부는 BOM 단계에서 확인 |
| Mic connector | v1은 XH2.54 5P through-hole 승인. `C53201004` 우선, JLC 조립 시 `C7429635` 대체 가능. v2에서 JST-GH 축소 검토 |

## 1차 추천 결정안

```text
MCU:       ESP32-S3-MINI-1-N8 / C2913206
3V3:       TLV62569PDDCR / C398365
USB-C:     TYPE-C-31-M-31 / C2760486
DAC:       PCM5102APWR / C107671
AMP:       PAM8403DR-H / C17337
USB ESD:   USBLC6-2SC6 / C7519
5V input:  XH2.54 2P through-hole
Mic conn:  XH2.54 5P through-hole for v1
```

## 제작/조립 비용 예상

정확한 가격은 Gerber, BOM, CPL을 JLCPCB 견적 화면에 올려야 나온다. 현재 부품 구성과 v1 외부 보드 기준으로는 다음 정도로 예상한다.

가정:

- 2-layer 또는 4-layer FR-4
- 보드 크기 약 `40 mm x 60 mm`
- 한 면 SMT 조립
- PCB 5장 주문
- PCBA 2~5장 조립
- XH2.54 through-hole connector는 JLCPCB가 wave soldering/manual assembly로 받아주는 경우

예상 범위:

| 항목 | 예상 |
|---|---|
| PCB 제작 | 약 `$5~15` |
| JLCPCB economic PCBA setup + stencil | 약 `$9.5`부터 |
| SMT 조립비 | 납땜 joint 기준이라 소량에서는 매우 작음 |
| extended/basic feeder 비용 | 부품 분류에 따라 약 `$10~35` |
| 주요 부품비 | 보드당 약 `$8~12` |
| through-hole connector 수동 조립 | 가능할 경우 추가 `$3.5 + joint 비용` 수준 |
| 배송비 | 대략 `$15~35` |

따라서 v1 prototype 1회 주문은 대략 다음으로 잡는다.

```text
2장 조립: 약 $70~130
5장 조립: 약 $100~180
```

환율을 `1 USD = 1,450 KRW` 정도로 잡으면:

```text
2장 조립: 약 10만~19만 원
5장 조립: 약 15만~26만 원
```

관세/부가세, 빠른 배송 옵션, 부품 재고 변동, extended part 수에 따라 더 올라갈 수 있다.

## 커스텀 PCB가 오면 부품이 모두 붙어있는가

JLCPCB에서 `PCB Assembly`를 켜고, BOM/CPL에서 해당 부품을 선택하면 보드 위 SMD 부품은 납땜된 상태로 온다.

붙어올 가능성이 높은 것:

- ESP32-S3-MINI-1-N8
- TLV62569PDDCR
- PCM5102APWR
- PAM8403DR-H
- USBLC6-2SC6
- USB-C connector
- SMD resistor/capacitor/inductor/fuse

확인 필요:

- XH2.54 through-hole connector
- speaker connector
- 헤드셋 harness connector

JLCPCB FAQ 기준으로 through-hole connector도 wave soldering/manual assembly 대상이면 조립 가능하다. 하지만 BOM 매칭 화면에서 assembly 지원이 안 뜨면 보드에는 안 붙어오고, 따로 납땜해야 한다.

붙어오지 않는 것:

- INMP441 마이크 모듈 3개
- 헤드셋 내부 스피커
- 헤드셋 본체
- X1200 UPS
- Raspberry Pi
- 헤드셋 내부 배선/harness cable

즉, 커스텀 PCB는 "외부 오디오 보드"로 조립되어 올 수 있지만, 헤드셋 안에 들어가는 마이크/스피커/배선은 별도 조립 작업이 필요하다.
