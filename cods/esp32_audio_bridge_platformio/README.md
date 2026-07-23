# ESP32 Audio Bridge MVP for VS Code / PlatformIO

이 폴더는 VS Code에서 PlatformIO 확장으로 열어 사용할 ESP32-WROOM-32D용 MVP 오디오 브릿지 프로젝트입니다.

Arduino IDE용 `.ino` 버전은 `../esp32_audio_bridge_mvp`에 있습니다.

## VS Code에서 여는 방법

1. VS Code를 연다.
2. Extensions에서 `PlatformIO IDE`를 설치한다.
3. `File > Open Folder...`로 이 폴더를 연다.
   - 경로: `cods/esp32_audio_bridge_platformio`
4. PlatformIO가 `platformio.ini`를 읽을 때까지 기다린다.
5. 왼쪽 PlatformIO 탭에서 `esp32dev > General > Build`를 누른다.
6. ESP32를 Micro-USB로 연결한 뒤 `Upload`를 누른다.
7. `Monitor`를 열고 `115200 baud`에서 `Audio bridge ready.`를 확인한다.

## 보드 설정

기본 설정은 다음과 같습니다.

```ini
[env:esp32dev]
platform = espressif32
board = esp32dev
framework = arduino
monitor_speed = 115200
upload_speed = 921600
```

보드가 `ESP32 Dev Module` 계열이면 보통 `esp32dev`로 시작할 수 있습니다. 다른 보드라면 PlatformIO board id만 바꾸면 됩니다.

## 핀맵

`src/main.cpp` 상단에서 수정할 수 있습니다.

| 기능 | ESP32 GPIO |
|---|---|
| I2S mic BCLK | GPIO26 |
| I2S mic LRCLK / WS | GPIO25 |
| I2S mic DIN | GPIO34 |
| I2S speaker BCLK | GPIO27 |
| I2S speaker LRCLK / LRC | GPIO14 |
| I2S speaker DOUT | GPIO22 |
| SPI MOSI | GPIO23 |
| SPI MISO | GPIO19 |
| SPI SCLK | GPIO18 |
| SPI CS | GPIO5 |
| SPI READY | GPIO4 |

주의: ESP32의 GPIO6-GPIO11은 내부 flash에 연결된 경우가 많으므로 사용하지 않습니다.

## 공유 프로토콜 헤더

`src/main.cpp`는 Arduino IDE 버전과 같은 SPI frame header를 쓰기 위해 다음 파일을 include합니다.

```cpp
#include "../../esp32_audio_bridge_mvp/audio_bridge_protocol.h"
```

따라서 `audio_bridge_protocol.h`를 수정하면 Arduino IDE 버전과 PlatformIO 버전이 같은 프레임 포맷을 공유합니다.

## 현재 MVP 범위

현재 코드는 1채널 왕복 검증용입니다.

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

이 경로가 확인되면 주변음 L/R 2채널, 붐 마이크 1채널, 출력 L/R 2채널로 확장합니다.

