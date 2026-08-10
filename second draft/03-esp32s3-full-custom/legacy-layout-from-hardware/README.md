# SAFIRA 2번 ESP32-S3-MINI Full Custom KiCad 회로도

작성일: 2026-08-10

ESP32-S3-MINI-1-N8을 직접 실장하는 full custom board 초안이다. 1번 carrier board보다 제작 리스크가 크므로, 현재는 다음 단계 비교와 검토용 회로도다.

## 파일

- `safira_esp32s3_full_custom.kicad_pro`
- `safira_esp32s3_full_custom.kicad_sch`
- `safira_esp32s3_full_custom.kicad_pcb`
- `safira_symbols.kicad_sym`
- `erc-report.txt`
- `pcb-drc-report.txt`

## 핵심 net

| 기능 | ESP32-S3 GPIO / Net |
|---|---|
| 주변음 INMP BCLK | GPIO4 / `AMB_BCLK` |
| 주변음 INMP WS | GPIO5 / `AMB_WS` |
| 주변음 INMP shared SD | GPIO6 / `AMB_SD` |
| 사용자 INMP BCLK | GPIO7 / `AUD_BCLK` |
| 사용자 INMP WS | GPIO8 / `AUD_WS` |
| 사용자 INMP SD | GPIO9 / `VOICE_SD` |
| PCM5102A DIN | GPIO10 / `SPK_DOUT` |
| USB D- | GPIO19 / `USB_D_N` |
| USB D+ | GPIO20 / `USB_D_P` |

## 제작 주의

- ESP32-S3-MINI-1-N8은 5V를 직접 받지 않는다. TLV62569로 만든 3.3V를 공급한다.
- USB-C `VBUS`는 v1에서 보드 5V rail과 직결하지 않고 sense/test pad로 둔다.
- `SPK_MINUS_NOT_GND`는 GND가 아니다.
- antenna keepout, TLV62569 buck layout, USB ESD/series resistor 위치가 PCB layout에서 중요하다.
- 현재 full custom PCB layout은 검토용 초안이다. 공식 footprint 검증 전까지 주문용으로 사용하지 않는다.
