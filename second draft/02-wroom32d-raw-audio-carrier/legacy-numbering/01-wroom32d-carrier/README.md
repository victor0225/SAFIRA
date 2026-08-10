# ESP32-WROOM-32D Carrier PCB 기준 문서

상태: MVP 1차 carrier board 기준
작성일: 2026-08-09

이 폴더는 SAFIRA MVP에서 먼저 제작할 **ESP32-WROOM-32D 개발보드 carrier PCB** 기준만 다룬다.

## 1번 보드 범위

- ESP32-WROOM-32D 개발보드를 female header/socket에 꽂아 사용한다.
- 라즈베리파이와 ESP32 개발보드는 개발보드의 Micro USB로 연결한다.
- 헤드셋 내부에는 INMP441 마이크 3개와 스피커 1개만 넣는다.
- carrier PCB에는 PCM5102A DAC, PAM8403 amp, INMP441 5P 커넥터 3개, 스피커 2P 커넥터, 5V 입력, 필요한 수동소자와 test pad를 둔다.
- ESP32-S3-MINI 직접 실장, USB-C native USB, USBLC6, BOOT/RESET, TLV62569 완전 커스텀 전원부는 이 보드의 필수 범위에서 제외한다.

## 문서 목록

1. [요구사항](./carrier-pcb-requirements-2026-08-09.md)
2. [개발보드 핀 매핑표](./wroom32d-devboard-pin-map-2026-08-09.md)
3. [블록 다이어그램](./carrier-block-diagram-2026-08-09.md)
4. [재사용/제외 부품 목록](./carrier-vs-full-custom-reuse-exclude-2026-08-09.md)
5. [3V3 전원 선택 기준](./carrier-3v3-power-selection-2026-08-09.md)
6. [KiCad 회로도 net list 초안](./carrier-kicad-netlist-draft-2026-08-09.md)
7. [제작 전 bring-up checklist](./carrier-bringup-checklist-2026-08-09.md)

## 업로드 코드

- PlatformIO 프로젝트: `C:\Users\C\Codex projects\SAFIRA\prototype\cods\esp32_inmp3_usb_speaker_bridge_platformio`
- 기준 입력: INMP441 3개
- 기준 출력: PCM5102A -> PAM8403 -> speaker 1개
- USB 연결: ESP32-WROOM-32D 개발보드 Micro USB

## 가장 중요한 결정

- `SPK-`는 GND가 아니다. 스피커 커넥터 실크는 `SPK+ / SPK-`로 쓰고, `SPK-`를 `GND`로 표기하지 않는다.
- 3V3 전원은 개발보드 3V3 또는 carrier regulator 3V3 중 하나만 선택한다. 두 3V3 출력을 직접 묶지 않는다.
- 기존 테스트 성공 GPIO는 우선 유지한다.
- 사용자용 3번째 INMP441은 `AUD_BCLK/AUD_WS/VOICE_SD` 구조로 확정한다. `AUD_BCLK/AUD_WS`는 PCM5102A와 공유하며, 현재 기준 코드는 WROOM-32D에서 I2S1 TX+RX full-duplex 후보 구조로 작성되어 있다.
