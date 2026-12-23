# 2026-08-09 PAM8403 amp 주변 부품 검토

## 목적

v1 커스텀 PCB에서는 `PCM5102A` DAC의 analog output을 `PAM8403DR-H` class-D amplifier로 증폭해서 헤드셋 내부 스피커 1개로 출력한다.

현재 모듈 실험에서는 PAM8403 계열 출력이 확인되었다. 다만 다음 문제가 이미 관찰되었다.

- 입력/출력 volume이 높으면 스피커 출력이 찢어지거나 거칠어진다.
- PAM8403의 speaker output은 GND 기준 출력이 아니라 BTL output이다.
- 5V 전원 안정성이 출력 잡음에 직접 영향을 준다.

따라서 v1 회로는 "크게 출력하기"보다 "작게 시작하고 조절 가능하게 만들기"를 우선한다.

## 결론

PAM8403 주변 회로는 다음으로 가는 것을 추천한다.

```text
+5V -> PAM8403 PVDD/VDD
GND -> PAM8403 PGND/GND

PCM5102A OUTL
  -> DAC output RC filter
  -> optional attenuation
  -> 0.47uF input coupling capacitor
  -> PAM8403 INL

PAM8403 +OUT_L -> speaker +
PAM8403 -OUT_L -> speaker -

PAM8403 INR -> 0.47uF -> GND
PAM8403 +OUT_R / -OUT_R -> no connect

MUTE -> 100k pull-up to +5V
SHDN -> 100k pull-up to +5V
VREF -> 1uF or 0.47uF to GND
```

v1에서는 스피커 1개만 쓰므로 left channel만 실사용한다.

## 2026-08-09 재검토 결과

`PAM8403DR-H / C17337`은 v1에서 계속 사용한다.

단, Diodes 공식 제품 페이지 기준 `PAM8403H` 계열은 `NRND(Not Recommended for New Design)`로 표시된다. 공식 데이터시트도 대체 부품으로 `PAM8406` 사용을 안내한다. 따라서 장기 양산용 최종 부품으로는 다시 볼 필요가 있다. 하지만 이번 목표는 커스텀 PCB v1 1장으로 현재 배선/코드가 보드에서도 동작하는지 확인하는 것이므로, LCSC 재고가 있고 이미 모듈 실험으로 소리 출력까지 확인한 `PAM8403DR-H`를 쓰는 판단이 맞다.

중요한 함정이 하나 있다. `PAM8403` 일반 자료와 `PAM8403H / PAM8403DR-H` 자료가 검색 결과에서 섞여 나오며, 왼쪽 출력 pin 번호가 서로 뒤집힌 자료가 있다. v1 BOM의 부품은 `PAM8403DR-H`이므로 회로도 symbol은 반드시 Diodes 공식 `PAM8403H` PDF의 SOIC-16 pinout 기준으로 맞춘다.

```text
v1 기준 부품: PAM8403DR-H / C17337
회로도 기준: PAM8403H pinout
패키지: SOIC-16 / SOP-16 계열
```

특히 pin 1과 pin 3을 반대로 잡으면 speaker `SPK_PLUS`, `SPK_MINUS`가 뒤집힌다. 스피커 극성만 뒤집히는 수준이라 소리는 날 수 있지만, 문서/실크/하네스 기준이 틀어져 이후 디버깅이 피곤해진다. KiCad symbol을 만들거나 가져올 때 pin 번호를 아래 표와 1:1로 대조한다.

v1에서 쓰는 pinout 기준:

```text
pin 1  = -OUT_L = SPK_MINUS
pin 3  = +OUT_L = SPK_PLUS
pin 14 = +OUT_R = no connect
pin 16 = -OUT_R = no connect
```

일반 `PAM8403` 자료 중에는 pin 1이 `+OUT_L`, pin 3이 `-OUT_L`로 표기된 것이 있으므로, `C17337 / PAM8403DR-H` 회로도에는 그대로 가져오지 않는다.

v1에서 가장 중요한 우선순위:

1. speaker `SPK-`를 GND로 착각하지 않게 한다.
2. 5V 전원 capacitor를 PAM8403 가까이에 충분히 둔다.
3. PCM5102A 출력이 너무 커서 PAM8403이 clipping되지 않게 감쇠 저항 자리를 둔다.
4. `MUTE`, `SHDN`, `VREF`, 미사용 `INR`을 뜨지 않게 처리한다.
5. speaker 출력선과 마이크/DAC analog/USB 선을 멀리 둔다.

즉, PAM8403은 "칩 하나만 올리면 되는 부품"이 아니라, 5V 전원 안정화와 입력 레벨 조절을 같이 설계해야 성공률이 올라간다.

## 회로도에 그대로 넣을 연결

| PAM8403 pin/function | v1 net | 처리 |
|---|---|---|
| `PVDD`, `VDD` | `+5V` | 3.3V가 아니라 5V rail에서 공급 |
| `PGND`, `GND` | `GND` | power/analog ground는 보드 GND에 연결 |
| `INL` | `AMP_INL` | PCM5102A `DAC_LOUT_FILT`에서 감쇠/AC coupling 후 입력 |
| `INR` | `AMP_INR_UNUSED` | 0.47uF로 AC-ground 처리 |
| `VREF` | `AMP_VREF` | 1uF 또는 0.47uF로 GND bypass |
| `MUTE` | `AMP_MUTE` | 100k pull-up to `+5V`, test pad |
| `SHDN` | `AMP_SHDN` | 100k pull-up to `+5V`, test pad |
| `+OUT_L` | `SPK_PLUS` | speaker connector pin 1 |
| `-OUT_L` | `SPK_MINUS` | speaker connector pin 2, GND 아님 |
| `+OUT_R`, `-OUT_R` | no connect | right channel 미사용 |

`NC` pin은 실제 symbol에서 no-connect flag를 붙인다.

### SOIC-16 pin 번호 대조

회로도 symbol/footprint를 고를 때 아래 pin 번호와 반드시 맞춘다.

| Pin | 이름 | v1 연결 |
|---:|---|---|
| 1 | `-OUT_L` | `SPK_MINUS` |
| 2 | `PGND` | `GND` |
| 3 | `+OUT_L` | `SPK_PLUS` |
| 4 | `PVDD` | `+5V` |
| 5 | `MUTE` | `R_MUTE_PU 100k -> +5V`, `TP_MUTE` |
| 6 | `VDD` | `+5V` |
| 7 | `INL` | `C_INL` 뒤 `AMP_INL` |
| 8 | `VREF` | `C_VREF -> GND` |
| 9 | `NC` | no connect |
| 10 | `INR` | `C_INR -> GND` |
| 11 | `GND` | `GND` |
| 12 | `SHDN` | `R_SHDN_PU 100k -> +5V`, `TP_SHDN` |
| 13 | `PVDD` | `+5V` |
| 14 | `+OUT_R` | no connect |
| 15 | `PGND` | `GND` |
| 16 | `-OUT_R` | no connect |

## 핵심 주의

### SPK-는 GND가 아니다

PAM8403은 BTL output이므로 speaker 양쪽 선 모두 amplifier output이다.

```text
맞음:
PAM +OUT_L -> speaker +
PAM -OUT_L -> speaker -

틀림:
PAM -OUT_L -> GND
speaker -  -> GND
```

스피커 커넥터 실크에는 `SPK+`, `SPK-`, `NOT GND`를 표기한다.

### 출력 LC filter는 v1에서 생략

PAM8403은 filterless class-D amp라 speaker를 직접 구동할 수 있다. v1에서는 LC output filter를 넣지 않는다.

다만 EMI와 긴 스피커 선 대응을 위해 ferrite bead footprint는 option으로 둔다.

```text
PAM +OUT_L -> FB_LP / 0R -> SPK_PLUS
PAM -OUT_L -> FB_LN / 0R -> SPK_MINUS
```

기본 실장은 0R 또는 short로 시작하고, 노이즈/EMI 문제가 있으면 ferrite bead를 넣는다.

공식 데이터시트 기준으로도 LC filter 없이 쓸 때 speaker outgoing line에 ferrite bead를 두는 것이 EMI 억제에 유리하다. 따라서 v1에서는 `FB_LP`, `FB_LN` footprint를 넣되, 처음 조립은 0R로 시작한다.

## 전원

PAM8403은 `+5V` rail에서 직접 공급한다. `+3V3` rail에서 공급하지 않는다.

```text
+5V -> PVDD pin 4
+5V -> VDD  pin 6
+5V -> PVDD pin 13

GND -> PGND pin 2
GND -> GND  pin 11
GND -> PGND pin 15
```

전원 capacitor:

| Ref | 값 | 연결 | 배치 |
|---|---:|---|---|
| `C_PAM_HF` | 0.1uF | `+5V` to `GND` | PAM VDD/PVDD 최대한 가까이 |
| `C_PAM_MID` | 1uF | `+5V` to `GND` | PAM VDD/PVDD 가까이 |
| `C_PAM_BULK` | 220uF~470uF | `+5V` to `GND` | PAM8403 근처 |

판단:

- datasheet는 고주파 transients에는 VDD 가까운 1uF ceramic을, 저주파 전원 noise에는 audio power amplifier 근처 20uF 이상 capacitor를 권장한다.
- v1에서는 스피커 전류가 5V rail을 흔들 수 있으므로 220uF~470uF bulk 자리를 둔다.
- 보드 전체 `+5V` 입력에도 bulk가 있지만, PAM8403 근처에 별도 bulk를 두는 쪽이 안전하다.

회로도에서는 `PVDD` pin 4와 pin 13을 모두 `+5V`에 연결한다. 한쪽만 연결하면 안 된다. `VDD` pin 6도 같은 `+5V` rail에 연결한다.

layout에서는 capacitor를 "큰 것 하나"로 끝내지 않는다.

```text
PAM8403 VDD/PVDD 바로 옆: 0.1uF + 1uF
PAM8403 근처 5V rail:     220uF~470uF bulk
보드 5V 입력 근처:        별도 bulk / fuse 뒤 bulk
```

class-D amp는 스피커 전류가 순간적으로 커지므로, bulk capacitor가 멀리 있으면 실제로는 효과가 떨어진다. 커스텀 PCB에서는 `C_PAM_HF`, `C_PAM_MID`, `C_PAM_BULK`를 `U_AMP` 주변에 묶어 배치한다.

## 입력 경로

### left channel 사용

PCM5102A 문서의 `DAC_LOUT_FILT`를 PAM8403 left input으로 보낸다.

```text
DAC_LOUT_FILT
  -> R_AMP_ATT_TOP 10k
  -> AMP_L_AC
  -> C_INL 0.47uF
  -> PAM8403 INL

AMP_L_AC
  -> R_AMP_ATT_BOTTOM DNP or 1k/2.2k/4.7k
  -> GND
```

기본 populate 추천:

| Ref | 기본값 | 의미 |
|---|---:|---|
| `R_AMP_ATT_TOP` | 10k | DAC 출력 제한/입력 보호 |
| `R_AMP_ATT_BOTTOM` | DNP | 소프트웨어 volume으로 먼저 조절 |
| `C_INL` | 0.47uF | PAM 입력 coupling capacitor |

왜 `R_AMP_ATT_BOTTOM`을 DNP로 시작하는가:

- 실험에서 `volume 0.01` 수준으로 낮추면 출력이 깨끗해졌다.
- 하드웨어에서 1k를 바로 넣으면 너무 작게 들릴 수 있다.
- footprint만 두고 DNP로 시작하면, 출력이 너무 크거나 찢어질 때 1k/2.2k/4.7k를 납땜해 감쇠를 조정할 수 있다.

감쇠 저항을 실장할 때의 대략적인 효과:

| `R_AMP_ATT_TOP` | `R_AMP_ATT_BOTTOM` | 대략 감쇠 | 용도 |
|---:|---:|---:|---|
| 10k | DNP | 없음 | 기본 bring-up |
| 10k | 4.7k | 약 0.32배 | 살짝 큰 출력 완화 |
| 10k | 2.2k | 약 0.18배 | 출력 찢어짐 완화 |
| 10k | 1k | 약 0.09배 | 매우 큰 출력/잡음 확인용 |

1차 조립에서는 `R_AMP_ATT_BOTTOM`을 비워둔다. 소프트웨어 volume과 PCM5102A 출력이 안정적인지 본 뒤, 출력이 계속 과하면 그때 4.7k부터 내려간다.

### right channel 미사용 처리

v1에서는 right channel 출력은 쓰지 않는다. 하지만 `INR`이 뜨면 잡음원이 될 수 있으므로 AC-ground 처리한다.

```text
PAM8403 INR -> C_INR 0.47uF -> GND
PAM8403 +OUT_R -> no connect
PAM8403 -OUT_R -> no connect
```

right output은 GND에 묶지 않는다.

## MUTE / SHDN

PAM8403의 `MUTE`, `SHDN`은 active low다. low로 내리면 출력 mute/shutdown이 된다.

v1에서는 ESP32 GPIO를 아끼기 위해 자동 제어하지 않고 pull-up으로 항상 켜둔다.

```text
MUTE -> R_MUTE_PU 100k -> +5V
SHDN -> R_SHDN_PU 100k -> +5V

MUTE -> TP_MUTE
SHDN -> TP_SHDN
```

datasheet상 내부 pull-up이 있어 floating으로도 동작할 수 있지만, v1에서는 상태를 명확히 하기 위해 외부 pull-up을 넣는다.

bring-up 때 강제로 끄고 싶으면 test pad에서 GND로 당기면 된다.

ESP32 GPIO로 제어하지 않는 이유:

- v1 목표는 "오디오 경로가 확실히 동작하는 보드"다.
- `MUTE/SHDN` 자동 제어는 없어도 출력 검증이 가능하다.
- GPIO를 추가로 쓰면 firmware/부팅 상태에 따라 스피커가 켜지지 않는 디버깅 지점이 늘어난다.

따라서 v1에서는 pull-up + test pad가 제일 단순하다. 전원 투입 pop noise가 실제로 문제가 되면 v2에서 GPIO 제어 또는 RC delay를 검토한다.

## VREF

`VREF`는 내부 analog reference pin이다. 반드시 capacitor로 GND에 bypass한다.

```text
PAM8403 VREF -> C_VREF 1uF or 0.47uF -> GND
```

추천은 `1uF`다. datasheet는 0.47uF~1.0uF ceramic을 권장하고, 값이 커질수록 power on/off pop noise를 줄이는 데 유리하다.

## speaker connector

v1 스피커 커넥터는 2P다.

```text
J_SPK pin 1 -> SPK_PLUS
J_SPK pin 2 -> SPK_MINUS
```

실크:

```text
1 SPK+
2 SPK-
SPK- NOT GND
```

speaker connector에는 GND pin을 추가하지 않는다. 실수 유도 요인이 된다.

## 추천 주변 부품

### main IC

| 용도 | 추천 | 비고 |
|---|---|---|
| amplifier | DIODES `PAM8403DR-H`, LCSC `C17337` | SOIC-16, 5V class-D stereo amp |

JLCPCB 검색에서는 같은 `PAM8403DR-H`가 다른 JLC part number로 보이거나 품절/대체 안내가 뜰 수 있다. v1 BOM에서는 `C17337`을 우선 넣고, 주문 직전 JLCPCB BOM 화면에서 실제 assembly 가능 여부를 확인한다.

### capacitor

| 용도 | 추천 |
|---|---|
| 0.1uF decoupling | YAGEO `CC0603KRX7R9BB104`, JLCPCB/LCSC `C14663`, 100nF 50V X7R 0603 |
| 1uF VREF / power mid | Kyocera AVX `0603YC105JAT2A`, JLCPCB `C2177011`, 1uF 16V X7R 0603 |
| 0.47uF input coupling | Samsung `CL10B474KA8NNNC`, LCSC `C1623`, 470nF 25V X7R 0603 |
| 470uF PAM bulk | Honor Elec `RVT1A471M0607`, LCSC `C87858`, 470uF 10V SMD,D6.3xL7.7mm |
| 470uF bulk 대체 | KNSCHA `RVT470UF10V67RV0159`, LCSC `C2858856`, 470uF 10V SMD,D6.3xL7.7mm |

`C_PAM_BULK`는 키가 있는 부품이므로 PCB 외곽/커넥터 간섭을 확인한다. 공간이 빡빡하면 220uF footprint로 줄일 수 있다.

### resistor / ferrite

| 용도 | 추천 |
|---|---|
| attenuation top 10k | YAGEO `RC0603FR-0710KL`, JLCPCB `C98220`, 10kΩ 0603 1% |
| attenuation bottom 1k option | UNI-ROYAL `0603WAF1001T5E`, LCSC `C21190`, 1kΩ 0603 1% |
| MUTE/SHDN pull-up 100k | YAGEO `RC0603FR-07100KL`, LCSC `C14675`, 100kΩ 0603 1% |
| output ferrite option | Sunlord `GZ1608D601TF`, JLCPCB `C1002`, 600Ω@100MHz 0603 |
| ferrite 대신 0R option | JLCPCB BOM 단계에서 0603 0R 기본 부품 매칭 |

## v1 승인 부품

PAM8403 주변부는 다음으로 확정하는 것을 추천한다.

```text
U_AMP:             PAM8403DR-H / C17337
C_PAM_HF:          CC0603KRX7R9BB104 / C14663 / 0.1uF
C_PAM_MID:         0603YC105JAT2A / C2177011 / 1uF
C_PAM_BULK:        RVT1A471M0607 / C87858 / 470uF 10V
C_INL:             CL10B474KA8NNNC / C1623 / 0.47uF
C_INR:             CL10B474KA8NNNC / C1623 / 0.47uF
C_VREF:            0603YC105JAT2A / C2177011 / 1uF
R_AMP_ATT_TOP:     RC0603FR-0710KL / C98220 / 10k
R_AMP_ATT_BOTTOM:  DNP by default, 1k/2.2k/4.7k option
R_MUTE_PU:         RC0603FR-07100KL / C14675 / 100k
R_SHDN_PU:         RC0603FR-07100KL / C14675 / 100k
FB_LP:             0R default, GZ1608D601TF / C1002 option
FB_LN:             0R default, GZ1608D601TF / C1002 option
J_SPK:             XH2.54 2P
```

## 회로도 작성용 netlist 초안

KiCad에서 `DAC and Amplifier` 페이지에 아래 흐름으로 그린다.

```text
U_DAC PCM5102APWR
  OUTL -> R_OUTL 470R -> DAC_LOUT_FILT

DAC_LOUT_FILT -> R_AMP_ATT_TOP 10k -> AMP_L_AC
AMP_L_AC      -> R_AMP_ATT_BOTTOM DNP -> GND
AMP_L_AC      -> C_INL 0.47uF -> U_AMP INL

U_AMP PAM8403DR-H
  pin 1  -OUT_L -> FB_LN/0R -> J_SPK pin 2 SPK_MINUS
  pin 2  PGND   -> GND
  pin 3  +OUT_L -> FB_LP/0R -> J_SPK pin 1 SPK_PLUS
  pin 4  PVDD   -> +5V
  pin 5  MUTE   -> R_MUTE_PU 100k -> +5V, TP_MUTE
  pin 6  VDD    -> +5V
  pin 7  INL    <- C_INL
  pin 8  VREF   -> C_VREF 1uF -> GND
  pin 9  NC     -> NC flag
  pin 10 INR    -> C_INR 0.47uF -> GND
  pin 11 GND    -> GND
  pin 12 SHDN   -> R_SHDN_PU 100k -> +5V, TP_SHDN
  pin 13 PVDD   -> +5V
  pin 14 +OUT_R -> NC flag
  pin 15 PGND   -> GND
  pin 16 -OUT_R -> NC flag
```

`FB_LP`, `FB_LN`은 기본 0R 실장으로 시작한다. ferrite bead는 출력선 노이즈/EMI 문제가 실제로 보일 때만 대체한다.

## test pad

bring-up을 위해 다음 test pad를 둔다.

```text
TP_AMP_5V
TP_AMP_GND
TP_AMP_INL
TP_AMP_VREF
TP_MUTE
TP_SHDN
TP_SPK_PLUS
TP_SPK_MINUS
```

정상 확인 기준:

- `TP_AMP_5V`가 5V 근처다.
- `VREF`가 안정적으로 잡힌다.
- `MUTE`, `SHDN`이 high다.
- `SPK_PLUS`, `SPK_MINUS` 어느 쪽도 GND와 쇼트가 아니다.

## layout 기준

- PAM8403 power path와 speaker output path는 굵고 짧게 한다.
- `C_PAM_HF`, `C_PAM_MID`는 VDD/PVDD와 GND 가까이에 둔다.
- `C_PAM_BULK`는 PAM8403 근처 5V rail에 둔다.
- speaker output trace는 PCM5102A analog output, INMP441 data line, ESP32 USB D+/D-에서 떨어뜨린다.
- `SPK_PLUS/SPK_MINUS`는 커넥터까지 쌍으로 같이 간다.
- class-D 출력이므로 speaker output 주변 copper pour/ground plane coupling을 과하게 붙이지 않는다.

## v1에서 제외

- stereo speaker 2개 출력
- LC output filter
- ESP32 GPIO로 MUTE/SHDN 제어
- PAM8403 gain 변경 회로
- speaker negative를 GND로 보는 커넥터 구성

## 남은 확인

- `PAM8403DR-H` symbol/footprint가 `PAM8403H` SOIC-16 pinout과 맞는지 확인
- KiCad/LCSC/EasyEDA에서 자동으로 불러온 symbol이 일반 `PAM8403` pinout이 아닌지 확인
- JLCPCB BOM 업로드 화면에서 `C17337`, `C1623`, `C2177011`, `C87858`, `C1002` assembly 가능 여부 확인
- 스피커 실제 임피던스가 4Ω/8Ω 중 무엇인지 확인
- 실제 출력 테스트 후 `R_AMP_ATT_BOTTOM` populate 값을 확정

## bring-up 순서

1. 스피커를 꽂기 전에 `SPK_PLUS`와 `SPK_MINUS`가 GND와 쇼트가 아닌지 측정한다.
2. 전원을 넣고 `TP_AMP_5V`가 5V 근처인지 본다.
3. `TP_MUTE`, `TP_SHDN`이 high인지 본다.
4. `TP_AMP_VREF`가 흔들리지 않는지 본다.
5. 처음 출력은 firmware/software volume을 낮게 둔다.
6. 440Hz tone을 짧게 재생한다.
7. 소리가 작고 깨끗하면 volume을 천천히 올린다.
8. 찢어짐이 빠르게 나타나면 `R_AMP_ATT_BOTTOM` 4.7k부터 실장해 본다.

여기서 중요한 것은 소리를 바로 크게 내는 것이 아니다. v1에서는 "깨끗하게 작은 출력이 난다"를 먼저 확인하고, 그 다음 크기를 올린다.

## 참고 자료

- Diodes PAM8403H product page: https://www.diodes.com/part/view/PAM8403H
- Diodes PAM8403H official PDF: https://www.diodes.com/datasheet/download/PAM8403H.pdf
- PAM8403 generic datasheet via DigiKey, pinout 비교용: https://www.digikey.com/htmldatasheets/production/1282043/0/0/1/pam8403.html
- LCSC `PAM8403DR-H C17337`: https://www.lcsc.com/product-detail/Audio-Power-OpAmps_Diodes-Incorporated_C17337.html
- LCSC `CL10B474KA8NNNC C1623`: https://lcsc.com/product-detail/Multilayer-Ceramic-Capacitors-MLCC-SMD-SMT_Samsung-Electro-Mechanics-CL10B474KA8NNNC_C1623.html
- JLCPCB `0603YC105JAT2A C2177011`: https://jlcpcb.com/partdetail/KyoceraAVX-0603YC105JAT2A/C2177011
- LCSC `RVT1A471M0607 C87858`: https://lcsc.com/products/Aluminum-Electrolytic-Capacitors-SMD_418.html?brand=991
- JLCPCB `GZ1608D601TF C1002`: https://jlcpcb.com/partdetail/Sunlord-GZ1608D601TF/C1002
