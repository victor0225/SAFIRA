# 1번 WROOM-32D Carrier Pin-To-Pin 표

## ESP32 개발보드 header/socket

| Carrier net | ESP32-WROOM-32D dev board GPIO | 연결 대상 |
|---|---:|---|
| `MIC_BCLK` | GPIO26 | `J_AMB_L.3`, `J_AMB_R.3` |
| `MIC_WS` | GPIO25 | `J_AMB_L.4`, `J_AMB_R.4` |
| `AMB_SD` | GPIO34 | `J_AMB_L.5`, `J_AMB_R.5`, `R_AMB_SD_PD` |
| `VOICE_SD` | GPIO35 | `J_VOICE.5`, `R_VOICE_SD_PD` |
| `AUD_BCLK` | GPIO27 | `J_VOICE.3`, `PCM5102A.BCK` |
| `AUD_WS` | GPIO14 | `J_VOICE.4`, `PCM5102A.LRCK` |
| `DAC_DIN` | GPIO22 | `PCM5102A.DIN` |
| `DEV_3V3` | 3V3 pin | `JP_DEV_3V3` 입력 |
| `GND` | GND pin | 전체 공통 GND |

## 마이크 커넥터

| Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 | 마이크 쪽 SEL |
|---|---|---|---|---|---|---|
| `J_AMB_L` | `3V3_AUDIO` | `GND` | `MIC_BCLK` | `MIC_WS` | `AMB_SD` | GND |
| `J_AMB_R` | `3V3_AUDIO` | `GND` | `MIC_BCLK` | `MIC_WS` | `AMB_SD` | 3V3 |
| `J_VOICE` | `3V3_AUDIO` | `GND` | `AUD_BCLK` | `AUD_WS` | `VOICE_SD` | GND |

## 출력 커넥터

| Connector | Pin | Net | 주의 |
|---|---:|---|---|
| `J_SPK` | 1 | `SPK_PLUS` | PAM8403 L+ |
| `J_SPK` | 2 | `SPK_MINUS_NOT_GND` | GND 아님 |
