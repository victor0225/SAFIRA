# ESP32 Mic Serial Probe for VS Code / PlatformIO

이 폴더는 VS Code에서 PlatformIO 확장으로 열어 사용할 ESP32-WROOM-32D용 마이크 입력 확인 프로젝트입니다.

Arduino IDE용 `.ino` 버전은 `../esp32_mic_serial_probe`에 있습니다.

## VS Code에서 여는 방법

1. VS Code를 연다.
2. Extensions에서 `PlatformIO IDE`를 설치한다.
3. `File > Open Folder...`로 이 폴더를 연다.
   - 경로: `cods/esp32_mic_serial_probe_platformio`
4. PlatformIO가 `platformio.ini`를 읽을 때까지 기다린다.
5. 왼쪽 PlatformIO 탭에서 `esp32dev > General > Build`를 누른다.
6. ESP32를 Micro-USB로 연결한 뒤 `Upload`를 누른다.
7. `Monitor`를 열고 `115200 baud`에서 `Probe ready.`를 확인한다.

## 테스트 실행 방법

ESP32를 USB로 연결한 뒤 이 폴더에서 실행합니다.

```powershell
pio test -e esp32dev
```

VS Code에서는 PlatformIO 탭에서 `esp32dev > Advanced > Test`를 눌러도 됩니다.

테스트 파일은 `test/test_mic_level_stats.cpp`에 있고, 마이크 RMS / peak-to-peak 계산 로직만 먼저 확인합니다.

## 확인 목표

이 코드는 라즈베리파이 연결 전에 ESP32가 마이크 입력을 읽는지 먼저 확인합니다.

```text
INMP441 왼쪽 주변음 마이크
INMP441 오른쪽 주변음 마이크
MAX9814 아날로그 음성 마이크
-> ESP32-WROOM-32D
-> Micro-USB Serial
-> 노트북 Serial Monitor
```

Serial Monitor에는 200 ms마다 다음 값이 출력됩니다.

```text
ambL_rms=... ambL_pp=... ambR_rms=... ambR_pp=... voice_rms=... voice_pp=... voice=0|1
```

`voice=1`이면 MAX9814 음성 마이크 입력의 RMS 레벨이 `VOICE_RMS_ACTIVE_THRESHOLD`보다 크다는 뜻입니다.

## 핀맵

`src/main.cpp` 상단에서 수정할 수 있습니다.

| 기능 | ESP32 GPIO | 연결 |
|---|---:|---|
| INMP441 BCLK | GPIO26 | 왼쪽/오른쪽 마이크 BCLK 공통 |
| INMP441 WS / LRCLK | GPIO25 | 왼쪽/오른쪽 마이크 WS 공통 |
| INMP441 DOUT / SD | GPIO34 | 왼쪽/오른쪽 마이크 DOUT 공통 |
| MAX9814 OUT | GPIO35 | 아날로그 음성 마이크 출력 |

INMP441 2개를 같은 I2S 버스에 묶을 때는 두 마이크의 L/R 선택 핀을 서로 다르게 설정해야 합니다.

| 마이크 | L/R 선택 |
|---|---|
| 왼쪽 주변음 | GND 또는 Left 설정 |
| 오른쪽 주변음 | 3.3V 또는 Right 설정 |

보드마다 L/R 핀 이름이 `L/R`, `SEL`, `WS`, `LR`처럼 다를 수 있으니 구매한 모듈 실크를 확인합니다.

## 공유 통계 헤더

`src/main.cpp`는 Arduino IDE 버전과 같은 RMS / peak-to-peak 계산을 쓰기 위해 다음 파일을 include합니다.

```cpp
#include "../../esp32_mic_serial_probe/mic_level_stats.h"
```

따라서 `mic_level_stats.h`를 수정하면 Arduino IDE 버전과 PlatformIO 버전이 같은 판정 로직을 공유합니다.
