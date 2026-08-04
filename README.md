# SAFIRA Soohyun

방음 헤드셋 기반 ESP32 오디오 브릿지 조사 자료를 모아두는 저장소입니다.

## 현재 결론

1. 보유 중인 `ESP32-WROOM-32D` 1개를 우선 사용한다.
2. 베이스 헤드셋은 `3M PELTOR Optime 105 / H10A`를 우선 구매 후보로 둔다.
3. Raspberry Pi 5와 ESP32 사이의 본 통신은 `SPI`를 우선 검토한다.
4. ESP32의 Micro-USB는 전원, 펌웨어 업로드, UART 디버그용으로 남긴다.
5. 주변음은 좌/우 `INMP441 I2S MEMS 마이크` 2개로 구성한다.
6. 사용자 음성 마이크도 MVP에서는 `INMP441 I2S MEMS 마이크`를 우선 검토한다. `MAX9814 + ESP32 ADC` 구조는 잡음과 live 안정성 문제가 있어 보조 후보로 내린다.
7. 출력은 `PCM5102A stereo DAC` 1개와 보유 중인 `PAM8403 stereo amp` 1개, `8Ω 3W 스피커` 2개를 사용한다.
8. 전원은 5V 2A 보조배터리를 쓰되, PAM8403은 ESP32 5V 핀을 거치지 않고 배터리 5V에서 직접 분기한다.

## 문서

- [ESP32 오디오 브릿지 조사 및 배선안](docs/audio-bridge-plan.md)
- [ESP32 오디오 브릿지 HTML 요약판](docs/audio-bridge-plan.html)
- [2026-07-23 ESP32-헤드셋 기본 오디오 입출력 경로 MVP 초안](docs/mvp-audio-io-path-2026-07-23.md)
- [2026-07-24 구매 및 구현 결정 정리](docs/purchase-and-integration-plan-2026-07-24.md)
- [2026-07-13 오늘 한 일 정리](docs/today-summary-2026-07-13.md)
- [2026-08-01 3마이크 WAV 녹음 실험 정리](docs/today-summary-2026-08-01.md)
- [2026-08-05 live 오디오 브릿지 실험 및 INMP441 3개 결론](docs/today-summary-2026-08-05.md)

## 코드

- [ESP32 코드 폴더 안내](cods/README.md)
- [Arduino IDE용 ESP32 Audio Bridge MVP 스케치](cods/esp32_audio_bridge_mvp/README.md)
- [VS Code / PlatformIO용 ESP32 Audio Bridge MVP 프로젝트](cods/esp32_audio_bridge_platformio/README.md)
