# ESP32 Voice USB Speaker Bridge

ESP32-WROOM-32D가 INMP441 I2S 마이크 2개와 MAX9814 아날로그 마이크 1개를 USB Serial로 PC에 보내고, PC가 다시 보낸 PCM을 `PCM5102A -> PAM8403 -> 스피커`로 출력하는 PlatformIO 프로젝트입니다.

오늘 목표인 `INMP441 주변음 L/R + MAX9814 -> ESP32 -> Micro-USB -> PC -> Micro-USB -> ESP32 -> 스피커 1개` 왕복 확인용입니다.

## 핀맵

| 기능 | ESP32 GPIO | 연결 |
|---|---:|---|
| INMP441 BCLK | GPIO26 | 왼쪽/오른쪽 마이크 BCLK 공통 |
| INMP441 WS / LRCLK | GPIO25 | 왼쪽/오른쪽 마이크 WS 공통 |
| INMP441 DOUT / SD | GPIO34 | 왼쪽/오른쪽 마이크 DOUT 공통 |
| MAX9814 OUT | GPIO35 | 사용자 음성 analog 입력 |
| PCM5102A BCLK / BCK | GPIO27 | I2S bit clock |
| PCM5102A LRCLK / LCK / WS | GPIO14 | I2S left-right clock |
| PCM5102A DIN | GPIO22 | I2S audio data out |
| ESP32 GND | PCM5102A GND | 공통 GND |

INMP441 2개는 기존 주변음 녹음 배선처럼 `BCLK`, `WS`, `DOUT`을 공유하고, L/R 선택 핀만 서로 다르게 둡니다.

MAX9814는 다음처럼 연결합니다.

```text
MAX9814 V+  -> ESP32 3V3
MAX9814 GND -> ESP32 GND
MAX9814 OUT -> ESP32 GPIO35
MAX9814 G   -> ESP32 3V3
MAX9814 AR  -> 연결 안 함
```

ESP32는 `ambient_left`, `ambient_right`, `max9814` 3채널을 PC로 보내고, PC 스크립트가 이 중 하나 또는 mix를 1채널로 만들어 스피커로 돌려보냅니다.

## 오디오 출력 배선

```text
ESP32 GPIO27  -> PCM5102A BCK / BCLK
ESP32 GPIO14  -> PCM5102A LCK / LRCK / WS
ESP32 GPIO22  -> PCM5102A DIN
ESP32 GND     -> PCM5102A GND

PCM5102A LOUT -> PAM8403 L
PCM5102A GND  -> PAM8403 GND / 가운데 핀
PCM5102A ROUT -> PAM8403 R

PAM8403 L+ L- -> 스피커 1개
```

스피커 1개만 쓸 때는 PAM8403의 `L+/L-` 한 쌍에만 연결하면 됩니다. PAM8403의 `L-`, `R-`는 GND가 아닙니다.

## 전원

PAM8403 전원은 PCM5102A에서 따지 말고 5V 2A 전원에서 직접 분기합니다.

```text
5V 2A +
├─ ESP32 5V/VIN 또는 Micro-USB 5V
├─ PCM5102A VIN/VCC
└─ PAM8403 VCC

5V 2A GND
├─ ESP32 GND
├─ PCM5102A GND
└─ PAM8403 GND
```

첫 테스트에서는 ESP32는 노트북 Micro-USB로 전원/데이터를 받고, PCM5102A와 PAM8403만 5V 2A에서 전원을 받아도 됩니다. 이때도 GND는 반드시 공통으로 묶습니다.

## 업로드

VS Code에서 이 폴더를 엽니다.

```text
cods/esp32_voice_usb_speaker_bridge_platformio
```

PlatformIO에서 `Upload`를 실행합니다. 기본 포트는 `COM3`, baud는 `921600`입니다.

## 실시간 주변음 왕복 테스트

PlatformIO Monitor는 닫고 실행합니다.

```powershell
cd C:\Users\C\SAFIRA\cods\esp32_voice_usb_speaker_bridge_platformio
python tools\voice_loopback.py --port COM3 --seconds 20 --volume 0.01 --lowpass 2400 --output mix --save voice_loopback_capture.wav
```

PC 스크립트가 ESP32에서 받은 `M3C0` 3채널 마이크 패킷을 `SPK0` 1채널 패킷으로 돌려보내므로, 스피커에서 선택한 입력이 들려야 합니다.
`--output`은 `mix`, `ambient`, `max`, `left`, `right` 중 하나를 고릅니다.
`--volume`은 스피커로 다시 보내는 출력만 줄이고, `--save`를 주면 ESP32에서 받은 원본 입력을 3개 WAV로 저장합니다.
`--lowpass`는 스피커로 나가는 출력의 높은 주파수 성분을 줄입니다. 더 강하게 줄이려면 `--lowpass 1800`처럼 낮춥니다.
스크립트가 `START` 명령을 보내기 전까지 ESP32는 바이너리 오디오를 시작하지 않습니다.

저장 파일 예시:

```text
voice_loopback_capture_ambient_left.wav
voice_loopback_capture_ambient_right.wav
voice_loopback_capture_max9814.wav
```

## WAV 재생 테스트

8 kHz, 16-bit mono WAV 파일을 스피커로 재생할 수 있습니다.

```powershell
python tools\play_wav_serial.py C:\Users\C\SAFIRA\cods\esp32_voice_usb_speaker_bridge_platformio\voice_loopback_capture.wav --port COM3 --volume 0.01 --lowpass 2400
```

## 테스트 톤 재생

WAV 파일 없이 스피커 출력 경로만 확인하려면 440 Hz 테스트 톤을 보냅니다.

```powershell
python tools\play_tone_serial.py --port COM3 --seconds 5 --freq 440 --volume 0.20
```

소리가 너무 크면 `--volume 0.05`, 작으면 `--volume 0.40`처럼 조절합니다.

## 현재 설정

| 항목 | 값 |
|---|---:|
| sample rate | 8000 Hz |
| frame size | 160 samples, 20 ms |
| serial baud | 921600 |
| mic input | INMP441 L/R + MAX9814, 3-channel PCM |
| speaker output | mono input duplicated to L/R stereo |

20 ms frame은 10 ms frame보다 지연은 조금 늘지만, PC Serial 왕복 타이밍이 흔들릴 때 무음 프레임이 끼는 현상을 줄이기 위한 설정입니다.
예상 지연은 PC Python 왕복 기준으로 대략 `50~120 ms + 스피커/앰프 체감 지연`부터 시작할 가능성이 큽니다. 나중에 Raspberry Pi에서 AI 모델이 들어가면 모델 처리 시간만큼 추가됩니다.
