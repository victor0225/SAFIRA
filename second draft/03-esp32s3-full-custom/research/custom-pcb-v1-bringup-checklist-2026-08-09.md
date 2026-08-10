# 2026-08-09 커스텀 PCB v1 제작 전 체크리스트

## 핵심 판단

v1에서 새 기능용 디바이스를 더 추가할 필요는 낮다.

다만 보드가 한 번에 동작하지 않을 가능성은 충분히 있으므로, 회로에는 다음을 반드시 남긴다.

- 전원 보호
- 전원 안정화
- USB 연결 안정화
- BOOT / RESET 수동 제어
- 오디오 신호 test pad
- 전류 측정 지점

즉, 추가해야 하는 것은 기능 칩이 아니라 디버깅과 안전을 위한 부품/패드다.

실제 KiCad 회로도 작성은 [2026-08-09 커스텀 PCB v1 회로도 작성 계획](custom-pcb-v1-schematic-plan-2026-08-09.md)을 따른다.

## v1 보드 필수 블록

```text
X1200 UPS 5V OUT
  -> 5V 입력 보호
  -> 5V rail
       ├─ PAM8403 amp
       └─ 3.3V 1A급 regulator
            ├─ ESP32-S3-MINI-1-N8
            ├─ INMP441 3개
            └─ PCM5102A DAC

Raspberry Pi USB
  -> ESP32-S3 native USB data

Headset harness
  -> INMP441 3개
  -> speaker 1개
```

## 추가 디바이스 판단

| 항목 | v1 판단 | 이유 |
|---|---|---|
| MAX9814 | 제외 | 실험에서 노이즈와 안정성 문제가 있었음 |
| 무선 통신 모듈 | 제외 | MVP는 유선 USB 통신 검증이 우선 |
| 별도 USB-UART chip | 제외 | ESP32-S3 native USB 사용 |
| SPI 본구현 | 제외 | v1은 USB 통신으로 검증, SPI는 test pad 후보 |
| TDM audio codec | 제외 | 3채널 정밀 동기화는 v2 후보 |
| 배터리 충전 회로 | 제외 | X1200 UPS가 전원 역할 담당 |

## 반드시 넣을 것

### 전원 입력

- X1200 5V OUT용 `XH2.54-2P` 또는 동급 5V 입력 커넥터
- `5V`, `GND` 극성 실크 표시
- 입력 fuse 또는 polyfuse
- 전류 측정용 jumper 또는 0R resistor 자리
- 5V test pad
- GND test pad

### 3.3V 전원

- 5V에서 3.3V로 낮추는 1A급 regulator
- regulator 데이터시트 기준 입력 capacitor
- regulator 데이터시트 기준 출력 capacitor
- 3.3V test pad
- ESP32-S3 근처 `10uF + 0.1uF`
- PCM5102A 근처 `10uF + 0.1uF`
- 각 INMP441 근처 `0.1uF`, 가능하면 `1uF` 추가

### ESP32-S3-MINI-1-N8

- 3V3 전원 입력
- GND 충분히 연결
- EN / CHIP_PU pull-up
- RESET 버튼
- GPIO0 pull-up
- BOOT 버튼
- 안테나 keepout 영역
- strapping pin에 의도하지 않은 회로 연결 금지

### USB-C

- USB D+ / D-를 ESP32-S3 native USB 핀에 연결
- D+ / D- 각각 22R series resistor
- CC1 / CC2 각각 5.1k pull-down
- USB ESD diode 권장
- USB GND와 보드 GND 공통
- USB VBUS는 X1200 5V rail에 직접 연결하지 않음

### INMP441 입력

- 주변음 L/R은 같은 I2S bus 공유
- 사용자 음성 INMP441은 별도 I2S data line 사용
- 각 마이크 커넥터는 5선 기준

```text
3V3
GND
BCLK
WS
SD
```

- `SEL`은 PCB까지 끌고 오지 않고 마이크 쪽에서 고정
- 주변음 L `SEL -> GND`
- 주변음 R `SEL -> 3V3`
- 사용자 음성 `SEL -> GND`
- BCLK, WS, SD test pad

### PCM5102A DAC

- `BCK <- ESP32 AUD_BCLK`
- `LRCK <- ESP32 AUD_WS`
- `DIN <- ESP32 SPK_DOUT`
- `SCK -> GND`
- `FMT -> GND`
- `FLT -> GND`
- `DEMP -> GND`
- `XSMT -> 3V3`
- `LOUT` test pad
- PAM8403 입력 전 test pad

### PAM8403 amp

- VCC는 5V rail에서 공급
- GND는 보드 GND
- 입력은 PCM5102A `LOUT`
- 출력은 speaker `SPK+`, `SPK-`
- `SPK-`를 GND에 연결하지 않음
- PAM8403 근처 `220uF~470uF` bulk capacitor
- speaker 커넥터 극성 실크 표시

## 제작 전 회로 리뷰 체크

- [ ] 5V와 3.3V가 직접 쇼트되어 있지 않음
- [ ] USB VBUS와 X1200 5V rail이 직접 쇼트되어 있지 않음
- [ ] ESP32-S3-MINI에 5V가 직접 들어가지 않음
- [ ] EN / GPIO0 pull-up이 있음
- [ ] BOOT / RESET 버튼이 있음
- [ ] USB CC 저항이 있음
- [ ] USB D+ / D-가 뒤집히지 않음
- [ ] INMP441 `SEL` 고정 방향이 맞음
- [ ] PAM8403 speaker output을 GND에 연결하지 않음
- [ ] 안테나 keepout 영역을 지킴
- [ ] 주요 신호 test pad가 있음
- [ ] 모든 커넥터에 1번 핀 표시가 있음

## 보드 수령 후 bring-up 순서

1. 전원 넣기 전 멀티미터로 `5V-GND`, `3V3-GND` 쇼트 확인
2. 가능하면 전류 제한 가능한 전원공급기로 5V 입력
3. 3.3V가 안정적으로 나오는지 확인
4. ESP32-S3가 발열 없이 부팅되는지 확인
5. USB로 펌웨어 업로드 가능 여부 확인
6. Serial log 출력 확인
7. I2S clock 출력 확인
8. INMP441 3개 입력 RMS 값 확인
9. PCM5102A/PAM8403로 440Hz tone 출력 확인
10. USB voice loopback 확인
11. 라즈베리파이 USB 연결로 동일 테스트
12. X1200 UPS에서 구동하면서 전압 강하와 발열 확인

## 실패 시 먼저 볼 것

| 증상 | 우선 확인 |
|---|---|
| ESP32가 안 켜짐 | 3.3V regulator 출력, EN pull-up, GND |
| USB 인식 안 됨 | D+ / D-, CC 저항, USB GND, BOOT 상태 |
| 업로드 안 됨 | GPIO0 BOOT 버튼, RESET 버튼, strapping pin |
| 마이크 값이 0 | BCLK, WS, SD, SEL, 3V3 |
| 좌우 마이크가 같게 들림 | 주변음 L/R `SEL` 고정 방향 |
| 스피커 무음 | PCM5102A 설정 핀, XSMT, PAM8403 5V |
| 스피커 잡음 | 5V bulk capacitor, GND 배선, 출력 볼륨 |
| USB 끊김 | 3.3V 전압 강하, 5V 입력 전류, ESD/배선 |

## 결정 문장

v1 PCB는 기능 칩을 더 늘리지 않고, 현재 확정된 ESP32-S3-MINI-1-N8, INMP441 3개, PCM5102A, PAM8403 구성으로 간다. 대신 전원 보호, regulator 안정화, BOOT/RESET, test pad, 커넥터 실크를 충분히 넣어서 실패 원인을 찾을 수 있는 보드로 만든다.
