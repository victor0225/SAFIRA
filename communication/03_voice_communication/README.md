# 최종 UDP 통신

`code/audio_full_duplex.py`는 최종 적용된 전이중 통신 본체입니다. 16 kHz PCM16 mono를 20 ms마다 SPK0 UDP 패킷으로 보내고 받습니다. AI 추론은 포함하지 않습니다.

`--config configs/testRPI/network_config.json` 또는 Pi 예제 JSON을 사용합니다. 공개 주소는 예제이므로 실제 WireGuard 주소로 변경하십시오. 내 listen_port는 상대 peer_port와 일치해야 합니다. 코드에 남아 있는 이전 --role 기본 주소를 현재 Pi 설정 대신 사용하지 마십시오.

PipeWire로 직접 입출력하거나, 상위 연결부가 송신원·수신 출력만 외부 프로세스 경로로 교체합니다. GUI를 사용하는 동안 이 본체를 별도로 실행하면 포트가 충돌합니다. 전체 실행법·검증 상태는 루트 README를 참조하십시오.
