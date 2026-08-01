# ESP32 Mic Serial Probe

ESP32-WROOM-32D에 주변음 I2S MEMS 마이크 2개와 MAX9814 analog 음성 마이크 1개가 실제로 들어오는지 확인하는 진단용 Arduino 스케치입니다.

이 스케치는 Raspberry Pi, SPI, PCM5102A, PAM8403을 쓰지 않습니다. 노트북과 ESP32를 Micro-USB로 연결하고 Arduino Serial Monitor에서 입력 레벨만 확인합니다.

## 목표

```text
INMP441 주변음 L/R 2개 -> ESP32 I2S0 stereo RX
MAX9814 voice mic OUT -> ESP32 ADC1
ESP32 Micro-USB       -> 노트북 Serial Monitor
```

Serial Monitor에는 200ms마다 다음 형식으로 출력됩니다.

```text
ambL_rms=123 ambL_pp=240 ambR_rms=118 ambR_pp=230 voice_rms=32 voice_pp=70 voice=0
ambL_rms=140 ambL_pp=280 ambR_rms=132 ambR_pp=260 voice_rms=650 voice_pp=1600 voice=1
```

`voice=1`이면 MAX9814 음성 입력의 RMS 레벨이 threshold를 넘었다는 뜻입니다. 처음에는 조용할 때와 말할 때의 `voice_rms` 차이를 보고 `VOICE_RMS_ACTIVE_THRESHOLD` 값을 조절합니다.

## 배선

### INMP441 주변음 L/R

| ESP32 | 왼쪽 INMP441 | 오른쪽 INMP441 | 설명 |
|---|---|---|---|
| `3V3` | `VCC` | `VCC` | 3.3V 전원 |
| `GND` | `GND` | `GND` | 공통 GND |
| `GPIO26` | `SCK` / `BCLK` | `SCK` / `BCLK` | bit clock 공유 |
| `GPIO25` | `WS` / `LRCLK` | `WS` / `LRCLK` | left/right clock 공유 |
| `GPIO34` | `SD` / `DOUT` | `SD` / `DOUT` | data line 공유 |
| `GND` | `L/R` / `SEL` | - | 왼쪽 slot 선택 |
| `3V3` | - | `L/R` / `SEL` | 오른쪽 slot 선택 |

권장:

```text
공유 SD/DOUT 라인 -> 100kΩ -> GND
```

왼쪽을 두드렸는데 `ambR_*`가 더 크게 움직이면 `.ino` 상단의 값을 바꿉니다.

```cpp
static constexpr size_t AMBIENT_LEFT_CHANNEL_INDEX = 1;
static constexpr size_t AMBIENT_RIGHT_CHANNEL_INDEX = 0;
```

### MAX9814 음성 마이크

| ESP32 | MAX9814 | 설명 |
|---|---|---|
| `3V3` 또는 `5V` | `VIN` | 모듈 전원 |
| `GND` | `GND` | 공통 GND |
| `GPIO35` | `OUT` | analog voice input |

MAX9814는 INMP441처럼 I2S 디지털 마이크가 아닙니다. `OUT`은 analog 신호이므로 ESP32 `ADC1` 핀으로 읽습니다.

## 사용 방법

1. Arduino IDE에서 `esp32_mic_serial_probe.ino`를 엽니다.
2. ESP32 보드와 포트를 선택합니다.
3. 업로드합니다.
4. Serial Monitor를 `115200 baud`로 엽니다.
5. 왼쪽/오른쪽 주변 마이크를 각각 두드려 `ambL_*`, `ambR_*`가 따로 반응하는지 봅니다.
6. 붐마이크에 말해서 `voice_rms`가 올라가고 `voice=1`로 바뀌는지 봅니다.

## 튜닝 값

`.ino` 상단의 값을 바꿔 threshold를 조절합니다.

```cpp
static constexpr uint32_t AMBIENT_ACTIVE_THRESHOLD = 400;
static constexpr uint32_t VOICE_RMS_ACTIVE_THRESHOLD = 500;
```

주변이 조용한 상태의 `voice_rms`보다 충분히 크고, 말할 때의 `voice_rms`보다 낮게 `VOICE_RMS_ACTIVE_THRESHOLD`를 잡으면 됩니다.

## 다음 단계

이 스케치에서 세 입력 레벨이 확인되면 다음 단계에서 raw 음성 데이터를 CSV 또는 binary로 Serial에 흘려 노트북에서 저장합니다.
