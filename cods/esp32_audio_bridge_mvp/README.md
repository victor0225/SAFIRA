# ESP32 Audio Bridge MVP Code

이 폴더는 ESP32-WROOM-32D에 업로드할 MVP 오디오 브릿지 Arduino 스케치입니다.

현재 코드는 가장 작은 1채널 왕복 경로를 먼저 검증하는 용도입니다.

```text
I2S MEMS 마이크 1개
-> ESP32 I2S0 RX
-> ESP32 SPI slave
-> Raspberry Pi SPI master
-> ESP32 SPI slave
-> ESP32 I2S1 TX
-> MAX98357A 1개
-> 소형 스피커 1개
```

주변음 L/R 2채널, 붐 마이크 1채널, 출력 L/R 2채널은 이 1채널 왕복 경로가 먼저 된 뒤 확장합니다.

## 파일

| 파일 | 역할 |
|---|---|
| `esp32_audio_bridge_mvp.ino` | ESP32에 업로드할 Arduino 스케치 |
| `audio_bridge_protocol.h` | ESP32와 Raspberry Pi가 공유할 SPI frame header 포맷 |
| `tests/protocol_test.cpp` | PC에서 protocol header encode/decode를 검증하는 C++ 테스트 |

## Arduino IDE 업로드 방법

1. Arduino IDE에서 `cods/esp32_audio_bridge_mvp/esp32_audio_bridge_mvp.ino`를 연다.
2. Boards Manager에서 ESP32 board package를 설치한다.
3. 보드는 `ESP32 Dev Module` 또는 현재 개발보드에 맞는 ESP32 계열 보드를 선택한다.
4. ESP32 개발보드를 Micro-USB로 PC에 연결한다.
5. Port를 선택하고 Upload를 누른다.
6. Serial Monitor를 `115200 baud`로 열어 `Audio bridge ready.`가 뜨는지 확인한다.

Micro-USB는 전원, 업로드, UART 디버그용입니다. Raspberry Pi와의 본 오디오 송수신은 아래 GPIO SPI 배선을 사용합니다.

## 기본 핀맵

보드/배선 상황에 따라 `.ino` 상단의 핀 번호를 바꿔도 됩니다.

### I2S MEMS 마이크 1개

| ESP32 | I2S MEMS Mic | 설명 |
|---|---|---|
| GPIO26 | `BCLK` | bit clock |
| GPIO25 | `LRCLK` / `WS` | left/right clock |
| GPIO34 | `DOUT` | mic data output -> ESP32 input |
| 3V3 | `3V` | 전원 |
| GND | `GND` | ground |
| GND | `SEL` | left mono slot |

### MAX98357A I2S Amp 1개

| ESP32 | MAX98357A | 설명 |
|---|---|---|
| GPIO27 | `BCLK` | bit clock |
| GPIO14 | `LRC` | left/right clock |
| GPIO22 | `DIN` | ESP32 audio output -> amp input |
| 5V 또는 3V3 | `VIN` | amp 전원 |
| GND | `GND` | ground |
| 스피커 | `OUT+/-` | 4Ω 이상 소형 스피커 |

MAX98357A는 작은 스피커 구동용입니다. 실제 헤드폰 유닛에 바로 연결하기 전에는 4-8Ω 소형 스피커로 먼저 검증합니다.

### Raspberry Pi SPI0 연결

| Raspberry Pi | ESP32 | 설명 |
|---|---|---|
| GPIO10 / pin 19 / `MOSI` | GPIO23 | Pi -> ESP32 |
| GPIO9 / pin 21 / `MISO` | GPIO19 | ESP32 -> Pi |
| GPIO11 / pin 23 / `SCLK` | GPIO18 | SPI clock |
| GPIO8 / pin 24 / `CE0` | GPIO5 | chip select |
| GND | GND | 공통 ground |
| 선택 GPIO | GPIO4 | ESP32 ready 신호 |

주의: ESP32의 GPIO6-GPIO11은 내부 flash에 연결된 경우가 많으므로 사용하지 않습니다.

## SPI 프레임 포맷

한 SPI transaction은 고정 길이입니다.

```text
20 byte header + 512 byte PCM payload = 532 byte
```

오디오 설정:

| 항목 | 값 |
|---|---:|
| sample rate | 16000 Hz |
| channels | 1 |
| bits per sample | 16 |
| samples per frame | 256 |
| frame duration | 약 16 ms |

ESP32 -> Raspberry Pi:

```text
kind = FRAME_KIND_MIC_TO_PI
payload = int16 PCM mic samples
```

Raspberry Pi -> ESP32:

```text
kind = FRAME_KIND_PI_TO_SPK
payload = int16 PCM speaker samples
```

Pi 쪽 코드가 아직 없으면 우선 `FRAME_KIND_PI_TO_SPK` 헤더와 무음 또는 테스트 tone payload를 보내면 됩니다.

## PC 테스트

ESP32 없이 protocol header encode/decode만 확인할 수 있습니다.

```powershell
g++ -std=c++17 cods\esp32_audio_bridge_mvp\tests\protocol_test.cpp -o C:\tmp\audio_bridge_protocol_test.exe
C:\tmp\audio_bridge_protocol_test.exe
```

## 확장 순서

1. 현재 1ch 경로로 마이크 입력과 스피커 출력을 검증한다.
2. 주변음 L/R I2S MEMS 마이크 2개를 I2S stereo 입력으로 확장한다.
3. 붐 마이크 1개를 별도 입력으로 추가한다.
4. MAX98357A 2개 또는 stereo DAC + headphone amp로 출력 L/R을 확장한다.
5. Raspberry Pi의 AI 처리 결과를 `FRAME_KIND_PI_TO_SPK` payload로 연결한다.
