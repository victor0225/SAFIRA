# ESP32 Three Mic WAV Recorder

ESP32-WROOM-32D가 INMP441 주변음 마이크 2개와 MAX9814 음성 마이크 1개를 30초 동안 읽고, 노트북 Python 스크립트가 WAV 파일 3개로 저장하는 PlatformIO 프로젝트입니다.

## 출력 파일

기본 실행 결과는 `recordings` 폴더에 생깁니다.

```text
ambient_left.wav
ambient_right.wav
voice.wav
```

## 배선

| 기능 | ESP32 GPIO | 연결 |
|---|---:|---|
| INMP441 BCLK | GPIO26 | 왼쪽/오른쪽 마이크 BCLK 공통 |
| INMP441 WS / LRCLK | GPIO25 | 왼쪽/오른쪽 마이크 WS 공통 |
| INMP441 DOUT / SD | GPIO34 | 왼쪽/오른쪽 마이크 DOUT 공통 |
| MAX9814 OUT | GPIO35 | 아날로그 음성 마이크 출력 |

INMP441 2개는 L/R 선택 핀을 서로 다르게 둡니다.

| 마이크 | L/R 선택 |
|---|---|
| 왼쪽 주변음 | GND 또는 Left 설정 |
| 오른쪽 주변음 | 3.3V 또는 Right 설정 |

## 업로드

VS Code에서 이 폴더를 엽니다.

```text
cods/esp32_three_mic_wav_recorder_platformio
```

PlatformIO 탭에서 `esp32dev > General > Upload`를 누릅니다. 기본 포트는 `COM3`, baud는 `921600`입니다.

## 녹음

PlatformIO Monitor는 바이너리 PCM을 깨뜨릴 수 있으므로 닫고, Python 스크립트를 실행합니다.

```powershell
cd C:\Users\C\SAFIRA\cods\esp32_three_mic_wav_recorder_platformio
python tools\record_three_wav.py --port COM3 --out recordings
```

30초가 끝나면 `recordings` 폴더에 WAV 파일 3개가 생깁니다.

녹음이 시작되면 콘솔에 `START`, WAV 저장이 끝나면 `DONE`이 표시됩니다.

## 현재 설정

| 항목 | 값 |
|---|---:|
| sample rate | 8000 Hz |
| bit depth | 16-bit PCM |
| duration | 30 sec |
| channels | 3개를 각각 mono WAV로 저장 |
| serial baud | 921600 |

8 kHz로 잡은 이유는 USB Serial 921600 baud에서 3채널 16-bit PCM을 안정적으로 보내기 위해서입니다.

MAX9814 음성 마이크는 `micros()` 기준으로 125 us마다 샘플링해 8 kHz에 맞춥니다. 녹음 producer task와 Serial 전송을 분리해, Serial 전송 때문에 음성 샘플링이 크게 끊기는 문제를 줄였습니다.

`voice.wav`에는 약 180 Hz high-pass 필터를 적용해 MAX9814의 저음 먹먹함을 줄입니다. INMP441 주변음 파일에는 이 필터를 적용하지 않습니다.
