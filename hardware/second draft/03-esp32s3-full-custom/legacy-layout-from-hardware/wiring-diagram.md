# 2번 ESP32-S3-MINI Full Custom 배선도

작성일: 2026-08-10

## 전체 구조

```mermaid
flowchart LR
  UPS["X1200 / external 5V"] --> JPWR["J_PWR 2P"] --> FUSE["F1 / 5V rail"]
  FUSE --> PAM["PAM8403 amp 5V"]
  FUSE --> REG["TLV62569 3.3V buck"] --> V33["3V3 rail"]
  V33 --> ESP["ESP32-S3-MINI-1-N8"]
  V33 --> MICCONN["INMP441 5P connectors x3"]
  V33 --> PCM["PCM5102A DAC"]

  USB["USB-C data/debug"] --> ESD["USBLC6 + 22R"] --> ESP
  AMB["Ambient L/R INMP441"] --> MICCONN --> ESP
  VOICE["Voice INMP441"] --> MICCONN --> ESP
  ESP --> PCM --> PAM --> SPK["Speaker 2P<br/>SPK- NOT GND"]
```

## PCB에서 꼭 보일 것

- ESP32-S3-MINI는 5V가 아니라 `3V3`만 받는다.
- USB-C `VBUS`는 보드 `5V_FUSED`와 직결하지 않는다.
- TLV62569 주변 `L1`, `CIN`, `COUT`, feedback resistor는 실제 부품으로 둔다.
- ESP32-S3 antenna keepout은 PCB layout에 표시한다.
