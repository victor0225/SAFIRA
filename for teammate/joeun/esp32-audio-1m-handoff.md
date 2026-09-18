# ESP32 오디오 인계서: 16 kHz / 1Mbaud

## 팀원이 먼저 알아야 할 것

2026-09-16 실물 시험에서 클릭음 개선과 현재 음량을 사용자가 수용했습니다. 지연 및 작은 소리의 끊김은 미해결로 남기고 추가 실험을 중단했습니다. 제품 전체 검증 완료를 의미하지 않습니다.

기준 코드는 [ESP32 프로젝트](../prototype/cods/esp32_inmp3_usb_speaker_bridge_platformio/README.md)입니다. 이 문서는 저장소 루트의 `for teammate`에 두어 Pi·AI 담당자가 바로 확인하도록 했습니다.

**Pi 담당자가 바꿀 핵심은 serial baud를 2,000,000 또는 921600에서 1,000,000으로 맞추는 것입니다.** 샘플레이트, PCM 형식, 패킷 구조와 채널 순서는 바꾸지 않았습니다. ESP32 펌웨어와 호스트 코드를 같은 커밋으로 맞춰야 합니다.

## 정확한 통신 계약

| 항목 | 기준 |
|---|---|
| UART | 1,000,000 baud, 8 data bits, no parity, 1 stop bit (8N1) |
| 흐름 제어 | 현재 예제는 RTS/CTS 및 XON/XOFF 흐름 제어를 사용하지 않음 |
| 샘플 | 16,000 Hz, signed PCM16 little-endian |
| 프레임 | 20 ms, 채널당 320 samples, 초당 50 packets |
| ESP32 → Pi | M3C0, 3채널 interleaved |
| 채널 순서 | ambient_left, ambient_right, voice |
| Pi → ESP32 | SPK0, mono 320 samples; 동일 신호를 DAC L/R에 출력 |
| 시작 | ASCII START_INMP_SPEAKER + LF, STARTED 응답 대기 |
| 수신 전용 | START_INMP_ONLY + LF |
| 디버그 | 주기 DBG0 기본 OFF; 바이너리 스트림에 임의 로그를 섞지 않음 |

패킷 헤더는 양방향 모두 8 bytes입니다.

| byte offset | 내용 |
|---|---|
| 0–3 | ASCII M3C0 또는 SPK0 |
| 4–5 | uint16 little-endian sequence (65535 다음 0) |
| 6–7 | uint16 little-endian sample count = 320 (바이트 수나 960이 아님) |
| 8 이후 | PCM16 payload |

M3C0 payload는 `L0,R0,V0,L1,R1,V1,...`이며 1920 bytes, 패킷 전체는 1928 bytes입니다. SPK0 payload는 640 bytes, 전체는 648 bytes입니다. serial read 한 번이 패킷 하나와 일치한다고 가정하지 않습니다. 누적 버퍼에서 magic과 길이를 확인하고 sequence로 누락을 확인합니다. CRC나 송신 시각은 현재 헤더에 없습니다.

## 왜 1Mbaud인가

현재 시험 장치의 USB 장치 설명은 CP2102 USB to UART Bridge Controller였습니다. 칩 표면 마킹까지 확인한 기록은 없으므로 다른 팀원 보드도 같다고 단정하지 않습니다. CP2102/9 공식 UART 최대는 1 Mbps입니다. CP2102N의 최대 3 Mbaud와 혼동하면 안 됩니다. USB 자체의 12 Mbps 속도도 UART 처리량과 다릅니다. [CP2102/9 데이터시트](https://www.silabs.com/documents/public/data-sheets/CP2102-9.pdf), [CP2102N 데이터시트](https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf)

현재 보드·16 kHz·3채널·PCM16·20 ms 프레임을 유지한다는 조건에서 다음과 같이 결정했습니다.

```text
M3C0: (8 + 320 × 3 × 2) × 50 = 96,400 bytes/s
8N1: 1 byte당 start 1 + data 8 + stop 1 = 10 bits
요구 UART 속도: 964,000 bit/s

921600 baud → 최대 92,160 bytes/s: 부족
964000 baud → 계산상 딱 맞는 값: 여유 없음, 실제 보드 검증 없음
1000000 baud → 최대 100,000 bytes/s: 이론상 3,600 bytes/s 여유
2000000 baud → 현재 CP2102 공식 규격 밖; 시험 중 문자 깨짐/시작 실패
```

1M은 넉넉한 선택이 아니라 현재 조건에서 확인한 선택입니다. 이론상 여유 3.6%는 드라이버·스케줄링까지 포함한 안정성 보장이 아닙니다. SPK0는 반대 방향으로 32,400 bytes/s를 사용하므로 단순히 uplink와 합쳐 한 UART 방향의 한도와 비교하지 않습니다. 다만 ESP32 처리 시간과 USB/호스트 자원은 공유합니다.

## 전원만 켰을 때와 Pi 연결 후의 차이

전원 투입 → ESP32 C++ 자체 루프백 → START 명령 수신 → USB 브리지 순서입니다.

- 자체 루프백: 세 마이크 평균, 볼륨 0.01, 소프트웨어 로우패스 OFF, 파일 저장 없음, AI 없음.
- Pi 브리지: ESP32는 M3C0를 보내고 Pi의 SPK0를 재생합니다. 자체 루프백과 동시에 섞어 재생하지 않습니다.
- 호스트 프로그램 종료: 자동 자체 루프백 복귀 없음. EN 또는 전원 재시작으로 복귀합니다.
- Pi가 전원만 공급해도 ESP32 자체 루프백은 실행하지만, Pi의 Python이나 AI가 자동 실행되는 것은 아닙니다. 이번 작업에는 Pi 자동시작 서비스 설치가 없습니다.
- ESP32 USB 전원과 별도로 기존 PCM/PAM 전원이 필요합니다. PAM의 L-/R-는 GND가 아닙니다.

## Pi에서 실행

저장소 위치가 `~/Soohyun`인 경우의 예시입니다. 실제 clone 위치와 serial 장치명으로 바꿉니다. 포트는 `python3 -m serial.tools.list_ports`로 확인합니다.

```bash
cd ~/Soohyun/prototype/cods/esp32_inmp3_usb_speaker_bridge_platformio
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pyserial
python tools/raspi_pcm16_stream.py --port /dev/ttyUSB0 --baud 1000000 --seconds 20 --save-prefix pi_capture
```

수신 전용 명령 후에는 EN으로 재시작한 뒤 다음을 실행합니다. 다른 serial monitor는 닫습니다.

```bash
python tools/raspi_pcm16_stream.py --port /dev/ttyUSB0 --baud 1000000 --speaker mix --volume 0.01
```

녹음은 `pi_capture_ambient_left.wav`, `pi_capture_ambient_right.wav`, `pi_capture_voice.wav`로 저장됩니다. 이 Pi 명령 경로는 코드와 자체 테스트를 확인하되, 이번 Windows 실험 결과를 Pi 실물 성공으로 간주하지 않습니다.

AI 연동은 기존 `--speaker ai-fallback` / `--speaker ai-model` 경로를 보존했습니다. fallback은 학습 모델이 아니며, 모델 실행에는 기존 AI stem 의존성과 checkpoint가 별도로 필요합니다. AI 추론 때문에 serial 수신을 오래 멈추지 않도록 팀원 환경에서 누락과 처리량을 다시 확인해야 합니다.

## 바뀐 것과 유지한 것

| 변경 | 의미 |
|---|---|
| 1Mbaud 통일 | 펌웨어·호스트·모니터 일치. 업로드 전용 921600은 유지 |
| DAC 작은 비영 신호 | PCM16→I2S32 변환에서 ±256, 즉 24-bit 1 LSB를 추가. USB 입력에는 적용하지 않음 |
| UART TX 버퍼 4096 / RX 4096 | 송수신 버퍼 설정 |
| serial 수신을 최대 256 bytes씩 처리 | byte별 API 호출 부담을 줄임 |
| 전원 투입 자체 루프백 | PC 명령 없이 시연 가능 |
| I2S1 DMA 4→2개 | 마지막 시험 상태를 유지. 지연 개선 입증은 아님; I2S0는 4개 |
| 소프트웨어 로우패스 OFF | 주변음 정보 보존을 우선. 원래 USB 입력에는 해당 출력 필터가 없었음 |

기존 GPIO, 16 kHz, 320 samples, 채널 순서, 패킷 구조는 유지했습니다. PCM16 입력은 INMP441 원시 24-bit 그대로가 아니라 기존 `raw >> 14`와 int16 clipping 처리를 거친 값입니다. 무가공 센서 데이터라고 부르지 않습니다. 16 kHz 수집에서 8 kHz 이상 주파수까지 보존한다고 주장하지 않습니다.

## 수용 근거와 남은 일

연속 시험음은 깨끗하고 시험음 시작/끝에서만 클릭이 발생했습니다. 작은 비영 신호 추가 뒤 시험음과 세 마이크 혼합에서 사용자가 클릭음이 사라졌다고 확인했습니다. PCM5102A zero-data mute 전환과 관련됐다는 해석을 지지하지만 내부 동작을 계측해 확정한 것은 아닙니다.

UART 수신 처리 개선 후 30초 오디오를 30.015초에 처리한 기록이 있습니다. 이는 실시간 처리율이며 15 ms의 입→귀 지연이라는 뜻이 아닙니다. 이 시험은 I2S1 버퍼를 2개로 줄이기 전 상태입니다. 마지막 2개·필터 OFF 상태의 USB 왕복 실물 재검증은 하지 않았습니다.

지연 누적은 사용자 청감으로 제기됐지만 소프트웨어 큐의 지속 증가로 확인되지 않았습니다. 작은 소리에서 선풍기처럼 끊기는 느낌도 남아 있습니다. 장비 측정과 추가 원인 규명 없이 사용자가 여기서 실험을 마치기로 했습니다. 팀원은 이를 해결 완료로 전달하지 않습니다.

상세 수치·실험 로그는 [검증 기록](../prototype/cods/esp32_inmp3_usb_speaker_bridge_platformio/docs/validation-20260916.md)을 확인합니다. 이번 인계는 클릭음 개선된 시연 기준이며, 탐지 정확도·청력 보호 성능·AI 성능을 검증한 결과가 아닙니다.

## joeun 저장소를 반영할 팀원 에이전트에게

### 검토 기준과 작업 경계

2026-09-16에 [joeun 커밋 ae28387a3284097a5b804c5f0dca266c9d5c1aae](https://github.com/SAFIRA-ondevice/joeun/tree/ae28387a3284097a5b804c5f0dca266c9d5c1aae)를 읽고 아래 문제를 확인했습니다. 이 절은 **수정 지침이며 joeun에 수정이 적용됐다는 보고가 아닙니다.** 작업 시작 시 최신 브랜치와 미커밋 변경을 확인하고, 이미 반영된 수정은 중복 적용하지 않습니다.

목표는 기존 PCB 헤드셋 경로인 `ESP32 → M3C0 → Pi → SPK0 → ESP32 → PCM/PAM`을 현재 펌웨어와 호환시키는 것입니다. 기존 ALSA 출력과 AI 기능을 삭제하지 말고 출력 대상을 명시적으로 구분합니다. GPIO, 샘플레이트, 채널 순서, PCM 형식, DAC 클릭음 방지 처리는 변경하지 않습니다. 아래 지침을 수행하려고 새 하드웨어나 펌웨어 재설계를 시작하지 않습니다.

### 1. 통신 속도를 맞춥니다

**확인한 문제:** `tools/raspi_pcm16_stream.py`와 루트 `receive_m3c0_wav.py`는 `SERIAL_BAUD = 2_000_000`으로 고정됐습니다. `run_speaker_bridge.sh`는 baud를 넘기지 않습니다. `tactical_audio_ai_codex/raspberry_pi`의 수신·AI 도구는 `--baud` 기본값이 921600입니다.

**수정 방법:** 모든 현재 실행 진입점의 기본 runtime baud를 1000000으로 맞춥니다. 고정된 도구에는 `--baud` 옵션을 추가해 serial 생성에 사용하고, 셸 실행기도 같은 값을 전달합니다. README와 인계서의 기존 2M/921600 기준을 갱신합니다. 업로드 속도까지 일괄 치환하지 않습니다. 다른 보드에서 사용할 명시적 baud override는 유지합니다.

**검증:** CLI 기본값 및 override가 실제 serial 객체까지 전달되는 단위 테스트를 추가합니다. 최종 실행 로그에 포트·baud·출력 대상을 표시하고 Pi에서 STARTED와 정상 M3C0 수신을 확인합니다. baud만 바꿔도 헤드셋 출력까지 해결되는 것은 아닙니다.

### 2. ALSA 출력과 PCB 헤드셋 출력을 분리합니다

**확인한 문제:** `run_speaker_bridge.sh`의 `--speaker mix`는 Pi의 `aplay`로 출력합니다. `start_stream()`은 항상 `START_INMP_ONLY`를 보냅니다. SPK0 반환 구현이 없어 PCB 헤드셋으로 소리가 돌아오지 않습니다.

**수정 방법:** 기존 혼합 소스 선택과 별도로 출력 대상(예: `--output-device esp32|alsa|none`)을 구분합니다. 옵션 이름은 저장소 관례에 맞춰도 되지만 의미는 문서에 명확히 씁니다. ESP32 출력은 `START_INMP_SPEAKER\n` 후 STARTED를 확인하고, 320 samples의 mono PCM16을 `struct.pack('<4sHH', b'SPK0', sequence, 320) + payload`로 반환합니다. sequence는 uint16 범위로 순환시킵니다. 수신 전용 또는 ALSA만 사용할 때는 START_INMP_ONLY를 사용합니다.

Soohyun의 [raspi_pcm16_stream.py](../prototype/cods/esp32_inmp3_usb_speaker_bridge_platformio/tools/raspi_pcm16_stream.py)의 `write_speaker_packet()`과 채널 혼합 함수를 참고하되, joeun의 기존 CLI·테스트·AI 경로를 통째로 덮어쓰지 않습니다. ESP32 출력 초기 볼륨은 현재 시연 기준 0.01로 맞춥니다. 기존 셸 기본 0.2나 Python 기본 1.0을 그대로 새 헤드셋 경로의 기본값으로 사용하지 않습니다. ALSA의 음량과 동일한 실제 음압이라고 가정하지 않습니다.

**클릭음 처리:** 최신 ESP32 펌웨어의 DAC 비영 신호 처리를 그대로 사용합니다. Pi의 마이크 원본이나 SPK0 PCM에 같은 신호를 중복 추가하지 않습니다. Pi ALSA 출력에는 이 펌웨어 처리가 적용되지 않습니다. 무음에서도 선택한 ESP32 출력 경로의 프레임 공급을 유지하고, 큰 프레임 경계 불연속이나 출력 starvation이 생기면 별도 원인으로 기록합니다. 기존 클릭음이 모든 조건에서 사라진다고 보장하지 않습니다.

**검증:** 출력 대상에 따라 START 명령이 달라지는지, SPK0가 648 bytes이며 count=320인지, 음수 PCM과 sequence 순환이 맞는지 검사합니다. ESP32 모드에서 aplay를 실행하지 않는지, ALSA 모드를 보존했는지도 확인합니다.

### 3. 부팅 안내문을 스트림으로 오인하지 않게 합니다

**재현한 문제:** `start_stream()`은 입력에서 M3C0 문자열만 발견해도 이미 스트리밍 중이라고 판단합니다. 실제 현재 펌웨어의 부팅 안내문 `M3C0 packets: ESP32 -> PC, channels=...`만 FakePort에 주었는데 STARTED 없이 시작 함수가 정상 반환했습니다. 최초 START가 부팅 중 유실됐다면 재전송도 중단되어 수신 실패로 이어질 수 있습니다. 기존 8개 테스트는 통과했지만 이 경우를 검증하지 않았습니다.

**수정 방법:** STARTED 응답을 기본 시작 완료 조건으로 사용합니다. 이미 스트리밍 중인 장치 지원이 필요하면 문자열 검색이 아니라 유효한 헤더의 count=320과 전체 payload까지 검증하고, 받아 둔 bytes를 실제 파서로 넘깁니다. 단, M3C0 수신만으로 현재 ESP32가 INMP_ONLY인지 INMP_SPEAKER인지 알 수 없습니다. 출력 모드를 바꿀 때는 제어된 재시작 후 명시적 START와 ACK를 확인합니다. 현재 펌웨어의 스트림 중 텍스트 명령으로 모드가 바뀐다고 가정하지 않습니다.

**검증:** 부팅 문구만 입력, 분할된 STARTED, 안내문+STARTED+첫 패킷의 한 번 수신, 잘린 패킷, 잘못된 count, 이미 스트리밍 중인 경우, timeout을 테스트합니다. 시작 확인 때문에 첫 오디오 패킷을 버리지 않도록 합니다. 새 옵션·재시작 방법과 기존 세션 종료 후 재실행 절차도 문서화합니다.

### 4. 지연 누적 위험을 줄이고 관측 가능하게 합니다

**코드에서 확인한 위험:** 기본 스피커 경로가 수신→WAV 기록→혼합→aplay write/flush를 같은 반복문에서 수행합니다. 출력이 막히면 입력을 못 읽습니다. AI 경로도 수신과 특징 추출·추론을 같은 스레드에서 수행합니다. 느린 처리가 직렬 버퍼에 밀림을 만들 가능성이 있으나 Pi 실물에서 그 발생량을 측정한 것은 아닙니다.

**수정 방법:** 먼저 AI·WAV 기록 없이 순수 USB 왕복 기준을 측정합니다. serial 수신을 느린 재생·추론·디스크 기록에 묶지 않는 수신 경로로 분리하고, 기존 파서를 재사용합니다. 데이터를 넘기는 큐는 상한을 두고 길이·최고 길이·가장 오래된 프레임의 호스트 수신 후 경과 시간·누락·출력 대기를 기록합니다. 하나의 serial 포트는 한 프로세스가 관리하고, 수신과 송신 작업이 중복 reader/writer를 만들지 않도록 합니다. 부분 write와 timeout도 처리합니다.

낮은 지연을 위한 큐 초과 시 오래된 프레임 제거는 무손실 녹음과 다른 정책입니다. 실시간 모드와 녹음 모드를 구분하고, drop 횟수를 숨기지 않습니다. 고정된 버퍼 숫자를 정답으로 복사하지 말고 Pi 측정으로 선정하며, 프레임 삭제나 무음 전환으로 새 클릭이 생기는지도 확인합니다. 큐가 무한히 쌓이도록 두거나 매번 serial 입력을 초기화해 문제를 가리지 않습니다. AI는 최신 처리 가능한 윈도우를 다루도록 하되 모델 입력의 누락·불연속 처리 정책을 명시합니다.

`missing` 계산이 `0 < gap < 1000`만 세는 기존 로직은 큰 점프를 누락 0처럼 보이게 할 수 있습니다. sequence wrap, 재시작/역순, 큰 discontinuity를 구분해 기록합니다. sequence에 문제가 없다는 사실만으로 낮은 지연을 입증하지 않습니다. 호스트 timestamp는 호스트 수신 이후 대기만 측정하며 마이크 실제 수집 시각이나 입→귀 지연이 아닙니다.

**검증:** 느린 출력/추론을 가짜로 주입해 큐 상한, drop/오류 보고, 정상 종료를 테스트합니다. Pi에서 처리율·누락·대기열 추이를 기록하고, AI 및 저장 기능을 하나씩 켜 비교합니다. ALSA 출력은 별도 장치 클록과 버퍼의 영향을 받으므로 ESP32 반환 경로와 결과를 섞지 않습니다. 자동화 테스트만으로 지연 해결 판정을 내리지 않습니다.

### 반영 후 완료 보고 조건

- 최신 Soohyun 펌웨어 커밋과 joeun 수정 커밋, 실제 사용 보드·Pi·포트·실행 명령을 기록합니다.
- 통신은 1Mbaud, 16 kHz, 320 samples, L/R/voice 순서이며 필터 OFF를 유지합니다. 추가 전처리가 필요하면 기존 기준과 구분합니다.
- 단위 테스트와 별도로 Pi 실물에서 3채널 수신 및 PCB 헤드셋 SPK0 반환을 확인합니다. Pi 장치가 없으면 미검증으로 표시합니다.
- 연속 작은 시험음, 시험음/무음 전환, 말하기/쉬기, 작은 주변음 순으로 클릭과 끊김을 확인합니다. 저음량으로 시작하고 시험 중 바꾼 조건을 기록합니다.
- 2분 이상 실행하며 초반/후반의 큐와 청감을 비교합니다. 2분 통과는 장시간 안정성 보장이 아닙니다. 장비 없이 정확한 전체 지연 수치를 추정해 쓰지 않습니다.
- 해결한 호환성 문제, 청감으로 확인한 개선, 여전히 재현되는 현상, 확인하지 못한 항목을 분리해 README와 인계 문서에 남깁니다.

팀원 에이전트는 이 절을 실행 지침으로 삼되, 사용자에게 단순히 "Pi에서도 해결됨"이라고 보고하지 않습니다. 현재 확인된 것은 소스 호환성 문제와 시작 오판 재현이며, Pi 실물의 클릭음·지연 해결 여부는 반영 후 시험해야 합니다.
