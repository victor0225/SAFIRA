# ESP32-S3-MINI Full Custom Board 범위

작성일: 2026-08-09

## 목적

이 문서는 SAFIRA 2번 보드인 **ESP32-S3-MINI 완전 커스텀 PCB**의 범위를 1번 carrier board와 분리하기 위한 기준 문서다.

현재 우선순위는 1번 carrier board다. 2번 보드는 carrier board에서 오디오 경로가 충분히 검증된 뒤 진행한다.

## 2번 보드에서 직접 설계할 항목

| 블록 | 포함 여부 | 설명 |
|---|---:|---|
| ESP32-S3-MINI-1-N8 | 포함 | 개발보드 없이 모듈 직접 실장 |
| USB-C connector | 포함 | Raspberry Pi/PC 연결용 native USB |
| USB ESD 보호 | 포함 | USBLC6-2SC6 등 후보 |
| BOOT/RESET | 포함 | EN, GPIO0, auto-program 회로까지 검토 |
| 3V3 regulator | 포함 | TLV62569 등 buck regulator 후보 |
| PCM5102A DAC | 포함 | carrier board 검증 회로 재사용 |
| PAM8403 amp | 포함 | carrier board 검증 회로 재사용 |
| INMP441 connectors | 포함 | carrier board 검증 pinout 재사용 |
| speaker connector | 포함 | `SPK+ / SPK- NOT GND` 기준 재사용 |

## 1번 carrier board에서 검증 후 재사용할 항목

| 항목 | 2번으로 넘기는 조건 |
|---|---|
| INMP441 주변음 L/R 배선 | carrier에서 정상 수집 확인 |
| 사용자용 3번째 INMP441 | WROOM-32D 또는 S3에서 펌웨어 입력 구조 확인 |
| PCM5102A 설정 pin | 출력 잡음/샘플링 안정성 확인 |
| PAM8403 입력/전원 회로 | low volume부터 안정 출력 확인 |
| 3V3 regulator 필요성 | DEV_3V3 vs CARRIER_3V3 잡음 차이 비교 |
| SPK connector silk | 오배선 방지 실크 확정 |

## 2번에서만 필요한 리스크

- ESP32-S3-MINI 전원 sequencing
- USB-C CC resistor, ESD, D+/D- routing
- EN/GPIO0 boot strap
- RF antenna keepout
- JLCPCB/LCSC 부품 재고와 assembly 가능 여부
- 처음 제작한 보드가 부팅하지 않을 가능성

## 현재 보류 결정

2번 보드는 지금 바로 주문하지 않는다.

먼저 1번 carrier board에서 다음을 확인한다.

1. 개발보드 socket 방식이 정상 동작한다.
2. INMP441 주변음 L/R 입력이 안정적이다.
3. 스피커 출력이 안정적이다.
4. 3번째 INMP441 입력 구조를 firmware로 검증한다.
5. Raspberry Pi와 Micro USB serial bridge가 MVP 지연 시간 안에 들어온다.

이 다섯 개가 확인되면 2번 full custom board로 넘어간다.

