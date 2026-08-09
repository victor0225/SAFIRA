# SAFIRA ESP32 Codes

SAFIRA MVP 오디오 브릿지 코드 모음입니다.

## 폴더 선택

| 폴더 | 사용할 도구 | 설명 |
|---|---|---|
| `01-wroom32d-carrier-inmp3-bridge_platformio` | VS Code + PlatformIO + Python | 1번 WROOM-32D 개발보드 carrier PCB용. INMP441 3개 + PCM5102A/PAM8403 USB serial bridge |
| `02-esp32s3-full-custom-inmp3-bridge_platformio` | VS Code + PlatformIO + Python | 2번 ESP32-S3-MINI full custom PCB용. 1번과 같은 protocol, S3 핀맵/native USB 기준 |
| `esp32_mic_serial_probe` | Arduino IDE | 주변음 L/R I2S 마이크와 MAX9814 음성 마이크 입력을 USB Serial로 먼저 확인 |
| `esp32_mic_serial_probe_platformio` | VS Code + PlatformIO | 같은 마이크 입력 확인 코드를 VS Code/PlatformIO에서 Build/Upload |
| `esp32_three_mic_wav_recorder_platformio` | VS Code + PlatformIO + Python | 주변음 L/R + 음성 마이크를 30초 녹음해 WAV 3개로 저장 |
| `esp32_voice_usb_speaker_bridge_platformio` | VS Code + PlatformIO + Python | 사용자 음성을 USB Serial로 PC에 보냈다가 PCM5102A/PAM8403 스피커로 다시 출력 |
| `esp32_audio_bridge_mvp` | Arduino IDE | `.ino`를 바로 열어 업로드하는 형식 |
| `esp32_audio_bridge_platformio` | VS Code + PlatformIO | VS Code에서 프로젝트 폴더로 열고 Build/Upload하는 형식 |

현재 1번/2번 최신 코드는 같은 MVP 목표를 가집니다.

```text
INMP441 주변음 L/R + INMP441 사용자 음성
-> ESP32
-> USB serial
-> PC/Raspberry Pi
-> USB serial
-> ESP32
-> PCM5102A
-> PAM8403
-> speaker
```

## 먼저 추천하는 순서

1. 1번 carrier 제작 전/후에는 `01-wroom32d-carrier-inmp3-bridge_platformio`를 기준 코드로 쓴다.
2. 2번 full custom PCB 제작 후에는 `02-esp32s3-full-custom-inmp3-bridge_platformio`를 기준 코드로 쓴다.
3. 이전 실험 재현이 필요하면 기존 `esp32_*` 폴더를 참고한다.
4. MAX9814 관련 기존 프로젝트는 보관용이다. 최신 MVP 방향은 INMP441 3개다.
