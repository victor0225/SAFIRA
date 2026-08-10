# Prototype

선 연결 상태에서 검증한 ESP32 오디오 브릿지와 초기 조사 자료입니다. PCB 제작안과 구분해 보관합니다.

## 구성

| 경로 | 내용 |
|---|---|
| `cods/esp32_inmp3_usb_speaker_bridge_platformio` | 현재 기준 firmware: INMP441 3개, USB serial, PCM5102A/PAM8403 출력 |
| `cods/esp32_mic_serial_probe_platformio` | 입력 레벨 확인 실험 |
| `cods/esp32_three_mic_wav_recorder_platformio` | 3채널 WAV 녹음 실험 |
| `cods/esp32_voice_usb_speaker_bridge_platformio` | MAX9814와 speaker bridge 비교 실험 |
| `docs` | 초기 조사, 구매 판단, WAV/live loopback 결과 |

## 현재 기준 경로

```text
INMP441 ambient L/R + INMP441 voice
-> ESP32-WROOM-32D
-> Micro USB serial
-> PC 또는 Raspberry Pi
-> Micro USB serial
-> ESP32-WROOM-32D
-> PCM5102A
-> PAM8403 L/R
-> speaker L/R
```

IDE 설정, `.pio`, `.vscode`, 녹음 WAV는 로컬 실험 산출물이라 Git에는 올리지 않는다.
