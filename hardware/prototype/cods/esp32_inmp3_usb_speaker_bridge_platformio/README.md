# ESP32 INMP441x3 USB Speaker Bridge

지금 ESP32-WROOM-32D 개발보드에 올릴 기준 PlatformIO 프로젝트다.

## 2026-09-16 확정 상태

실물에서 클릭음이 사라진 상태를 사용자가 수용했다. 추가 잡음·지연 실험은 중단했다.

- 런타임 통신은 **1,000,000 baud, 8N1**이다. 이전 921600 또는 팀원의 2000000 설정을 그대로 사용하면 안 된다.
- 16 kHz, signed PCM16 little-endian, 20 ms/320 samples, 마이크 3채널 순서는 유지했다.
- 전원만 켜면 ESP32 내부에서 3마이크 평균 혼합 루프백을 실행한다. Python을 ESP32에 업로드한 것이 아니라 C++ 펌웨어가 수행한다.
- 자체 루프백 볼륨은 0.01, 소프트웨어 로우패스는 OFF다. 두 스피커에는 같은 mono 신호를 출력한다.
- DAC 출력에 작은 비영(非零) 신호를 넣어 무음 전환 클릭음을 개선했다. USB 마이크 PCM에는 이 처리를 넣지 않는다.
- 자체 루프백에 AI 모델은 없다. Pi의 AI 연동 코드와는 별도 경로다.
- 지연의 실제 입→귀 측정, 장시간 안정성, 작은 주변음의 끊김, Pi 실물 회귀 시험은 미완료다.

[팀원 인계서](../../../for%20teammate/esp32-audio-1m-handoff.md)와 [검증 기록](docs/validation-20260916.md)에 근거와 한계를 정리했다.

## 전원과 실행 모드

1. ESP32 전원 및 기존 PCM/PAM 전원을 공급하면 자체 루프백이 시작된다. USB로 ESP32만 켠다고 별도 전원인 PCM/PAM까지 켜지는 것은 아니다.
2. PC/Pi가 `START_INMP_SPEAKER\n` 또는 `START\n`을 보내면 `STARTED` 응답 후 USB 왕복 모드로 바뀐다.
3. 이때부터 헤드셋 소리는 PC/Pi가 보내는 `SPK0`에 따른다. 호스트 프로그램이 끝나면 자체 루프백으로 자동 복귀하지 않는다. EN 또는 전원 재시작으로 복귀한다.
4. 수신 전용은 `START_INMP_ONLY\n`을 사용한다. 이 모드에서는 마이크를 보내되 호스트 스피커 패킷을 재생하지 않는다.

부팅 문자는 바이너리 오디오가 아니다. `STARTED`까지 읽고 이후에는 M3C0 헤더와 길이로 파싱한다. 기본 주기 DBG0 출력은 꺼져 있다. 이미 USB 모드에 진입했다면 새 시험 전에 EN으로 재시작하고, 한 포트를 두 프로그램이 동시에 열지 않는다.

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

ESP32가 PC/Raspberry Pi로 보내는 `M3C0` packet은 16 kHz, 16-bit, 20 ms frame, 3채널이다.

채널 순서:

```text
ambient_left, ambient_right, voice
```

PC/Raspberry Pi가 ESP32로 보내는 `SPK0` packet은 16 kHz, 16-bit, 20 ms frame, mono 1채널이다. 이 USB PCM16 packet 규격은 끝까지 유지한다.

PCM5102A 출력과 사용자 INMP441은 같은 I2S1 timing bus를 16 kHz로 공유한다. ESP32는 ambient L/R와 사용자 음성의 320 samples를 그대로 Pi에 보내고, Pi에서 돌아온 320 samples를 그대로 PCM5102A에 출력한다. 따라서 Pi와 주고받는 형식도 16 kHz PCM16이고, DAC의 BCK는 1.024 MHz가 된다.

## 업로드

VS Code에서 이 폴더를 연다.

```text
C:\Users\C\Codex projects\SAFIRA\prototype\cods\esp32_inmp3_usb_speaker_bridge_platformio
```

PlatformIO에서 `Upload`를 실행한다. 기본 포트는 `COM3`이다.

## 실시간 loopback 테스트

PlatformIO Monitor는 닫고 실행한다.

```powershell
cd "C:\Users\C\Codex projects\SAFIRA\prototype\cods\esp32_inmp3_usb_speaker_bridge_platformio"
python tools\voice_loopback.py --port COM3 --seconds 20 --volume 0.01 --lowpass 0 --output mix --esp-inmp-speaker --save inmp3_loopback.wav
```

사용자 voice만 스피커로 돌려보낼 때:

```powershell
python tools\voice_loopback.py --port COM3 --seconds 20 --volume 0.01 --lowpass 0 --output voice --esp-inmp-speaker --save voice_loopback.wav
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

학습된 AI model이 아직 없을 때 `--speaker ai-fallback`을 쓰면 `AI stem`의 안전 fallback을 사용한다. 이 모드는 L/R 주변음 평균만 SPK0로 보내며 입 앞 voice는 헤드셋 출력에 섞지 않는다. PyTorch 의존성은 `AI stem/requirements.txt`에 있다.

## 현재 유지한 안정 설정

| 항목 | 값 |
|---|---:|
| USB PCM16 transport | 16000 Hz, 320 samples, 20 ms |
| 사용자 INMP441 / PCM5102A I2S1 | 16000 Hz, 320 samples, 20 ms |
| serial baud | 1000000 (8N1) |
| 기본 output volume | 0.01 |
| 기본 소프트웨어 lowpass | OFF (0) |
| I2S0 DMA / I2S1 DMA 개수 | 4 / 2 |
| UART RX / TX 소프트웨어 버퍼 | 4096 / 4096 bytes |

`upload_speed=921600`은 플래시 업로드 전용이다. 실행 중 통신 및 모니터의 1000000과 달라도 정상이다.

M3C0는 `(8 + 320 × 3 × 2) × 50 = 96,400 bytes/s`를 요구한다. 8N1에서는 최소 964,000 baud이며 921600으로는 부족하다. 현재 CP2102의 공식 최대 UART 속도는 1 Mbps이므로 2M 대신 1M을 사용한다. 여유는 이론상 3.6%로 작아, 추가 텍스트 로그나 처리 지연을 무제한 허용할 수 없다. [제조사 CP2102/9 데이터시트](https://www.silabs.com/documents/public/data-sheets/CP2102-9.pdf)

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
5. microphone/USB stream과 분리해서 아래 tone command부터 실행한다. tone도 무음이면 업로드된 펌웨어, 포트, START 응답, 전원과 PCM/PAM 배선을 순서대로 확인한다. 배선 문제로 단정하지 않는다.

```powershell
python tools\play_tone_serial.py --port COM3 --seconds 5 --freq 440 --volume 0.01
```

