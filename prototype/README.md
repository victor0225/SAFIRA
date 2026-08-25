# Prototype

선 연결 상태에서 검증한 ESP32 오디오 브릿지와 초기 조사 자료입니다. PCB 제작안과 구분해 보관합니다.

## 구성

| 경로 | 내용 |
|---|---|
| `cods/esp32_inmp3_usb_speaker_bridge_platformio` | 현재 기준 firmware: INMP441 3개, USB serial, PCM5102A/PAM8403 출력 |
| `cods/esp32_mic_serial_probe_platformio` | 입력 레벨 확인 실험 |
| `cods/esp32_three_mic_wav_recorder_platformio` | 3채널 WAV 녹음 실험 |
| `cods/esp32_voice_usb_speaker_bridge_platformio` | MAX9814와 speaker bridge 비교 실험 |
| `docs` | 초기 조사, 구매 판단, WAV/live loopback 결과 |

## 현재 ESP32 업로드 기준

팀원이 ESP32 코드를 수정하고 업로드할 때는 아래 PlatformIO 프로젝트를 기준으로 한다.

```text
prototype/cods/esp32_inmp3_usb_speaker_bridge_platformio/
```

| 파일 | 역할 |
|---|---|
| `src/main.cpp` | 현재 flash 대상 firmware. INMP441 3개 수신, M3C0 전송, SPK0 speaker 수신을 구현한다. |
| `platformio.ini` | `esp32dev`, upload/monitor port와 921600 baud PlatformIO 설정 |
| `README.md` | 핀맵, packet 형식, Pi 수신 및 loopback 명령 |
| `tools/raspi_pcm16_stream.py` | Pi에서 M3C0을 받고 SPK0을 ESP32에 돌려보내는 기준 script |

현재 firmware source of truth는 `src/main.cpp`이다. 이 파일의 transport 상수는 다음과 같다.

| 항목 | 값 |
|---|---:|
| serial baud | `921600` |
| M3C0 sample rate | `16000 Hz` |
| frame | 채널당 `320 samples` = `20 ms` |
| M3C0 입력 채널 | `ambient_left`, `ambient_right`, `voice` |
| SPK0 반환 | mono PCM16, `320 samples` = `20 ms` |

M3C0의 세 채널은 PCM16 little-endian interleaved 순서로 전송한다. Raspberry Pi AI가 처리한 mono PCM16은 같은 길이의 SPK0 packet으로 ESP32에 돌려보내며, ESP32는 이를 PCM5102A/PAM8403을 통해 좌·우 스피커에 같은 신호로 출력한다.

AI 설계 문서에서 부르는 `mouth_reference`는 이 firmware와 Pi script에서 `voice`로 표기한 세 번째 채널이다. packet 채널 순서는 바꾸지 않는다.

VS Code에서 위 폴더를 열어 PlatformIO `Upload`를 실행한다. 업로드 전에는 `platformio.ini`의 `upload_port`가 실제 COM 포트와 맞는지 확인한다. 코드 변경 뒤에는 Pi 쪽 baud와 frame 계약도 함께 확인한다.

## 현재 기준 경로

```text
INMP441 ambient L/R + INMP441 voice
-> ESP32-WROOM-32D
-> Micro USB serial
-> PC 또는 Raspberry Pi
-> Micro USB serial
-> ESP32-WROOM-32D
-> PCM5102A
-> PAM8403 L/R
-> speaker L/R
```

IDE 설정, `.pio`, `.vscode`, 녹음 WAV는 로컬 실험 산출물이라 Git에는 올리지 않는다.

## 최종 프로토타입 배선

이 배선은 현재 성공한 `esp32_inmp3_usb_speaker_bridge_platformio` 코드 기준이다. PCB 제작 전 선 연결로 다시 테스트할 때 이 표를 기준으로 본다.

### 전체 연결 흐름

```text
INMP441 주변음 L/R + INMP441 사용자 음성
-> ESP32-WROOM-32D
-> Micro USB serial
-> PC 또는 Raspberry Pi
-> Micro USB serial
-> ESP32-WROOM-32D
-> PCM5102A
-> PAM8403
-> 좌/우 스피커
```

### ESP32와 INMP441 3개

INMP441의 `SEL`은 ESP32까지 끌고 오지 않고, 각 마이크 모듈 쪽에서 `GND` 또는 `3V3`에 고정한다.

| INMP441 | INMP441 pin | ESP32 / 전원 연결 | 설명 |
|---|---|---|---|
| 주변음 L | `VDD`, `3V` | ESP32 `3V3` | 마이크 전원 |
| 주변음 L | `GND` | ESP32 `GND` | 공통 GND |
| 주변음 L | `SCK`, `BCLK` | ESP32 `GPIO26` | 주변음 I2S0 BCLK |
| 주변음 L | `WS`, `LRCLK` | ESP32 `GPIO25` | 주변음 I2S0 WS |
| 주변음 L | `SD`, `DOUT` | ESP32 `GPIO34` | 주변음 shared data |
| 주변음 L | `SEL`, `L/R` | `GND` | left slot |
| 주변음 R | `VDD`, `3V` | ESP32 `3V3` | 마이크 전원 |
| 주변음 R | `GND` | ESP32 `GND` | 공통 GND |
| 주변음 R | `SCK`, `BCLK` | ESP32 `GPIO26` | 주변음 L과 공유 |
| 주변음 R | `WS`, `LRCLK` | ESP32 `GPIO25` | 주변음 L과 공유 |
| 주변음 R | `SD`, `DOUT` | ESP32 `GPIO34` | 주변음 L과 공유 |
| 주변음 R | `SEL`, `L/R` | `3V3` | right slot |
| 사용자 음성 | `VDD`, `3V` | ESP32 `3V3` | 마이크 전원 |
| 사용자 음성 | `GND` | ESP32 `GND` | 공통 GND |
| 사용자 음성 | `SCK`, `BCLK` | ESP32 `GPIO27` | voice/audio I2S1 BCLK |
| 사용자 음성 | `WS`, `LRCLK` | ESP32 `GPIO14` | voice/audio I2S1 WS |
| 사용자 음성 | `SD`, `DOUT` | ESP32 `GPIO35` | voice data |
| 사용자 음성 | `SEL`, `L/R` | `GND` | 단일 마이크라 GND 고정 |

`GPIO34`와 `GPIO35`는 ESP32 입력 전용 핀이므로 INMP441 `SD/DOUT` 입력으로 쓰기 좋다. `AMB_SD(GPIO34)`와 `VOICE_SD(GPIO35)`에는 10k 또는 100k pulldown을 GND로 걸어도 된다.

### ESP32와 PCM5102A

PCM5102A는 ESP32의 I2S 디지털 출력을 analog L/R로 바꾸는 DAC다. PAM8403에 바로 ESP32를 연결하지 않고, 반드시 `ESP32 -> PCM5102A -> PAM8403` 순서로 연결한다.

| PCM5102A pin | 연결 |
|---|---|
| `VIN` | 외부 `5V` 또는 선택한 DAC 전원 |
| `GND` | 공통 `GND` |
| `BCK`, `BCLK` | ESP32 `GPIO27` |
| `LCK`, `LRCK`, `RCK` | ESP32 `GPIO14` |
| `DIN` | ESP32 `GPIO22` |
| `SCK` | `GND`에 연결 또는 SCK solder bridge 납땜 |
| `L`, `LOUT`, `LROUT` | PAM8403 `L` 입력 |
| `R`, `ROUT` | PAM8403 `R` 입력 |
| `G`, `AGND` | PAM8403 입력 `G` 또는 공통 `GND` |

PCM5102A 모듈은 설정 납땜이 중요하다. 소리가 안 나면 이 부분을 먼저 본다.

| PCM 설정 | 납땜/연결 기준 | 의미 |
|---|---|---|
| `H1L`, `FLT`, `1` | `L` 쪽, `GND` | normal filter |
| `H2L`, `DEMP`, `2` | `L` 쪽, `GND` | de-emphasis off |
| `H3L`, `XSMT`, `3` | `H` 쪽, `3V3` | unmute |
| `H4L`, `FMT`, `4` | `L` 쪽, `GND` | I2S format |
| `SCK bridge` | `SCK -> GND` | ESP32에서 별도 MCLK를 안 쓰는 3-wire I2S |

위쪽 핀에 직접 선으로 처리한다면 `1 -> GND`, `2 -> GND`, `3 -> 3V3`, `4 -> GND`, `SCK -> GND`로 보면 된다. 다만 이번 프로토타입은 네가 말한 대로 PCM 모듈 자체에서 납땜 처리하는 것을 우선한다.

### PCM5102A와 PAM8403

| PCM5102A | PAM8403 | 설명 |
|---|---|---|
| `L`, `LOUT`, `LROUT` | `L` input | 왼쪽 analog 입력 |
| `G`, `AGND` | `G` input | audio ground |
| `R`, `ROUT` | `R` input | 오른쪽 analog 입력 |

PAM8403의 입력 쪽 `L G R`은 analog 입력이다. 출력 쪽 `L+/L-`, `R+/R-`와 섞으면 안 된다.

### PAM8403과 스피커 2개

PAM8403은 BTL 출력이라 `L-`, `R-`가 GND가 아니다. 스피커의 `-` 표시는 amp의 음극 출력일 뿐이고, 공통 GND에 묶으면 안 된다.

| PAM8403 | 연결 |
|---|---|
| `5V+` | 외부 5V 전원 `+` |
| `5V-` | 외부 5V 전원 `-`, 공통 `GND` |
| `L+` | 왼쪽 스피커 `+` |
| `L-` | 왼쪽 스피커 `-`, GND 아님 |
| `R+` | 오른쪽 스피커 `+` |
| `R-` | 오른쪽 스피커 `-`, GND 아님 |

### 전원과 GND

ESP32는 PC 또는 Raspberry Pi와 연결한 Micro USB로 전원과 serial data를 같이 받는다. PAM8403은 스피커 전류가 커질 수 있으므로 ESP32 보드의 5V 핀에서 따지 말고 외부 5V 2A 또는 Raspberry Pi UPS의 별도 5V output에서 직접 받는 쪽을 기준으로 한다.

```text
PC 또는 Raspberry Pi USB
-> ESP32 Micro USB

외부 5V 2A 또는 Raspberry Pi UPS 5V OUT
-> PAM8403 5V+
-> PCM5102A VIN

공통 GND
-> ESP32 GND
-> INMP441 3개 GND
-> PCM5102A GND
-> PAM8403 5V-
```

주의할 점은 `GND`는 모두 공통으로 묶되, PAM8403의 `L-`, `R-` 스피커 출력은 절대 GND에 묶지 않는 것이다.

### 빠른 점검 순서

1. 전원 넣기 전 `5V-GND`, `3V3-GND`가 쇼트가 아닌지 멀티미터로 확인한다.
2. PCM5102A의 `SCK`, `H1L`, `H2L`, `H3L`, `H4L` 납땜 상태를 확인한다.
3. ESP32 업로드 후 serial 로그에서 `ambient I2S0 pins: BCLK=26 WS=25 DIN=34`, `audio I2S1 full-duplex pins: BCLK=27 WS=14 DIN=35 DOUT=22`가 뜨는지 확인한다.
4. `voice_loopback.py`로 INMP441 3개 입력과 스피커 출력을 확인한다.
5. 스피커에서 고주파음이 나면 PAM8403 입력 `L/G/R`, 전원 GND, 볼륨, PCM 설정 납땜 순서로 확인한다.
