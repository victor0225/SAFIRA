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
