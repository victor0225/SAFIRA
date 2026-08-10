# ESP32-WROOM-32D Carrier PCB 요구사항

작성일: 2026-08-09

## 목표

SAFIRA MVP에서 현재 breadboard/점퍼선으로 성공한 오디오 경로를 carrier PCB로 옮긴다.

목표 경로:

```text
INMP441 주변음 L/R + INMP441 사용자 음성
  -> ESP32-WROOM-32D 개발보드
  -> Micro USB
  -> PC 또는 Raspberry Pi 5
  -> Micro USB
  -> ESP32-WROOM-32D 개발보드
  -> PCM5102A DAC
  -> PAM8403 amp
  -> 헤드셋 내부 스피커 1개
```

## 보드 타입 구분

| 구분 | 이름 | 이번 제작 여부 | 설명 |
|---|---|---:|---|
| 1번 | WROOM-32D 개발보드 carrier PCB | 예 | 개발보드를 소켓에 꽂는 MVP용 보드 |
| 2번 | ESP32-S3-MINI 완전 커스텀 PCB | 아니오 | ESP32 모듈, USB-C, 전원부까지 직접 실장하는 다음 단계 |

## 필수 포함 부품

| 블록 | 필수 항목 | 비고 |
|---|---|---|
| MCU | ESP32-WROOM-32D 개발보드용 female header/socket | 개발보드는 별도 구매/보유품 사용 |
| 입력 | INMP441 5P 커넥터 3개 | 주변음 L, 주변음 R, 사용자 음성 |
| 출력 DAC | PCM5102A 회로 | I2S 입력, analog line 출력 |
| 출력 amp | PAM8403 회로 | 스피커 1개만 우선 사용 |
| 스피커 | 2P 커넥터 1개 | `SPK+`, `SPK-`; `SPK-`는 GND 아님 |
| 전원 | 5V 입력 커넥터 | PAM8403 및 optional 3V3 regulator 입력 |
| 전원 선택 | 3V3 source jumper | 개발보드 3V3 또는 carrier 3V3 중 하나 |
| 검증 | test pad | 5V, 3V3, GND, ambient mic I2S, audio full-duplex I2S, amp 입력/출력 |

## 제외 또는 optional

| 항목 | carrier v1 처리 |
|---|---|
| ESP32-S3-MINI-1-N8 직접 실장 | 제외 |
| USB-C native USB 회로 | 제외 |
| USBLC6 USB ESD 보호 | 제외 |
| ESP32 BOOT/RESET 회로 | 개발보드에 이미 있으므로 제외 |
| TLV62569 완전 커스텀 전원부 | 필수 제외, carrier 3V3 옵션 footprint로만 고려 |
| Raspberry Pi GPIO/SPI 직접 연결 | 제외. 데이터는 개발보드 Micro USB 사용 |

## 기존 테스트 성공 기준

현재 성공한 코드/배선은 다음 구조다.

| 기능 | GPIO | 기존 코드 기준 |
|---|---:|---|
| 주변음 INMP441 BCLK | GPIO26 | `PIN_I2S_MIC_BCLK` |
| 주변음 INMP441 WS/LRCLK | GPIO25 | `PIN_I2S_MIC_WS` |
| 주변음 INMP441 SD | GPIO34 | `PIN_I2S_MIC_DIN` |
| 기존 MAX9814 ADC | GPIO35 | `PIN_MAX9814_ADC` |
| audio/DAC BCLK | GPIO27 | `PIN_I2S_SPK_BCLK` |
| audio/DAC WS/LRCLK | GPIO14 | `PIN_I2S_SPK_WS` |
| PCM5102A DIN | GPIO22 | `PIN_I2S_SPK_DOUT` |

현재 기준 코드 위치:

- `C:\Users\C\Codex projects\SAFIRA\prototype\cods\esp32_inmp3_usb_speaker_bridge_platformio\src\main.cpp`
- `C:\Users\C\Codex projects\SAFIRA\prototype\cods\esp32_inmp3_usb_speaker_bridge_platformio\README.md`

## 3번째 INMP441 clock/data 결정

INMP441 2개는 같은 `BCLK`, `WS`, `SD`를 공유하고 `SEL`을 L/R로 나누면 한 I2S stereo stream으로 받을 수 있다.

INMP441 3개는 같은 `SD` 한 줄에 모두 묶으면 안 된다. I2S stereo slot은 기본적으로 L/R 두 자리뿐이라서 3번째 마이크가 같은 data line에서 다른 마이크와 충돌할 수 있다.

2번 full custom board 기준과 맞추기 위해 carrier v1도 다음처럼 설계한다.

| 마이크 | clock | data | 상태 |
|---|---|---|---|
| 주변음 L | `MIC_BCLK`, `MIC_WS` | `AMB_SD` | 기존 테스트 성공 |
| 주변음 R | `MIC_BCLK`, `MIC_WS` | `AMB_SD` | 기존 테스트 성공 |
| 사용자 음성 INMP441 | `AUD_BCLK`, `AUD_WS` | `VOICE_SD` | 하드웨어 확정, 펌웨어 검증 필요 |

`AUD_BCLK`, `AUD_WS`는 PCM5102A의 `BCK`, `LRCK`와 공유한다. 이 말은 사용자 음성이 자동으로 스피커로 흘러간다는 뜻이 아니다. 같은 I2S controller에서 TX(DAC 출력)와 RX(voice INMP 입력)가 같은 BCLK/WS를 공유하는 full-duplex 후보 구조라는 뜻이다.

carrier v1 pin 기준:

| 기능 | GPIO | carrier net |
|---|---:|---|
| 주변음 I2S0 BCLK | GPIO26 | `MIC_BCLK` |
| 주변음 I2S0 WS | GPIO25 | `MIC_WS` |
| 주변음 I2S0 DIN | GPIO34 | `AMB_SD` |
| 사용자/출력 I2S1 BCLK | GPIO27 | `AUD_BCLK` |
| 사용자/출력 I2S1 WS | GPIO14 | `AUD_WS` |
| 사용자 I2S1 DIN | GPIO35 | `VOICE_SD` |
| DAC I2S1 DOUT | GPIO22 | `DAC_DIN` |

현재 firmware는 I2S1을 speaker TX로만 설정한다. 따라서 `VOICE_SD`를 실제로 읽으려면 I2S1을 TX+RX full-duplex로 바꾸는 펌웨어 검증이 필요하다.

## 실크/커넥터 표기 규칙

- 스피커 커넥터: `SPK+`, `SPK-`
- 금지 표기: `SPK GND`, `L- GND`, `R- GND`
- 마이크 커넥터: `3V3`, `GND`, `BCLK`, `WS`, `SD`
- 사용자 마이크 connector silk: `VOICE INMP441`
- 주변음 connector silk: `AMB L INMP441`, `AMB R INMP441`

## 참고 출처

- 현재 기준 코드: `C:\Users\C\Codex projects\SAFIRA\prototype\cods\esp32_inmp3_usb_speaker_bridge_platformio\src\main.cpp`
- Espressif ESP32-WROOM-32 datasheet: https://documentation.espressif.com/esp32-wroom-32_datasheet_en.html
- Espressif ESP32 hardware design guidelines: https://documentation.espressif.com/esp-hardware-design-guidelines/en/latest/esp32/index.html
- Espressif ESP-IDF I2S programming guide: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/i2s.html
