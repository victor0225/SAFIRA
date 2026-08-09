# 2번 ESP32-S3 Full Custom INMP441x3 USB Speaker Bridge

ESP32-S3-MINI-1-N8을 직접 실장하는 2번 full custom board용 PlatformIO 프로젝트다.

이 코드는 1번 carrier용 코드와 같은 protocol/tool을 쓰고, 핀만 full custom 문서 기준으로 바꾼 버전이다.

## 핀맵

| 기능 | ESP32-S3 GPIO | board net | 연결 |
|---|---:|---|---|
| 주변음 BCLK | GPIO4 | `AMB_BCLK` | ambient L/R INMP441 BCLK |
| 주변음 WS/LRCLK | GPIO5 | `AMB_WS` | ambient L/R INMP441 WS |
| 주변음 SD | GPIO6 | `AMB_SD` | ambient L/R INMP441 SD 공유 |
| 사용자/출력 BCLK | GPIO7 | `AUD_BCLK` | voice INMP441 BCLK + PCM5102A BCK |
| 사용자/출력 WS/LRCLK | GPIO8 | `AUD_WS` | voice INMP441 WS + PCM5102A LRCK |
| 사용자 SD | GPIO9 | `VOICE_SD` | voice INMP441 SD |
| DAC data out | GPIO10 | `SPK_DOUT` | PCM5102A DIN |

`AUD_BCLK/AUD_WS`는 voice INMP441과 PCM5102A가 공유한다. 이것은 voice가 바로 스피커로 흘러간다는 뜻이 아니라, I2S full-duplex clock domain을 공유한다는 뜻이다.

## USB

`platformio.ini`는 ESP32-S3 native USB CDC serial 기준이다.

```ini
-DARDUINO_USB_MODE=1
-DARDUINO_USB_CDC_ON_BOOT=1
```

보드 제작 후 USB-C 회로가 정상이라면 PC/Raspberry Pi에서 serial port로 보인다.

## 오디오 packet

ESP32-S3가 PC/Raspberry Pi로 보내는 `M3C0` packet은 8 kHz, 16-bit, 20 ms frame, 3채널이다.

채널 순서:

```text
ambient_left, ambient_right, voice
```

PC/Raspberry Pi가 ESP32-S3로 보내는 `SPK0` packet은 8 kHz, 16-bit, 20 ms frame, mono 1채널이다.

## 업로드

VS Code에서 이 폴더를 연다.

```text
C:\Users\C\SAFIRA\_github_sync\cods\02-esp32s3-full-custom-inmp3-bridge_platformio
```

PlatformIO에서 `Upload`를 실행한다. 실제 포트는 보드 연결 후 Device Manager에서 확인한다.

## 실시간 loopback 테스트

```powershell
cd C:\Users\C\SAFIRA\_github_sync\cods\02-esp32s3-full-custom-inmp3-bridge_platformio
python tools\voice_loopback.py --port COM3 --seconds 20 --volume 0.01 --lowpass 2400 --output voice --save s3_inmp3.wav
```

저장 파일:

```text
s3_inmp3_ambient_left.wav
s3_inmp3_ambient_right.wav
s3_inmp3_voice.wav
```

## 상태

이 코드는 2번 보드 제작 전 기준 코드다. 실제 검증은 full custom PCB 수령 후 USB boot, 3V3 rail, I2S clock, PCM5102A 출력 순서로 진행한다.

