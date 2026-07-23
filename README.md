# SAFIRA Soohyun

전술 헤드셋의 ESP32 오디오 브릿지 조사 자료를 모아두는 저장소입니다.

## 현재 결론

1. 보유 중인 `ESP32-WROOM-32D` 1개를 우선 사용한다.
2. 헤드셋 내부 오디오 경로는 유선으로 구성한다.
3. Raspberry Pi 5와 ESP32 사이의 본 통신은 `SPI`를 우선 검토한다.
4. ESP32의 Micro-USB는 전원, 펌웨어 업로드, UART 디버그용으로 남긴다.
5. 주변음은 좌/우 `I2S MEMS 마이크` 2개로 구성한다.
6. 사용자 붐 마이크는 시중 `analog electret boom mic`를 쓰되, `MAX9814` 같은 mic preamp를 거쳐 ESP32 `ADC1`로 입력하는 방향을 우선 검토한다.
7. 출력은 보유 중인 `PAM8403 stereo amp`와 `8Ω 3W 스피커 2개`를 활용하고, ESP32 I2S 출력과 PAM8403 사이에는 `PCM5102A` 같은 stereo I2S DAC를 둔다.

## 문서

- [ESP32 오디오 브릿지 조사 및 배선안](docs/audio-bridge-plan.md)
- [ESP32 오디오 브릿지 HTML 요약판](docs/audio-bridge-plan.html)
- [2026-07-23 ESP32-헤드셋 기본 오디오 입출력 경로 MVP 초안](docs/mvp-audio-io-path-2026-07-23.md)
- [2026-07-13 오늘 한 일 정리](docs/today-summary-2026-07-13.md)

## 코드

- [ESP32 코드 폴더 안내](cods/README.md)
- [Arduino IDE용 ESP32 Audio Bridge MVP 스케치](cods/esp32_audio_bridge_mvp/README.md)
- [VS Code / PlatformIO용 ESP32 Audio Bridge MVP 프로젝트](cods/esp32_audio_bridge_platformio/README.md)
