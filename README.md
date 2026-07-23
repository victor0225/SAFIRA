# SAFIRA Soohyun

전술 헤드셋의 ESP32 오디오 브릿지 조사 자료를 모아두는 저장소입니다.

## 현재 결론

1. 보유 중인 `ESP32-WROOM-32D` 1개를 우선 사용한다.
2. 헤드셋 내부 오디오 경로는 유선으로 구성한다.
3. Raspberry Pi 5와 ESP32 사이의 본 통신은 `SPI`를 우선 검토한다.
4. ESP32의 Micro-USB는 전원, 펌웨어 업로드, UART 디버그용으로 남긴다.
5. 주변음은 좌/우 `I2S MEMS 마이크` 2개, 붐 마이크는 `I2S MEMS 마이크` 1개로 프로토타입한다.
6. 출력은 초기 실험에서 `MAX98357A` I2S mono amp 2개 또는 stereo I2S DAC 방식을 비교한다.

## 문서

- [ESP32 오디오 브릿지 조사 및 배선안](docs/audio-bridge-plan.md)
- [ESP32 오디오 브릿지 HTML 요약판](docs/audio-bridge-plan.html)
- [2026-07-23 ESP32-헤드셋 기본 오디오 입출력 경로 MVP 초안](docs/mvp-audio-io-path-2026-07-23.md)
- [2026-07-13 오늘 한 일 정리](docs/today-summary-2026-07-13.md)

## 코드

- [ESP32 코드 폴더 안내](cods/README.md)
- [Arduino IDE용 ESP32 Audio Bridge MVP 스케치](cods/esp32_audio_bridge_mvp/README.md)
- [VS Code / PlatformIO용 ESP32 Audio Bridge MVP 프로젝트](cods/esp32_audio_bridge_platformio/README.md)
