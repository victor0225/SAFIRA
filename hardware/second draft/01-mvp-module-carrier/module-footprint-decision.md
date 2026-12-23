# 모듈 footprint 결정 메모

## 결정 요약

| 모듈 | 현재 결정 | 이유 |
|---|---|---|
| ESP32 DevKitC WROOM-32D V4 | 확정 | Espressif 공식 DevKitC V4 pinout, PCB layout, dimensions 자료가 있음 |
| PCM5102A module | 확정 | 사용자 제공 top-view 이미지 기준으로 왼쪽 세로 `SCK BCK DIN LCK GND VIN`, 위쪽 가로 `1 2 3 4 5 G R G L` 배열을 PCB layout에 반영함 |
| PAM8403 module | 확정 | 판매처 사진, 실물 사진, 실측 외곽 `18.0mm x 21.3mm`, 2.54mm pitch, row 간 약 16mm 기준이 확인됨 |

## PAM8403 footprint 기준

기준 방향은 `L G R` 입력과 `5V` 전원 pin이 아래쪽에 있는 방향이다.

| 위치 | 왼쪽에서 오른쪽 순서 | Carrier net |
|---|---|---|
| 하단 입력 row | `L`, `G`, `R` | `AMP_INL`, `GND`, `AMP_INR` |
| 하단 전원 row | `5V+`, `5V-` | `5V_IN`, `GND` |
| 상단 출력 row | `L-`, `L+`, `R+`, `R-` | `SPK_L_MINUS_NOT_GND`, `SPK_L_PLUS`, `SPK_R_PLUS`, `SPK_R_MINUS_NOT_GND` |

중요: PAM8403은 bridge output이므로 `L-`와 `R-`는 GND가 아니다. PCB net 이름도 `SPK_L_MINUS_NOT_GND`, `SPK_R_MINUS_NOT_GND`로 유지한다.

## 사용한 치수

| 항목 | 값 |
|---|---:|
| module width | 18.0mm |
| module height | 21.3mm |
| pin pitch | 2.54mm |
| 하단 row에서 상단 output row까지의 세로 거리 | 약 16mm |

## 남은 확인

- PCB 주문 전 KiCad PCB Editor에서 `J_PAM_MODULE` pad 위치가 판매처 사진 방향과 일치하는지 시각 확인한다.
- 실제 모듈을 종이에 올려 출력한 1:1 PCB preview 위에 대보면 가장 안전하다.

## 결론

MVP 1차 carrier board에서는 ESP32, PCM5102A, PAM8403 모두 footprint 확정 방향으로 진행한다.

PAM8403은 별도 connector 방식으로 보류하지 않고, 사진과 실측 기반 module footprint를 PCB layout에 반영한다.

## PCM5102A footprint 기준

`PCM5102A.lbr`의 `I2S_PCM_5100_SOUNDCARD` package는 pad label 확인에는 도움이 되었지만, PCB layout에는 사용자 제공 top-view 이미지의 실제 방향을 우선 반영한다.

기준 방향은 `SCK BCK DIN LCK GND VIN` 6핀이 왼쪽 세로 row에 있고, `1 2 3 4 5 G R G L` pad가 위쪽 가로 row에 있는 방향이다.

| Pad | Carrier net | 처리 |
|---|---|---|
| `SCK` | NC | 현재 ESP32 코드에서 MCLK 미사용 |
| `BCK` | `AUD_BCLK` | GPIO27 |
| `DIN` | `DAC_DIN` | GPIO22 |
| `LCK` | `AUD_WS` | GPIO14 |
| `GND` | `GND` | ground |
| `VIN` | `PCM_VIN` | `JP_DAC_VIN`으로 기본 5V 선택 |
| `L` | `AMP_INL` | PAM8403 left input |
| `G1`, `G2` | `GND` | output ground, 이미지의 `G R G L` 중 두 G |
| `R` | `AMP_INR` | optional right input |
| `1`~`5` | NC | `.lbr`에는 숫자 pad로만 표시되어 기능명이 확정되지 않아 우선 노출만 함 |
