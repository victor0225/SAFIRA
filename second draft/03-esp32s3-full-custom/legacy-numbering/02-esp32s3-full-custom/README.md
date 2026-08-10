# ESP32-S3-MINI Full Custom PCB 기준 문서

상태: 2번 보드, carrier board 이후 단계
작성일: 2026-08-09

이 폴더는 SAFIRA의 **완전 커스텀 PCB** 기준을 carrier board와 분리하기 위한 색인이다.

## 2번 보드 범위

- ESP32-S3-MINI-1-N8 모듈을 PCB에 직접 실장한다.
- USB-C native USB 회로를 설계한다.
- BOOT/RESET, EN pull-up, strapping, ESD 보호, 3V3 regulator를 직접 설계한다.
- PCM5102A DAC, PAM8403 amp, INMP441 connector 등 오디오 회로는 1번 carrier board에서 검증한 내용을 재사용한다.

## 1번 carrier board와 다른 점

| 항목 | 1번 carrier board | 2번 full custom board |
|---|---|---|
| ESP32 | WROOM-32D 개발보드를 socket에 꽂음 | ESP32-S3-MINI 직접 실장 |
| USB | 개발보드 Micro USB 사용 | USB-C 직접 설계 |
| 전원 | 개발보드 3V3 또는 carrier 3V3 선택 | 보드 자체 3V3 전원부 필수 |
| BOOT/RESET | 개발보드 회로 사용 | 직접 설계 |
| 리스크 | 낮음, 기존 테스트 배선 유지 | 높음, 회로/PCB bring-up 필요 |

## 기존 full custom 관련 문서

현재 full custom 검토 문서는 이 폴더의 `research`와 `legacy-numbering`에 보관되어 있다. carrier board와 구분하기 위해 새 검토는 이 폴더에서 이어간다.

## 업로드 코드

- 현재 별도 업로드 코드는 유지하지 않는다. 먼저 WROOM-32D 기준 코드 `C:\Users\C\Codex projects\SAFIRA\prototype\cods\esp32_inmp3_usb_speaker_bridge_platformio`로 오디오 경로를 검증하고, full custom PCB 제작 시점에 S3 핀맵으로 분기한다.
- 기준 입력: INMP441 3개
- 기준 출력: PCM5102A -> PAM8403 -> speaker 1개
- USB 연결: full custom PCB 제작 시 ESP32-S3 native USB CDC로 전환 예정

관련 문서:

- `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\research\custom-pcb-v1-requirements-2026-08-09.md`
- `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\research\custom-pcb-v1-schematic-plan-2026-08-09.md`
- `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\research\custom-pcb-v1-parts-candidates-2026-08-09.md`
- `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\research\custom-pcb-v1-tlv62569-power-rail-2026-08-09.md`
- `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\research\custom-pcb-v1-esp32-usb-boot-2026-08-09.md`
- `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\research\custom-pcb-v1-pcm5102a-dac-2026-08-09.md`
- `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\research\custom-pcb-v1-pam8403-amp-2026-08-09.md`
- `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\research\custom-pcb-v1-inmp441-headset-connectors-2026-08-09.md`
- `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\research\custom-pcb-v1-symbol-footprint-pin-check-2026-08-09.md`
- `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\research\custom-pcb-v1-pre-schematic-audit-2026-08-09.md`
- `C:\Users\C\Codex projects\SAFIRA\second draft\03-esp32s3-full-custom\research\custom-pcb-v1-bringup-checklist-2026-08-09.md`

## carrier board에서 넘어올 검증 결과

2번 full custom board로 넘어가기 전에 1번 carrier board에서 확인해야 하는 항목:

- INMP441 주변음 L/R 입력 안정성
- 사용자용 3번째 INMP441 동시 입력 가능 여부
- PCM5102A/PAM8403 출력 안정성
- 3V3 source 별 잡음 차이
- 스피커 출력 볼륨/노이즈 한계
- Raspberry Pi USB serial bridge realtime 성능
