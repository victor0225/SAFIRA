# ESP32 Voice USB Speaker Bridge

ESP32-WROOM-32D가 사용자 음성 ADC 입력을 USB Serial로 PC에 보내고, PC가 다시 보낸 PCM을 `PCM5102A -> PAM8403 -> 스피커`로 출력하는 PlatformIO 프로젝트입니다.

오늘 목표인 `사용자 음성 -> ESP32 -> Micro-USB -> PC -> Micro-USB -> ESP32 -> 스피커` 왕복 확인용입니다.

## 핀맵

| 기능 | ESP32 GPIO | 연결 |
|---|---:|---|
| MAX9814 OUT | GPIO35 | 사용자 음성 analog 입력 |
| PCM5102A BCLK / BCK | GPIO27 | I2S bit clock |
| PCM5102A LRCLK / LCK / WS | GPIO14 | I2S left-right clock |
| PCM5102A DIN | GPIO22 | I2S audio data out |
| ESP32 GND | PCM5102A GND | 공통 GND |

## 오디오 출력 배선

```text
ESP32 GPIO27  -> PCM5102A BCK / BCLK
ESP32 GPIO14  -> PCM5102A LCK / LRCK / WS
ESP32 GPIO22  -> PCM5102A DIN
ESP32 GND     -> PCM5102A GND

PCM5102A LOUT -> PAM8403 L
PCM5102A GND  -> PAM8403 GND / 가운데 핀
PCM5102A ROUT -> PAM8403 R

PAM8403 L+ L- -> 왼쪽 스피커
PAM8403 R+ R- -> 오른쪽 스피커
```

PAM8403의 `L-`, `R-`는 GND가 아닙니다. 스피커 두 선은 각각 `L+/L-`, `R+/R-`에만 연결합니다.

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

## 실시간 말하기 왕복 테스트

PlatformIO Monitor는 닫고 실행합니다.

```powershell
cd C:\Users\C\SAFIRA\cods\esp32_voice_usb_speaker_bridge_platformio
python tools\voice_loopback.py --port COM3 --seconds 20 --save voice_loopback_capture.wav
```

PC 스크립트가 ESP32에서 받은 `MIC0` 음성 패킷을 그대로 `SPK0` 패킷으로 돌려보내므로, 스피커에서 사용자 음성이 들려야 합니다.
스크립트가 `START` 명령을 보내기 전까지 ESP32는 바이너리 오디오를 시작하지 않습니다.

## WAV 재생 테스트

8 kHz, 16-bit mono WAV 파일을 스피커로 재생할 수 있습니다.

```powershell
python tools\play_wav_serial.py C:\Users\C\SAFIRA\cods\esp32_three_mic_wav_recorder_platformio\recordings\voice.wav --port COM3
```

## 현재 설정

| 항목 | 값 |
|---|---:|
| sample rate | 8000 Hz |
| frame size | 80 samples, 10 ms |
| serial baud | 921600 |
| voice input gain | 4x |
| speaker output | mono input duplicated to L/R stereo |

예상 지연은 PC Python 왕복 기준으로 대략 `30~80 ms + 스피커/앰프 체감 지연`부터 시작할 가능성이 큽니다. 나중에 Raspberry Pi에서 AI 모델이 들어가면 모델 처리 시간만큼 추가됩니다.
