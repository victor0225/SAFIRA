# 2026-08-09 PCM5102A DAC 주변 부품 검토

## 목적

v1 커스텀 PCB에서는 ESP32-S3에서 나온 I2S 스피커 데이터를 `PCM5102A`가 analog audio로 바꾸고, 그 신호를 `PAM8403` amplifier로 넘긴다.

현재 모듈 실험에서는 PCM5102A/PAM8403 조합으로 소리 출력이 확인되었다. 하지만 모듈을 쓰지 않고 `PCM5102APWR` IC를 직접 PCB에 올리면, 모듈 위에 있던 다음 회로를 직접 넣어야 한다.

- 전원 decoupling capacitor
- charge pump capacitor
- `SCK`, `FMT`, `FLT`, `DEMP`, `XSMT` 설정 핀
- analog output RC filter
- PAM8403 입력으로 넘기기 전 attenuation/volume 조정 여지

## 결론

PCM5102A는 v1에서 다음 방식으로 확정한다.

```text
ESP32 AUD_BCLK -> 22R -> PCM5102A BCK
ESP32 AUD_WS   -> 22R -> PCM5102A LRCK
ESP32 SPK_DOUT -> 22R -> PCM5102A DIN

PCM5102A SCK   -> GND
PCM5102A FMT   -> GND
PCM5102A FLT   -> GND
PCM5102A DEMP  -> GND
PCM5102A XSMT  -> +3V3

PCM5102A OUTL  -> RC filter -> PAM8403 L input path
PCM5102A OUTR  -> test pad / optional RC footprint
```

핵심은 `SCK`를 비워두지 않고 GND에 묶어 3-wire I2S mode로 쓰는 것이다. PCM5102A는 BCK 기준 PLL로 내부 system clock을 만들 수 있으므로 ESP32에서 별도 MCLK/SCK를 만들 필요가 없다.

TI 공식 part page 기준 `PCM5102APWR`는 `TSSOP (PW) 20핀` 부품이고, BCK reference로 내부 SCK를 생성하는 PLL을 지원한다. 따라서 v1의 ESP32-S3 `BCK/LRCK/DIN` 3선 I2S 출력 구조와 맞다. 이 블록은 이미 PCM5102A/PAM8403 모듈 실험에서 출력이 확인된 경로를 IC 직접 실장 회로로 옮기는 것이다.

## 사용 채널

v1에서는 mono speaker 1개를 먼저 검증한다.

| PCM5102A output | v1 처리 |
|---|---|
| `OUTL` | PAM8403 입력으로 사용 |
| `OUTR` | test pad + optional RC footprint, 기본 미사용 |

`OUTR`은 GND에 묶지 않는다. 쓰지 않는 analog output은 기본 no-connect로 두고, bring-up 확인을 위해 test pad만 둔다.

## 전원 연결

PCM5102A는 3.3V 단일 전원 구성이 가능하다.

```text
+3V3 -> CPVDD
+3V3 -> AVDD
+3V3 -> DVDD
GND  -> CPGND
GND  -> AGND
GND  -> DGND
```

주의:

- `CPVDD`, `AVDD`, `DVDD`는 모두 전원이 들어가야 한다.
- `AGND`가 떠 있으면 analog 회로가 동작하지 않을 수 있다.
- `LDOO`와 `VNEG`는 외부 부하에 전원을 공급하는 핀이 아니다. capacitor와 test pad 외에는 연결하지 않는다.

## 필수 capacitor

### 3.3V supply decoupling

각 전원 핀 주변에 decoupling을 둔다.

| Ref | 값 | 연결 |
|---|---:|---|
| `C_CPVDD_BULK` | 10uF | `CPVDD` to `GND` |
| `C_CPVDD_DEC` | 0.1uF | `CPVDD` to `GND` |
| `C_AVDD_BULK` | 10uF | `AVDD` to `GND` |
| `C_AVDD_DEC` | 0.1uF | `AVDD` to `GND` |
| `C_DVDD_BULK` | 10uF | `DVDD` to `GND` |
| `C_DVDD_DEC` | 0.1uF | `DVDD` to `GND` |

배치는 0.1uF를 IC 전원 핀에 가장 가깝게 둔다. 10uF는 그 다음 가까운 위치에 둔다.

### charge pump / internal LDO

PCM5102A의 DirectPath output은 내부 charge pump를 쓴다. 이 부분 capacitor는 값 변경을 보수적으로 봐야 한다.

| Ref | 값 | 연결 |
|---|---:|---|
| `C_CP_FLY` | 2.2uF | `CAPP` to `CAPM` |
| `C_VNEG` | 2.2uF | `VNEG` to `CPGND/GND` |
| `C_LDOO_BULK` | 10uF | `LDOO` to `GND` |
| `C_LDOO_DEC` | 0.1uF | `LDOO` to `GND` |

주의:

- `CAPP-CAPM` 2.2uF와 `VNEG-GND` 2.2uF는 권장값을 그대로 쓴다.
- `VNEG`는 음전압 rail이라 외부 회로 전원으로 쓰지 않는다.
- `LDOO`도 외부 회로 전원으로 쓰지 않는다.

## 설정 핀

v1은 ESP32 I2S 표준 출력과 맞추기 위해 hardware pin을 고정한다.

| Pin | v1 연결 | 의미 |
|---|---|---|
| `SCK` | GND | 3-wire I2S, 내부 PLL 사용 |
| `FMT` | GND | I2S format |
| `FLT` | GND | normal latency filter |
| `DEMP` | GND | de-emphasis off |
| `XSMT` | +3V3 | soft un-mute |

실장 방식은 다음을 추천한다.

```text
SCK  -> 0R or direct -> GND
FMT  -> 10k -> GND
FLT  -> 10k -> GND
DEMP -> 10k -> GND
XSMT -> 10k -> +3V3
```

`FMT/FLT/DEMP/XSMT`는 direct tie도 가능하지만, v1에서는 10k 저항으로 고정하고 test pad를 두면 bring-up 때 상태 확인과 수정이 쉽다.

## I2S 입력

PCM5102A는 ESP32의 speaker I2S 출력만 받는다.

```text
ESP32 GPIO7  AUD_BCLK -> R_AUD_BCLK 22R -> AUD_BCLK -> PCM5102A BCK + voice INMP441 SCK
ESP32 GPIO8  AUD_WS   -> R_AUD_WS   22R -> AUD_WS   -> PCM5102A LRCK + voice INMP441 WS
ESP32 GPIO10 SPK_DOUT -> R_DAC_DIN 22R -> PCM5102A DIN
```

`AUD_BCLK`, `AUD_WS`는 사용자 음성 INMP441과 clock을 공유한다. 이는 audio가 자동으로 스피커로 흐른다는 뜻이 아니다. clock만 같은 박자로 맞추는 것이고, 실제 speaker data는 `SPK_DOUT`으로 따로 들어간다.

22R series resistor는 ESP32 가까이에 둔다. `R_AUD_BCLK`, `R_AUD_WS`는 INMP441/헤드셋 커넥터 문서의 부품명과 통합해서 한 번만 실장한다. 긴 마이크 harness와 DAC가 같은 clock net을 볼 수 있으므로 source 쪽 damping이 유리하다.

## analog output

TI reference 회로와 유사하게 OUTL 뒤에는 RC filter footprint를 둔다.

```text
PCM5102A OUTL -> R_OUTL 470R -> DAC_LOUT_FILT
DAC_LOUT_FILT -> C_OUTL 2.2nF -> GND
DAC_LOUT_FILT -> PAM8403 input path
```

선택적으로 OUTR에도 같은 footprint를 둔다.

```text
PCM5102A OUTR -> R_OUTR 470R -> DAC_ROUT_FILT / TP_DAC_ROUT
DAC_ROUT_FILT -> C_OUTR 2.2nF -> GND
```

v1에서는 `OUTL`만 실제 PAM8403으로 넘긴다.

## PAM8403 입력 전 attenuation 자리

실험에서 출력 volume이 너무 높으면 PAM8403 출력이 찢어지거나 잡음처럼 들릴 수 있었다. 따라서 PCM5102A와 PAM8403 사이에는 감쇠 저항 자리를 둔다.

```text
DAC_LOUT_FILT
  -> R_AMP_ATT_TOP 10k
  -> AMP_L_AC
  -> C_INL 0.47uF
  -> PAM8403 INL

AMP_L_AC
  -> R_AMP_ATT_BOTTOM DNP by default
  -> GND
```

추천 기본값:

| Ref | 값 | 역할 |
|---|---:|---|
| `R_AMP_ATT_TOP` | 10k | DAC 출력 제한 |
| `R_AMP_ATT_BOTTOM` | DNP | PAM 입력 전 감쇠 option |
| `C_INL` | 0.47uF | PAM8403 input coupling |

판단:

- `R_AMP_ATT_BOTTOM`를 1k로 실장하면 출력이 많이 낮아진다.
- 기본은 DNP로 두고, 출력이 너무 크거나 찢어질 때 1k/2.2k/4.7k를 붙여 조정한다.
- 최종 populate 값은 PAM8403 상세 회로 검토 문서를 따른다.

즉, DAC 문서에서는 "감쇠 자리 필요"까지만 확정하고, 실제 populate 값은 PAM8403 입력 회로와 함께 결정한다.

## 추천 주변 부품

### capacitor

| 용도 | 추천 |
|---|---|
| 0.1uF decoupling | YAGEO `CC0603KRX7R9BB104`, JLCPCB/LCSC `C14663`, 100nF 50V X7R 0603 |
| 10uF decoupling | Samsung `CL21A106KAYNNNE`, LCSC `C15850`, 10uF 25V X5R 0805 |
| 2.2uF charge pump | Samsung `CL10A225KO8NNNC`, LCSC `C23630`, 2.2uF 16V X5R 0603 |
| 2.2nF output filter | FH `0603B222K500NT`, LCSC `C1604`, 2.2nF 50V X7R 0603 |

### resistor

| 용도 | 추천 |
|---|---|
| 설정 핀 10k | YAGEO `RC0603FR-0710KL`, JLCPCB `C98220`, 10kΩ 0603 1% |
| I2S series 22R | FH `RS-03K22R0FT`, LCSC `C174301`, 22Ω 0603 1% |
| output RC 470R | UNI-ROYAL `0603WAF4700T5E`, LCSC `C23179`, 470Ω 0603 1% |
| attenuation 1k | UNI-ROYAL `0603WAF1001T5E`, LCSC `C21190`, 1kΩ 0603 1% |

`C23179`, `C21190`은 흔한 값이지만 표시 stock이 화면마다 다르게 보일 수 있다. BOM 업로드 시 assembly 가능 여부를 최종 확인한다.

## test pad

bring-up을 위해 다음 test pad를 둔다.

```text
TP_DAC_BCK
TP_DAC_LRCK
TP_DAC_DIN
TP_DAC_XSMT
TP_DAC_LDOO
TP_DAC_VNEG
TP_DAC_OUTL
TP_DAC_OUTR
```

정상 동작 확인 기준:

- `LDOO`가 약 1.8V 근처로 보인다.
- `VNEG`가 음전압으로 내려간다.
- `BCK/LRCK/DIN`이 ESP32 출력 sample rate와 맞게 나온다.
- `XSMT`가 high이다.

## layout 기준

- PCM5102A 주변 capacitor는 IC 핀 가까이에 둔다.
- digital clock trace는 analog output trace와 떨어뜨린다.
- `OUTL/OUTR`은 PAM8403 power switching node와 멀리 둔다.
- `VNEG`, `LDOO`, `CAPP`, `CAPM` 주변 trace는 짧게 한다.
- analog output test pad는 두되, 긴 stub가 되지 않게 한다.

## v1에서 제외

- 외부 MCLK/SCK 생성 회로
- PCM5102A I2C 제어
- headphone jack
- stereo speaker 출력
- OUTR을 GND에 묶는 처리
- VNEG/LDOO를 다른 회로 전원으로 사용하는 처리

## v1 승인 부품

PCM5102A 주변부는 다음으로 확정한다.

```text
U_DAC:          PCM5102APWR / C107671
C_CPVDD_BULK:  CL21A106KAYNNNE / C15850 / 10uF
C_CPVDD_DEC:   CC0603KRX7R9BB104 / C14663 / 0.1uF
C_AVDD_BULK:   CL21A106KAYNNNE / C15850 / 10uF
C_AVDD_DEC:    CC0603KRX7R9BB104 / C14663 / 0.1uF
C_DVDD_BULK:   CL21A106KAYNNNE / C15850 / 10uF
C_DVDD_DEC:    CC0603KRX7R9BB104 / C14663 / 0.1uF
C_CP_FLY:      CL10A225KO8NNNC / C23630 / 2.2uF
C_VNEG:        CL10A225KO8NNNC / C23630 / 2.2uF
C_LDOO_BULK:   CL21A106KAYNNNE / C15850 / 10uF
C_LDOO_DEC:    CC0603KRX7R9BB104 / C14663 / 0.1uF
R_SCK_GND:     0R or direct short to GND
R_FMT_PD:      RC0603FR-0710KL / C98220 / 10k
R_FLT_PD:      RC0603FR-0710KL / C98220 / 10k
R_DEMP_PD:     RC0603FR-0710KL / C98220 / 10k
R_XSMT_PU:     RC0603FR-0710KL / C98220 / 10k
R_AUD_BCLK:    RS-03K22R0FT / C174301 / 22R / INMP441 문서와 공통 부품
R_AUD_WS:      RS-03K22R0FT / C174301 / 22R / INMP441 문서와 공통 부품
R_DAC_DIN:     RS-03K22R0FT / C174301 / 22R
R_OUTL:        0603WAF4700T5E / C23179 / 470R
C_OUTL:        0603B222K500NT / C1604 / 2.2nF
R_OUTR:        0603WAF4700T5E / C23179 / 470R / optional
C_OUTR:        0603B222K500NT / C1604 / 2.2nF / optional
R_AMP_ATT_TOP:    RC0603FR-0710KL / C98220 / 10k / PAM 문서와 공통 부품
R_AMP_ATT_BOTTOM: DNP by default, 1k/2.2k/4.7k option / PAM 문서와 공통 부품
C_INL:            CL10B474KA8NNNC / C1623 / 0.47uF / PAM 문서와 공통 부품
```

## 남은 확인

- `PCM5102APWR` footprint가 TSSOP-20 `PW` 패키지와 정확히 맞는지 확인
- ESP32 firmware의 I2S 출력이 PCM5102A 3-wire PLL 지원 sample rate/BCK 조합에 들어가는지 확인
- PAM8403 입력 회로의 `R_AMP_ATT_BOTTOM` populate 값은 출력 테스트 후 확정
- JLCPCB BOM 업로드 화면에서 `C107671`, `C23630`, `C1604`, `C23179`, `C21190` assembly 가능 여부 확인

## 참고 자료

- TI PCM5102A product page: https://www.ti.com/product/PCM5102A
- TI PCM5102APWR part page: https://www.ti.com/product/PCM5102A/part-details/PCM5102APWR
- TI PCM510xA datasheet via DigiKey: https://www.digikey.in/en/htmldatasheets/production/1210612/0/0/1/pcm5100-02a
- TI E2E, SCK GND / 3-wire mode discussion: https://e2e.ti.com/support/audio-group/audio/f/audio-forum/688835/pcm5100a-starting-with-pcm5100a-hardware-design
- TI E2E, charge pump capacitor value: https://e2e.ti.com/support/audio-group/audio/f/audio-forum/338897/pcm5102-decoupling-capacitors
- TI E2E, VNEG/LDOO and SCK GND debug: https://e2e.ti.com/support/audio-group/audio/f/audio-forum/1519541/pcm5102a-vneg-0v-no-output-signal
- LCSC `CL10A225KO8NNNC C23630`: https://www.lcsc.com/product-detail/Multilayer-Ceramic-Capacitors-MLCC-SMD-SMT_SAMSUNG_CL10A225KO8NNNC_2-2uF-225-10-16V_C23630.html
- LCSC `0603B222K500NT C1604`: https://www.lcsc.com/product-detail/C1604.html
- LCSC `0603WAF1001T5E C21190`: https://www.lcsc.com/product-detail/Chip-Resistor-Surface-Mount_UNI-ROYAL-0603WAF1001T5E_C21190.html
