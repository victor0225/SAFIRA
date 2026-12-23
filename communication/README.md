# SAFIRA 통신 시스템 · 음성 인터페이스 최종본

최종 적용한 UDP 전이중 통신, 입출력 연결부, testRPI GUI를 정리한 저장소입니다. **AI 추론 본체·모델·ESP32 펌웨어·실제 인증정보·녹음 파일은 포함하지 않습니다.** AI와 통신은 별도 프로세스이며 이 저장소는 PCM 전달과 실행 연결만 담당합니다.

## 사용된 기술과 적용 사유

| 기술 | 적용 목적 |
| --- | --- |
| UDP / Python socket | 두 장치의 실시간 전이중 음성 송수신 |
| WireGuard VPN | 서로 다른 네트워크 사이의 암호화된 연결 |
| AWS EC2 / IP forwarding / iptables | 장치 간 패킷 중계; 서버에서 AI 처리를 하지 않음 |
| PCM S16LE / SPK0 | 16 kHz·모노, 20 ms마다 640-byte PCM + 8-byte 순번/샘플 수 헤더 |
| PipeWire / stdbuf | 마이크·스피커 연결; GUI 입력에서 약 256 ms 묶음 전달을 해제 |
| localhost UDP / Unix socket | AI·통신·입출력 프로세스 사이의 음성 전달 |
| Tkinter / 비차단 표시 큐 | 실제 AI 구간과 송수신 PCM 파형 관찰 |

수신 순번·간격 통계와 제한 버퍼는 코드별로 사용합니다. 별도 실험용 지터 버퍼 코드를 최종 적용한 것으로 포함하지 않았습니다.

## 최종 파일

- `02_encryption/`: WireGuard 중계 구성 설명
- `03_voice_communication/`: 최종 UDP 본체, 네트워크 JSON 예제, 테스트
- `04_ai_communication_bridge/`: 현재 AI 결과 전달·ESP32/단일 마이크 입출력·프로세스 관리 연결부 (AI 모델 아님)
- `05_audio_monitor/`: 최종 GUI, 1=WAV / 2=실시간 통화, 마이크 버퍼 수정본

초기 UDP 측정기, 개별 TX/RX 스크립트, 이전 파형 실행기·수신 녹음 실행기 및 미사용 구형 tap은 제거했습니다. Git 이력에서 복구할 수 있습니다. 구버전 `run_ai_communication.py`는 현행 mono 실행기가 사용하는 프로세스 관리 함수 때문에 보존하며, 독립 실행 명령으로 안내하지 않습니다.

## 준비 및 설정

Raspberry Pi OS의 PipeWire·WireGuard·Python·Tkinter와 이미 사용하던 외부 AI 가상환경을 사용합니다. 새 모델이나 패키지를 자동으로 설치하지 않습니다. 연결부는 NumPy, AI 관찰 실행은 외부 AI의 PyTorch 환경이 필요합니다.

공개 JSON의 `10.77.0.x`는 **예시 주소**입니다. 양쪽 `03_voice_communication/configs/*/network_config.json`을 실제 WireGuard 주소로 바꾸고 local/peer IP 및 포트를 서로 맞춥니다. GUI와 별도 duplex를 중복 실행하지 않습니다.

`04_ai_communication_bridge/profiles/testRPI_mono.json`과 `pi.json`의 `/opt/...`는 **예시 절대 경로**입니다. python_executable, ai_script, duplex_script, network_config, ai_args 안의 모델 경로를 설치 환경에 맞게 수정합니다. Unix socket 디렉터리는 현재 사용자가 쓸 수 있어야 합니다. `input_target/output_target: null`은 기본 마이크·스피커를 뜻하며 특정 장치 ID를 넣을 수도 있습니다.

## 실행

저장소 루트 기준, testRPI 데스크톱 터미널에서:

```bash
python3 05_audio_monitor/run_audio_monitor.py --role testRPI
```

GUI·AI·통신·입출력이 함께 시작됩니다. 1번은 사용자가 준비한 16 kHz PCM16 mono WAV를 AI에 입력하고, 2번은 마이크를 사용합니다. WAV는 GUI의 파일 선택으로 지정합니다. SSH만으로 PC 화면에 창이 뜨지는 않습니다.

ESP32를 사용하는 Pi는 외부 AI 환경의 Python으로 실행합니다. 예시 설치 경로 기준:

```bash
/opt/safira-ai/.venv/bin/python 04_ai_communication_bridge/run_isolated_ai_communication.py --role pi --continuous --wait-for-serial
```

기본 외부 AI runtime 위치는 `/opt/safira-ai/final_runtime_20261006`입니다. 다른 위치는 `--final-runtime`으로 지정하고, 직렬 장치가 다르면 `--serial-port`로 지정합니다. AI 코드·모델은 별도 공급이 필요합니다.

ESP32 실행기는 외부 AI 배포본의 디렉터리 구조도 사용합니다. runtime의 상위 디렉터리에 `run_candidate_communication.py`와 `final_runtime_20261005/selected_model.json` 및 그 파일들이 참조하는 모델이 있어야 합니다. `live_final.py` 하나만 복사해서 실행할 수는 없습니다. 이 외부 AI 배포본은 본 저장소에 포함하지 않습니다.

AI 없는 UDP 단독 실행은 다음과 같습니다.

```bash
python3 03_voice_communication/code/audio_full_duplex.py --config 03_voice_communication/configs/testRPI/network_config.json
```

종료는 GUI 창 닫기 또는 터미널 Ctrl+C입니다.

## 필요한 데이터 규격

- 네트워크: 16,000 Hz, signed 16-bit little-endian, mono
- 1프레임: 320 samples / 20 ms / PCM 640 bytes
- UDP: `SPK0` + little-endian uint16 순번 + uint16 샘플 수 + PCM = 648 bytes
- 외부 AI 입력: 기존 M3C0 3채널 계약 유지. 단일 마이크를 복제하는 것은 실제 3마이크 분리 정확도와 다릅니다.

## 진행 결과와 한계

- WireGuard/AWS 경유 통신, 네트워크 변경 후 연결 및 UDP 양방향 시험을 수행했습니다.
- 단일 마이크 호환 연결부와 최종 GUI의 WAV·실시간 모드를 구현했습니다.
- 마이크 데이터가 약 256 ms마다 몰리던 문제를 `stdbuf -o0`로 수정했습니다. 수정 후 AI·통신 단기 실행에서 비교 파형 최대 간격 22.83 ms, 입력 누락·출력대기·지연폐기 0을 관찰했고 사용자가 연속 발성 파형 개선을 확인했습니다.
- 최종 Pi 대상 전환에서 송신 패킷은 확인했지만 마지막 관찰에서는 역방향 패킷이 없었습니다. 최종 양방향 실청·장시간 안정성을 완료로 표기하지 않습니다.
- 현재 적용 설정 `speech_background`는 음성+배경음을 송신합니다. 드론·총소리가 상대방에게 들린다는 보고가 있으며, 음성만 송신하도록 실제 변경한 상태는 아닙니다.
- 기존 master/rx gain 0.01을 유지합니다. JBL 출력 음량 문제와 Bluetooth 지연·에코는 최종 검증하지 않았습니다.

## 향후 검토 (프로젝트 종료 시 미해결)

착용자 음성 전용 송신·분리 잔여음, 최종 Pi 양방향 청취, 장시간 지연/끊김, JBL 출력 gain을 재개 시 확인합니다. 이번 공개 정리는 기능 수정이나 AI 재제작이 아닙니다.

## 테스트

NumPy가 있는 기존 환경에서 각각 실행합니다.

```bash
python3 -m unittest discover -s 03_voice_communication/tests
python3 -m unittest discover -s 04_ai_communication_bridge/tests
python3 -m unittest discover -s 05_audio_monitor/tests
```

실제 AI 관찰 테스트는 PyTorch와 외부 AI가 필요합니다. `SAFIRA_TEST_AI_SCRIPT`로 live_final.py 경로를 지정하지 않았거나 환경이 없으면 해당 검사는 skip됩니다.

공개 정리본 검증: 통신 17개, 연결부 51개, GUI 12개 통과, 외부 AI 의존 검사 2개 skip. 공개용 경로 배치에서의 실제 장치 청취 시험을 새로 수행한 것은 아닙니다.
