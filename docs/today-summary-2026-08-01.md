# 2026-08-01 오늘 한 일 정리

## 담당 task

ESP32-WROOM-32D 1개로 주변음 마이크 2개와 사용자 음성 마이크 1개를 동시에 읽고, 노트북에서 WAV로 저장해 실제 입력 품질을 확인했다. 시연 목표는 3M 방음 헤드셋에 내부 스피커와 마이크를 장착하고, ESP32가 헤드셋-라즈베리파이 사이 오디오 입출력 통로 역할을 하게 하는 것이다.

## 오늘 진행한 작업

- `esp32_three_mic_wav_recorder_platformio` 프로젝트에서 30초 동안 3개 마이크를 동시에 녹음하는 구조를 사용했다.
- INMP441 주변음 마이크 2개는 같은 I2S 버스를 공유해 좌/우 채널로 입력받았다.
- MAX9814 아날로그 음성 마이크는 ESP32 ADC1 GPIO35로 입력받았다.
- Python 스크립트로 ESP32가 보낸 serial PCM 데이터를 받아 `ambient_left.wav`, `ambient_right.wav`, `voice.wav` 3개 파일로 저장했다.
- 녹음 시작/종료 확인을 쉽게 하기 위해 콘솔에 `START`, `DONE`, 초 단위 진행 상태가 표시되도록 했다.
- MAX9814 음성 입력의 소리가 굵고 지직거리는 문제를 확인하고, 소프트웨어 gain을 여러 단계로 바꿔 비교했다.
- 현재 recorder 코드의 MAX9814 voice software gain은 `centered << 2`, 즉 4배로 설정되어 있다.
- `voice.wav`의 20~30초 구간에 대해 후처리 필터 미리보기 파일을 만들어 봤다.
- 후처리로 일부 고역 잡음은 줄일 수 있었지만, 사용자 기준으로는 만족스럽지 않아 MAX9814 + ESP32 내장 ADC 조합의 한계를 확인했다.

## 현재 코드/파일 상태

| 항목 | 위치 | 상태 |
|---|---|---|
| 3마이크 WAV 녹음 PlatformIO 프로젝트 | `cods/esp32_three_mic_wav_recorder_platformio` | 사용 중 |
| 펌웨어 메인 코드 | `cods/esp32_three_mic_wav_recorder_platformio/src/main.cpp` | voice gain 4x |
| WAV 저장 스크립트 | `cods/esp32_three_mic_wav_recorder_platformio/tools/record_three_wav.py` | 사용 중 |
| 후처리 미리보기 스크립트 | `cods/esp32_three_mic_wav_recorder_platformio/tools/clean_voice_preview.py` | 실험용 |
| 원본 voice 20~30초 클립 | `cods/esp32_three_mic_wav_recorder_platformio/recordings/voice_20_30_original.wav` | 비교용 |
| 정리된 voice 20~30초 클립 | `cods/esp32_three_mic_wav_recorder_platformio/recordings/voice_20_30_cleaned.wav` | 비교용 |

## 실험 결과

### INMP441 주변음 마이크

- 주변음 L/R 입력은 숫자 변화와 WAV 녹음 모두 확인했다.
- 오른쪽 주변음 마이크에 말했을 때 해당 채널 수치가 크게 변해 좌/우 채널 구분이 가능함을 확인했다.
- 소리 품질은 MAX9814보다 더 깔끔하게 느껴졌다.
- INMP441처럼 마이크, 증폭, ADC가 모듈 내부에서 처리되어 I2S 디지털 신호로 나오는 방식이 현재 실험에는 유리해 보인다.

### MAX9814 아날로그 음성 마이크

- ESP32 ADC로 입력 자체는 가능했다.
- 3.3V 전원 연결 시 5V 또는 잘못된 연결 상태보다 잡음이 줄어드는 차이를 확인했다.
- MAX9814의 `G` 핀은 GND가 아니라 gain 설정 핀이다.
- `G -> 3.3V` 연결은 40 dB gain 설정으로 보고, 이 방향이 현재는 더 적합하다.
- 여전히 배경에 지직거리는 잡음과 날카로운 소리가 남았다.
- 소프트웨어 gain을 1x, 2x, 4x로 바꿔 봤고, 현재는 4x로 둔 상태다.

## 오늘 얻은 판단

- 아날로그 마이크가 무조건 나쁜 것은 아니지만, 깨끗한 음성 입력을 만들려면 저잡음 프리앰프, 안정적인 전원, 바이어스, 오디오용 ADC, 필터/DSP가 필요하다.
- ESP32 내장 ADC는 오디오 품질 면에서 한계가 있어 MAX9814 출력이 INMP441만큼 깨끗하게 나오기 어렵다.
- 싼 헤드셋도 USB/Bluetooth 칩 내부의 ADC/DSP나 전용 오디오 회로 덕분에 생각보다 깔끔하게 들릴 수 있다.
- 현재 목표가 "voice도 INMP441처럼 깔끔하게"라면 MAX9814를 계속 보정하기보다 디지털 I2S 마이크를 사용자 음성용으로도 쓰는 방향이 더 현실적이다.
- 다음 입력 구조 후보는 `INMP441 3개` 구성이다.

## 다음 후보 구조

```text
주변음 L INMP441
주변음 R INMP441
사용자 음성 INMP441
        ↓
ESP32-WROOM-32D
        ↓
USB Serial / 이후 Raspberry Pi SPI
        ↓
노트북 또는 Raspberry Pi에서 WAV 저장/AI 처리
```

주변음 L/R 2개는 기존처럼 같은 I2S 버스에서 좌/우 채널로 받고, 사용자 음성 INMP441 1개는 별도 I2S 입력 또는 별도 구성으로 받는 방향을 검토한다. 단, 이후 스피커 출력 I2S까지 붙일 경우 ESP32의 I2S 자원 충돌 여부를 다시 확인해야 한다.

## 남은 확인 항목

- INMP441 3개를 ESP32-WROOM-32D 1개에서 안정적으로 동시에 읽을 수 있는지 확인.
- 사용자 음성용 INMP441을 붐마이크 위치에 물리적으로 장착할 수 있는지 확인.
- 방음 헤드셋 내부 배선, 마이크 고정, 외부 소리 수집 위치 결정.
- MAX9814를 계속 보조 후보로 둘지, INMP441 3개 방향으로 완전히 전환할지 결정.
- 라즈베리파이와 연결할 때 USB serial을 임시로 쓸지, 최종 목표대로 SPI를 쓸지 다음 단계에서 결정.

## Slack 공유용 요약

오늘은 ESP32-WROOM-32D에서 주변음 INMP441 2개와 MAX9814 음성 마이크 1개를 동시에 30초 녹음해 WAV 3개로 저장하는 실험을 진행했습니다. INMP441 주변음 L/R은 정상적으로 채널 구분과 녹음이 되었고, 소리도 비교적 깔끔했습니다. MAX9814 아날로그 음성 입력은 ESP32 ADC로 읽히긴 했지만 지직거리는 배경 잡음과 날카로운 소리가 남았고, 후처리 필터로도 만족스럽게 개선되지는 않았습니다. 현재 코드의 voice gain은 4x로 둔 상태입니다. 결론적으로 voice도 깔끔해야 한다면 MAX9814 보정보다는 INMP441을 사용자 음성용까지 포함해 총 3개 쓰는 구성을 다음 후보로 검토하는 것이 좋아 보입니다.
