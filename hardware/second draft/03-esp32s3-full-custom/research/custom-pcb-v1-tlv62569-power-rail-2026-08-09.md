# 2026-08-09 TLV62569 3.3V 전원부 주변 부품 검토

## 목적

현재 목표는 개발보드/모듈 배선에서 성공한 오디오 구조를 커스텀 PCB에서도 안정적으로 재현하는 것이다.

따라서 TLV62569 전원부는 "작게 만들기"보다 다음을 우선한다.

1. ESP32-S3-MINI가 안정적으로 부팅한다.
2. USB 연결이 끊기지 않는다.
3. INMP441 3개와 PCM5102A가 같은 3.3V rail에서 흔들리지 않는다.
4. 보드 1장 제작 시 멀티미터/오실로스코프로 원인 추적이 가능하다.

## 전원부 역할

```text
X1200 UPS 5V OUT
  -> fuse/polyfuse
  -> +5V rail
  -> TLV62569 buck converter
  -> +3V3 rail
       ├─ ESP32-S3-MINI-1-N8
       ├─ INMP441 3개
       └─ PCM5102A
```

PAM8403은 `+5V`에서 직접 공급하고, TLV62569의 `+3V3` rail에서 공급하지 않는다.

## TLV62569 기준 요약

| 항목 | 기준 |
|---|---|
| 입력 | 2.5V~5.5V |
| 출력 | 0.6V~VIN adjustable |
| 최대 출력 전류 | 2A |
| switching frequency | typical 1.5MHz |
| 권장 inductor | 2.2uH 기준 |
| 권장 입력 capacitor | 대부분 4.7uF 이상, 큰 값은 입력 ripple 감소 |
| 권장 출력 capacitor | 10uF~47uF |
| feedback 기준 전압 | 0.6V |

## 1차 권장 회로

```text
+5V
  |
  C_IN_BULK 10uF~22uF
  |
TLV62569 VIN
TLV62569 EN  <- pull-up to +5V
TLV62569 SW  -> L1 2.2uH -> +3V3
TLV62569 FB  <- R_TOP / R_BOT divider from +3V3
TLV62569 PG  -> optional pull-up + test pad
TLV62569 GND -> GND plane

+3V3
  |
  C_OUT 22uF + 22uF
  |
ESP32 / INMP441 / PCM5102A
```

## 출력 전압 설정

TLV62569의 feedback 기준 전압은 0.6V다.

```text
VOUT = 0.6V * (1 + R_TOP / R_BOT)
```

3.3V를 만들려면:

```text
R_TOP / R_BOT = 4.5
```

권장:

```text
R_TOP = 453kΩ
R_BOT = 100kΩ
```

계산:

```text
VOUT = 0.6 * (1 + 453k / 100k)
     = 3.318V
```

3.3V rail 기준으로 충분히 정상 범위다. ESP32-S3-MINI, INMP441, PCM5102A 모두 3.3V 계열 부품이므로 이 정도 오차는 허용 가능하다.

## 1차 부품 후보

### TLV62569 본체

| 역할 | 후보 |
|---|---|
| buck converter | `TLV62569PDDCR`, LCSC `C398365` |

이미 주요 부품으로 확정했다.

### Inductor

| 역할 | 후보 | 판단 |
|---|---|---|
| L1 | `NR5040-2R2MTSX01`, LCSC `C22459305` | 2.2uH, shielded, 4.3A rating, 5A saturation, DCR 22mΩ |

선정 이유:

- TLV62569의 일반 권장값인 2.2uH와 맞는다.
- ESP32 피크 전류를 고려해도 포화전류 여유가 크다.
- shielded inductor라 주변 오디오/USB 신호에 주는 자기장 노이즈가 상대적으로 낮다.
- 5x5mm라 작지는 않지만 v1 외부 보드에서는 안정성이 더 중요하다.

### 입력 capacitor

| 역할 | 후보 | 판단 |
|---|---|---|
| C_IN1 | Samsung `CL21A106KAYNNNE`, LCSC `C15850` | 10uF, 25V, X5R, 0805 |
| C_IN2 | 0.1uF 0603 X7R/X5R | 고주파 decoupling |

선정 이유:

- 입력은 X1200 5V rail에 연결되므로 6.3V capacitor보다 10V/25V 여유가 낫다.
- 0805 10uF 25V는 0603 10uF보다 DC bias에 따른 유효 용량 감소를 덜 걱정할 수 있다.
- TLV62569 VIN 핀에 최대한 가깝게 둔다.

### 출력 capacitor

| 역할 | 후보 | 판단 |
|---|---|---|
| C_OUT1 | Samsung `CL10A226MP8NUNE`, LCSC `C86295` | 22uF, 10V, X5R, 0603 |
| C_OUT2 | Samsung `CL10A226MP8NUNE`, LCSC `C86295` | 22uF, 10V, X5R, 0603 |
| C_OUT_HF | 0.1uF 0603 X7R/X5R | 고주파 decoupling |

선정 이유:

- TLV62569 출력 capacitor 권장 범위 10uF~47uF 안에 nominal 44uF로 들어간다.
- 실제 MLCC는 DC bias로 유효 용량이 줄기 때문에 22uF 1개보다 2개가 안전하다.
- 출력 capacitor는 inductor 뒤의 `+3V3` rail에 가깝게 둔다.

주의:

- 출력 capacitor를 과하게 늘리면 안정성 검토가 더 필요하다.
- v1에서는 `2 x 22uF` 이상으로 과하게 늘리지 않는다.

### Feedback resistor

| 역할 | 후보 | 판단 |
|---|---|---|
| R_TOP | 453kΩ, 0603, 1% | +3V3에서 FB로 |
| R_BOT | YAGEO `RC0603FR-07100KL`, LCSC `C14675` | FB에서 GND로 |

선정 이유:

- `R_BOT = 100kΩ`은 TI forum에서 언급된 noise sensitivity 측면에서도 무난한 값이다.
- `R_TOP = 453kΩ`을 쓰면 출력이 약 3.318V로 맞는다.
- 1% 저항을 사용한다.

대안:

- 정확히 3.300V에 가깝게 가려면 `R_TOP = 450kΩ`, `R_BOT = 100kΩ`도 가능하다.
- JLCPCB/LCSC 매칭이 쉬운 쪽을 최종 BOM에서 선택한다.

### EN 처리

| 역할 | 후보 | 판단 |
|---|---|---|
| R_EN | 100kΩ, 0603, 1% | EN을 +5V에 pull-up |
| TP_EN_REG | test pad | EN 상태 확인용 |

선정 이유:

- 별도 전원 sequencing이 필요 없으므로 X1200 5V가 들어오면 3.3V rail이 바로 켜지게 한다.
- 필요하면 bring-up 때 EN test pad로 강제 제어할 수 있다.

### PG 처리

| 역할 | 후보 | 판단 |
|---|---|---|
| R_PG | 499kΩ 또는 100kΩ, 0603 | PG pull-up |
| TP_PG | test pad | power-good 확인용 |

권장:

```text
PG -> 499kΩ -> +3V3
PG -> TP_PG
```

PG는 필수 기능은 아니지만, 1장 제작에서는 3.3V rail이 정상으로 올라왔는지 확인하는 디버깅 포인트로 유용하다.

## 5V 입력 보호

TLV62569 앞단만 보면 필수는 아니지만, 보드 전체 안정성을 위해 `+5V` 입력에 보호를 둔다.

| 역할 | 후보 | 판단 |
|---|---|---|
| F1 | Brightking `SMD1206B200TF`, LCSC `C269122` | 6V, hold 2A, 1206 resettable fuse |
| 대안 | JDTfuse `ASMD1206-150`, LCSC `C135341` | 6V, hold 1.5A |

권장:

`SMD1206B200TF / C269122`

이유:

- X1200에서 보드로 들어오는 5V 입력 전체를 보호한다.
- ESP32/DAC/마이크/PAM8403을 모두 고려하면 1.5A보다 2A가 v1에서 덜 빡빡하다.
- 스피커 볼륨을 낮게 쓸 계획이지만, bring-up 중 실수 대비 여유가 있는 편이 낫다.

## Test pad

TLV62569 전원부에는 다음 test pad를 둔다.

```text
TP_5V_IN
TP_5V_AFTER_FUSE
TP_3V3
TP_GND
TP_EN_REG
TP_PG
```

보드 1장 제작에서는 이 test pad들이 사실상 필수다.

## Layout 우선순위

TLV62569는 부품값만 맞아서는 부족하다. PCB 배치가 중요하다.

우선순위:

1. `VIN capacitor`를 TLV62569 VIN/GND에 최대한 가깝게 둔다.
2. `SW node` 면적을 작게 한다.
3. `SW -> inductor -> output capacitor` 경로를 짧게 한다.
4. feedback divider는 SW node와 inductor에서 떨어뜨린다.
5. GND plane을 끊지 않는다.
6. `+3V3`는 ESP32, INMP441, PCM5102A로 충분한 폭으로 보낸다.
7. PAM8403의 큰 스피커 전류 경로와 TLV feedback 경로를 떨어뜨린다.

## 승인 요청안

TLV62569 주변 부품은 다음으로 1차 확정하는 것을 추천한다.

```text
U_REG:    TLV62569PDDCR / C398365
L1:       NR5040-2R2MTSX01 / C22459305 / 2.2uH / Isat 5A
C_IN1:    CL21A106KAYNNNE / C15850 / 10uF 25V X5R 0805
C_IN2:    CC0603KRX7R9BB104 / C14663 / 0.1uF 50V X7R 0603
C_OUT1:   CL10A226MP8NUNE / C86295 / 22uF 10V X5R 0603
C_OUT2:   CL10A226MP8NUNE / C86295 / 22uF 10V X5R 0603
C_OUT_HF: CC0603KRX7R9BB104 / C14663 / 0.1uF 50V X7R 0603
R_TOP:    RT0603BRD07453KL / C861412 / 453kΩ 0603 0.1%
R_BOT:    RC0603FR-07100KL / C14675 / 100kΩ 0603 1%
R_EN:     RC0603FR-07100KL / C14675 / 100kΩ 0603 1%
R_PG:     RC0603FR-07499KL / C131054 / 499kΩ 0603 1%
F1:       SMD1206B200TF / C269122 / 6V 2A resettable fuse
```

## 2026-08-09 승인 결과

사용자 승인으로 TLV62569 3.3V 전원부 후보를 v1 기준 확정한다.

확정 범위:

- TLV62569 본체
- 2.2uH shielded inductor
- 입력/output capacitor 구성
- 3.3V feedback resistor 값
- EN pull-up
- PG pull-up/test pad
- 5V 입력 polyfuse

주의:

이 승인은 회로값 기준 승인이다. 실제 PCB에서는 layout이 같은 중요도를 가진다. `VIN capacitor`, `SW node`, `inductor`, `output capacitor`, `feedback divider`, `GND plane` 배치를 데이터시트 기준으로 다시 검토한다.

## 남은 확인

- TLV62569 footprint가 `PDDCR` 패키지와 정확히 맞는지 확인
- JLCPCB에서 `C22459305`, `C15850`, `C86295`, `C14663`, `C269122`, `C861412`, `C131054`가 assembly 가능으로 뜨는지 확인

## 참고 자료

- TI TLV62569 product page: https://www.ti.com/product/TLV62569
- TLV62569 datasheet via DigiKey: https://www.digikey.com/en/htmldatasheets/production/2051322/0/0/1/tlv62569pddct.html
- TI E2E inductor current rating: https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/843991/tlv62569-inductor-current-rating
- TI E2E feedback resistor note: https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/960503/tlv62569-feedback-resistor-and-feed-forward-cap-setting
- TI E2E output capacitor discussion: https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1294590/tlv62569-schematic-review
- JLCPCB `RT0603BRD07453KL C861412`: https://jlcpcb.com/partdetail/YAGEO-RT0603BRD07453KL/C861412
- JLCPCB `RC0603FR-07499KL C131054`: https://jlcpcb.com/partdetail/YAGEO-RC0603FR07499KL/C131054
