# 2026-08-09 커스텀 PCB v1 symbol/footprint pin 대조표

## 목적

이 문서는 KiCad 회로도 작성 직전에 symbol pin, footprint pad, BOM 부품이 서로 맞는지 확인하기 위한 대조표다.

부품 선정 문서가 "무엇을 쓸지"를 정했다면, 이 문서는 "그 부품을 회로도에 잘못 꽂지 않았는지"를 확인한다.

v1에서 가장 위험한 실수는 다음이다.

- ESP32-S3-MINI module pad 번호를 ESP32 chip GPIO 번호처럼 착각
- USB D+ / D- 뒤바뀜
- USBLC6-2SC6 I/O pair를 한쪽만 연결
- TLV62569PDDCR의 SOT23-6 pin 방향 착각
- PCM5102APWR TSSOP-20 pin 번호 착각
- PAM8403DR-H `SPK-`를 GND로 착각
- XH2.54 connector pin 1 방향 뒤집힘

## 결론

아래 표를 기준으로 KiCad symbol/footprint를 대조한다.

```text
회로도 작성: 가능
PCB layout 시작: symbol-footprint association 확인 후 가능
JLCPCB 주문: BOM/CPL 업로드 화면에서 footprint, rotation, assembly 가능 여부 확인 후 가능
```

이 문서는 제작 주문의 최종 승인서가 아니다. KiCad에서 실제 symbol을 놓고, footprint를 지정하고, ERC/DRC/BOM/CPL을 확인할 때 다시 체크해야 한다.

## 대조 원칙

1. 부품 이름이 같아도 package suffix가 다르면 pin 번호가 다를 수 있다.
2. symbol의 pin name만 믿지 말고, pin number와 footprint pad number를 같이 본다.
3. top view / bottom view / mating face view를 섞어 보지 않는다.
4. USB-C, XH connector는 전기 pin보다 물리 방향이 더 위험하다.
5. optional/DNP 부품도 footprint와 net 이름을 정리해 둔다.

## ESP32-S3-MINI-1-N8

기준 부품:

```text
ESP32-S3-MINI-1-N8
LCSC/JLC 후보: C2913206
Package: ESP32-S3-MINI-1 module, 65 pins
```

v1에서 쓰는 module pad만 대조한다.

| Module pad/name | v1 net | 회로도 처리 |
|---|---|---|
| `3V3` pad 3 | `+3V3` | TLV62569 출력, 5V 직접 연결 금지 |
| `GND` pads 1, 2, 42, 43, 46-65 | `GND` | 모두 GND plane 연결 |
| `IO0` pad 4 | `GPIO0_BOOT` | 10k pull-up, BOOT switch to GND |
| `IO4` pad 8 | `AMB_BCLK` | `R_AMB_BCLK 22R` 앞 ESP32 side |
| `IO5` pad 9 | `AMB_WS` | `R_AMB_WS 22R` 앞 ESP32 side |
| `IO6` pad 10 | `AMB_SD` | `R_AMB_SD_LINK 0R` 거쳐 입력 |
| `IO7` pad 11 | `AUD_BCLK` | `R_AUD_BCLK 22R` 앞 ESP32 side |
| `IO8` pad 12 | `AUD_WS` | `R_AUD_WS 22R` 앞 ESP32 side |
| `IO9` pad 13 | `VOICE_SD` | `R_VOICE_SD_LINK 0R` 거쳐 입력 |
| `IO10` pad 14 | `SPK_DOUT` | `R_DAC_DIN 22R` 거쳐 PCM5102A `DIN` |
| `IO19` pad 23 | `USB_D_N` | USB D- |
| `IO20` pad 24 | `USB_D_P` | USB D+ |
| `IO45` pad 41 | `GPIO45_STRAP` | v1 오디오에 사용하지 않음 |
| `IO46` pad 44 | `GPIO46_STRAP` | 10k pulldown 권장, v1 오디오에 사용하지 않음 |
| `EN` pad 45 | `ESP_EN` | 10k pull-up, RESET switch to GND, floating 금지 |

검수:

- [ ] KiCad symbol이 ESP32-S3-MINI-1 module symbol인지 확인한다. ESP32-S3 bare chip symbol을 쓰지 않는다.
- [ ] `GPIO19 = USB D-`, `GPIO20 = USB D+`가 뒤집히지 않았는지 확인한다.
- [ ] `EN`은 floating이 아니고 pull-up/reset 회로가 있다.
- [ ] `GPIO0`은 boot switch가 있고 기본 high다.
- [ ] antenna keepout을 footprint와 PCB edge에서 확인한다.

## TLV62569PDDCR

기준 부품:

```text
TLV62569PDDCR
LCSC/JLC 후보: C398365
Package: DDC, SOT23-6 / SOT-23-THIN-6
```

`PDDCR`은 power-good pin이 있는 6핀 DDC package 기준으로 본다.

| Pin | Name | v1 net | 회로도 처리 |
|---:|---|---|---|
| 1 | `EN` | `REG_EN` | `R_EN 100k -> +5V` |
| 2 | `GND` | `GND` | GND plane |
| 3 | `SW` | `REG_SW` | `L1 2.2uH`로 연결, 민감/고속 node |
| 4 | `VIN` | `+5V_FUSED` | input capacitor 가까이 |
| 5 | `PG` | `REG_PG` | `R_PG 499k -> +3V3`, `TP_REG_PG`; 미사용 시 floating 가능하지만 v1은 test용 사용 |
| 6 | `FB` | `REG_FB` | feedback divider 중간점 |

검수:

- [ ] `SW`와 `VIN`을 바꾸지 않는다.
- [ ] `FB`가 `+3V3`에 직접 붙지 않고 divider 중간점에 간다.
- [ ] `PG` pull-up은 5.5V보다 높은 전압에 연결하지 않는다.
- [ ] `VIN capacitor`, `SW-L1`, `output capacitor`, `FB divider`가 layout에서 TLV62569 가까이에 있다.

## USB-C TYPE-C-31-M-31

기준 부품:

```text
TYPE-C-31-M-31
LCSC/JLC 후보: C2760486
Package: USB-C receptacle, 16P, right-angle SMD
```

USB-C connector는 footprint마다 pad naming이 다를 수 있다. 따라서 아래는 v1의 의도 net 기준이다.

| USB-C function | v1 net | 회로도 처리 |
|---|---|---|
| `D+` pins `A6`, `B6` | `USB_CONN_D_P` | A6/B6를 같은 net으로 묶음 |
| `D-` pins `A7`, `B7` | `USB_CONN_D_N` | A7/B7를 같은 net으로 묶음 |
| `CC1` | `USB_CC1` | 5.1k to GND |
| `CC2` | `USB_CC2` | 5.1k to GND |
| `VBUS` pins | `USB_VBUS_SENSE` | 보드 `+5V`와 직결하지 않음, test pad only |
| `GND` / shell | `GND` | GND, shield 처리 footprint 확인 |

검수:

- [ ] `A6/B6`가 D+로 묶였는지 확인한다.
- [ ] `A7/B7`가 D-로 묶였는지 확인한다.
- [ ] `CC1`, `CC2` 각각 5.1k pulldown이 있다.
- [ ] USB `VBUS`가 X1200 `+5V` rail과 직결되지 않았다.
- [ ] C2760486 footprint의 pad number와 symbol pin name을 실제 LCSC/JLC footprint에서 확인한다.
- [ ] right-angle connector의 삽입 방향이 PCB 외곽과 맞는다.

## USBLC6-2SC6

기준 부품:

```text
USBLC6-2SC6
LCSC/JLC 후보: C7519
Package: SOT23-6L
```

ST datasheet 기준 SOT23-6L functional pin은 다음이다.

| Pin | Name | v1 net 후보 | 회로도 처리 |
|---:|---|---|---|
| 1 | `I/O1` | `USB_CONN_D_P` | connector side 또는 ESP32 side 중 한쪽 |
| 6 | `I/O1` | `USB_ESD_D_P` | pin 1과 같은 보호 channel의 반대쪽, `R_USB_DP 22R`로 ESP32 `USB_D_P`에 연결 |
| 2 | `GND` | `GND` | GND |
| 3 | `I/O2` | `USB_CONN_D_N` | connector side 또는 ESP32 side 중 한쪽 |
| 4 | `I/O2` | `USB_ESD_D_N` | pin 3과 같은 보호 channel의 반대쪽, `R_USB_DM 22R`로 ESP32 `USB_D_N`에 연결 |
| 5 | `VBUS` | `USB_VBUS_SENSE` | VBUS/reference, 100nF to GND option 검토 |

위 표에서는 `I/O1 = D+`, `I/O2 = D-`로 잡았다. 반대로 잡아도 동작 원리는 같지만, 한 번 정하면 회로도/PCB/문서에서 끝까지 같은 기준을 유지한다.

검수:

- [ ] pin 1과 pin 6은 같은 USB line의 양쪽이다.
- [ ] pin 3과 pin 4는 다른 USB line의 양쪽이다.
- [ ] `D+`와 `D-`가 USBLC6과 22R series resistor를 지난 뒤 ESP32 `GPIO20/GPIO19`로 각각 간다.
- [ ] `GND` pin은 짧게 GND plane에 연결한다.
- [ ] USBLC6은 USB-C connector 가까이에 둔다.

## PCM5102APWR

기준 부품:

```text
PCM5102APWR
LCSC/JLC 후보: C107671
Package: PW, TSSOP-20
```

TI datasheet 기준 TSSOP-20 pinout이다.

| Pin | Name | v1 net | 회로도 처리 |
|---:|---|---|---|
| 1 | `CPVDD` | `+3V3_DAC` | 3.3V, decoupling |
| 2 | `CAPP` | `DAC_CAPP` | charge pump capacitor |
| 3 | `CPGND` | `GND` | charge pump ground |
| 4 | `CAPM` | `DAC_CAPM` | charge pump capacitor |
| 5 | `VNEG` | `DAC_VNEG` | capacitor to GND |
| 6 | `OUTL` | `DAC_OUTL` | `R_OUTL 470R` 후 PAM8403 input path |
| 7 | `OUTR` | `DAC_OUTR` | optional test/RC, v1 출력 미사용 |
| 8 | `AVDD` | `+3V3_DAC` | 3.3V, decoupling |
| 9 | `AGND` | `GND` | analog ground |
| 10 | `DEMP` | `DAC_DEMP` | low = off, v1 GND/pulldown |
| 11 | `FLT` | `DAC_FLT` | low = normal latency, v1 GND/pulldown |
| 12 | `SCK` | `DAC_SCK` | 3-wire I2S용 GND |
| 13 | `BCK` | `AUD_BCLK` | ESP32 GPIO7 clock net |
| 14 | `DIN` | `SPK_DOUT` | ESP32 GPIO10 data |
| 15 | `LRCK` | `AUD_WS` | ESP32 GPIO8 word clock |
| 16 | `FMT` | `DAC_FMT` | low = I2S, v1 GND/pulldown |
| 17 | `XSMT` | `DAC_XSMT` | high = unmute, v1 pull-up to +3V3 |
| 18 | `LDOO` | `DAC_LDOO` | capacitor to GND |
| 19 | `DGND` | `GND` | digital ground |
| 20 | `DVDD` | `+3V3_DAC` | 3.3V, decoupling |

검수:

- [ ] `SCK`가 floating이 아니라 GND로 처리되어 있다.
- [ ] `BCK`, `LRCK`, `DIN` 순서를 바꾸지 않는다.
- [ ] `XSMT`가 high로 올라가 있어 mute가 풀린다.
- [ ] `CAPP/CAPM`, `VNEG`, `LDOO` capacitor가 빠지지 않았다.
- [ ] `OUTL`만 PAM8403으로 가고, `OUTR`은 no-connect가 아니라 optional test/RC로 정리한다.

## PAM8403DR-H

기준 부품:

```text
PAM8403DR-H
LCSC/JLC 후보: C17337
Package: SOIC-16 / SOP-16
회로도 기준: PAM8403H / PAM8403DR-H pinout
```

주의: 일반 `PAM8403` 데이터시트와 `PAM8403H / PAM8403DR-H` 데이터시트가 검색 결과에서 섞이며, left output pin 번호가 서로 다르게 보일 수 있다. v1은 `C17337 / PAM8403DR-H`를 쓰므로 Diodes 공식 `PAM8403H` PDF 기준으로 대조한다.

| Pin | Name | v1 net | 회로도 처리 |
|---:|---|---|---|
| 1 | `-OUT_L` | `SPK_MINUS` | speaker connector pin 2, GND 아님 |
| 2 | `PGND` | `GND` | power ground |
| 3 | `+OUT_L` | `SPK_PLUS` | speaker connector pin 1 |
| 4 | `PVDD` | `+5V` | amp power |
| 5 | `MUTE` | `AMP_MUTE` | 100k pull-up to +5V, test pad |
| 6 | `VDD` | `+5V` | amp supply |
| 7 | `INL` | `AMP_INL` | `C_INL` 뒤 입력 |
| 8 | `VREF` | `AMP_VREF` | 1uF to GND |
| 9 | `NC` | NC | no-connect flag |
| 10 | `INR` | `AMP_INR_UNUSED` | 0.47uF to GND |
| 11 | `GND` | `GND` | ground |
| 12 | `SHDN` | `AMP_SHDN` | 100k pull-up to +5V, test pad |
| 13 | `PVDD` | `+5V` | amp power |
| 14 | `+OUT_R` | NC | no-connect flag |
| 15 | `PGND` | `GND` | power ground |
| 16 | `-OUT_R` | NC | no-connect flag |

검수:

- [ ] `SPK_MINUS`는 GND가 아니다.
- [ ] pin 1 `-OUT_L`, pin 3 `+OUT_L`가 speaker connector에 정확히 간다.
- [ ] `MUTE`, `SHDN`은 active low이므로 v1에서 pull-up으로 켜둔다.
- [ ] `PVDD` pin 4와 pin 13을 모두 +5V에 연결한다.
- [ ] 미사용 right output은 GND에 묶지 않는다.

## INMP441 module connectors

v1에서는 raw INMP441 IC를 PCB에 직접 올리지 않는다. 헤드셋 내부 INMP441 module 3개를 외부 PCB의 XH2.54 5P connector로 연결한다.

| Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 |
|---|---|---|---|---|---|
| `J_AMB_L` | `+3V3_MIC` | `GND` | `AMB_BCLK` | `AMB_WS` | `AMB_SD` |
| `J_AMB_R` | `+3V3_MIC` | `GND` | `AMB_BCLK` | `AMB_WS` | `AMB_SD` |
| `J_VOICE` | `+3V3_MIC` | `GND` | `AUD_BCLK` | `AUD_WS` | `VOICE_SD` |

마이크 쪽 고정:

| Module | `SEL/LR` 처리 |
|---|---|
| ambient L | GND |
| ambient R | +3V3 |
| voice | GND |

검수:

- [ ] `SEL/LR` pin은 PCB까지 오지 않는다.
- [ ] 각 5P connector의 pin 1 방향이 실크와 footprint에서 일치한다.
- [ ] `J_AMB_L`, `J_AMB_R`, `J_VOICE`는 모두 같은 pin 순서다.
- [ ] `AMB_SD`와 `VOICE_SD`에는 100k pulldown이 있다.
- [ ] `+3V3_MIC`는 별도 regulator가 아니라 `+3V3`에서 분기한 net이다.

## XH2.54 2P connectors

v1에서는 2P connector를 전원 입력과 스피커 출력에 쓴다. 둘은 pin 의미가 완전히 다르므로 실크를 크게 둔다.

### `J_PWR_IN`

| Pin | Net |
|---:|---|
| 1 | `+5V_IN` |
| 2 | `GND` |

검수:

- [ ] X1200 UPS 5V OUT 하네스의 +5V/GND와 방향이 맞는다.
- [ ] pin 1 marker가 보드 실크에 크다.

### `J_SPK`

| Pin | Net |
|---:|---|
| 1 | `SPK_PLUS` |
| 2 | `SPK_MINUS` |

검수:

- [ ] `SPK_MINUS`는 GND가 아니다.
- [ ] `J_PWR_IN`과 혼동되지 않도록 위치와 실크를 분리한다.

## KiCad symbol-footprint 체크리스트

회로도 작성 후 layout 전에 다음을 체크한다.

- [ ] 모든 주요 IC의 MPN과 package suffix가 문서와 같다.
- [ ] `ESP32-S3-MINI-1-N8`는 module footprint이고 bare chip footprint가 아니다.
- [ ] `TLV62569PDDCR`는 SOT23-6 `DDC` footprint다.
- [ ] `PCM5102APWR`는 TSSOP-20 `PW` footprint다.
- [ ] `PAM8403DR-H`는 SOIC-16/SOP-16 footprint pinout이 문서와 맞다.
- [ ] `USBLC6-2SC6`는 SOT23-6L footprint다.
- [ ] `TYPE-C-31-M-31`는 16P right-angle SMD footprint다.
- [ ] XH2.54 2P/5P는 pin 1 방향이 실크와 맞다.
- [ ] no-connect pin에는 ERC용 no-connect flag를 둔다.
- [ ] DNP 부품은 BOM에서 제외되도록 속성을 정리한다.

## 주문 전 다시 확인할 항목

- JLCPCB BOM 업로드 화면에서 `C2913206`, `C398365`, `C2760486`, `C107671`, `C17337`, `C7519`, `C53201004`가 실제 조립 가능 상태인지 확인한다. `C53201004`가 조립 대상으로 잡히지 않으면 `C7429635` 같은 wave soldering 지원 XH2.54 5P 대체 후보를 확인한다.
- through-hole XH connector는 JLCPCB SMT assembly에 자동 포함되지 않을 수 있다. manual/wave soldering 또는 직접 납땜 가능성을 열어둔다.
- USB-C connector는 footprint/rotation이 틀리면 물리적으로 꽂히지 않으므로 CPL preview를 반드시 본다.
- ESP32-S3-MINI antenna keepout과 USB-C/PAM8403/speaker trace가 간섭하지 않는지 layout에서 본다.

## 참고 자료

- Espressif `ESP32-S3-MINI-1 & ESP32-S3-MINI-1U Datasheet`: https://documentation.espressif.com/esp32-s3-mini-1_mini-1u_datasheet_en.html
- TI `TLV62569` datasheet: https://www.ti.com/lit/ds/symlink/tlv62569.pdf
- LCSC `TYPE-C-31-M-31 C2760486`: https://www.lcsc.com/product-detail/C2760486.html
- TI `PCM5102A` datasheet: https://www.ti.com/lit/ds/symlink/pcm5102a.pdf
- Diodes `PAM8403H` product page: https://www.diodes.com/part/view/PAM8403H
- Diodes `PAM8403H` official PDF: https://www.diodes.com/datasheet/download/PAM8403H.pdf
- ST `USBLC6-2` product page: https://www.st.com/en/protections-and-emi-filters/usblc6-2.html
- ST `USBLC6-2` datasheet: https://www.st.com/resource/en/datasheet/usblc6-2.pdf
- LCSC `XY-XH2.54-5PZZ C53201004`: https://www.lcsc.com/product-detail/C53201004.html
- JLCPCB `ZX-XH2.54-5PZZ C7429635`: https://jlcpcb.com/partdetail/ZX-XH2.54-5PZZ/C7429635
