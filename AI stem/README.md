# SAFIRA AI Stem

> 이 폴더의 코드는 초기 3입력·5종 설계 골격입니다. 실제 최종 Pi는 별도의 mono·4종 분리 모델을 사용했습니다. [최종 기능·성능 및 반납 정리 기록](final-records/README.md)을 먼저 확인하세요. 최종 Pi 추가 작업물은 2026-10-13 정리했으며, 아래 명령은 초기 골격용이지 삭제된 최종 실행본의 복구 안내가 아닙니다.

학습 전 단계에서 16 kHz 3입력 오디오 경로와 맞물리는 AI 코드 골격이다.

## 팀 문서

- [AI 구조 선택 이유](docs/team-ai-structure-rationale.md)
- [구현 현황](docs/implementation-status.md)
- [Codex 구현 명세](for%20teammate/01-codex-implementation-brief.md)
- [팀 안내서](for%20teammate/02-team-guide.md)

## 입력과 출력

- 입력: `ambient_left`, `ambient_right`, `mouth_reference`의 float32 waveform `[batch, 3, samples]`
- 활동 점수: `self_voice`, `external_speech`, `gun`, `drone`, `residual`
- 분리 stem: 위 다섯 class에 대응하는 mono waveform `[batch, 5, samples]`
- 헤드셋 출력: self voice를 제외한 stem에 gain envelope와 limiter를 적용한 mono PCM16

`MultiTaskSTFTModel`은 3입력 STFT encoder, mouth-reference conditioning, sigmoid 활동 점수 head, mask decoder를 제공한다. `self_voice_hat`은 mouth reference의 mask 추정치이고, 나머지 네 환경 stem은 L/R 평균의 mask 추정치다. 환경 decoder에는 사용자 음성의 L/R 누설을 설명하고 헤드셋 stem에서는 버리는 별도 mask도 있어, 사용자의 발화가 residual에 그대로 섞이는 것을 피하도록 학습한다.

## 안전한 기본 동작

학습된 model을 전달하지 않은 `StreamAudioPipeline`은 L/R ambient 평균만 PCM16 헤드셋 출력으로 통과시킨다. mouth channel은 헤드셋 fallback에 섞지 않고, 통신용 self voice 출력도 무음으로 둔다. 랜덤 초기화 model을 speaker에 사용하지 않는다.

학습된 model 경로에서는 `stem_gain_policy`로 클래스별 최대 gain을 둔다. 실제 목표 gain은 `activity_score * policy_gain`이며, gain mixer가 attack/release envelope와 최종 limiter를 적용한다. 정책값은 실측 및 안전 요구가 정해진 뒤 조정한다.

## 테스트

```bash
python -m unittest discover -s tests -v
```

PyTorch가 필요하다. ESP32 flash와 Raspberry Pi 실측은 이 폴더의 범위 밖이다.

## 데이터만 준비되면 실행하는 순서

팀원의 개선된 원본 WAV는 복사해 model에 직접 넣는 것이 아니라, source manifest에 등록한다. WAV는 16 kHz mono PCM16이어야 하며 기존 `speech`와 `unknown` class는 각각 `external_speech`, `residual`로 읽힌다.

```json
{
  "sources": [
    {"path": "team-data/gun_001.wav", "class": "gun", "source_id": "gun_001"},
    {"path": "team-data/drone_001.wav", "class": "drone", "source_id": "drone_001"},
    {"path": "team-data/speech_001.wav", "class": "speech", "source_id": "speaker_ext_001"}
  ]
}
```

`self_voice`와 검수된 `residual` source를 추가한 뒤 아래 세 명령으로 dataset, checkpoint를 만든다.

```bash
python -m safira_audio_ai.build_dataset --manifest sources.json --output generated-data
python -m safira_audio_ai.train --dataset generated-data --output checkpoints/safira-stem.pt --device cpu
```

Pi 경로는 `StreamAudioPipeline.from_checkpoint("checkpoints/safira-stem.pt", 16000, 320)`로 checkpoint를 로드한다. 브리지에서는 `python tools/raspi_pcm16_stream.py --port /dev/ttyUSB0 --speaker ai-model --model-checkpoint /path/safira-stem.pt`를 사용한다. synthetic scene은 첫 학습용이며, 점프선과 완성 헤드셋의 동시 3채널 녹음으로 반드시 재학습해야 한다.
