# 1번 MVP carrier 최종 회로도 요구사항

## 목표

1번 회로도는 더 이상 초안이 아니라 실제 제작 전 검토용 최종 회로도에 가까워야 한다.

핵심 방향:

- ESP32 DevKitC WROOM-32D V4 CP2102 개발보드를 female socket으로 carrier 위에 꽂는다.
- PCM5102A DAC 모듈을 모든 노출 pin이 맞는 header/socket으로 carrier 위에 꽂는다.
- PAM8403 amplifier 모듈을 모든 노출 pin이 맞는 header/socket으로 carrier 위에 꽂는다.
- INMP441 3개와 speaker는 헤드셋 쪽 외부 부품이므로 carrier에는 하네스 connector만 둔다.
- 보조 resistor/capacitor/jumper는 carrier PCB 안에 둔다.

## 제품 기준

| 부품 | 구매 링크 | 회로도 처리 |
|---|---|---|
| ESP32 DevKitC WROOM-32D V4 CP2102 | https://www.devicemart.co.kr/goods/view?no=15313999 | J2/J3 19핀 female socket |
| PCM5102A DAC module | https://www.coupang.com/vp/products/7206616240?vendorItemId=85374301215&sourceType=MyCoupang_my_orders_list_product_title | module 전체 pin socket |
| PAM8403 amp module | https://www.devicemart.co.kr/goods/view?no=1326893 | module 전체 pin socket |

## ESP32 DevKitC V4 연결

Espressif ESP32-DevKitC V4 header block 기준을 사용한다.

| ESP32 header | Pin | 이름 | Net |
|---|---:|---|---|
| J2 | 1 | 3V3 | `DEV_3V3` |
| J2 | 5 | IO34 | `AMB_SD` |
| J2 | 6 | IO35 | `VOICE_SD` |
| J2 | 9 | IO25 | `MIC_WS` |
| J2 | 10 | IO26 | `MIC_BCLK` |
| J2 | 11 | IO27 | `AUD_BCLK` |
| J2 | 12 | IO14 | `AUD_WS` |
| J2 | 14 | GND | `GND` |
| J2 | 19 | 5V | 기본 NC, optional jumper only |
| J3 | 1 | GND | `GND` |
| J3 | 3 | IO22 | `DAC_DIN` |
| J3 | 7 | GND | `GND` |

## INMP441 하네스

각 INMP441은 carrier와 5선만 연결한다. `SEL`은 마이크 쪽에서 고정한다.

| Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 | SEL |
|---|---|---|---|---|---|---|
| `J_AMB_L` | `3V3_AUDIO` | `GND` | `MIC_BCLK` | `MIC_WS` | `AMB_SD` | GND |
| `J_AMB_R` | `3V3_AUDIO` | `GND` | `MIC_BCLK` | `MIC_WS` | `AMB_SD` | 3V3 |
| `J_VOICE` | `3V3_AUDIO` | `GND` | `AUD_BCLK` | `AUD_WS` | `VOICE_SD` | GND |

## PCM5102A module socket

PCM5102A module은 일부 pin만 연결하더라도, 고정을 위해 노출 pin 전체를 socket footprint로 만든다.
기준 상품은 Coupang `7206616240`의 PCM5102A I2S module이며, 판매 정보상 5V 정격과 6핀 main header가 확인된다.

### I2S 입력 쪽

| Module pin label | Net | 처리 |
|---|---|---|
| `VIN` 또는 `VCC` | `PCM_VIN` | `JP_DAC_VIN` 기본은 `5V_IN`, 3V3 option은 보류 |
| `GND` | `GND` | 연결 |
| `SCK` | `GND` 또는 NC | 현재 ESP32 코드에서는 MCLK 미사용, 모듈 solder jumper 상태 확인 |
| `BCK` | `AUD_BCLK` | GPIO27 |
| `DIN` | `DAC_DIN` | GPIO22 |
| `LCK`, `LRCK`, `RCK` | `AUD_WS` | GPIO14 |

### control pin 쪽

| Module pin label | 권장 처리 | 이유 |
|---|---|---|
| `FLT` | GND 또는 socket-only | normal latency filter |
| `DEMP`, `DMP` | GND 또는 socket-only | de-emphasis off |
| `XSMT`, `XMT` | 3V3 pull-up 또는 module jumper 확인 | low이면 mute 가능 |
| `FMT` | GND 또는 socket-only | I2S format |
| `A3V3` | socket-only test point | module 내부 analog 3.3V일 수 있음 |
| `AGND` | `GND` 또는 analog return test point | DAC output 기준 |
| `ROUT` | `AMP_INR` 또는 socket-only | 현재 mono는 optional |
| `LOUT`, `LROUT` | `AMP_INL` | PAM8403 left input |

중요: 회로도 net은 URL 상품 기준으로 고정한다. 다만 PCB footprint의 물리적인 구멍 위치와 뒷면 H1L-H4L solder jumper 상태는 주문 전 실물과 다시 대조한다.

## PAM8403 module socket

PAM8403 module도 일부 channel만 쓰더라도 노출 pin 전체를 socket으로 받는다.
기준 상품은 DeviceMart `1326893`의 SZH-AMBO-003 PAM8403 2 x 3W module이다.

| Module pin label | Net | 처리 |
|---|---|---|
| `L` 또는 `INL` | `AMP_INL` | PCM LOUT 연결 |
| `G`, `GND`, 입력 GND | `GND` | audio input ground |
| `R` 또는 `INR` | `AMP_INR` | 100k pulldown 또는 GND 고정 |
| `5V+`, `VCC` | `5V_IN` | 외부 5V amp 전원 |
| `5V-`, `GND` | `GND` | amp power ground |
| `L+` | `SPK_L_PLUS` | speaker connector |
| `L-` | `SPK_L_MINUS_NOT_GND` | speaker connector, GND 금지 |
| `R+` | `SPK_R_PLUS` | optional socket |
| `R-` | `SPK_R_MINUS_NOT_GND` | optional socket, GND 금지 |

현재 speaker 1개 MVP는 left channel을 기본 사용한다. right channel은 socket으로 빼되 입력은 GND 기준으로 고정할 수 있게 100k 또는 solder jumper option을 둔다.

## 보조 부품

| Reference | 값 | 연결 | 필수도 |
|---|---|---|---|
| `R_AMB_SD_PD` | 100k | `AMB_SD` to `GND` | 권장 |
| `R_VOICE_SD_PD` | 100k | `VOICE_SD` to `GND` | 권장 |
| `R_AMP_INL_PD` | 100k | `AMP_INL` to `GND` | 권장 |
| `R_AMP_INR_PD` | 100k | `AMP_INR` to `GND` | 권장 |
| `C_MIC_3V3_0U1` | 0.1uF | `3V3_AUDIO` to `GND` | 필수 |
| `C_MIC_3V3_1U` | 1uF | `3V3_AUDIO` to `GND` | 권장 |
| `C_AMP_5V_0U1` | 0.1uF | `5V_IN` to `GND` | 필수 |
| `C_AMP_5V_BULK` | 100uF 이상 | `5V_IN` to `GND` | 권장 |
| `JP_3V3_SRC` | 3-pin jumper | `DEV_3V3`, `REG_3V3`, `3V3_AUDIO` | 권장 |
| `JP_DAC_VIN` | 3-pin jumper | 기본 `5V_IN` to `PCM_VIN`, option `3V3_AUDIO` to `PCM_VIN` | URL 상품은 5V 기준 |

## 최종 회로도 체크리스트

- [ ] ESP32 J2/J3 pin 번호가 Espressif DevKitC V4 문서와 일치한다.
- [ ] PCM5102A module의 실제 pin 수와 회로도 socket pin 수가 일치한다.
- [ ] PAM8403 module의 실제 pin 수와 회로도 socket pin 수가 일치한다.
- [ ] PCM5102A `JP_DAC_VIN` 기본 연결이 `5V_IN` 쪽으로 되어 있다.
- [ ] `SPK_L_MINUS_NOT_GND`, `SPK_R_MINUS_NOT_GND`는 GND symbol에 연결되지 않는다.
- [ ] J2 pin 19 `5V`와 external `5V_IN`은 기본 직결하지 않는다.
- [ ] 3V3 source는 jumper로 하나만 선택한다.
- [ ] PCM `XSMT`가 mute 상태로 방치되지 않는다.
- [ ] PAM unused input이 floating 상태로 남지 않는다.
- [ ] 5V bulk capacitor가 PAM module socket 가까이에 있다.
- [ ] mic decoupling capacitor가 INMP441 하네스 connector 가까이에 있다.

## 근거 링크

- DeviceMart ESP32 DevKitC WROOM-32D V4: https://www.devicemart.co.kr/goods/view?no=15313999
- Espressif ESP32-DevKitC V4 guide: https://documentation.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html
- ESP32-WROOM-32D datasheet: https://documentation.espressif.com/esp32-wroom-32d_esp32-wroom-32u_datasheet_en.html
- DeviceMart PAM8403 module: https://www.devicemart.co.kr/goods/view?no=1326893
- PAM8403 datasheet reference: https://www.digikey.com/htmldatasheets/production/1282043/0/0/1/pam8403.html
- PCM5102A module pinout reference: https://manuals.plus/asin/B09C5QX228
- PCM5102A control pin handling reference: https://e2e.ti.com/support/audio-group/audio/f/audio-forum/345234/pcm5102a-terminal-processing-of-hardware-control-pin
