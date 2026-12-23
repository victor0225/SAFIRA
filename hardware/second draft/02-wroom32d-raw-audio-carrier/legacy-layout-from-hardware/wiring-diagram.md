# 1번 WROOM-32D Carrier 배선도

작성일: 2026-08-10

## 전체 구조

```mermaid
flowchart LR
  RPI["PC / Raspberry Pi<br/>USB data + ESP32 dev board power"] --> USB["ESP32-WROOM-32D dev board<br/>micro USB"]
  USB --> CARRIER["Carrier PCB"]

  AMBL["INMP441 ambient L<br/>SEL=L/GND"] --> JAL["J_AMB_L 5P"] --> CARRIER
  AMBR["INMP441 ambient R<br/>SEL=R/3V3"] --> JAR["J_AMB_R 5P"] --> CARRIER
  VOICE["INMP441 voice<br/>SEL=L/GND"] --> JV["J_VOICE 5P"] --> CARRIER

  CARRIER --> PCM["PCM5102A DAC"] --> PAM["PAM8403 amp"] --> JSPK["J_SPK 2P"] --> SPK["Speaker"]
  PWR["External 5V for PAM/optional rail"] --> JPWR["J_PWR 2P"] --> CARRIER
```

## PCB에서 꼭 보일 것

- `J_AMB_L`, `J_AMB_R`, `J_VOICE`는 모두 5P connector다.
- `J_SPK` pin 2는 `SPK_MINUS_NOT_GND`다. GND가 아니다.
- `JP_DEV_3V3`는 개발보드 3V3를 오디오 3V3로 쓰는 0R 또는 solder jumper 자리다.
- SD line pulldown은 `R_AMB_SD_PD`, `R_VOICE_SD_PD`로 둔다.
