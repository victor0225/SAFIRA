# V7 Stereo MVP Carrier

## V7의 목적

현재 작동한 선 연결을 PCB로 옮기면서, 실제 헤드셋 사용의 스피커 2개와 INMP441 3개를 지원한다. ESP32, PCM5102A, PAM8403은 이미 검증한 모듈을 socket에 꽂는다.

| 항목 | V7 결정 |
|---|---|
| board | 49 x 68 mm, 4-layer |
| audio input | INMP441 ambient L/R 2개 + voice 1개 |
| audio output | PAM8403 L/R 각각 speaker L/R 1개 |
| ESP32-Pi | DevKitC Micro USB: serial data + DevKitC 전원 |
| carrier 5V | UPS의 별도 XH 2P output -> PCM/PAM only |
| DRC | KiCad 10: violation 0, unconnected pad 0 |

## V7 반영 사항

1. `J_SPK_L`, `J_SPK_R` 2P를 분리해 PAM8403의 L/R BTL 출력을 각각 연결했다.
2. PAM 5V rail에 `1uF X7R`과 `100uF 16V radial`을 넣었다. 5V와 speaker output trace는 1.0 mm다.
3. INMP441 5P connector마다 `0.1uF X7R`을 하나씩, 마이크 rail에 `1uF X7R` bulk를 넣었다.
4. 헤드셋과 UPS의 외부 connector pad는 2.50 mm pitch로 정했다. ESP/PCM/PAM module socket은 2.54 mm pitch를 유지한다.

## 외부 connector pin table

| connector | pin 1 | pin 2 | pin 3 | pin 4 | pin 5 |
|---|---|---|---|---|---|
| `J_AMB_L` | 3V3 | GND | GPIO26 `MIC_BCLK` | GPIO25 `MIC_WS` | GPIO34 `AMB_SD` |
| `J_AMB_R` | 3V3 | GND | GPIO26 `MIC_BCLK` | GPIO25 `MIC_WS` | GPIO34 `AMB_SD` |
| `J_VOICE` | 3V3 | GND | GPIO27 `AUD_BCLK` | GPIO14 `AUD_WS` | GPIO35 `VOICE_SD` |
| `J_SPK_L` | `SPK_L_PLUS` | `SPK_L_MINUS_NOT_GND` | - | - | - |
| `J_SPK_R` | `SPK_R_PLUS` | `SPK_R_MINUS_NOT_GND` | - | - | - |
| `J_5V_IN` | `5V_IN` | GND | - | - | - |

`SPK_L_MINUS_NOT_GND`와 `SPK_R_MINUS_NOT_GND`는 PAM8403 BTL 출력이다. 어느 쪽도 GND에 연결하면 안 된다.

## 헤드셋 쪽 SEL 고정

SEL은 5P harness에 넣지 않는다. 각 INMP441 module 근처에서 고정한다.

| microphone | SEL |
|---|---|
| ambient L | GND |
| ambient R | 3V3 |
| voice | GND |

ambient L/R은 같은 `AMB_SD`를 공유하므로 각각 다른 WS slot에서 데이터를 내보낸다. ESP32는 GPIO34로 해당 stereo stream을 받는다.

## module socket과 power jumper

| item | V7 처리 |
|---|---|
| ESP32 DevKitC | carrier가 5V로 직접 공급하지 않는다. 라즈베리파이 Micro USB가 전원과 USB serial을 담당한다. |
| PCM5102A VIN | `JP_DAC_VIN` jumper를 5V_IN-PCM_VIN으로 연결하는 기본값 |
| microphone 3V3 | `JP_3V3_SRC` jumper를 DEV_3V3-3V3_AUDIO로 연결하는 기본값 |
| PAM8403 VDD | carrier 5V_IN에서 직접 공급 |
| common ground | ESP DevKitC GND, PCM GND, PAM GND, INMP GND, UPS GND를 carrier에서 공통화 |

## layout 파일과 검증

```text
safira_mvp_module_carrier_stereo_v7_49x68_4layer.kicad_pcb
pcb-drc-report-stereo-v7-49x68-4layer.txt
tools/build_compact_v7.py
```

생성 순서는 `build`, `cleanup`, `zones`다. `cleanup`은 KiCad 10 Python binding의 field 표시 문제를 피하기 위한 별도 process다.

## 주문 직전 기계 검증

- 보유 ESP32 DevKitC, PCM5102A, PAM8403 module을 socket pad 위에 실제로 올려 pin row 위치와 USB/3.5mm jack 간섭을 확인한다.
- 외부 connector는 2.50 mm-pitch XH wafer와 같은 family의 female housing/crimp를 쓴다. 2.54 mm Dupont housing과 섞지 않는다.
- 5V cable은 UPS의 pogo pin이 아니라 별도 XH 2P output에서 가져온다.
- UPS와 Raspberry Pi AI load를 함께 켠 뒤, PAM 출력 레벨에서 5V rail을 측정한다.
