# SAFIRA 오디오 브릿지 주간 진행 및 PCB 제작 준비

기준일: 2026-08-11

## 한 줄 결론

MVP 입력은 `INMP441 3개`로 확정하고, 검증한 ESP32-WROOM-32D, PCM5102A, PAM8403 모듈을 소켓에 꽂는 `01-mvp-module-carrier V7`을 첫 제작 대상으로 둔다. 현재는 Gerber까지 생성했고 KiCad DRC도 0건이다. 다만 실제 모듈의 핀 간격과 커넥터 방향을 인쇄물 위에서 대조한 뒤 주문해야 한다.

제작은 JLCPCB fabrication only를 권장한다. 49 x 68 mm 4-layer V7을 기준으로 보드와 국제 배송에 약 4만~9만원, 직접 납땜할 소켓·커넥터·주변 수동 부품에 약 2만~5만원이 예상된다. 이미 가진 ESP32, PCM5102A, PAM8403, INMP441 3개, 스피커 2개를 다시 사지 않는다면 총 새 지출의 현실적인 범위는 약 6만~14만원이다. 최종 금액은 Gerber 업로드 후 JLCPCB의 배송 옵션을 선택한 화면에서 확정한다.

## 목표 구조

```text
헤드셋
  INMP441 ambient L + ambient R + voice
  speaker L + speaker R
        |
        | XH harness
        v
V7 module carrier
  ESP32-WROOM-32D DevKitC
  PCM5102A module
  PAM8403 module
        |
        | DevKitC Micro USB
        v
PC 또는 Raspberry Pi
  오디오 처리와 AI 모델
```

ESP32 DevKitC는 Raspberry Pi의 Micro USB에서 전원과 serial data를 받는다. PAM8403와 PCM5102A의 5V는 UPS의 별도 XH 2P 5V output에서 받는다. 모든 GND는 carrier에서 공통화하지만, PAM8403 스피커 출력의 `SPK-`는 GND가 아니다.

## 이번 주 진행 과정

### 1차: 마이크 입력 구조를 실제 녹음으로 검증

- ESP32-WROOM-32D에서 INMP441 주변음 L/R 2개와 MAX9814 아날로그 음성 마이크 1개를 동시에 읽어 30초 WAV 3개로 저장했다.
- INMP441 L/R은 같은 I2S 입력을 공유하고 SEL을 서로 반대로 고정해 좌우 채널을 구분했다.
- MAX9814는 ESP32 내장 ADC와 함께 쓸 때 지직거림, 저음 과장, 샘플링 불안정이 남았다. gain 변경과 후처리 필터도 비교했지만 INMP441 수준의 깨끗한 음성에는 도달하지 못했다.
- 결론적으로 사용자 음성도 아날로그 MAX9814 대신 INMP441을 쓰는 것이 MVP 품질과 구현 난이도 모두에서 유리하다고 판단했다.

### 2차: 실시간 오디오 bridge와 출력 안정화

- ESP32에서 받은 마이크 PCM을 Micro USB serial로 PC에 보내고, PC가 같은 serial 경로로 PCM을 되돌려 `PCM5102A -> PAM8403 -> speaker`로 출력하는 live loopback을 만들었다.
- 초기에는 20초 오디오를 70초 이상에 처리할 정도로 패킷 주기가 틀어졌다. 8 kHz, 16-bit, 160 sample, 20 ms frame으로 통일하고 task와 전송 타이밍을 조정해 실시간에 맞췄다.
- 스피커의 툭툭거림은 출력 큐를 6 frame jitter buffer로 바꿔 줄였다.
- MAX9814 ADC task를 포함하면 약 5~6초 후 데이터가 멈췄다. fake-only, INMP-only, INMP + speaker 분리 실험은 성공했으므로 USB serial, I2S INMP 입력, DAC·amp 출력 자체가 주원인은 아니었다.
- INMP 입력만 사용하는 loopback은 `realtime=1.00x`, `resync=0/0B`로 20초 동작을 확인했다.

### 3차: INMP441 3개 기준 firmware 확정

현재 기준 firmware는 다음 경로를 구현한다.

```text
ambient L/R INMP441 + voice INMP441
  -> ESP32-WROOM-32D
  -> USB serial
  -> PC 또는 Raspberry Pi
  -> USB serial
  -> ESP32-WROOM-32D
  -> PCM5102A -> PAM8403 -> speaker L/R
```

| 기능 | GPIO | 연결 |
|---|---:|---|
| 주변음 BCLK | GPIO26 | ambient L/R INMP441 BCLK |
| 주변음 WS | GPIO25 | ambient L/R INMP441 WS |
| 주변음 SD | GPIO34 | ambient L/R INMP441 SD 공유 |
| 사용자 음성 및 DAC BCLK | GPIO27 | voice INMP441 BCLK, PCM5102A BCK |
| 사용자 음성 및 DAC WS | GPIO14 | voice INMP441 WS, PCM5102A LRCK |
| 사용자 음성 SD | GPIO35 | voice INMP441 SD |
| DAC data | GPIO22 | PCM5102A DIN |

마이크 SEL은 헤드셋 쪽 INMP441 module에서 고정한다.

| 마이크 | SEL 연결 |
|---|---|
| ambient L | GND |
| ambient R | 3V3 |
| voice | GND |

### 4차: 첫 PCB 제작안 V7 생성

첫 제작안은 raw IC 보드가 아니다. 이미 동작을 확인한 module을 carrier PCB의 2.54 mm female socket에 꽂는 방식이다. 이 선택은 첫 보드에서 ESP32-S3, native USB, buck converter, raw DAC, raw amp를 한꺼번에 검증해야 하는 위험을 피한다.

V7 사양은 다음과 같다.

| 항목 | V7 결정 |
|---|---|
| PCB 크기와 층 | 49 x 68 mm, 4-layer |
| 입력 | INMP441 3개, XH 2.50 mm 5P connector 3개 |
| 출력 | PAM8403 L/R BTL 출력, XH 2.50 mm 2P connector 2개 |
| 모듈 | ESP32-WROOM-32D DevKitC, PCM5102A, PAM8403을 socket 장착 |
| carrier 전원 | UPS의 별도 XH 2P 5V output을 PCM5102A와 PAM8403에 공급 |
| 마이크 3V3 | DevKitC 3V3에서 공급하는 기본 jumper 설정 |
| 검증 | KiCad 10 DRC 0 violations, 0 unconnected pads |

V7에는 INMP441 3개 옆 0.1uF decoupling capacitor, 마이크 rail 1uF, PAM 5V rail 1uF와 100uF, 100k pull-down 4개를 추가했다. 이는 지금의 선 연결에서 동작한 전기적 구성을 PCB에서도 반복하고, 전원 변동과 입력 부동 상태를 줄이기 위한 최소 주변 부품이다.

## 이번 주의 결정

1. MVP 입력은 INMP441 3개다. MAX9814와 ESP32 internal ADC 조합은 V7에서 제외한다.
2. 첫 제작은 `01-mvp-module-carrier V7`이다. ESP32, PCM5102A, PAM8403을 직접 실장하는 2번과 ESP32-S3를 포함한 full custom 3번은 비교안으로 보관하고 주문하지 않는다.
3. 라즈베리파이 연결은 지금 검증한 Micro USB serial을 유지한다. SPI나 Bluetooth는 이 첫 PCB의 범위에 넣지 않는다.
4. V7은 bare PCB를 받아 직접 납땜한다. module socket과 XH connector는 실측 후 조정이 쉬운 through-hole 부품이므로 초기 mixed assembly보다 이 경로가 적합하다.

## 주문 전 구매 목록

### 이미 보유하거나 현재 검증에 사용한 주요 부품

아래 부품이 실제로 모두 보유되어 있다면 V7을 위해 다시 구매할 필요가 없다.

| 품목 | 수량 | V7에서의 역할 |
|---|---:|---|
| ESP32-WROOM-32D DevKitC | 1 | USB audio bridge와 INMP441 I2S 제어 |
| PCM5102A module | 1 | I2S DAC |
| PAM8403 module | 1 | stereo class-D speaker amp |
| INMP441 module | 3 | ambient L, ambient R, 사용자 음성 |
| 8 ohm 3 W speaker | 2 | headset L/R 출력 |
| Raspberry Pi 5와 USB data cable | 1 set | AI 처리와 ESP32 연결 |

### V7 carrier에 직접 실장할 주변 부품

| 품목 | 수량 | 사양과 이유 |
|---|---:|---|
| 0.1uF capacitor | 3 | 50V X7R, 0805. 각 INMP441 connector의 3V3-GND 근처에 배치 |
| 1uF capacitor | 2 | 25V X7R, 0805. microphone rail과 PAM 5V rail의 고주파 전원 변동 완화 |
| 100uF capacitor | 1 | 16V 이상, radial, 5 mm lead pitch. PAM8403 5V rail의 저주파 부하 변화 완화 |
| 100k resistor | 4 | 1 percent, 0805. ambient SD, voice SD, PAM L input, PAM R input pull-down |
| 2.54 mm jumper shunt | 2 | `JP_3V3_SRC`, `JP_DAC_VIN` 기본 선택용 |

### carrier와 헤드셋을 실제로 연결하기 위한 구매품

| 품목 | 수량 | 이유 |
|---|---:|---|
| XH 2.50 mm vertical 5P wafer | 3 | ambient L, ambient R, voice INMP441 harness용 |
| XH 2.50 mm vertical 2P wafer | 3 | speaker L, speaker R, UPS 5V input용 |
| XH 2.50 mm female housing과 crimp contact | 5P 3 set, 2P 3 set | PCB wafer의 mating side. 2.54 mm Dupont나 2.0 mm PH와 혼용하지 않음 |
| 2.54 mm female socket header, breakaway | 3 strips 이상 | ESP32, PCM5102A, PAM8403 module을 carrier에 고정. 실제 module pin row 길이에 맞춰 절단 |
| 2.54 mm male pin header | 필요한 경우 | 보유 module에 male pin이 아직 납땜되어 있지 않은 경우에만 사용 |
| UPS 5V OUT XH 2P harness | 1 | carrier의 `J_5V_IN`으로 5V 공급. pogo pin이 아닌 별도 output 사용 |
| 수축튜브, cable tie, M2 standoff 또는 절연 tape | 필요한 만큼 | 헤드셋 내 배선 strain relief와 carrier 고정 |

X1200 UPS가 아직 없다면 함께 준비한다. V7은 작은 LiPo cell을 carrier에 직접 연결하는 설계가 아니라 UPS의 조절된 5V output을 받는 설계다.

### V7에서 지금 구매하지 않는 부품

- MAX9814과 아날로그 붐마이크용 ADC 회로
- ESP32-S3-MINI-1-N8, TLV62569, USB-C, USBLC6
- PCM5102A와 PAM8403 raw IC

이 부품들은 2번과 3번 설계안의 후보이며, V7 첫 제작의 필수품이 아니다.

## 제작비와 일정 예상

### 권장 주문 방식: fabrication only

V7은 `v7-stereo-gerbers-draft.zip`을 JLCPCB quote page에 올려 bare PCB만 주문하고, socket·XH connector·수동 부품은 직접 납땜한다. JLCPCB는 4-layer standard board를 일반적으로 2~5 영업일에 제작하고, 국제 배송은 선택한 운송사에 따라 2~7 영업일이 걸린다고 안내한다. 따라서 주문 전 기계 확인이 끝난 뒤 결제하면 서울 수령까지 보수적으로 7~14일을 잡는 것이 좋다.

| 항목 | 예상 범위 | 산정 기준 |
|---|---:|---|
| 49 x 68 mm 4-layer bare PCB | 1만~3만원 | 프로토타입 수량과 표면처리 옵션에 따라 달라짐 |
| JLCPCB 국제 배송 | 3만~6만원 | 배송사와 배송 속도에 따라 달라짐 |
| PCB와 국제 배송 합계 | 4만~9만원 | 주문 직전 quote에서 확정 |
| socket, XH connector, housing, crimp, R/C, jumper | 2만~5만원 | 국내 소매 최소 수량과 배송비 포함한 범위 |
| 새 지출 합계 | 6만~14만원 | 주요 module, INMP441, 스피커, Raspberry Pi, UPS를 이미 보유한 경우 |

이 금액에는 헤드셋 본체, Raspberry Pi, UPS, 이미 가진 ESP32·PCM5102A·PAM8403·INMP441·스피커의 재구매 비용이 포함되지 않는다. JLCPCB의 online quote는 Gerber, PCB 옵션, 수량, 배송 국가를 모두 넣어야 정확한 금액을 보여 준다. 한 장만 필요한 경우에도 제조사의 최소 수량 옵션이 적용될 수 있으므로, 남는 보드는 재작업과 배선 확인용 예비품으로 보관한다.

SMT와 through-hole mixed assembly를 JLCPCB에 맡기는 방법도 가능하지만, V7의 핵심은 이미 보유한 module과 socket의 물리적 fit이다. 첫 판은 fabrication only가 더 빠르고 수정 위험이 낮다. JLCPCB의 공식 안내상 assembly에는 setup fee, stencil, SMT joint 비용이 추가되고 through-hole connector는 manual or wave-soldering 조건과 추가 납기가 붙는다.

### 주문 후 도착까지의 순서

1. KiCad board를 1:1로 인쇄해 ESP32, PCM5102A, PAM8403을 올려보고 header hole 위치, USB connector 돌출, 3.5 mm jack 간섭을 확인한다.
2. XH 5P와 2P의 pitch, body 폭, latch 방향을 실제 구매할 wafer와 대조한다.
3. Gerber zip을 JLCPCB viewer에 올리고 board outline, 4-layer 설정, drill, silk의 `SPK- NOT GND` 표기를 다시 본다.
4. fabrication only로 결제하고, 국내 부품은 같은 날 병행 주문한다.
5. PCB 수령 후 모듈을 꽂기 전에 멀티미터로 `5V_IN-GND`, `3V3_AUDIO-GND` short가 없는지 확인한다.
6. 수동 부품, XH connector, socket 순서로 납땜하고 각 납땜을 육안 검사한다.
7. PCM5102A와 PAM8403만 장착한 뒤 UPS 5V를 넣고, ESP32 Micro USB는 Raspberry Pi 또는 PC에서만 공급한다. 두 5V source를 병렬 연결하지 않는다.
8. INMP441 3개와 스피커 2개를 연결한다. 각 speaker의 `SPK+`와 `SPK-`는 PAM8403의 같은 L 또는 R 쌍에만 연결한다. `SPK-`를 GND에 연결하지 않는다.
9. 현재 firmware를 올린 뒤 PC loopback부터 재검증하고, 그 다음 Raspberry Pi AI process를 사이에 넣는다.

## 남은 리스크와 다음 검증

| 항목 | 현재 상태 | 주문 전 또는 수령 후 검증 |
|---|---|---|
| module footprint | KiCad DRC 0이지만 실제 hole 위치는 미검증 | 1:1 printout에 보유 module을 올려 확인 |
| XH housing | pad pitch는 2.50 mm 기준 | 실제 wafer body와 latch 방향 확인 |
| PAM idle 고주파음 | 기존 선 연결에서 관찰됨 | V7의 decoupling과 input pull-down 적용 후 power-only, PCM-only, full loopback으로 분리 측정 |
| UPS 5V headroom | 설계상 충분한 출력 후보 | Raspberry Pi AI load와 speaker output을 동시에 켜고 5V rail 전압 측정 |
| USB serial live latency | PC loopback에서 약간의 지연을 허용하는 MVP | Raspberry Pi AI 처리 시간을 포함해 측정. 필요하면 frame size와 jitter buffer를 다시 조정 |

## 참고 산출물

- [현재 INMP441 3개 firmware README](prototype/cods/esp32_inmp3_usb_speaker_bridge_platformio/README.md)
- [V7 구조와 커넥터 표](second%20draft/01-mvp-module-carrier/v7-stereo-carrier.md)
- [V7 주변 부품과 구매 링크](second%20draft/01-mvp-module-carrier/v7-parts-and-purchase-links.md)
- [V7 fabrication output 안내](second%20draft/01-mvp-module-carrier/fabrication/v7-stereo/README.md)
- [JLCPCB 온라인 견적](https://cart.jlcpcb.com/kr/quote)
- [JLCPCB SMT lead time 안내](https://jlcpcb.com/help/article/smt-service-lead-time-overview)
- [JLCPCB PCB assembly 비용 안내](https://jlcpcb.com/help/article/pcb-assembly-price)

## 제출용 요약

이번 주에는 ESP32-WROOM-32D를 헤드셋과 Raspberry Pi 사이의 오디오 bridge로 검증했다. 입력은 주변음 L/R과 사용자 음성에 INMP441 3개를 사용하기로 정했고, MAX9814 아날로그 입력은 잡음과 ESP32 ADC sampling 불안정으로 MVP에서 제외했다. INMP441 기반 USB serial loopback은 8 kHz, 20 ms frame에서 실시간에 가깝게 안정 동작했고, PCM5102A와 PAM8403을 통한 speaker 출력도 jitter buffer를 적용해 확인했다. 다음 단계는 검증한 module을 소켓에 꽂는 49 x 68 mm 4-layer V7 carrier PCB를 제작하는 것이다. 주문 전 실제 module과 connector의 기계 치수를 1:1 printout으로 대조하고, JLCPCB fabrication only로 주문한 뒤 socket, XH connector, capacitor, resistor를 직접 납땜해 bring-up을 진행한다.
