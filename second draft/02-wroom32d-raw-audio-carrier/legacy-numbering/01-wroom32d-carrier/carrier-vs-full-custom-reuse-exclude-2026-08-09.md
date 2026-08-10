# Carrier Board와 Full Custom Board 부품 구분

작성일: 2026-08-09

## 결론

1번 carrier board는 **현재 테스트 성공한 WROOM-32D 개발보드 배선을 PCB로 정리하는 것**이 목적이다.

2번 full custom board는 **ESP32-S3-MINI를 직접 실장하고 USB-C/전원부/BOOT 회로까지 직접 설계하는 다음 단계**다.

## 1번 carrier board에서 재사용할 부품/회로

| 항목 | 처리 |
|---|---|
| PCM5102A DAC | 재사용. I2S speaker 출력 경로 유지 |
| PAM8403 amp | 재사용. 스피커 1개 출력에 사용 |
| INMP441 5P connector | 3개 사용 |
| XH2.54 2P speaker connector | 사용. `SPK+ / SPK-` 실크 필수 |
| 5V input connector | 사용. PAM8403 및 optional regulator 입력 |
| 0.1uF decoupling capacitor | 각 IC/모듈 전원 가까이에 배치 |
| 1uF/10uF capacitor | DAC/3V3 rail 안정화 |
| PAM8403 bulk capacitor | 220uF~470uF급 권장 |
| I2S series resistor | 22R~47R footprint 권장 |
| test pad | 5V, 3V3, GND, I2S, amp 출력에 배치 |

## 1번 carrier board에서 제외할 부품/회로

| 항목 | 제외 이유 |
|---|---|
| ESP32-S3-MINI-1-N8 | 개발보드를 꽂는 구조라 직접 실장하지 않음 |
| USB-C connector | 라즈베리파이 연결은 개발보드 Micro USB 사용 |
| USBLC6-2SC6 | USB-C data 보호 회로이므로 carrier v1 필수 아님 |
| BOOT/RESET switch circuit | 개발보드에 이미 있음 |
| ESP32 EN pull-up / GPIO0 boot circuit | 개발보드에 이미 있음 |
| TLV62569 full custom buck | carrier v1에서는 optional 3V3 regulator footprint로만 분리 |
| ESP32 antenna keepout 설계 | 개발보드 자체 RF 설계 사용 |

## 2번 full custom board로 넘길 항목

| 항목 | full custom 문서에서 계속 다룸 |
|---|---|
| ESP32-S3-MINI-1-N8 직접 실장 | 예 |
| USB-C native USB | 예 |
| USBLC6-2SC6 | 예 |
| BOOT/RESET 회로 | 예 |
| TLV62569 기반 3V3 전원부 | 예 |
| ESP32 모듈 전원/strapping 검증 | 예 |
| JLCPCB/LCSC 부품번호/재고 검토 | 예 |

## 문서 위치

- 1번 carrier board: `C:\Users\C\Codex projects\SAFIRA\second draft\02-wroom32d-raw-audio-carrier\legacy-numbering\01-wroom32d-carrier`
- 2번 full custom board: `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\legacy-numbering\02-esp32s3-full-custom`

