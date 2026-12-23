# AI Stem 구현 현황

## 현재 상태

원본 음원만 준비되면 synthetic 3채널 dataset 생성, 학습·검증, checkpoint 저장, Pi bridge checkpoint 로딩까지 실행할 수 있는 코드가 구현되어 있다. 아직 실제 데이터 학습이나 Raspberry Pi 5 성능 실측은 수행하지 않았다.

## 구현 완료

| 구간 | 구현 내용 | 위치 |
|---|---|---|
| 모델 | 3입력 STFT multi-task 모델, 5개 활동 점수, 5개 stem 출력 | `safira_audio_ai/model.py` |
| 자기 음성 누설 | L/R에 섞인 사용자 음성을 환경 stem으로 보내지 않기 위한 discard mask | `safira_audio_ai/model.py` |
| 출력 제어 | stem별 정책 gain, attack/release, final limiter | `safira_audio_ai/mixer.py` |
| 실시간 입력 | 16 kHz, 320 sample, 20 ms PCM16 frame 처리 | `safira_audio_ai/pipeline.py` |
| 데이터 import | source manifest의 원본 WAV 읽기, `speech`/`unknown` 별칭 처리 | `safira_audio_ai/data.py` |
| 데이터 생성 | source들을 섞어 3채널 mixture와 5개 정답 stem 생성 | `safira_audio_ai/build_dataset.py` |
| 학습 | Dataset, stem L1 loss, 활동 BCE loss, validation, checkpoint 저장 | `safira_audio_ai/train.py` |
| checkpoint | 모델 설정과 weight 저장·복원 | `safira_audio_ai/checkpoint.py` |
| Pi 연결 | `--speaker ai-model --model-checkpoint ...` | `prototype/cods/esp32_inmp3_usb_speaker_bridge_platformio/tools/raspi_pcm16_stream.py` |

## 팀원이 준비할 입력

각 source는 **16 kHz, mono, PCM16 WAV**여야 한다. 원본이 다른 형식이면 원본은 보관하고 학습용 사본을 변환한다.

```json
{
  "sources": [
    {"path": "team-data/gun_001.wav", "class": "gun", "source_id": "gun_001"},
    {"path": "team-data/drone_001.wav", "class": "drone", "source_id": "drone_001"},
    {"path": "team-data/speech_001.wav", "class": "speech", "source_id": "external_speaker_001"}
  ]
}
```

기존 개선 데이터는 우선 `gun`, `drone`, `speech` 세 source로 넣는다. 이후 아래를 추가한다.

- `self_voice`: 사용자 본인 발화 원본과 실제 3채널 동시 녹음
- `residual`: gun, drone, speech가 아닌 환경음으로 검수된 원본

## 데이터 도착 후 실행 순서

```bash
cd "AI stem"
python -m safira_audio_ai.build_dataset --manifest sources.json --output generated-data
python -m safira_audio_ai.train --dataset generated-data --output checkpoints/safira-stem.pt --device cpu
```

Pi에서 checkpoint를 적용할 때는 다음 경로를 사용한다.

```bash
python tools/raspi_pcm16_stream.py \
  --port /dev/ttyUSB0 \
  --speaker ai-model \
  --model-checkpoint /path/to/safira-stem.pt
```

## 아직 하지 않은 일

- 팀원의 실제 원본 데이터 import 및 데이터 품질 검수
- 사용자 음성·residual 원본 수집
- 실제 3채널 동시 녹음 추가 및 synthetic 데이터와의 결합
- hyperparameter, gain 정책, activity 임계값 조정
- 실제 테스트셋 정확도·분리 품질 평가
- Raspberry Pi 5 CPU, 메모리, 추론 시간, ESP32 왕복 지연 실측
- ESP32 flash 및 헤드셋 청취 평가

## 검증된 범위

자동 테스트는 다음을 검증한다.

- 모델 출력 shape과 self voice 누설 억제 mask 구조
- gain smoothing과 limiter
- source manifest에서 dataset 생성
- 생성 dataset의 loss 계산
- checkpoint 저장·복원과 stream pipeline 로딩
- 16 kHz PCM16 bridge frame 계약

이는 코드 경로 검증이지 음향 성능 증명은 아니다. 정확도와 지연은 실제 데이터와 Raspberry Pi 5에서 별도 측정해야 한다.
