# SAFIRA ESP32 Code

현재 ESP32-WROOM-32D 개발보드에 올릴 기준 코드는 하나만 유지한다.

## 현재 사용할 폴더

| 폴더 | 사용할 도구 | 설명 |
|---|---|---|
| `esp32_inmp3_usb_speaker_bridge_platformio` | VS Code + PlatformIO + Python | INMP441 3개 입력 + PCM5102A/PAM8403 출력 USB serial bridge |

## 목표 경로

```text
INMP441 주변음 L/R + INMP441 사용자 음성
-> ESP32-WROOM-32D
-> USB serial
-> PC/Raspberry Pi
-> USB serial
-> ESP32-WROOM-32D
-> PCM5102A
-> PAM8403
-> speaker
```

## 업로드

VS Code에서 다음 폴더를 연다.

```text
C:\Users\C\Codex projects\SAFIRA\prototype\cods\esp32_inmp3_usb_speaker_bridge_platformio
```

PlatformIO에서 `Upload`를 실행한다. 기본 포트는 `COM3`이다.

## 실시간 테스트

```powershell
cd C:\Users\C\Codex projects\SAFIRA\prototype\cods\esp32_inmp3_usb_speaker_bridge_platformio
python tools\voice_loopback.py --port COM3 --seconds 20 --volume 0.01 --lowpass 2400 --output voice --save voice_loopback.wav
```

## 정리한 코드

다음 폴더들은 이전 실험용으로 `prototype/cods`에 보관한다. 현재 제작 기준 코드가 아니다.

- Arduino `.ino` MVP 초안
- SPI/MAX98357A 초기 브릿지 초안
- `esp32_mic_serial_probe_platformio`
- `esp32_three_mic_wav_recorder_platformio`
- `esp32_voice_usb_speaker_bridge_platformio`

