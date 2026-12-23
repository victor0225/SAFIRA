# 3번 ESP32-S3 full custom board

## 목표

ESP32-S3-MINI-1-N8, USB-C, 3.3V 전원부, PCM5102A, PAM8403, 마이크 커넥터, 스피커 커넥터를 모두 한 PCB에 직접 실장하는 최종 후보안이다.

## 1번과의 차이

| 항목 | 1번 MVP module carrier | 3번 full custom |
|---|---|---|
| ESP32 | 개발보드 socket | ESP32-S3-MINI 직접 실장 |
| USB | 개발보드 micro USB | USB-C native USB |
| 3V3 | 개발보드 3V3 또는 optional regulator | onboard regulator 필수 |
| PCM/PAM | 모듈 socket | raw IC 직접 실장 |
| 리스크 | 낮음 | 높음 |

## 참고할 기존 파일

이전 `hardware/02-esp32s3-full-custom` 폴더가 이 안의 출발점이다.

## 주문 전 추가 검토

- ESP32-S3 antenna keepout
- USB D+/D- routing
- USBLC6 방향과 footprint
- EN/BOOT/RESET 회로
- 3.3V regulator layout
- RF와 class-D amplifier noise 분리
