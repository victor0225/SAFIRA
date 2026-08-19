# ESP32 INMP441x3 USB Speaker Bridge

지금 ESP32-WROOM-32D 개발보드에 올릴 기준 PlatformIO 프로젝트다.

목표:

```text
INMP441 주변음 L/R + INMP441 사용자 음성
  -> ESP32-WROOM-32D
  -> Micro USB serial
  -> PC/Raspberry Pi
  -> Micro USB serial
  -> ESP32-WROOM-32D
  -> PCM5102A -> PAM8403 -> speaker
```

## 핀맵

| 기능 | ESP32 GPIO | net | 연결 |
|---|---:|---|---|
| 주변음 BCLK | GPIO26 | `MIC_BCLK` | ambient L/R INMP441 BCLK |
| 주변음 WS/LRCLK | GPIO25 | `MIC_WS` | ambient L/R INMP441 WS |
| 주변음 SD | GPIO34 | `AMB_SD` | ambient L/R INMP441 SD 공유 |
| 사용자/출력 BCLK | GPIO27 | `AUD_BCLK` | voice INMP441 BCLK + PCM5102A BCK |
| 사용자/출력 WS/LRCLK | GPIO14 | `AUD_WS` | voice INMP441 WS + PCM5102A LRCK |
| 사용자 SD | GPIO35 | `VOICE_SD` | voice INMP441 SD |
| DAC data out | GPIO22 | `DAC_DIN` | PCM5102A DIN |

`SPK-`는 GND가 아니다. PAM8403의 `L+/L-` 또는 `R+/R-` 한 쌍만 스피커에 연결한다.

## INMP441 SEL/LR

| 마이크 | SEL/LR |
|---|---|
| ambient L | GND |
| ambient R | 3V3 |
| voice | GND |

SEL/LR은 ESP32까지 끌고 오지 않고 마이크 모듈 쪽에서 고정한다.

## 오디오 packet

ESP32가 PC/Raspberry Pi로 보내는 `M3C0` packet은 8 kHz, 16-bit, 20 ms frame, 3채널이다.

채널 순서:

```text
ambient_left, ambient_right, voice
```

PC/Raspberry Pi가 ESP32로 보내는 `SPK0` packet은 8 kHz, 16-bit, 20 ms frame, mono 1채널이다. 이 USB PCM16 packet 규격은 끝까지 유지한다.

PCM5102A 출력과 사용자 INMP441은 같은 I2S1 timing bus를 쓰되, I2S1 자체는 16 kHz로 동작한다. ESP32는 사용자 음성 320 samples를 160 samples로 2:1 평균 downsample하여 Pi에 보내고, Pi에서 돌아온 160 samples는 두 번씩 복제하여 320 samples로 PCM5102A에 출력한다. 따라서 Pi와 주고받는 형식은 계속 8 kHz PCM16이고, DAC의 BCK는 1.024 MHz가 된다.

## 업로드

VS Code에서 이 폴더를 연다.

```text
C:\Users\C\Codex projects\SAFIRA\prototype\cods\esp32_inmp3_usb_speaker_bridge_platformio
```

PlatformIO에서 `Upload`를 실행한다. 기본 포트는 `COM3`이다.

레이트 변환만 빠르게 확인할 때는 아래 host test를 실행한다.

```powershell
g++ -std=c++17 -Wall -Wextra -pedantic test\audio_rate_bridge_test.cpp -o $env:TEMP\safira_audio_rate_bridge_test.exe
& $env:TEMP\safira_audio_rate_bridge_test.exe
```

## 실시간 loopback 테스트

PlatformIO Monitor는 닫고 실행한다.

```powershell
cd C:\Users\C\Codex projects\SAFIRA\prototype\cods\esp32_inmp3_usb_speaker_bridge_platformio
python tools\voice_loopback.py --port COM3 --seconds 20 --volume 0.01 --lowpass 2400 --output ambient --save inmp3_loopback.wav
```

사용자 voice만 스피커로 돌려보낼 때:

```powershell
python tools\voice_loopback.py --port COM3 --seconds 20 --volume 0.01 --lowpass 2400 --output voice --save voice_loopback.wav
```

저장 파일:

```text
inmp3_loopback_ambient_left.wav
inmp3_loopback_ambient_right.wav
inmp3_loopback_voice.wav
```

## Raspberry Pi PCM16 수신

ESP32 펌웨어는 이미 3채널 `PCM16` raw frame을 USB serial로 보낸다. Raspberry Pi에서는 같은 Micro USB 케이블을 꽂고 아래처럼 받으면 된다.

배선은 현재 성공한 배선 그대로 둔다. 추가로 연결할 선은 없고, ESP32에는 이 폴더의 펌웨어가 업로드되어 있으면 된다.

```bash
cd ~/SAFIRA/prototype/cods/esp32_inmp3_usb_speaker_bridge_platformio
python3 -m pip install pyserial
python3 tools/raspi_pcm16_stream.py --port /dev/ttyUSB0
```

녹음 파일을 같이 남길 때:

```bash
python3 tools/raspi_pcm16_stream.py --port /dev/ttyUSB0 --seconds 20 --save-prefix pi_capture
```

생성 파일:

```text
pi_capture_ambient_left.wav
pi_capture_ambient_right.wav
pi_capture_voice.wav
```

라즈베리에서 받은 값을 다시 ESP32 스피커로 돌려보낼 때:

```bash
python3 tools/raspi_pcm16_stream.py --port /dev/ttyUSB0 --speaker voice --volume 0.01
```

`--speaker none`은 입력만 받는 모드이고, `--speaker voice`, `ambient`, `mix`는 받은 PCM16 frame에서 해당 소리를 mono speaker packet으로 다시 보낸다. 나중에 AI 모델을 붙일 때는 `payload -> unpack_channels() -> AI 처리 -> write_speaker_packet()` 흐름에 모델 출력을 넣으면 된다.

## 현재 유지한 안정 설정

| 항목 | 값 |
|---|---:|
| USB PCM16 transport | 8000 Hz, 160 samples, 20 ms |
| 사용자 INMP441 / PCM5102A I2S1 | 16000 Hz, 320 samples, 20 ms |
| serial baud | 921600 |
| 기본 output volume | 0.01 |
| 기본 lowpass | 2400 Hz |

20 ms USB frame은 이전 테스트에서 PC serial 왕복 타이밍이 안정적이었던 설정이다. PCM5102A module의 `SCK`는 GND에 연결한 상태로 이 펌웨어를 시험한다.

## PCM5102A module jumper

보드 뒷면 `H1L`, `H2L`, `H3L`, `H4L`은 각 숫자 설정 pad를 High 또는 Low로 고정하는 solder jumper다. ESP32 I2S 기준으로 아래처럼 납땜한다.

```text
1 -> L  (FLT: normal-latency filter)
2 -> L  (DEMP: off)
3 -> H  (XSMT: soft un-mute)
4 -> L  (FMT: I2S format)
```

각 번호 pad는 `H` 또는 `L` 중 한쪽에만 연결한다. `H`와 `L`을 서로 연결하면 안 된다. `5`는 module 내부의 A3V3 test/output pad이므로 외부 5V나 GND에 연결하지 않고 비워 둔다.

## PCM/PAM 무음 점검 순서

1. PCM jumper가 `1-L`, `2-L`, `3-H`, `4-L`인지 육안으로 확인한다.
2. PCM `SCK`와 `GND`가 연결됐는지 확인한다.
3. PCM `VIN`은 5V, PCM `GND`와 PAM `G`는 공통 GND인지 확인한다.
4. PCM `L/G/R`은 PAM `L/G/R` input으로 연결한다. PAM의 speaker output `L+`, `L-`, `R+`, `R-`는 GND가 아니다.
5. microphone/USB stream과 분리해서 아래 tone command부터 실행한다. tone도 무음이면 PCM, PAM 또는 전원 배선 문제다.

```powershell
python tools\play_tone_serial.py --port COM3 --seconds 5 --freq 440 --volume 0.01
```

