# 2026-08-09 INMP441 3마이크/헤드셋 커넥터 주변 회로 검토

## 목적

v1 커스텀 PCB에서는 헤드셋 안의 `INMP441` 마이크 3개를 외부 PCB의 `XH2.54 5P` 커넥터 3개로 연결한다.

목표는 지금 ESP32 개발보드와 점퍼선으로 성공한 구조를 커스텀 PCB에서도 그대로 재현하는 것이다.

- 주변음 L/R INMP441 2개
- 사용자 음성 INMP441 1개
- 주변음 L/R은 `BCLK`, `WS`, `SD`를 공유
- 사용자 음성은 별도 `VOICE_SD`
- `SEL` / `L/R`은 PCB까지 끌고 오지 않고 마이크 쪽에서 고정
- 각 마이크는 5선 하네스 기준

## 결론

v1은 개별 5P 커넥터 3개로 간다. 이 블록은 v1 회로도 반영 기준으로 승인한다.

```text
J_AMB_L  -> 주변음 왼쪽 INMP441
J_AMB_R  -> 주변음 오른쪽 INMP441
J_VOICE  -> 사용자 음성 INMP441
```

각 5P 커넥터 pin 순서는 모두 동일하게 한다.

```text
Pin 1: +3V3
Pin 2: GND
Pin 3: BCLK
Pin 4: WS
Pin 5: SD
```

이렇게 하면 마이크 커넥터를 서로 바꿔 꽂아도 전원 pin 위치는 같으므로 즉시 파손될 가능성이 낮다. 대신 채널이 잘못 잡히거나 데이터가 다른 bus로 들어가므로 소프트웨어/실크 기준으로 다시 꽂으면 된다.

PCB와 헤드셋 사이에는 `SEL/LR` 선을 추가하지 않는다. `SEL/LR`은 마이크 모듈 또는 mic carrier 안에서 고정한다.

## 2026-08-09 재검토 결과

INMP441/헤드셋 커넥터 블록은 v1 기준으로 다음 구조를 승인한다.

```text
+-------------------- 헤드셋 내부 --------------------+
|                                                     |
|  [INMP441 주변 L] -- 5선 --> J_AMB_L                |
|  [INMP441 주변 R] -- 5선 --> J_AMB_R                |
|  [INMP441 사용자] -- 5선 --> J_VOICE                |
|                                                     |
|  각 마이크의 SEL/LR은 헤드셋 내부에서 고정          |
|  SEL 선은 외부 PCB까지 끌고 오지 않음               |
+-------------------------+---------------------------+
                          |
                          | XH2.54 5P 하네스 3개
                          v
+-------------------- 외부 커스텀 PCB ----------------+
|                                                     |
|  J_AMB_L  J_AMB_R  J_VOICE                          |
|     |        |        |                              |
|     +-- AMB I2S bus   +-- AUD I2S input bus          |
|                                                     |
|  ESP32-S3-MINI                                       |
|    GPIO4/5/6  <- 주변음 L/R                          |
|    GPIO7/8/9  <- 사용자 음성                         |
|                                                     |
+-----------------------------------------------------+
```

TDK 공식 제품 페이지 기준 `INMP441`은 `Production (NRND)`로 표시된다. 따라서 장기 양산용 마이크 IC로는 v2에서 대안을 다시 볼 필요가 있다. 하지만 v1은 INMP441 raw IC를 PCB에 직접 실장하는 것이 아니라, 이미 테스트한 INMP441 모듈 3개를 헤드셋 내부에 넣고 외부 PCB와 연결하는 구조다. 현재 성공한 입력 코드/배선을 재현하는 것이 우선이므로 v1에서는 INMP441 모듈 3개를 유지한다.

TDK 제품 페이지의 전기 특성 기준으로 INMP441은 typ. current consumption이 약 `2.2mA`다. 세 개를 써도 마이크 자체 전류는 대략 `6.6mA` 수준이므로, v1의 `+3V3` rail에서 전류가 부족해지는 주 원인은 마이크가 아니라 ESP32-S3와 배선/전원 안정성이다.

v1에서 가장 중요한 우선순위:

1. 세 마이크 커넥터의 pin 순서를 모두 같게 해서 오삽입 피해를 줄인다.
2. 주변음 L/R은 `AMB_SD` 공유 + `SEL/LR` 반대 고정으로 좌우를 구분한다.
3. 사용자 음성은 `VOICE_SD` 단독 line을 사용한다.
4. `SD` line에는 100k pulldown을 둔다.
5. `BCLK`, `WS` clock line에는 ESP32 가까이에 22R series resistor를 둔다.
6. I2S 하네스는 가능하면 짧게 유지하고, PAM8403 스피커 출력선과 떨어뜨린다.

데이터시트 근거:

- INMP441은 I2S 24-bit digital microphone이고, `L/R` pin으로 left/right channel slot을 결정한다.
- stereo 구성에서는 left/right 마이크의 `SD` pin을 같은 data line에 묶는 구성이 가능하다.
- `SD`는 자신이 출력하지 않는 구간에 tri-state가 되며, common data line에는 100k pulldown이 권장된다.
- 전원은 1.8V~3.3V 범위에서 동작 가능하고, v1에서는 ESP32/PCM5102A와 같은 `+3V3` rail을 쓴다.
- 각 마이크 VDD 근처에는 0.1uF decoupling capacitor가 필요하다.
- VDD가 공급되지 않은 상태에서 `SCK/WS` clock을 계속 넣는 것은 권장되지 않는다. v1에서는 마이크와 ESP32가 같은 `+3V3` rail을 쓰므로 정상 전원 순서에서는 문제가 작지만, 마이크 커넥터 hot-plug는 피한다.

## 전체 연결

```text
ESP32 GPIO4  -> R_AMB_BCLK 22R -> AMB_BCLK -> J_AMB_L pin3 + J_AMB_R pin3
ESP32 GPIO5  -> R_AMB_WS   22R -> AMB_WS   -> J_AMB_L pin4 + J_AMB_R pin4
ESP32 GPIO6  <- AMB_SD          <- J_AMB_L pin5 + J_AMB_R pin5
AMB_SD       -> R_AMB_SD_PD 100k -> GND

ESP32 GPIO7  -> R_AUD_BCLK 22R -> AUD_BCLK -> J_VOICE pin3 + PCM5102A BCK
ESP32 GPIO8  -> R_AUD_WS   22R -> AUD_WS   -> J_VOICE pin4 + PCM5102A LRCK
ESP32 GPIO9  <- VOICE_SD        <- J_VOICE pin5
VOICE_SD     -> R_VOICE_SD_PD 100k -> GND
```

`AUD_BCLK`, `AUD_WS`는 사용자 음성 마이크와 PCM5102A가 공유한다. 이것은 audio가 자동으로 스피커로 흐른다는 뜻이 아니라, 같은 clock 기준으로 입력과 출력을 동작시키기 위한 것이다.

## 주변음 L/R shared SD 구조

INMP441의 `SD` output은 자신이 선택된 channel을 출력할 때만 drive하고, 나머지 시간에는 tri-state가 된다. 따라서 주변음 L/R 두 마이크의 `SD`를 같은 `AMB_SD`에 묶을 수 있다.

```text
ambient L SEL/LR -> GND
ambient R SEL/LR -> +3V3

ambient L SD ----+
                 +---- AMB_SD ---- ESP32 GPIO6
ambient R SD ----+

AMB_SD -> 100k -> GND
```

`AMB_SD`의 100k pulldown은 두 마이크가 모두 SD를 drive하지 않는 짧은 구간에 data line이 떠 있는 것을 줄이기 위한 부품이다.

## 사용자 음성 마이크

사용자 음성 INMP441은 단독 data line을 쓴다.

```text
voice SEL/LR -> GND
voice SD     -> VOICE_SD -> ESP32 GPIO9
VOICE_SD     -> 100k -> GND
```

사용자 음성은 mono로만 쓰므로 `SEL/LR`은 GND에 고정한다. 이때 voice sample은 left channel 위치로 들어온다.

## SEL / L/R 고정

`SEL`은 PCB 커넥터까지 끌고 오지 않는다.

각 마이크 쪽에서 다음처럼 고정한다.

| 마이크 | SEL/LR 연결 | 의미 |
|---|---|---|
| 주변음 L | GND | left channel |
| 주변음 R | +3V3 | right channel |
| 사용자 음성 | GND | left channel mono |

마이크 모듈을 쓰는 경우 모듈의 `L/R`, `SEL`, 또는 `LR` 표기 pin을 위 기준으로 고정한다. raw INMP441 IC 또는 별도 mic carrier를 만들 경우 `CHIPEN`은 `+3V3`에 묶어 항상 enable한다.

왜 SEL을 6번째 선으로 빼지 않는가:

- v1 배선은 이미 좌/우/사용자 역할이 고정되어 있다.
- SEL은 동작 중 바꿀 필요가 없다.
- SEL을 PCB까지 끌고 오면 하네스가 5선에서 6선으로 늘고, 오삽입/단선 포인트도 늘어난다.
- PCB 입장에서는 `SD`가 어느 channel slot에 나오는지만 알면 되므로, SEL은 마이크 근처에서 납땜/점퍼로 고정하는 편이 단순하다.

사용자 음성 마이크는 `SEL/LR -> GND`로 고정한다. 필요하면 right slot으로 바꿀 수는 있지만, v1 firmware와 문서 기준은 left slot mono다.

`SEL/LR` 고정은 하네스가 아니라 마이크 모듈 쪽 납땜 작업이다. 즉, 외부 PCB 커넥터는 계속 5선이고, 마이크별 역할은 헤드셋 내부에서 다음처럼 물리적으로 고정된다.

```text
AMB_L  module SEL/LR -> module GND
AMB_R  module SEL/LR -> module VDD
VOICE  module SEL/LR -> module GND
```

## 실제 INMP441 모듈 쪽 배선

시중 INMP441 breakout module은 pin 이름이 조금씩 다르게 적혀 있을 수 있다. PCB 쪽 net 이름과 모듈 pin 이름을 다음처럼 대응한다.

| PCB 커넥터 net | 흔한 모듈 표기 | 의미 |
|---|---|---|
| `+3V3_MIC` | `VDD`, `VCC`, `3V3` | 마이크 전원 |
| `GND` | `GND` | ground |
| `BCLK` | `SCK`, `BCLK`, `CLK` | I2S bit clock |
| `WS` | `WS`, `LRCLK`, `LRCK` | I2S word select |
| `SD` | `SD`, `DOUT`, `DATA` | I2S data output |
| 없음 | `L/R`, `LR`, `SEL` | 마이크 쪽에서 고정 |

중요:

- `L/R`, `LR`, `SEL` pin은 절대 floating으로 두지 않는다.
- v1 PCB의 5P 커넥터에는 `SEL` 선이 없으므로, 마이크 모듈 쪽에서 짧은 점퍼선이나 solder bridge로 `GND` 또는 `VDD`에 고정한다.
- module에 `CHIPEN`, `EN`이 따로 노출되어 있으면 `+3V3`에 고정한다. 일반적인 INMP441 breakout은 이미 enable 처리되어 있을 가능성이 높지만, 실물 pin label을 보고 확인한다.

마이크 쪽 고정 배선은 다음처럼 생각하면 된다.

```text
ambient L module:
  VDD  <- J_AMB_L pin1 +3V3
  GND  <- J_AMB_L pin2 GND
  SCK  <- J_AMB_L pin3 AMB_BCLK
  WS   <- J_AMB_L pin4 AMB_WS
  SD   -> J_AMB_L pin5 AMB_SD
  L/R  -> GND, module side local fixed

ambient R module:
  VDD  <- J_AMB_R pin1 +3V3
  GND  <- J_AMB_R pin2 GND
  SCK  <- J_AMB_R pin3 AMB_BCLK
  WS   <- J_AMB_R pin4 AMB_WS
  SD   -> J_AMB_R pin5 AMB_SD
  L/R  -> VDD, module side local fixed

voice module:
  VDD  <- J_VOICE pin1 +3V3
  GND  <- J_VOICE pin2 GND
  SCK  <- J_VOICE pin3 AUD_BCLK
  WS   <- J_VOICE pin4 AUD_WS
  SD   -> J_VOICE pin5 VOICE_SD
  L/R  -> GND, module side local fixed
```

즉, PCB와 헤드셋 사이 하네스는 계속 5선이고, `SEL/LR` 고정은 헤드셋 내부 마이크 모듈 근처에서 끝난다.

## 커넥터 pinout

### J_AMB_L

| Pin | Net | 하네스 destination |
|---:|---|---|
| 1 | `+3V3_MIC` | ambient L VDD |
| 2 | `GND` | ambient L GND |
| 3 | `AMB_BCLK` | ambient L SCK |
| 4 | `AMB_WS` | ambient L WS |
| 5 | `AMB_SD` | ambient L SD |

마이크 쪽 고정:

```text
ambient L SEL/LR -> GND
ambient L CHIPEN -> +3V3, 모듈에서 이미 처리되어 있으면 추가 배선 없음
```

### J_AMB_R

| Pin | Net | 하네스 destination |
|---:|---|---|
| 1 | `+3V3_MIC` | ambient R VDD |
| 2 | `GND` | ambient R GND |
| 3 | `AMB_BCLK` | ambient R SCK |
| 4 | `AMB_WS` | ambient R WS |
| 5 | `AMB_SD` | ambient R SD |

마이크 쪽 고정:

```text
ambient R SEL/LR -> +3V3
ambient R CHIPEN -> +3V3, 모듈에서 이미 처리되어 있으면 추가 배선 없음
```

### J_VOICE

| Pin | Net | 하네스 destination |
|---:|---|---|
| 1 | `+3V3_MIC` | voice VDD |
| 2 | `GND` | voice GND |
| 3 | `AUD_BCLK` | voice SCK |
| 4 | `AUD_WS` | voice WS |
| 5 | `VOICE_SD` | voice SD |

마이크 쪽 고정:

```text
voice SEL/LR -> GND
voice CHIPEN -> +3V3, 모듈에서 이미 처리되어 있으면 추가 배선 없음
```

## 전원 decoupling

INMP441은 VDD 근처에 0.1uF decoupling capacitor가 필요하다.

v1에서는 두 위치를 구분한다.

### PCB 쪽

PCB 커넥터 cluster 근처에 microphone rail bulk를 둔다.

```text
+3V3_MIC -> C_MIC_CONN_BULK 10uF -> GND
+3V3_MIC -> C_MIC_CONN_DEC  0.1uF -> GND
```

이 capacitor는 헤드셋으로 나가는 3.3V rail 전체를 보강한다.

### 마이크 쪽

마이크 모듈 또는 mic carrier 쪽에는 각 마이크마다 decoupling을 둔다.

```text
INMP441 VDD -> 0.1uF -> GND
가능하면 VDD -> 1uF -> GND 추가
```

이미 INMP441 breakout module을 쓰는 경우 대부분 0.1uF가 모듈에 들어있을 가능성이 높다. 그래도 하네스가 길어지면 mic carrier 쪽에 1uF를 추가할 수 있는 footprint를 두는 편이 안전하다.

v1에서 INMP441 모듈을 직접 헤드셋 안에 붙이는 경우:

- 모듈 위 decoupling이 확인되면 추가 capacitor 없이 시작 가능
- 모듈 위 capacitor 유무가 불확실하면 마이크 근처에 `0.1uF`를 추가할 자리 확보
- 하네스가 길어져 잡음/끊김이 보이면 마이크 근처 `1uF` 추가를 검토

### PCB 쪽 3.3V net 이름

세 마이크 커넥터는 같은 `+3V3_MIC` rail을 쓴다. 이 rail은 별도 regulator가 아니라 보드의 `+3V3`에서 분기한 net이다.

```text
+3V3 -> +3V3_MIC -> J_AMB_L pin1
                 -> J_AMB_R pin1
                 -> J_VOICE pin1
```

`+3V3_MIC`라는 net 이름을 쓰는 이유는 마이크 커넥터 구역의 전원 분기를 회로도에서 눈에 띄게 하기 위해서다. 전기적으로는 TLV62569가 만든 `+3V3`와 같은 전원이다.

## series resistor / jumper

### clock line

ESP32가 drive하는 clock line에는 22R series resistor를 둔다.

| Ref | 연결 | 기본값 |
|---|---|---:|
| `R_AMB_BCLK` | ESP32 GPIO4 -> `AMB_BCLK` | 22R |
| `R_AMB_WS` | ESP32 GPIO5 -> `AMB_WS` | 22R |
| `R_AUD_BCLK` | ESP32 GPIO7 -> `AUD_BCLK` | 22R |
| `R_AUD_WS` | ESP32 GPIO8 -> `AUD_WS` | 22R |

이 resistor는 ESP32 pin 가까이에 둔다.

주의:

- 최종 회로도에서는 `R_AUD_BCLK`, `R_AUD_WS`를 공통 source resistor로 한 번만 두고, 그 뒤에서 voice mic과 PCM5102A로 branch한다.
- PCM5102A 문서에서도 같은 부품명을 쓰므로 DAC 쪽 BCK/LRCK용 22R을 별도로 추가하지 않는다.
- `SPK_DOUT -> PCM5102A DIN`은 별도 22R을 유지한다.

### data line

data line에는 100k pulldown을 둔다.

| Ref | 연결 | 기본값 |
|---|---|---:|
| `R_AMB_SD_PD` | `AMB_SD` -> GND | 100k |
| `R_VOICE_SD_PD` | `VOICE_SD` -> GND | 100k |

debug 편의를 위해 각 SD line에는 0R jumper footprint를 둘 수 있다.

| Ref | 연결 | 기본값 |
|---|---|---:|
| `R_AMB_SD_LINK` | `AMB_SD` -> ESP32 GPIO6 | 0R |
| `R_VOICE_SD_LINK` | `VOICE_SD` -> ESP32 GPIO9 | 0R |

이 0R은 필수는 아니지만, 첫 PCB bring-up에서 특정 line을 끊어 확인할 수 있어서 유용하다.

## 하네스 길이와 배선

I2S는 긴 외부 케이블용 인터페이스가 아니다. v1에서는 짧은 헤드셋 하네스라는 조건으로 간다.

권장:

- 가능하면 각 마이크 하네스는 20cm 이하
- MVP에서 최대 30cm 정도를 목표
- 50cm 이상은 불안정 가능성이 커지므로 별도 buffer/차동 전송 검토 필요
- `BCLK`와 `WS`는 스피커 출력선, PAM8403 주변, USB D+/D-와 떨어뜨린다.
- 가능하면 ribbon cable pin 순서를 그대로 유지한다.

하네스 pin 순서:

```text
3V3 - GND - BCLK - WS - SD
```

GND가 3V3와 clock 사이에 있어 전원/신호 기준점 역할을 한다. v1에서는 shield cable까지 요구하지 않지만, 잡음이 심하면 GND 포함 twisted pair 또는 shielded cable을 검토한다.

권장 하네스 구성:

| 선 | 역할 | 배선 주의 |
|---|---|---|
| `3V3` | 마이크 전원 | 세 마이크에 같은 3.3V rail 사용 |
| `GND` | 기준 전위 | 가능하면 각 마이크 하네스마다 반드시 포함 |
| `BCLK` | I2S bit clock | 스피커 출력선과 떨어뜨림 |
| `WS` | I2S word select | `BCLK`와 같은 경로로 짧게 이동 |
| `SD` | 마이크 data | ambient는 L/R 공유, voice는 단독 |

커넥터/하네스 실크 추천:

```text
J_AMB_L   1:3V3 2:GND 3:BCLK 4:WS 5:SD   SEL=GND
J_AMB_R   1:3V3 2:GND 3:BCLK 4:WS 5:SD   SEL=3V3
J_VOICE   1:3V3 2:GND 3:BCLK 4:WS 5:SD   SEL=GND
```

PCB 위에는 `SEL` pin이 없으므로, 실크에는 `SEL fixed on mic side` 문구를 작게 남긴다.

### pin 1 방향 검수

XH2.54 header는 단순하지만, 실제 사고는 대부분 pin 1 방향에서 난다.

회로도/PCB/하네스에서 같은 기준을 쓴다.

```text
PCB connector front view 기준:
Pin 1 = +3V3
Pin 2 = GND
Pin 3 = BCLK
Pin 4 = WS
Pin 5 = SD
```

PCB silkscreen:

```text
J_AMB_L
1 +3V3
2 GND
3 BCLK
4 WS
5 SD
SEL=GND ON MIC
```

하네스 라벨:

```text
AMB_L  1 red=3V3  2 black=GND  3 BCLK  4 WS  5 SD
AMB_R  1 red=3V3  2 black=GND  3 BCLK  4 WS  5 SD
VOICE  1 red=3V3  2 black=GND  3 BCLK  4 WS  5 SD
```

실제 색상은 가진 선 색에 맞춰 바꿔도 되지만, `3V3`와 `GND`만큼은 매번 같은 색으로 고정한다.

## 잘못 꽂았을 때의 리스크

v1에서는 세 마이크 커넥터 pinout을 동일하게 유지한다.

장점:

- `J_AMB_L`, `J_AMB_R`, `J_VOICE`를 서로 바꿔 꽂아도 3V3/GND 위치는 같다.
- 실수 시 마이크가 다른 bus로 들어갈 뿐, 전원 reverse보다 덜 위험하다.
- 소프트웨어 RMS/log로 잘못 꽂은 connector를 찾아낼 수 있다.

주의:

- XH housing 없이 Dupont wire로 뒤집어 꽂으면 위험하다.
- PCB에는 각 connector 옆에 `L`, `R`, `VOICE`, `1:3V3`, `2:GND`를 크게 표시한다.
- 하네스에도 라벨을 붙인다.

### 오삽입별 영향

| 상황 | 예상 결과 | 파손 위험 |
|---|---|---|
| `J_AMB_L`과 `J_AMB_R`를 서로 바꿈 | 좌우가 뒤집힘 | 낮음 |
| `J_VOICE`를 `J_AMB_L/R`에 꽂음 | 사용자 음성이 ambient bus로 들어감 | 낮음 |
| `J_AMB_L/R`를 `J_VOICE`에 꽂음 | 주변음 한쪽이 voice bus로 들어감 | 낮음 |
| XH housing 없이 Dupont으로 pin 순서를 뒤집음 | 3V3/GND/신호가 뒤섞임 | 높음 |
| speaker 2P를 mic 5P에 억지로 연결 | 전원/출력 쇼트 가능 | 높음 |

따라서 v1에서는 가능하면 XH housing을 쓰고, Dupont 낱선으로 바로 꽂는 방식을 피한다. 초기 bring-up용 Dupont을 써야 한다면 커넥터 옆에 pin 1 방향 표시를 크게 두고 멀티미터로 `3V3/GND`를 먼저 확인한다.

## 추천 주변 부품

### connector

| 용도 | 추천 |
|---|---|
| `J_AMB_L` | XYECONN `XY-XH2.54-5PZZ`, LCSC `C53201004`, XH2.54 5P through-hole |
| `J_AMB_R` | XYECONN `XY-XH2.54-5PZZ`, LCSC `C53201004`, XH2.54 5P through-hole |
| `J_VOICE` | XYECONN `XY-XH2.54-5PZZ`, LCSC `C53201004`, XH2.54 5P through-hole |

주문/조립 주의:

- LCSC `C53201004`는 XH2.54 5P through-hole이며 전류 정격 2A, 전압 정격 250V로 확인된다.
- JLCPCB PCBA 화면에서 `C53201004`가 바로 조립 대상으로 잡히지 않으면, 같은 XH2.54 5P through-hole 계열 중 wave soldering 지원이 보이는 `Megastar ZX-XH2.54-5PZZ / C7429635`를 대체 후보로 둔다.
- 둘 다 전기적 역할은 같지만 footprint 치수와 pin 1 방향은 반드시 JLC/EasyEDA footprint preview로 확인한다.
- XH2.54 through-hole은 SMT reflow가 아니라 wave soldering/manual assembly 영역이므로, JLC 견적 화면에서 조립 가능 여부가 최종 판단이다.

### resistor / capacitor

| 용도 | 추천 |
|---|---|
| 22R clock series | FH `RS-03K22R0FT`, LCSC `C174301`, 22Ω 0603 1% |
| 100k SD pulldown | YAGEO `RC0603FR-07100KL`, JLCPCB/LCSC `C14675`, 100kΩ 0603 1% |
| 0R debug jumper | UNI-ROYAL `0603WAF0000T5E`, LCSC `C21189`, 0Ω 0603 |
| 0.1uF decoupling | YAGEO `CC0603KRX7R9BB104`, JLCPCB/LCSC `C14663`, 100nF 50V X7R 0603 |
| 1uF optional local bulk | Kyocera AVX `0603YC105JAT2A`, JLCPCB `C2177011`, 1uF 16V X7R 0603 |
| 10uF connector bulk | Samsung `CL21A106KAYNNNE`, LCSC `C15850`, 10uF 25V X5R 0805 |

## v1 승인 부품

INMP441/헤드셋 커넥터 주변부는 다음으로 확정한다.

```text
J_AMB_L:          XY-XH2.54-5PZZ / C53201004
J_AMB_R:          XY-XH2.54-5PZZ / C53201004
J_VOICE:          XY-XH2.54-5PZZ / C53201004
J_AMB_L/R/VOICE assembly alternative: Megastar ZX-XH2.54-5PZZ / C7429635

R_AMB_BCLK:       RS-03K22R0FT / C174301 / 22R
R_AMB_WS:         RS-03K22R0FT / C174301 / 22R
R_AUD_BCLK:       RS-03K22R0FT / C174301 / 22R
R_AUD_WS:         RS-03K22R0FT / C174301 / 22R

R_AMB_SD_PD:      RC0603FR-07100KL / C14675 / 100k
R_VOICE_SD_PD:    RC0603FR-07100KL / C14675 / 100k
R_AMB_SD_LINK:    0603WAF0000T5E / C21189 / 0R optional
R_VOICE_SD_LINK:  0603WAF0000T5E / C21189 / 0R optional

C_MIC_CONN_BULK:  CL21A106KAYNNNE / C15850 / 10uF
C_MIC_CONN_DEC:   CC0603KRX7R9BB104 / C14663 / 0.1uF
```

마이크 쪽 decoupling:

```text
각 INMP441 VDD-GND: 0.1uF 필수
각 INMP441 VDD-GND: 1uF optional
```

## 회로도 작성용 netlist 초안

KiCad의 `I2S Microphones` 페이지에는 아래 흐름으로 그린다.

```text
ESP32-S3-MINI
  GPIO4 -> R_AMB_BCLK 22R -> AMB_BCLK
  GPIO5 -> R_AMB_WS   22R -> AMB_WS
  GPIO6 <- R_AMB_SD_LINK 0R <- AMB_SD
  AMB_SD -> R_AMB_SD_PD 100k -> GND

  GPIO7 -> R_AUD_BCLK 22R -> AUD_BCLK
  GPIO8 -> R_AUD_WS   22R -> AUD_WS
  GPIO9 <- R_VOICE_SD_LINK 0R <- VOICE_SD
  VOICE_SD -> R_VOICE_SD_PD 100k -> GND

+3V3 -> +3V3_MIC
+3V3_MIC -> C_MIC_CONN_BULK 10uF -> GND
+3V3_MIC -> C_MIC_CONN_DEC  0.1uF -> GND

J_AMB_L
  pin1 +3V3_MIC
  pin2 GND
  pin3 AMB_BCLK
  pin4 AMB_WS
  pin5 AMB_SD

J_AMB_R
  pin1 +3V3_MIC
  pin2 GND
  pin3 AMB_BCLK
  pin4 AMB_WS
  pin5 AMB_SD

J_VOICE
  pin1 +3V3_MIC
  pin2 GND
  pin3 AUD_BCLK
  pin4 AUD_WS
  pin5 VOICE_SD
```

`AUD_BCLK`, `AUD_WS`는 `PCM5102A` 쪽으로도 이어진다. 회로도에서는 `R_AUD_BCLK`, `R_AUD_WS`를 한 번만 두고, 그 뒤 net을 voice mic과 DAC로 분기한다.

## test pad

bring-up을 위해 다음 test pad를 둔다.

```text
TP_AMB_BCLK
TP_AMB_WS
TP_AMB_SD
TP_AUD_BCLK
TP_AUD_WS
TP_VOICE_SD
TP_MIC_3V3
TP_MIC_GND
```

정상 확인 기준:

- `TP_MIC_3V3`가 3.3V 근처다.
- `AMB_BCLK`, `AMB_WS`, `AUD_BCLK`, `AUD_WS`가 ESP32에서 출력된다.
- `AMB_SD`는 주변 L/R 각각에 말했을 때 좌/우 RMS가 다르게 변한다.
- `VOICE_SD`는 사용자 음성 마이크에 말했을 때만 크게 변한다.
- `AMB_SD`, `VOICE_SD`가 완전히 floating 상태로 흔들리지 않는다.

## bring-up 전 연속성 체크

전원을 넣기 전에 멀티미터로 아래를 확인한다.

| 체크 | 정상 |
|---|---|
| 각 5P 커넥터 pin1과 `TP_MIC_3V3` | 연결됨 |
| 각 5P 커넥터 pin2와 `TP_MIC_GND` | 연결됨 |
| `+3V3_MIC`와 `GND` | 쇼트 아님 |
| `AMB_SD`와 `GND` | 100k 근처로 보임 |
| `VOICE_SD`와 `GND` | 100k 근처로 보임 |
| `AMB_BCLK`, `AMB_WS`, `AUD_BCLK`, `AUD_WS`와 GND | 쇼트 아님 |

마이크 모듈을 꽂기 전에도 한 번, 꽂은 후에도 한 번 확인한다. 특히 `AMB_R`의 `SEL/LR -> VDD` 고정이 빠지면 왼쪽/오른쪽 구분이 무너진다.

## layout 기준

- `R_AMB_BCLK`, `R_AMB_WS`, `R_AUD_BCLK`, `R_AUD_WS`는 ESP32 pin 가까이에 둔다.
- `R_AMB_SD_PD`, `R_VOICE_SD_PD`는 ESP32 input 쪽에 둔다.
- `J_AMB_L`, `J_AMB_R`, `J_VOICE`는 실크를 크게 넣고 서로 간격을 둔다.
- 커넥터 방향이 모두 같게 배치한다.
- `AMB_BCLK/AMB_WS`는 두 주변음 커넥터로 같은 길이에 가깝게 branch한다.
- 마이크 data/clock line은 PAM8403 speaker output과 떨어뜨린다.
- XH through-hole pad 주변에 strain relief용 나사 구멍이나 cable tie hole을 둘 수 있으면 좋다.

## v1에서 제외

- SEL을 PCB까지 끌고 오는 6선 하네스
- 각 마이크별 별도 BCLK/WS
- I2S line buffer/level shifter
- I2S over differential pair
- 마이크 하네스용 TVS/ESD array
- 통합 15P/17P connector

## 남은 확인

- 실제 사용하는 INMP441 module의 pin label이 `VDD/GND/SCK/WS/SD/LR`인지 확인
- 모듈에 `CHIPEN`/`EN`이 노출되어 있는지, 이미 VDD에 묶여 있는지 확인
- 모듈의 `L/R`, `LR`, `SEL` pin을 실제로 GND/VDD에 고정할 수 있는 납땜 위치 확인
- XH2.54 5P through-hole header가 JLCPCB 조립 대상인지 BOM 단계에서 확인. `C53201004`가 안 잡히면 `C7429635` 등 wave soldering 지원 5P XH 대체 후보 사용
- 하네스 실제 길이와 헤드셋 내부 고정 방법 확인
- 주변 L/R 물리 위치와 `SEL` 고정이 뒤바뀌지 않았는지 실물 조립 때 확인
- INMP441이 `Production (NRND)`이므로 장기 양산용 대체 마이크는 v2에서 검토

## 참고 자료

- TDK Product Center `INMP441`: https://product.tdk.com/en/search/sw_piezo/mic/mems-mic/info?part_no=INMP441
- INMP441 datasheet via DigiKey: https://www.digikey.in/en/htmldatasheets/production/1431884/0/0/1/inmp441-datasheet.html
- LCSC `XY-XH2.54-5PZZ C53201004`: https://www.lcsc.com/product-detail/C53201004.html
- JLCPCB `ZX-XH2.54-5PZZ C7429635`: https://jlcpcb.com/partdetail/ZX-XH2.54-5PZZ/C7429635
- LCSC `RS-03K22R0FT C174301`: https://www.lcsc.com/product-detail/C174301.html
- JLCPCB `RC0603FR-07100KL C14675`: https://jlcpcb.com/partdetail/Yageo-RC0603FR07100KL/C14675
- LCSC `0603WAF0000T5E C21189`: https://www.lcsc.com/ko/product-detail/C21189.html
