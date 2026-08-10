# ESP32 DevKitC WROOM-32D V4 기준 메모

## 보드

사용 보드는 DeviceMart의 `ESP32 DevKitC WROOM-32D V4 CP2102 개발보드 [CMODULE-40]`이다.

## pinout 기준

설계는 Espressif ESP32-DevKitC V4 header block 기준을 따른다.

### J2에서 사용하는 pin

| J2 pin | 이름 | Carrier net |
|---:|---|---|
| 1 | 3V3 | `DEV_3V3` |
| 5 | IO34 | `AMB_SD` |
| 6 | IO35 | `VOICE_SD` |
| 9 | IO25 | `MIC_WS` |
| 10 | IO26 | `MIC_BCLK` |
| 11 | IO27 | `AUD_BCLK` |
| 12 | IO14 | `AUD_WS` |
| 14 | GND | `GND` |

### J3에서 사용하는 pin

| J3 pin | 이름 | Carrier net |
|---:|---|---|
| 1 | GND | `GND` |
| 3 | IO22 | `DAC_DIN` |
| 7 | GND | `GND` |

## 전원 주의

Espressif 문서 기준 ESP32-DevKitC V4는 Micro USB, 5V header, 3V3 header 중 하나의 방식으로만 전원을 공급해야 한다.

따라서 1번 MVP carrier에서는 J2 pin 19의 `5V`를 PAM8403용 `5V_IN`에 기본 직결하지 않는다. 필요하면 나중에 solder jumper 또는 0R resistor option으로만 연결한다.

## 현재 compact PCB 상태

`safira_mvp_module_carrier_compact.kicad_pcb`는 위 pinout을 반영했지만, 자동 생성 routing의 간격 부족으로 DRC error가 남아 있다.

- 마지막 error-only DRC: 81 violations
- 미연결 pad: 0
- 원인: compact board 안에서 B.Cu vertical escape track과 via 간격이 부족함

다음 단계는 KiCad에서 실제 header/socket footprint를 배치한 뒤 손라우팅으로 DRC 0을 맞추는 것이다.
