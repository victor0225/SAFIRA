# 2026-07-13 오늘 한 일 정리

## 담당 task

ESP32를 활용하여 헤드셋의 주변 마이크와 붐 마이크에서 들어오는 소리를 Raspberry Pi 5 8GB로 보내고, AI 처리 후 Raspberry Pi에서 다시 ESP32를 통해 헤드폰 내부 스피커로 출력하는 방안을 조사했다.

## 오늘 정리한 결론

- 보유 중인 `ESP32-WROOM-32D` 1개를 사용해 1차 프로토타입을 구성한다.
- Bluetooth/Wi-Fi는 전파 방출로 탐지 위험이 있으므로 전술 환경에서는 유선 구성이 더 타당하다.
- Raspberry Pi와 ESP32 사이의 오디오 본 통신은 `SPI`를 우선 검토한다.
- ESP32 개발보드의 Micro-USB는 SPI가 아니라 USB-to-UART 경로이므로 전원, 업로드, 디버그용으로 사용한다.
- 주변음은 좌/우 방향감을 위해 I2S MEMS 마이크 2개로 stereo 입력을 구성한다.
- 붐 마이크는 I2S MEMS 마이크 1개로 mono 입력을 구성한다.
- 출력은 초기 실험에서 MAX98357A I2S mono amp 2개로 좌/우 스피커를 울리는 방식을 우선 검토한다.

## 정리된 문서

- [ESP32 오디오 브릿지 조사 및 배선안](audio-bridge-plan.md)

## 다음 할 일

- ESP32-WROOM-32D에서 I2S0 RX와 I2S1 full-duplex를 동시에 사용할 수 있는 예제/코드 구조 확인.
- Raspberry Pi SPI master와 ESP32 SPI slave로 오디오 프레임을 주고받는 프로토콜 설계.
- I2S MEMS 마이크 3개와 MAX98357A 2개 기준으로 실제 핀맵 확정.
- AI 모델 입력/출력 형식이 PCM 오디오인지, 분류 결과/필터 명령인지 팀원과 확인.

