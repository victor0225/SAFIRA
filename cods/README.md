# SAFIRA ESP32 Codes

ESP32-WROOM-32D에 올릴 MVP 오디오 브릿지 코드 모음입니다.

## 폴더 선택

| 폴더 | 사용할 도구 | 설명 |
|---|---|---|
| `esp32_mic_serial_probe` | Arduino IDE | 주변음 L/R I2S 마이크와 MAX9814 음성 마이크 입력을 USB Serial로 먼저 확인 |
| `esp32_mic_serial_probe_platformio` | VS Code + PlatformIO | 같은 마이크 입력 확인 코드를 VS Code/PlatformIO에서 Build/Upload |
| `esp32_three_mic_wav_recorder_platformio` | VS Code + PlatformIO + Python | 주변음 L/R + 음성 마이크를 30초 녹음해 WAV 3개로 저장 |
| `esp32_voice_usb_speaker_bridge_platformio` | VS Code + PlatformIO + Python | 사용자 음성을 USB Serial로 PC에 보냈다가 PCM5102A/PAM8403 스피커로 다시 출력 |
| `esp32_audio_bridge_mvp` | Arduino IDE | `.ino`를 바로 열어 업로드하는 형식 |
| `esp32_audio_bridge_platformio` | VS Code + PlatformIO | VS Code에서 프로젝트 폴더로 열고 Build/Upload하는 형식 |

두 버전 모두 같은 MVP 목표를 가집니다.

```text
I2S MEMS 마이크 1개
-> ESP32
-> SPI
-> Raspberry Pi
-> SPI
-> ESP32
-> MAX98357A
-> 소형 스피커
```

## 먼저 추천하는 순서

1. `esp32_mic_serial_probe`로 주변음 L/R과 MAX9814 음성 입력이 Serial Monitor에 들어오는지 확인한다.
2. `esp32_three_mic_wav_recorder_platformio`로 실제 WAV 파일 3개를 녹음해 들어본다.
3. `esp32_voice_usb_speaker_bridge_platformio`로 PC 왕복 스피커 출력이 되는지 확인한다.
4. Arduino IDE로 `esp32_audio_bridge_mvp` 업로드가 되는지 확인한다.
5. VS Code에서 PlatformIO 프로젝트를 열어 같은 코드가 빌드되는지 확인한다.
6. Raspberry Pi SPI master 코드를 붙여 ESP32와 frame을 주고받는다.
