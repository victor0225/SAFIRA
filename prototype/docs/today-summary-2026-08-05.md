# 2026-08-05 오늘 한 일 정리

## 담당 task

ESP32-WROOM-32D에서 마이크 입력을 PC로 보내고, PC가 다시 보낸 오디오를 `PCM5102A -> PAM8403 -> 스피커`로 출력하는 실시간 오디오 브릿지를 실험했다.

오늘의 핵심 목적은 기존 `INMP441 주변음 L/R + MAX9814 사용자 음성` 구조가 live loopback으로 안정적인지 확인하고, 문제가 생기면 원인을 분리해 다음 MVP 입력 구조를 결정하는 것이었다.

## 오늘 도출한 결론

- `INMP441 2개 -> ESP32 -> PC -> ESP32 -> 스피커` 경로는 20초 동안 실시간에 가깝게 안정적으로 동작했다.
- 최종 성공 로그 기준 `realtime=1.00x`, `resync=0/0B`로 패킷 손상 없이 동작했다.
- 출력 스피커의 툭툭거림은 1칸 큐 구조 때문으로 보고, 스피커 출력 큐를 6프레임 지터 버퍼로 바꾸자 소리가 깔끔해졌다.
- `MAX9814 + ESP32 ADC task`를 포함한 full 모드는 약 5~6초 지점에서 멈췄다.
- `fake-only`, `INMP-only`, `INMP + speaker` 실험은 성공했기 때문에 USB Serial, INMP441 I2S 입력, PCM5102A/PAM8403 출력 자체는 범인이 아니다.
- 따라서 MVP에서는 사용자 음성 마이크도 MAX9814 아날로그 방식보다 `INMP441 I2S 마이크`로 가는 것이 더 현실적이다.

## 실험 과정

### 1. Full loopback 실험

사용한 구조:

```text
INMP441 L/R + MAX9814
        -> ESP32
        -> USB Serial
        -> PC Python
        -> USB Serial
        -> ESP32
        -> PCM5102A -> PAM8403 -> speaker
```

초기에는 실시간보다 훨씬 느리게 동작했다. 20초 오디오를 처리하는 데 실제 시간은 약 70초 이상 걸렸다. 이후 ESP32 작업을 분리하고 프레임 크기를 20 ms 단위로 맞추면서 `realtime=1.00x` 근처까지 개선했다.

하지만 MAX9814를 포함한 full 모드에서는 약 5~6초 후 `M3C0` 마이크 패킷이 더 이상 PC에 도착하지 않는 문제가 반복되었다.

대표 timeout 상태:

```text
mic_frames: 204
speaker_packets: 204 또는 0
speaker_frames: 203 또는 0
adc_frames: 169~205
free_heap: 고정
```

메모리 누수는 아니었고, 패킷 손상도 아니었다.

### 2. Debug packet 추가

ESP32가 오디오 바이너리 사이에 1초마다 `DBG0` 진단 패킷을 보내도록 했다.

확인한 값:

| 항목 | 의미 |
|---|---|
| `uptime_ms` | ESP32 동작 시간 |
| `mic_frames` | ESP32가 PC로 보낸 마이크 프레임 수 |
| `speaker_packets` | ESP32가 PC에서 받은 스피커 패킷 수 |
| `speaker_frames` | ESP32가 실제 스피커 I2S로 쓴 프레임 수 |
| `adc_frames` | MAX9814 ADC task가 샘플링한 프레임 수 |
| `free_heap` | 남은 heap |

이 계측으로 스피커 역방향을 끊어도 full 입력에서는 멈춘다는 점을 확인했다.

### 3. No-speaker 실험

명령:

```powershell
python tools\voice_loopback.py --port COM3 --seconds 20 --no-speaker --save mic_only_capture.wav
```

결과:

- PC가 스피커 패킷을 돌려보내지 않아도 full 입력에서는 약 5~6초 후 멈췄다.
- 따라서 `PC -> ESP32 -> speaker` 역방향 경로는 주 원인이 아니었다.

### 4. ESP mic-only 실험

명령:

```powershell
python tools\voice_loopback.py --port COM3 --seconds 20 --no-speaker --esp-mic-only --save mic_only_capture.wav
```

결과:

- ESP32 내부 speaker task를 끄고도 full 입력에서는 약 5~6초 후 멈췄다.
- 따라서 PCM5102A/PAM8403 출력 task도 주 원인이 아니었다.

### 5. Fake-only 실험

명령:

```powershell
python tools\voice_loopback.py --port COM3 --seconds 20 --no-speaker --esp-fake-only --save fake_only.wav
```

결과:

- 성공.
- 실제 마이크를 읽지 않고 무음 패킷만 보냈을 때는 20초 동안 안정적으로 동작했다.
- 따라서 USB Serial 송신/PC 수신 자체는 문제가 아니었다.

### 6. INMP-only 실험

명령:

```powershell
python tools\voice_loopback.py --port COM3 --seconds 20 --no-speaker --esp-inmp-only --save inmp_only.wav
```

결과:

- 성공.
- INMP441 L/R만 읽고 MAX9814를 끈 상태에서는 20초 동안 안정적으로 동작했다.
- 따라서 INMP441 I2S 입력도 문제가 아니었다.

### 7. INMP + speaker live 실험

명령:

```powershell
python tools\voice_loopback.py --port COM3 --seconds 20 --volume 0.01 --lowpass 2400 --output ambient --esp-inmp-speaker --save inmp_speaker.wav
```

결과:

- 성공.
- `realtime=1.00x`, `resync=0/0B`로 20초 동안 안정적으로 동작했다.
- 저장된 `inmp_speaker_ambient_left.wav`, `inmp_speaker_ambient_right.wav` 녹음본도 문제 없었다.
- 초기에는 출력 스피커가 툭툭 끊겼지만, 스피커 큐를 6프레임 지터 버퍼로 바꾼 뒤 소리가 깔끔해졌다.
- 약간의 지연은 느껴졌지만 live demo 가능성이 확인되었다.

최종 성공 로그 요약:

```text
captured 20.00 sec audio in 19.94 sec wall
realtime=1.00x
resync=0/0B
adc:0
```

`adc:0`은 MAX9814 ADC task가 꺼져 있었다는 뜻이다.

## 코드 변경 요약

| 위치 | 변경 내용 |
|---|---|
| `cods/esp32_voice_usb_speaker_bridge_platformio/src/main.cpp` | ESP32 bridge task 분리, debug packet 추가, fake/inmp/full 실험 모드 추가 |
| `cods/esp32_voice_usb_speaker_bridge_platformio/src/main.cpp` | speaker queue를 1프레임에서 6프레임 지터 버퍼로 변경 |
| `cods/esp32_voice_usb_speaker_bridge_platformio/tools/voice_loopback.py` | `DBG0` 진단 패킷 파싱, `--no-speaker`, `--esp-fake-only`, `--esp-inmp-only`, `--esp-inmp-speaker` 옵션 추가 |
| `cods/esp32_voice_usb_speaker_bridge_platformio/tools/voice_loopback.py` | PC -> ESP32 스피커 패킷을 한 번의 write로 전송하도록 변경 |

## 현재 판단

MAX9814 모듈이 절대 사용할 수 없다는 뜻은 아니다. 다만 현재 구조에서는 `MAX9814 analog output -> ESP32 internal ADC -> 8 kHz software sampling` 방식이 INMP441 I2S 경로보다 불안정하고 잡음도 많았다.

MVP 목표가 "헤드셋에서 들어온 소리를 ESP32가 PC/Raspberry Pi로 보내고, 처리된 소리를 다시 스피커로 출력"하는 것이라면, 지금은 아날로그 마이크 보정에 시간을 쓰기보다 입력 전체를 디지털 I2S 마이크로 통일하는 쪽이 더 안전하다.

## 다음 추천 구조

```text
주변음 L INMP441
주변음 R INMP441
사용자 음성 INMP441
        ↓
ESP32-WROOM-32D
        ↓
USB Serial 임시 연결
        ↓
PC 또는 Raspberry Pi
        ↓
ESP32
        ↓
PCM5102A -> PAM8403 -> speaker
```

다음 단계에서는 INMP441 3개를 ESP32-WROOM-32D 1개에서 어떻게 안정적으로 동시에 읽을지 검토해야 한다. ESP32에는 I2S 컨트롤러가 2개뿐이므로, 주변음 L/R 2개는 기존처럼 같은 I2S bus의 stereo 입력으로 받고, 사용자 음성 INMP441 1개를 별도 I2S 입력으로 받을 수 있는지 확인해야 한다. 출력 I2S도 필요하므로 I2S 자원 배치가 다음 핵심 검토 항목이다.

## 남은 확인 항목

- INMP441 3개 + PCM5102A 출력 조합을 ESP32-WROOM-32D 1개에서 동시에 구성 가능한지 확인.
- 사용자 음성용 INMP441을 붐마이크 위치에 물리적으로 장착할 수 있는지 확인.
- INMP441 3번째 마이크를 별도 I2S bus로 받을지, 다른 ESP32를 추가할지, 또는 외부 audio codec을 쓸지 결정.
- 지터 버퍼 크기 3~6프레임 사이에서 지연과 출력 안정성 균형 조정.
- Raspberry Pi 연결 단계에서는 USB Serial 임시 구조를 유지할지, SPI 구조로 옮길지 결정.

## Slack 공유용 요약

오늘은 ESP32-WROOM-32D에서 `마이크 -> PC -> ESP32 -> 스피커` live audio loopback을 실험했습니다. MAX9814 아날로그 마이크를 포함한 full 구성은 약 5~6초 후 마이크 패킷이 멈추는 문제가 반복되었습니다. Debug packet과 격리 실험으로 원인을 분리한 결과, USB Serial, INMP441 I2S 입력, PCM5102A/PAM8403 출력 경로는 각각 안정적으로 동작했고, MAX9814 ADC task를 켠 구성에서만 문제가 발생했습니다. INMP441 L/R만 사용한 live loopback은 20초 동안 `realtime=1.00x`, `resync=0/0B`로 성공했고, 스피커 지터 버퍼를 적용하자 출력도 깔끔해졌습니다. 결론적으로 MVP 입력 구조는 MAX9814 아날로그 방식보다 INMP441 3개 구성으로 가는 것이 더 현실적입니다.
