# 2026-08-09 ESP32-S3-MINI USB/BOOT 주변 부품 검토

## 목적

TLV62569 전원부 다음으로 중요한 것은 ESP32-S3-MINI가 안정적으로 부팅되고, USB로 펌웨어 업로드와 데이터 송수신이 되는 것이다.

이 문서는 v1 커스텀 PCB에서 다음 기능을 보장하기 위한 주변 회로 기준이다.

- ESP32-S3-MINI-1-N8에 안정적인 3.3V 공급
- 수동 BOOT/RESET으로 펌웨어 업로드 가능
- USB-C를 통한 PC/Raspberry Pi 연결
- USB D+/D- ESD 보호
- bring-up 때 멀티미터/오실로스코프로 확인 가능한 test pad 확보

## 결론

ESP32-S3-MINI 주변 회로는 v1 기준으로 다음 구성으로 확정한다.

```text
+3V3
  -> ESP32-S3-MINI 3V3
  -> EN pull-up
  -> GPIO0 pull-up

USB-C
  -> CC1/CC2 5.1k pulldown
  -> USBLC6-2SC6 ESD
  -> 22R series resistor
  -> ESP32 GPIO19/GPIO20

BOOT/RESET
  -> GPIO0 button to GND
  -> EN button to GND
```

v1에서는 자동 다운로드 회로용 USB-UART chip을 넣지 않는다. ESP32-S3의 native USB로 업로드/로그/데이터 송수신을 한다.

공식 Espressif Hardware Design Guidelines 기준으로도 ESP32-S3는 USB Serial/JTAG controller를 내장하고, `GPIO19 = USB D-`, `GPIO20 = USB D+`로 사용할 수 있다. USB D+/D-에는 22Ω 또는 33Ω 수준의 series resistor 자리를 chip 가까이에 두는 것이 권장된다. v1은 현재 테스트한 USB 업로드/로그/데이터 경로를 native USB로 재현하는 목적이므로, 별도 USB-UART chip 없이 진행한다.

## 회로 연결

### 전원

```text
TLV62569 +3V3 -> ESP32-S3-MINI 3V3
GND            -> ESP32-S3-MINI GND
```

ESP32-S3-MINI 모듈에는 5V를 직접 넣지 않는다. 현재 개발보드는 USB 5V를 받아 보드 위 regulator가 3.3V로 낮춰주지만, 커스텀 PCB에서는 그 역할을 TLV62569 전원부가 한다.

ESP32-S3-MINI 가까이에 다음 decoupling capacitor를 둔다.

| Ref | 값 | 용도 |
|---|---:|---|
| `C_ESP_BULK` | 10uF | ESP32 순간 전류 완충 |
| `C_ESP_DEC` | 0.1uF | 고주파 decoupling |

### EN / CHIP_PU

```text
+3V3
  |
  R_EN 10k
  |
EN / CHIP_PU ---- SW_RESET ---- GND
        |
      C_EN 0.1uF
        |
       GND
```

판단:

- `EN/CHIP_PU`가 high이면 chip이 동작하고, low이면 reset된다.
- pull-up이 없으면 보드가 켜질 때 EN 상태가 떠서 부팅이 불안정할 수 있다.
- `C_EN`은 전원 인가 순간의 튐을 줄이고, 전원 rail이 안정된 뒤 ESP32가 켜지도록 돕는다.

### GPIO0 / BOOT

```text
+3V3
  |
  R_BOOT 10k
  |
GPIO0 ---- SW_BOOT ---- GND
```

사용 방법:

```text
일반 부팅: BOOT 버튼 놓고 RESET
다운로드 모드: BOOT 누른 상태에서 RESET
```

주의:

- GPIO0에는 high-value capacitor를 붙이지 않는다.
- GPIO0은 BOOT 전용으로 두고 오디오 신호에는 쓰지 않는다.

### GPIO46

```text
GPIO46 ---- R_GPIO46_PD 10k ---- GND
GPIO46 ---- TP_GPIO46
```

판단:

- GPIO46은 ESP32-S3 strapping pin이다.
- download boot 조건에서 GPIO46은 low가 필요하다.
- v1에서는 GPIO46을 오디오에 쓰지 않고, 10k pulldown으로 기본값을 고정하는 쪽을 추천한다.

## USB-C 연결

USB-C는 v1에서 전원 주입용이 아니라 데이터/업로드/디버그용이다. 보드 주전원은 X1200 UPS 5V OUT에서 들어온다.

```text
USB-C D-  -> USBLC6-2SC6 -> R_USB_DM 22R -> ESP32 GPIO19
USB-C D+  -> USBLC6-2SC6 -> R_USB_DP 22R -> ESP32 GPIO20
USB-C CC1 -> R_CC1 5.1k -> GND
USB-C CC2 -> R_CC2 5.1k -> GND
USB-C GND -> board GND
USB-C VBUS -> TP_USB_VBUS only
```

`USB VBUS`를 보드 `+5V` rail에 직접 연결하지 않는다. X1200 UPS 5V OUT과 PC/Raspberry Pi USB 5V가 서로 밀어 넣는 구조가 될 수 있기 때문이다.

v1에서는 `TP_USB_VBUS`만 두고, 필요하면 다음 revision에서 VBUS 감지 회로를 추가한다.

## USB layout 기준

USB full-speed라도 배치는 깔끔하게 해야 한다.

- D+/D-는 differential pair로 같이 간다.
- 길이를 최대한 맞춘다.
- 기준 GND plane이 끊기지 않게 한다.
- USB connector, ESD diode, series resistor, ESP32 순서로 짧게 둔다.
- D+/D-에 GND capacitor footprint는 둘 수 있지만 v1 기본값은 DNP로 둔다.

## 추천 주변 부품

### pull-up / pull-down 10k

| 용도 | 추천 |
|---|---|
| `R_EN` | YAGEO `RC0603FR-0710KL`, JLCPCB `C98220`, 10kΩ 0603 1% |
| `R_BOOT` | YAGEO `RC0603FR-0710KL`, JLCPCB `C98220`, 10kΩ 0603 1% |
| `R_GPIO46_PD` | YAGEO `RC0603FR-0710KL`, JLCPCB `C98220`, 10kΩ 0603 1% |

이전에 후보로 둔 `C25804` 10k도 값 자체는 맞지만, JLCPCB/LCSC 화면에서 재고 표시가 엇갈릴 수 있어 v1 BOM에는 `C98220`을 우선 후보로 둔다.

### USB CC 5.1k

| 용도 | 추천 |
|---|---|
| `R_CC1` | YAGEO `RC0603FR-075K1L`, LCSC `C105580`, 5.1kΩ 0603 1% |
| `R_CC2` | YAGEO `RC0603FR-075K1L`, LCSC `C105580`, 5.1kΩ 0603 1% |

`TYPE-C-31-M-31`은 USB-C receptacle이므로 CC1/CC2 각각에 5.1k pulldown을 넣어야 host가 이 보드를 USB device로 인식한다.

이전에 후보로 둔 `C23186`도 값 자체는 맞지만, 현재 확인 화면에서 stock 표시가 엇갈리므로 `C105580`을 우선 후보로 둔다.

### USB D+/D- series resistor

| 용도 | 추천 |
|---|---|
| `R_USB_DM` | FH `RS-03K22R0FT`, LCSC `C174301`, 22Ω 0603 1% |
| `R_USB_DP` | FH `RS-03K22R0FT`, LCSC `C174301`, 22Ω 0603 1% |

이전에 후보로 둔 `C23345`도 값 자체는 맞지만, 현재 확인 화면에서 stock 표시가 엇갈리므로 `C174301`을 우선 후보로 둔다.

### 0.1uF capacitor

| 용도 | 추천 |
|---|---|
| `C_EN` | YAGEO `CC0603KRX7R9BB104`, JLCPCB/LCSC `C14663`, 100nF 50V X7R 0603 |
| `C_ESP_DEC` | YAGEO `CC0603KRX7R9BB104`, JLCPCB/LCSC `C14663`, 100nF 50V X7R 0603 |

### ESP32 bulk capacitor

| 용도 | 추천 |
|---|---|
| `C_ESP_BULK` | 10uF, 10V 이상, X5R/X7R, 0603 또는 0805 |

TLV62569 문서에서 이미 `10uF 25V 0805 C15850`을 입력 capacitor로 추천했지만, ESP32 근처 decoupling용 10uF는 JLCPCB BOM 단계에서 재고가 안정적인 10uF 10V 이상 MLCC로 최종 매칭한다.

### BOOT / RESET 버튼

| 용도 | 추천 |
|---|---|
| `SW_BOOT` | XKB `TS-1187A-B-A-B`, JLCPCB `C318884`, SMD tactile switch |
| `SW_RESET` | XKB `TS-1187A-B-A-B`, JLCPCB `C318884`, SMD tactile switch |

## test pad

v1 보드는 실패 원인 추적이 중요하므로 다음 test pad를 둔다.

```text
TP_3V3
TP_GND
TP_EN
TP_GPIO0
TP_GPIO46
TP_USB_D_P
TP_USB_D_N
TP_USB_VBUS
```

## v1에서 제외

- USB-UART chip
- 자동 BOOT/RESET transistor 회로
- USB VBUS로 보드 전원을 직접 공급하는 회로
- GPIO45/GPIO46을 오디오 신호로 재사용하는 설계
- USB D+/D-에 기본 장착되는 capacitor

## v1 승인 부품

ESP32-S3-MINI USB/BOOT 주변부는 다음으로 확정한다.

```text
R_EN:          RC0603FR-0710KL / C98220 / 10k
R_BOOT:        RC0603FR-0710KL / C98220 / 10k
R_GPIO46_PD:   RC0603FR-0710KL / C98220 / 10k
C_EN:          CC0603KRX7R9BB104 / C14663 / 0.1uF
C_ESP_DEC:     CC0603KRX7R9BB104 / C14663 / 0.1uF
C_ESP_BULK:    10uF 10V+ X5R/X7R, JLCPCB BOM 단계에서 최종 매칭
R_CC1:         RC0603FR-075K1L / C105580 / 5.1k
R_CC2:         RC0603FR-075K1L / C105580 / 5.1k
R_USB_DM:      RS-03K22R0FT / C174301 / 22R
R_USB_DP:      RS-03K22R0FT / C174301 / 22R
SW_BOOT:       TS-1187A-B-A-B / C318884
SW_RESET:      TS-1187A-B-A-B / C318884
D_USB_ESD:     USBLC6-2SC6 / C7519
```

## 남은 확인

- ESP32-S3-MINI-1-N8 symbol/footprint에서 `GPIO19 = USB D-`, `GPIO20 = USB D+`가 맞게 연결되는지 확인
- `TYPE-C-31-M-31` footprint에서 A6/B6, A7/B7, CC1, CC2가 의도대로 net에 묶였는지 확인
- JLCPCB BOM 업로드 화면에서 위 C 번호들이 실제 assembly 가능으로 뜨는지 확인
- USB connector shield를 GND에 직접 또는 stitching capacitor/저항으로 연결할지 layout 단계에서 결정

## 참고 자료

- Espressif ESP32-S3 Hardware Design Guidelines, Schematic Checklist: https://documentation.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html
- Espressif ESP32-S3 Hardware Design Guidelines, PCB Layout Design: https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html
- ESP-IDF ESP32-S3 GPIO reference: https://docs.espressif.com/projects/esp-idf/en/release-v5.0/esp32s3/api-reference/peripherals/gpio.html
- LCSC/JLCPCB `TYPE-C-31-M-31 C2760486`: https://www.lcsc.com/product-image/C2760486.html
- JLCPCB `RC0603FR-0710KL C98220`: https://jlcpcb.com/partdetail/C98220
- LCSC `RC0603FR-075K1L C105580`: https://www.lcsc.com/product-detail/Chip-Resistor-Surface-Mount_YAGEO-RC0603FR-075K1L_C105580.html
- LCSC `RS-03K22R0FT C174301`: https://www.lcsc.com/category/1199.html?brand=63
- JLCPCB `CC0603KRX7R9BB104 C14663`: https://jlcpcb.com/partdetail/C14663
- JLCPCB `TS-1187A-B-A-B C318884`: https://jlcpcb.com/partdetail/XKBConnectivity-TS1187ABAB/C318884
