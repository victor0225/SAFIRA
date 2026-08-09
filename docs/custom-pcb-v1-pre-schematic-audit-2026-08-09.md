# 2026-08-09 커스텀 PCB v1 회로도 전 점검

## 결론

현재 문서 기준으로 `SAFIRA custom PCB v1`은 KiCad 회로도 초안을 그릴 수 있는 수준까지 왔다.

다만 바로 제작 주문을 넣을 수 있다는 뜻은 아니다. 지금 가능한 것은 "회로도 작성 시작"이고, 제작 전에는 symbol/footprint pin 대조, JLCPCB BOM 매칭, 커넥터 방향/하네스 극성 확인이 필요하다.

v1 판단:

```text
회로도 작성 시작: 가능
PCB layout 시작: 회로도 ERC 이후 가능
JLCPCB 주문: BOM/CPL/footprint 대조 이후 가능
```

## 확정된 구조

```text
X1200 UPS 5V OUT
  -> XH2.54 2P power input
  -> polyfuse
  -> +5V rail
       ├─ PAM8403 amp
       └─ TLV62569 buck
            └─ +3V3 rail
                 ├─ ESP32-S3-MINI-1-N8
                 ├─ INMP441 module 3개
                 └─ PCM5102A DAC

USB-C
  -> ESP32-S3 native USB data

Headset harness
  -> XH2.54 5P x 3 for INMP441
  -> XH2.54 2P x 1 for speaker
```

## 블록별 상태

| 블록 | 상태 | 회로도 반영 기준 |
|---|---|---|
| 5V 입력/보호 | v1 확정 | `XH2.54 2P`, `SMD1206B200TF / C269122` polyfuse |
| 3.3V buck | 승인 | `TLV62569PDDCR / C398365`, 2.2uH, 22uF x2, feedback 453k/100k |
| ESP32-S3-MINI | v1 승인 | USB native, BOOT/RESET, EN pull-up, GPIO0 pull-up |
| USB-C | 승인 | `TYPE-C-31-M-31 / C2760486`, CC 5.1k, D+/D- 22R, USBLC6-2SC6 |
| INMP441 입력 | v1 승인 | 5선 하네스 3개, `SEL/LR`은 mic side 고정, `+3V3_MIC` 분기, SD pulldown 100k |
| PCM5102A DAC | v1 승인 | 3-wire I2S, `SCK -> GND`, `XSMT -> 3V3`, OUTL만 사용 |
| PAM8403 amp | v1 승인 | left channel mono, `SPK-`는 GND 아님, 입력 감쇠 footprint |
| 스피커 커넥터 | 승인 | XH2.54 2P, `SPK+`, `SPK- NOT GND` 실크 |

## 회로도에 반드시 들어갈 DNP/option

아래는 "없어도 동작"이 아니라, v1 bring-up을 쉽게 하기 위해 footprint를 두는 항목이다.

| 항목 | 기본 | 이유 |
|---|---|---|
| `R_AMP_ATT_BOTTOM` | DNP | 출력이 너무 클 때 1k/2.2k/4.7k로 감쇠 조정 |
| `FB_LP`, `FB_LN` | 0R 기본, ferrite option | PAM8403 speaker EMI 대응 |
| `R_AMB_SD_LINK`, `R_VOICE_SD_LINK` | 0R option | 마이크 data line debug |
| `R_OUTR`, `C_OUTR` | optional | DAC right output test/debug |
| `JP_I_MEAS` | 0R 또는 solder jumper | 전체 전류 측정 |
| USB D+/D- to GND capacitor | DNP | USB waveform 문제 시에만 검토 |

## KiCad 전에 닫아야 할 항목

### 1. Symbol/footprint pin 대조

이 항목은 문서로 완전히 끝낼 수 없고, KiCad symbol을 놓는 순간 실제 pin 번호를 다시 봐야 한다.

세부 대조 기준은 [2026-08-09 커스텀 PCB v1 symbol/footprint pin 대조표](custom-pcb-v1-symbol-footprint-pin-check-2026-08-09.md)를 따른다.

- `ESP32-S3-MINI-1-N8`: USB `GPIO19 D-`, `GPIO20 D+`, EN/CHIP_PU, GPIO0
- `TLV62569PDDCR`: VIN, SW, FB, EN, PG, GND, package 방향
- `PCM5102APWR`: TSSOP-20 `PW`, BCK/LRCK/DIN, CPVDD, CAPP/CAPM, VNEG, LDOO
- `PAM8403DR-H`: `PAM8403H / PAM8403DR-H` SOIC-16 pinout 기준, pin 1 `-OUT_L`, pin 3 `+OUT_L`, pin 5 `MUTE`, pin 12 `SHDN`
- `TYPE-C-31-M-31`: A6/B6, A7/B7, CC1, CC2, shield pin
- `USBLC6-2SC6`: D+/D- 방향, GND, VBUS/reference pin 처리

### 2. Connector 방향

XH2.54 through-hole connector는 전기적으로 단순하지만 물리 방향이 중요하다.

- `J_PWR_IN` pin 1이 실제 X1200 5V OUT의 `+5V`와 맞는지 확인
- `J_AMB_L`, `J_AMB_R`, `J_VOICE`는 모두 같은 방향으로 배치
- 각 5P connector 옆에 `1:3V3 2:GND 3:BCLK 4:WS 5:SD` 실크 표시
- `J_SPK` 옆에 `SPK- NOT GND` 표시

### 3. JLCPCB BOM 매칭

문서에 적은 LCSC/JLC 번호가 있어도 주문 시점 BOM 화면에서 assembly 가능 여부를 다시 봐야 한다.

특히 확인할 항목:

- ESP32-S3-MINI-1-N8 module
- TYPE-C-31-M-31 USB-C connector
- XH2.54 through-hole connector 2P/5P
- PAM8403DR-H `C17337`
- INMP441 관련 커넥터 `C53201004`, JLC assembly 대체 후보 `C7429635`
- TLV62569 inductor `C22459305`
- TLV62569 polyfuse `C269122`
- 453k feedback resistor `C861412`
- 499k PG pull-up `C131054`

## 문서 기준으로 닫힌 항목

아래는 더 이상 "무엇을 고를지" 고민하지 않고 회로도에 옮기면 된다.

| 항목 | 결정 |
|---|---|
| MCU | `ESP32-S3-MINI-1-N8 / C2913206` |
| 3.3V regulator | `TLV62569PDDCR / C398365` |
| USB-C | `TYPE-C-31-M-31 / C2760486` |
| DAC | `PCM5102APWR / C107671` |
| AMP | `PAM8403DR-H / C17337` |
| USB ESD | `USBLC6-2SC6 / C7519` |
| mic connector | `XY-XH2.54-5PZZ / C53201004`, JLC assembly 대체 후보 `ZX-XH2.54-5PZZ / C7429635` |
| speaker/power connector | XH2.54 2P through-hole |
| mic harness pinout | `3V3 / GND / BCLK / WS / SD` |
| ambient L/R 구분 | L `SEL -> GND`, R `SEL -> 3V3` |
| voice mic 구분 | `VOICE_SD` 단독, `SEL -> GND` |
| speaker output | PAM8403 left BTL output, `SPK-` not GND |

## 설계상 의도적으로 남긴 선택지

이 선택지는 불확실해서 빠진 것이 아니라, v1 bring-up 중 조정 가능하게 남긴 것이다.

- `R_AMP_ATT_BOTTOM`: 기본 DNP, 출력이 크면 populate
- PAM8403 speaker ferrite: 기본 0R, EMI/잡음 문제 시 ferrite
- DAC `OUTR`: 기본 미사용, test pad/optional RC만 둠
- INMP441 SD 0R link: debug용 option

## v2에서 다시 볼 항목

v1 제작을 막는 항목은 아니지만, 장기 양산/소형화로 가면 다시 봐야 한다.

- `INMP441`은 TDK 기준 `Production (NRND)`
- `PAM8403H` 계열은 Diodes 기준 `NRND`
- XH2.54는 크고 투박하므로 v2에서는 JST-GH/SH 또는 통합 하네스 검토
- I2S는 긴 케이블용이 아니므로 하네스가 길어지면 buffer/차동 전송 검토
- 커스텀 mic carrier를 만들 경우 INMP441 대체품과 acoustic port 설계 검토

## 회로도 작성 순서

1. `Power` 페이지: X1200 5V input, fuse, bulk, TLV62569 buck
2. `ESP32-S3` 페이지: 3.3V, EN, GPIO0, BOOT/RESET, I2S GPIO
3. `USB` 페이지: USB-C, CC resistor, USBLC6, D+/D- 22R
4. `I2S Microphones` 페이지: INMP441 5P connectors, 22R clock, 100k SD pulldown
5. `DAC and Amplifier` 페이지: PCM5102A, PAM8403, speaker connector
6. `Test Pads` 페이지 또는 각 페이지: bring-up용 test pad
7. ERC 후 no-connect, power flag, DNP 부품 속성 정리
8. BOM export 전에 모든 C-number와 footprint 대조

## 참고 문서

- [2026-08-09 커스텀 PCB v1 회로도 작성 계획](custom-pcb-v1-schematic-plan-2026-08-09.md)
- [2026-08-09 커스텀 PCB v1 부품 후보](custom-pcb-v1-parts-candidates-2026-08-09.md)
- [2026-08-09 TLV62569 3.3V 전원부 주변 부품 검토](custom-pcb-v1-tlv62569-power-rail-2026-08-09.md)
- [2026-08-09 ESP32-S3-MINI USB/BOOT 주변 부품 검토](custom-pcb-v1-esp32-usb-boot-2026-08-09.md)
- [2026-08-09 커스텀 PCB v1 symbol/footprint pin 대조표](custom-pcb-v1-symbol-footprint-pin-check-2026-08-09.md)
- [2026-08-09 INMP441 3마이크/헤드셋 커넥터 주변 회로 검토](custom-pcb-v1-inmp441-headset-connectors-2026-08-09.md)
- [2026-08-09 PCM5102A DAC 주변 부품 검토](custom-pcb-v1-pcm5102a-dac-2026-08-09.md)
- [2026-08-09 PAM8403 amp 주변 부품 검토](custom-pcb-v1-pam8403-amp-2026-08-09.md)
