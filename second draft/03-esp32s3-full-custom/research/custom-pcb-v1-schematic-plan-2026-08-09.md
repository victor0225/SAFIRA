# 2026-08-09 커스텀 PCB v1 회로도 작성 계획

## 목적

이 문서는 KiCad 회로도 초안을 만들기 위한 연결 기준이다.

v1 목표는 다음 기능 검증이다.

- INMP441 3개 입력
- USB로 PC/Raspberry Pi에 오디오 전달
- USB로 받은 오디오를 PCM5102A/PAM8403을 통해 스피커 출력
- X1200 UPS 5V OUT으로 외부 커스텀 PCB 구동

부품 후보와 승인 상태는 [2026-08-09 커스텀 PCB v1 부품 후보](custom-pcb-v1-parts-candidates-2026-08-09.md)를 따른다.

3.3V buck converter 회로는 [2026-08-09 TLV62569 3.3V 전원부 주변 부품 검토](custom-pcb-v1-tlv62569-power-rail-2026-08-09.md)를 따른다.

ESP32-S3-MINI의 USB/BOOT/RESET 주변 회로는 [2026-08-09 ESP32-S3-MINI USB/BOOT 주변 부품 검토](custom-pcb-v1-esp32-usb-boot-2026-08-09.md)를 따른다.

PCM5102A DAC 주변 회로는 [2026-08-09 PCM5102A DAC 주변 부품 검토](custom-pcb-v1-pcm5102a-dac-2026-08-09.md)를 따른다.

PAM8403 amp 주변 회로는 [2026-08-09 PAM8403 amp 주변 부품 검토](custom-pcb-v1-pam8403-amp-2026-08-09.md)를 따른다.

`PAM8403DR-H`는 검색 결과에 `PAM8403` 일반 자료와 `PAM8403H` 자료가 섞여 나오므로, KiCad symbol/footprint는 반드시 `PAM8403H / PAM8403DR-H` SOIC-16 pinout으로 대조한다.

INMP441 3마이크/헤드셋 커넥터 주변 회로는 [2026-08-09 INMP441 3마이크/헤드셋 커넥터 주변 회로 검토](custom-pcb-v1-inmp441-headset-connectors-2026-08-09.md)를 따른다.

회로도 작성 직전 점검은 [2026-08-09 커스텀 PCB v1 회로도 전 점검](custom-pcb-v1-pre-schematic-audit-2026-08-09.md)을 따른다.

주요 IC/커넥터의 symbol pin, footprint pad, package suffix 대조는 [2026-08-09 커스텀 PCB v1 symbol/footprint pin 대조표](custom-pcb-v1-symbol-footprint-pin-check-2026-08-09.md)를 따른다.

## 전체 구조

```text
X1200 UPS 5V OUT
  -> J_PWR_IN
  -> FUSE
  -> +5V rail
       ├─ PAM8403
       └─ 3V3_REG
            ├─ ESP32-S3-MINI-1-N8
            ├─ INMP441 3개
            └─ PCM5102A

Raspberry Pi / PC USB
  -> USB-C connector
  -> ESP32-S3 native USB

Headset harness
  -> INMP441 ambient L
  -> INMP441 ambient R
  -> INMP441 voice
  -> speaker
```

## 회로도 페이지 구성

KiCad에서는 다음 페이지로 나누는 것을 권장한다.

1. `Power`
2. `ESP32-S3`
3. `USB`
4. `I2S Microphones`
5. `DAC and Amplifier`
6. `Connectors and Test Pads`

## 전원 회로

### 입력

| Ref | 부품 | 연결 |
|---|---|---|
| `J_PWR_IN` | XH2.54-2P 또는 동급 2핀 커넥터 | X1200 UPS 5V OUT 입력 |
| `F1` | fuse 또는 polyfuse | `J_PWR_IN.5V`와 `+5V` 사이 |
| `JP_I_MEAS` | 0R resistor 또는 solder jumper | 전류 측정용 optional |
| `C5V_BULK` | 220uF~470uF | `+5V`와 `GND` 사이 |
| `C5V_DEC` | 0.1uF | `+5V`와 `GND` 사이 |

```text
J_PWR_IN pin 1 -> F1 -> JP_I_MEAS -> +5V
J_PWR_IN pin 2 -> GND
```

커넥터 실크에는 반드시 `5V`, `GND`를 표기한다.

### 3.3V regulator

| Ref | 부품 | 연결 |
|---|---|---|
| `U_REG_3V3` | 3.3V 1A급 regulator | `+5V`를 `+3V3`로 변환 |
| `C_REG_IN` | regulator 입력 capacitor | 데이터시트 기준 |
| `C_REG_OUT` | regulator 출력 capacitor | 데이터시트 기준 |
| `TP_5V` | test pad | `+5V` |
| `TP_3V3` | test pad | `+3V3` |
| `TP_GND` | test pad | `GND` |

```text
+5V  -> U_REG_3V3 VIN
GND  -> U_REG_3V3 GND
+3V3 <- U_REG_3V3 VOUT
```

ESP32-S3-MINI-1-N8에는 5V를 직접 넣지 않는다. 반드시 `+3V3`만 공급한다.

## ESP32-S3-MINI-1-N8 회로

### 전원과 부팅

| ESP32-S3-MINI net | 연결 |
|---|---|
| `3V3` | `+3V3` |
| `GND` | `GND` |
| `EN` / `CHIP_PU` | 10k pull-up to `+3V3`, RESET 버튼으로 GND |
| `GPIO0` | 10k pull-up to `+3V3`, BOOT 버튼으로 GND |

```text
+3V3
  |
  10k
  |
EN / CHIP_PU ---- SW_RESET ---- GND
```

```text
+3V3
  |
  10k
  |
GPIO0 ---- SW_BOOT ---- GND
```

### 사용 GPIO

| 기능 | ESP32 GPIO | Net name | 방향 |
|---|---:|---|---|
| 주변음 I2S BCLK | GPIO4 | `AMB_BCLK` | ESP32 -> mic |
| 주변음 I2S WS/LRCLK | GPIO5 | `AMB_WS` | ESP32 -> mic |
| 주변음 I2S data | GPIO6 | `AMB_SD` | mic -> ESP32 |
| 사용자/출력 I2S BCLK | GPIO7 | `AUD_BCLK` | ESP32 -> mic/DAC |
| 사용자/출력 I2S WS/LRCLK | GPIO8 | `AUD_WS` | ESP32 -> mic/DAC |
| 사용자 음성 I2S data | GPIO9 | `VOICE_SD` | mic -> ESP32 |
| 스피커 I2S data | GPIO10 | `SPK_DOUT` | ESP32 -> DAC |
| USB D- | GPIO19 | `USB_D_N` | USB |
| USB D+ | GPIO20 | `USB_D_P` | USB |

### 사용하지 않을 pin 원칙

- `GPIO0`은 BOOT 외 용도로 쓰지 않는다.
- `GPIO45`, `GPIO46`은 오디오 신호에 쓰지 않는다.
- `GPIO3`은 v1 주요 오디오 신호에서 제외한다.
- 안테나 주변 keepout 영역을 둔다.

## USB-C 회로

| USB-C net | 연결 |
|---|---|
| `USB_D_N` | 22R series resistor 거쳐 ESP32 GPIO19 |
| `USB_D_P` | 22R series resistor 거쳐 ESP32 GPIO20 |
| `CC1` | 5.1k to GND |
| `CC2` | 5.1k to GND |
| `GND` | board GND |
| `VBUS` | 보드 5V rail에 직접 연결하지 않음 |

```text
USB-C D- -> 22R -> ESP32 GPIO19
USB-C D+ -> 22R -> ESP32 GPIO20
USB-C CC1 -> 5.1k -> GND
USB-C CC2 -> 5.1k -> GND
```

USB-C는 기본적으로 데이터, 업로드, 디버그용이다.

X1200 UPS 5V OUT이 보드 주전원이므로 USB VBUS와 `+5V`를 직결하지 않는다. 필요하면 VBUS 감지용 test pad만 둔다.

## INMP441 마이크 입력

### 주변음 L/R 공통 I2S bus

```text
ESP32 GPIO4 -> R_AMB_BCLK 22R -> AMB_BCLK -> ambient L SCK + ambient R SCK
ESP32 GPIO5 -> R_AMB_WS   22R -> AMB_WS   -> ambient L WS  + ambient R WS
ESP32 GPIO6 <- AMB_SD          <- ambient L SD  + ambient R SD
AMB_SD      -> R_AMB_SD_PD 100k -> GND
```

선택 핀:

```text
ambient L SEL -> GND
ambient R SEL -> +3V3
```

이 구조에서는 같은 `AMB_SD` 선으로 왼쪽/오른쪽 데이터가 번갈아 들어온다. ESP32는 `AMB_WS` 상태를 기준으로 좌/우 샘플을 구분한다.

### 사용자 음성 INMP441

```text
ESP32 GPIO7 -> R_AUD_BCLK 22R -> AUD_BCLK -> voice SCK + PCM5102A BCK
ESP32 GPIO8 -> R_AUD_WS   22R -> AUD_WS   -> voice WS  + PCM5102A LRCK
ESP32 GPIO9 <- VOICE_SD        <- voice SD
VOICE_SD    -> R_VOICE_SD_PD 100k -> GND
voice SEL -> GND
```

사용자 음성 마이크는 PCM5102A 출력과 `AUD_BCLK`, `AUD_WS` clock을 공유한다. clock 공유는 오디오가 직접 스피커로 흐른다는 뜻이 아니다. 실제 출력 여부는 ESP32/라즈베리 소프트웨어가 결정한다.

## 헤드셋 커넥터

v1 회로도에서는 개별 커넥터 4개를 기본으로 둔다. 배선 실수를 줄이기 위해 각 커넥터에는 1번 핀과 신호명을 실크로 표기한다.

마이크 커넥터 3개는 모두 같은 pin 순서를 쓴다. `+3V3_MIC`는 보드의 `+3V3`에서 분기한 마이크 커넥터용 net 이름이며, 별도 regulator 출력이 아니다.

### `J_AMB_L`

| Pin | Net |
|---:|---|
| 1 | `+3V3_MIC` |
| 2 | `GND` |
| 3 | `AMB_BCLK` |
| 4 | `AMB_WS` |
| 5 | `AMB_SD` |

`SEL/LR`은 마이크 쪽에서 GND에 고정한다. PCB까지 끌고 오지 않는다.

### `J_AMB_R`

| Pin | Net |
|---:|---|
| 1 | `+3V3_MIC` |
| 2 | `GND` |
| 3 | `AMB_BCLK` |
| 4 | `AMB_WS` |
| 5 | `AMB_SD` |

`SEL/LR`은 마이크 쪽에서 `+3V3`에 고정한다. PCB까지 끌고 오지 않는다.

### `J_VOICE`

| Pin | Net |
|---:|---|
| 1 | `+3V3_MIC` |
| 2 | `GND` |
| 3 | `AUD_BCLK` |
| 4 | `AUD_WS` |
| 5 | `VOICE_SD` |

`SEL/LR`은 마이크 쪽에서 GND에 고정한다. PCB까지 끌고 오지 않는다.

### `J_SPK`

| Pin | Net |
|---:|---|
| 1 | `SPK_PLUS` |
| 2 | `SPK_MINUS` |

`SPK_MINUS`는 GND가 아니다. PAM8403 bridge output의 음극 출력이다.

## PCM5102A DAC

PCM5102A는 v1에서 mono speaker 1개 출력만 검증한다. 회로는 모듈 실험에서 확인한 설정을 따른다.

| PCM5102A pin | Net |
|---|---|
| `BCK` | `AUD_BCLK` |
| `LRCK` | `AUD_WS` |
| `DIN` | `SPK_DOUT` |
| `VCC` | `+3V3` 또는 검증 회로 기준 |
| `GND` | `GND` |
| `SCK` | `GND` |
| `FMT` | `GND` |
| `FLT` | `GND` |
| `DEMP` | `GND` |
| `XSMT` | `+3V3` |
| `LOUT` | `DAC_LOUT` |
| `ROUT` | no connect 또는 test pad optional |

`DAC_LOUT`은 PAM8403의 `L_IN`으로 보낸다.

PCM5102A를 IC로 직접 넣는 경우 데이터시트에 필요한 capacitor와 analog output 회로를 그대로 넣어야 한다. v1에서 리스크를 줄이려면 이미 실험한 PCM5102A 모듈 회로를 복제하는 쪽이 낫다.

## PAM8403 amp

| PAM8403 pin | Net |
|---|---|
| `PVDD`, `VDD` | `+5V` |
| `PGND`, `GND` | `GND` |
| `INL` | `AMP_INL` |
| `INR` | `C_INR 0.47uF -> GND` |
| `VREF` | `C_VREF 1uF -> GND` |
| `MUTE` | `R_MUTE_PU 100k -> +5V`, `TP_MUTE` |
| `SHDN` | `R_SHDN_PU 100k -> +5V`, `TP_SHDN` |
| `+OUT_L` | `SPK_PLUS` |
| `-OUT_L` | `SPK_MINUS` |
| `+OUT_R`, `-OUT_R` | no connect |

mono speaker 1개 기준으로 `L` channel만 사용한다.

핀 번호는 `PAM8403H / PAM8403DR-H` 기준으로 잡는다. v1 기준 핵심 핀은 pin 1 `-OUT_L`, pin 3 `+OUT_L`, pin 5 `MUTE`, pin 12 `SHDN`이다.

PAM8403 입력은 다음 순서로 둔다.

```text
5V -> PAM8403 PVDD/VDD
GND -> PAM8403 PGND/GND

DAC_LOUT_FILT
  -> R_AMP_ATT_TOP 10k
  -> AMP_L_AC
  -> C_INL 0.47uF
  -> PAM8403 INL

AMP_L_AC
  -> R_AMP_ATT_BOTTOM DNP by default
  -> GND

PAM8403 +OUT_L -> optional FB/0R -> SPK_PLUS
PAM8403 -OUT_L -> optional FB/0R -> SPK_MINUS
```

출력 잡음 대응을 위해 PAM8403 전원 가까이에 `0.1uF + 1uF + 220uF~470uF` capacitor를 둔다. `SPK_MINUS`는 GND가 아니다.

## Test pad 목록

전원:

- `TP_5V`
- `TP_3V3`
- `TP_GND`

부팅/USB:

- `TP_EN`
- `TP_GPIO0`
- `TP_USB_D_P`
- `TP_USB_D_N`
- `TP_USB_VBUS`

마이크:

- `TP_AMB_BCLK`
- `TP_AMB_WS`
- `TP_AMB_SD`
- `TP_AUD_BCLK`
- `TP_AUD_WS`
- `TP_VOICE_SD`

출력:

- `TP_SPK_DOUT`
- `TP_DAC_LOUT`
- `TP_PAM_L_IN`
- `TP_SPK_PLUS`
- `TP_SPK_MINUS`

## 회로도 작성 순서

1. `Power` 페이지에서 `+5V`, `+3V3`, `GND` 생성
2. `ESP32-S3` 페이지에서 전원, EN, GPIO0, USB, I2S GPIO 배치
3. `USB` 페이지에서 USB-C, CC 저항, D+/D- series resistor 배치
4. `I2S Microphones` 페이지에서 `J_AMB_L`, `J_AMB_R`, `J_VOICE` 배치
5. `DAC and Amplifier` 페이지에서 PCM5102A, PAM8403, speaker connector 배치
6. 모든 주요 net에 test pad 배치
7. ERC 실행 후 power flag, no-connect, floating pin 정리
8. PCB 배치 전에 datasheet로 ESP32-S3-MINI physical pin 번호 최종 대조

## 회로도 전 남은 물리 확인

- XH2.54 커넥터를 세워 꽂을지, 눕혀 꽂을지
- 실제 X1200 5V OUT 하네스와 `J_PWR_IN` pin 1/2 방향
- 헤드셋 안에서 나온 마이크/스피커 선 길이와 외부 보드 위치
- KiCad/EasyEDA symbol pin 번호와 LCSC/JLC footprint pin 번호 대조
- symbol/footprint 세부 기준은 `custom-pcb-v1-symbol-footprint-pin-check-2026-08-09.md` 문서 확인

아래 항목은 별도 문서에서 v1 기준을 정했다.

- 3.3V regulator: `TLV62569PDDCR / C398365`
- USB-C connector: `TYPE-C-31-M-31 / C2760486`
- PCM5102A: `PCM5102APWR / C107671` IC 직접 실장
- PAM8403: `PAM8403DR-H / C17337` IC 직접 실장
- 헤드셋 커넥터: 개별 XH2.54 5P 3개 + XH2.54 2P 1개

## v1 결정 문장

v1 회로도는 `ESP32-S3-MINI-1-N8 + INMP441 3개 + PCM5102A + PAM8403 + X1200 5V 입력 + USB-C data` 구조로 작성한다. 새 기능 칩을 추가하지 않고, 전원 안정성, 부팅 가능성, USB 연결, 오디오 test pad를 충분히 넣어 제작 실패 리스크를 줄인다.
