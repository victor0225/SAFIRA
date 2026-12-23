# 최종 프로세스 연결부

외부 AI와 기존 UDP 통신을 독립 프로세스로 실행하고 PCM만 전달합니다. AI 분리 모델·추론 본체는 이 폴더에 없습니다.

- `ai_tap_runner.py / wearer_bridge.py`: 기존 AI 분리 결과의 안정 구간을 복사해 localhost UDP로 전달
- `ai_tap_mono_runner.py / socket_serial.py / mono_audio_device.py`: 단일 마이크·스피커와 기존 3채널 계약의 연결
- `duplex_input_esp32_runner.py / bridge_pcm_source.py / downlink_pcm_sink.py / esp32_downlink.py`: 기존 duplex의 송신·수신 연결
- `esp32_serial_gateway.py / run_isolated_ai_communication.py`: 한 직렬 포트를 gateway 프로세스가 소유하는 ESP32 경로
- `run_mono_ai_communication.py`: mono 프로세스 명령 생성·관리. GUI가 재사용
- `run_ai_communication.py`: 위 실행기가 가져오는 프로세스 관리 함수 의존성. 이전 CLI는 최종 실행법이 아님

프로필은 공개용 경로 예제입니다. 실제 경로로 수정 후 사용하며, 최종 GUI의 마이크 버퍼 수정은 `05_audio_monitor/input_device.py`에 있습니다. GUI 없이 이전 mono 실행기를 직접 사용하는 경우 같은 버퍼 수정이 자동 적용되는 것은 아닙니다.

현재 최종 적용값은 `uplink_source: speech_background`입니다. 이는 음성+배경음을 전송합니다. `speech` 옵션도 코드에 있지만 최종 실기 설정을 그 값으로 바꾼 것으로 기록하지 않습니다. 전체 실행 및 한계는 루트 README를 참조하십시오.
