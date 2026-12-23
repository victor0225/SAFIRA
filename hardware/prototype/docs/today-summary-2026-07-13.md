# 2026-07-13 오늘 한 일 정리

## 담당 task

ESP32를 활용하여 헤드셋의 주변 마이크와 붐 마이크에서 들어오는 소리를 Raspberry Pi 5 8GB로 보내고, AI 처리 후 Raspberry Pi에서 다시 ESP32를 통해 헤드폰 내부 스피커로 출력하는 방안을 조사했다.

## 오늘 정리한 결론

- 보유 중인 `ESP32-WROOM-32D` 1개를 사용해 1차 프로토타입을 구성한다.
- 베이스는 3M PELTOR Optime 105 / H10A 방음 귀덮개를 구매해 개조하고, 물리 방음은 헤드셋 구조에 맡긴다.
- Bluetooth/Wi-Fi는 전파 방출로 탐지 위험이 있으므로 전술 환경에서는 유선 구성이 더 타당하다.
- Raspberry Pi와 ESP32 사이의 오디오 본 통신은 `SPI`를 우선 검토한다.
- ESP32 개발보드의 Micro-USB는 SPI가 아니라 USB-to-UART 경로이므로 전원, 업로드, 디버그용으로 사용한다.
- 주변음은 좌/우 방향감을 위해 I2S MEMS 마이크 2개로 stereo 입력을 구성한다.
- 붐 마이크는 실제 제품형에 맞춰 시중 analog electret boom mic 또는 직접 구현한 electret 붐마이크를 쓰고, MAX9814 같은 mic preamp를 거쳐 ESP32 ADC1로 입력한다.
- 출력은 PCM5102A stereo DAC 1개, 보유 중인 PAM8403 stereo amp 1개, 8Ω 3W 스피커 2개를 활용한다. ESP32 I2S 출력과 PAM8403 analog 입력 사이에는 PCM5102A 같은 stereo I2S DAC가 필요하다.
- 5V 2A 보조배터리 하나를 쓰되, PAM8403은 ESP32 5V 핀을 거치지 않고 배터리 5V에서 직접 분기한다.
- I2S MEMS 마이크 모듈에서 실제 소리를 모으는 부품은 MEMS 마이크 칩이고, 브레이크아웃 보드는 전원 안정화와 연결 편의를 위한 보조 회로 역할을 한다.
- 시중 붐 마이크는 대부분 아날로그 출력일 수 있으므로, 바로 ESP32 I2S에 연결하기보다 mic bias, preamp, ADC 또는 I2S audio codec 필요 여부를 확인해야 한다.

## 정리된 문서

- [ESP32 오디오 브릿지 조사 및 배선안](audio-bridge-plan.md)

## 다음 할 일

- ESP32-WROOM-32D에서 I2S0 RX와 I2S1 full-duplex를 동시에 사용할 수 있는 예제/코드 구조 확인.
- Raspberry Pi SPI master와 ESP32 SPI slave로 오디오 프레임을 주고받는 프로토콜 설계.
- 3M Optime 105 / H10A 내부 장착 공간과 I2S MEMS 주변 마이크 2개, analog 붐 마이크, MAX9814, PCM5102A, PAM8403 기준 실제 핀맵 확정.
- 시중 붐 마이크 구매 시 analog electret 여부, 커넥터, 바이어스 전압, 지향성, 감도, 임피던스, 분해/납땜 가능 여부 확인.
- AI 모델 입력/출력 형식이 PCM 오디오인지, 분류 결과/필터 명령인지 팀원과 확인.
