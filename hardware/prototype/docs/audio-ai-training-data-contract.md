# SAFIRA 3입력 학습 데이터 계약

## 목적

실제 헤드셋 녹음과 기존 Top-1 데이터를 같은 규칙으로 받아, 3입력 감지와 분리 학습에 바로 쓸 수 있게 한다. 이 문서는 데이터 수집, 변환, 혼합, 라벨 작성의 기준이다.

## 고정 입력 규격

현재 ESP32-Pi transport를 학습 기준으로 사용한다.

| 항목 | 값 |
|---|---|
| sample rate | 16,000 Hz |
| sample format | signed PCM16 |
| 입력 채널 순서 | `ambient_left`, `ambient_right`, `mouth_reference` |
| transport block | 채널당 320 samples, 20 ms |
| offline 저장 | 동기화된 3개 mono WAV 또는 순서가 명시된 3채널 WAV |

현 배포 baseline 학습과 Pi 추론은 16 kHz 기준으로 맞춘다. 원본 파일이 16 kHz 이상이면 원본도 보관하고, 16 kHz 사본을 학습에 사용한다.

## 목표 클래스와 stem

| 클래스 | 감지 label | 분리 stem | 주 출력 경로 |
|---|---|---|---|
| 사용자 음성 | `self_voice` | `self_voice_hat` | 원격 통신 |
| 외부 사람 음성 | `external_speech` | `external_speech_hat` | 헤드셋 |
| 총성 계열 | `gun` | `gun_hat` | 헤드셋 |
| 드론 계열 | `drone` | `drone_hat` | 헤드셋 |
| 나머지 환경음 | `residual` | `residual_hat` | 헤드셋 |

`residual`은 정밀한 의미 분류가 아니라, 알려진 target stem을 제외하고 보존할 나머지 소리다. 감지 평가는 앞의 네 target class를 우선으로 하고, residual은 분리 보존 평가에 사용한다.

## 한 학습 예제의 구성

각 예제는 다음 묶음으로 저장한다.

```text
mixture/
  sample_id_ambient_left.wav
  sample_id_ambient_right.wav
  sample_id_mouth_reference.wav
stems/
  sample_id_self_voice.wav
  sample_id_external_speech.wav
  sample_id_gun.wav
  sample_id_drone.wav
  sample_id_residual.wav
labels/
  sample_id.json
```

stem은 최종 mono 출력 기준 파형으로 저장한다. 각 학습 예제의 `labels/sample_id.json`에는 다음을 기록한다.

```json
{
  "sample_id": "example_000001",
  "sample_rate_hz": 16000,
  "duration_ms": 1000,
  "active": {
    "self_voice": [[0, 620]],
    "external_speech": [[160, 900]],
    "gun": [[500, 560]],
    "drone": [],
    "residual": [[0, 1000]]
  },
  "sources": [
    {"class": "self_voice", "source_id": "speaker_01", "offset_ms": 0, "gain_db": -3.0},
    {"class": "gun", "source_id": "gun_04", "offset_ms": 500, "gain_db": -8.0}
  ],
  "recording_context": {
    "device_id": "headset_or_jumper_id",
    "room_id": "room_or_outdoor_id",
    "split_group": "person_place_day_group"
  }
}
```

## 데이터 생성 규칙

1. 실제 장착 상태에서 각 class를 단독으로 3채널 녹음한다.
2. 동일 장비/위치에서 얻은 단독 3채널 녹음을 시간 이동과 gain 변경으로 합성한다.
3. 합성할 때 세 채널을 각각 독립적으로 섞지 않는다. 한 source의 L/R/M 파형 묶음을 같이 이동하고 같은 gain을 적용해 물리적인 채널 관계를 보존한다.
4. 단독 녹음과 실제 겹침 녹음을 둘 다 test set에 넣는다.
5. 동일 사람, 같은 공간, 같은 날, 같은 원본 음원 조각은 train/validation/test에 중복 배치하지 않는다.

## 헤드셋 완성 후 필수 녹음

- 사용자 본인 음성: 말 크기, 머리 방향, 걷기, 조용한 환경과 소음 환경
- 외부 음성: 다른 화자, 거리, 방향, 동시 화자 수
- 총성 계열: 안전하고 합법적인 재생 환경에서 거리와 음량을 바꾼 녹음
- 드론 계열: 거리, 방향, 회전수 또는 음원 종류를 바꾼 녹음
- residual: 바람, 차량, 실내 소음, 알림음 등 목표가 아닌 환경음
- 동기화 측정: 클릭/손뼉/시험음과 장시간 드리프트 녹음

## 품질 검수

- 세 WAV의 길이와 sample rate가 일치한다.
- channel order가 `ambient_left`, `ambient_right`, `mouth_reference`인지 확인한다.
- clipping, drop, 무음 구간, 시작 오프셋을 자동 기록한다.
- source와 split group이 누락된 예제는 학습에 넣지 않는다.
