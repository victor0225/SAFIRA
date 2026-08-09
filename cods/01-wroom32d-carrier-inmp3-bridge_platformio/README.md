# 1번 WROOM-32D Carrier INMP441x3 USB Speaker Bridge

ESP32-WROOM-32D 개발보드를 carrier PCB에 꽂아 쓰는 1번 보드용 PlatformIO 프로젝트다.

목표:

```text
INMP441 주변음 L/R + INMP441 사용자 음성
  -> ESP32-WROOM-32D
  -> Micro USB serial
  -> PC/Raspberry Pi
  -> Micro USB serial
  -> ESP32-WROOM-32D
  -> PCM5102A -> PAM8403 -> speaker
```

## 핀맵

| 기능 | ESP32 GPIO | carrier net | 연결 |
|---|---:|---|---|
| 주변음 BCLK | GPIO26 | `MIC_BCLK` | ambient L/R INMP441 BCLK |
| 주변음 WS/LRCLK | GPIO25 | `MIC_WS` | ambient L/R INMP441 WS |
| 주변음 SD | GPIO34 | `AMB_SD` | ambient L/R INMP441 SD 공유 |
| 사용자/출력 BCLK | GPIO27 | `AUD_BCLK` | voice INMP441 BCLK + PCM5102A BCK |
| 사용자/출력 WS/LRCLK | GPIO14 | `AUD_WS` | voice INMP441 WS + PCM5102A LRCK |
| 사용자 SD | GPIO35 | `VOICE_SD` | voice INMP441 SD |
| DAC data out | GPIO22 | `DAC_DIN` | PCM5102A DIN |

`SPK-`는 GND가 아니다. PAM8403의 `L+/L-` 또는 `R+/R-` 한 쌍만 스피커에 연결한다.

## INMP441 SEL/LR

| 마이크 | SEL/LR |
|---|---|
| ambient L | GND |
| ambient R | 3V3 |
| voice | GND |

SEL/LR은 carrier PCB까지 끌고 오지 않고 마이크 모듈 쪽에서 고정한다.

## 오디오 packet

ESP32가 PC/Raspberry Pi로 보내는 `M3C0` packet은 8 kHz, 16-bit, 20 ms frame, 3채널이다.

채널 순서:

```text
ambient_left, ambient_right, voice
```

PC/Raspberry Pi가 ESP32로 보내는 `SPK0` packet은 8 kHz, 16-bit, 20 ms frame, mono 1채널이다. ESP32가 PCM5102A에 stereo duplicated 32-bit I2S frame으로 출력한다.

## 업로드

VS Code에서 이 폴더를 연다.

```text
C:\Users\C\SAFIRA\_github_sync\cods\01-wroom32d-carrier-inmp3-bridge_platformio
```

PlatformIO에서 `Upload`를 실행한다. 기본 포트는 `COM3`이다.

## 실시간 loopback 테스트

PlatformIO Monitor는 닫고 실행한다.

```powershell
cd C:\Users\C\SAFIRA\_github_sync\cods\01-wroom32d-carrier-inmp3-bridge_platformio
python tools\voice_loopback.py --port COM3 --seconds 20 --volume 0.01 --lowpass 2400 --output ambient --save carrier_inmp3.wav
```

사용자 voice만 스피커로 돌려보낼 때:

```powershell
python tools\voice_loopback.py --port COM3 --seconds 20 --volume 0.01 --lowpass 2400 --output voice --save carrier_voice.wav
```

저장 파일:

```text
carrier_inmp3_ambient_left.wav
carrier_inmp3_ambient_right.wav
carrier_inmp3_voice.wav
```

## 현재 유지한 안정 설정

| 항목 | 값 |
|---|---:|
| sample rate | 8000 Hz |
| frame size | 160 samples, 20 ms |
| serial baud | 921600 |
| 기본 output volume | 0.01 |
| 기본 lowpass | 2400 Hz |

20 ms frame은 이전 테스트에서 PC serial 왕복 타이밍이 안정적이었던 설정이다.

