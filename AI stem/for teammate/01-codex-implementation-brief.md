# SAFIRA AI 구조 변경 구현 명세

## 이 문서의 역할

이 문서는 Raspberry Pi에서 SAFIRA 오디오 AI를 실험·구현할 Codex를 위한 handoff다. 기존 4-class Top-1 분류기를 지우라는 요청이 아니라, 이를 baseline으로 보존하면서 겹친 소리를 독립적으로 제어할 수 있는 3입력 multi-task 구조를 검증하라는 요청이다.

정확도, 분리 품질, Pi 지연시간은 아직 증명되지 않았다. 실험 결과를 먼저 기록하고, 결과가 더 나은 구조를 보이면 아래의 세부 구현은 조정할 수 있다.

## 목표 동작

```text
M3C0 3채널 PCM16 입력
  -> 3입력 multi-task STFT 모델
       1) 감지 head: 5개 독립 활동 점수
       2) 분리 head: 5개 mono stem 파형
  -> 통신 경로: self_voice_hat
  -> 헤드셋 경로: external_speech_hat + gun_hat + drone_hat + residual_hat
  -> stem별 gain, attack/release, limiter
  -> SPK0 mono PCM16 출력
```

목표 stem은 아래 다섯 개다.

```text
self_voice
external_speech
gun
drone
residual
```

## 핵심 모델 계약

### 하나의 multi-task 모델, 두 기능 head

첫 후보는 감지 모델과 분리 모델을 별도 프로세스로 두 개 실행하는 방식이 아니다. 하나의 공유 STFT encoder 위에 감지 head와 분리 head를 둔다.

```text
[ambient_left, ambient_right, mouth_reference]
  -> shared STFT encoder + mouth-reference conditioning
  -> sigmoid activity head: 5 independent scores
  -> mask decoder: 5 output stems
```

이 방식은 Pi에서 중복 연산을 줄이고 감지와 분리가 같은 시간 문맥을 공유하게 한다. 통신 음성 품질이 부족하다는 실측 근거가 생길 때만 `self_voice` 전용 enhancement 모델을 별도 후보로 검토한다.

### multi-label 출력

활동 점수는 softmax Top-1이 아니라 각각 독립 sigmoid 값이다. 모델은 매 추론마다 다섯 점수와 다섯 stem을 전부 낸다.

```text
self_voice=0.83, external_speech=0.71, gun=0.64,
drone=0.08, residual=0.90
```

활성 stem을 고르는 일은 모델 안에서 하지 않는다. 출력 제어부가 클래스별 threshold와 hysteresis를 적용하며, 동시에 여러 stem이 활성화될 수 있다. `residual`은 연속적인 환경음을 보존하므로 다른 target과 별도로 항상 유효할 수 있다.

### gain 제어

gain은 학습 대상이 아닌 결정론적 오디오 정책이다.

```text
target_gain[stem] = activity_score[stem] * policy_gain[stem]
headset = sum(active_stem_hat * smoothed_target_gain)
```

gain 정책, threshold, attack/release 시간은 실제 청취·지연 실험 후 정한다. 모델은 gain을 직접 결정하지 않는다.

## 현재 레포 점검 결과

### 팀원 `joeun` 레포

- 16 kHz mono PCM16 WAV를 쓰는 `speech / drone / gunshot / background` 4-class CNN 학습 코드가 있다.
- `gunshot` 자료의 기존 라벨 오염을 발견했으며, 정확한 gunshot만 추출하고 background를 추가해 재학습하도록 문서화돼 있다.
- `live_m3c0_ai.py`는 M3C0을 받고 L/R 평균 mono 1초 문맥에 Top-1 추론을 수행한다. mouth 채널은 아직 새 구조에 쓰지 않는다.
- 배포 가능한 최신 weight는 패키지에 포함되지 않았다. 정제 데이터로 baseline을 먼저 재학습해야 한다.

### `Soohyun` 레포의 `AI stem`

- 3입력 STFT multi-task model 골격과 5 stem 출력 계약이 있다.
- source manifest에서 synthetic 3채널 mixture와 정답 stem을 만드는 도구가 있다.
- Dataset, 학습, validation, checkpoint 저장과 Pi bridge checkpoint 로딩 경로가 있다.
- 이는 코드 경로 검증용 구현이다. 실제 데이터의 정확도나 Pi 5 실시간 성능은 아직 측정하지 않았다.

## 인터페이스 고정 원칙

| 항목 | 현재 기준 | 구현 전 확인 |
|---|---|---|
| 샘플레이트 | 16,000 Hz | ESP32 firmware와 Pi가 실제로 일치하는지 |
| 프레임 | 채널당 320 samples, 20 ms | M3C0 `sample_count=320` 확인 |
| 입력 순서 | `ambient_left`, `ambient_right`, `mouth_reference` | WAV과 packet이 같은 순서인지 |
| Pi 출력 | `SPK0`, mono PCM16, 320 samples | ESP32 speaker 수신과 일치하는지 |
| serial baud | 문서·코드에 921600과 2000000 이력 존재 | 보드에 flash된 firmware 값을 source of truth로 확정 |

baud는 지금 문서만 보고 임의로 바꾸지 않는다. Pi에서 실제 firmware 설정, packet 누락률, 왕복 SPK0 재생을 측정한 뒤 하나의 값으로 고정하고 양쪽 레포에 반영한다.

## 데이터 재사용 계약

기존 4-class model weight를 새 model에 그대로 덮어쓰지 않는다. 입력과 출력 형태가 다르다.

```text
기존: 1채널 -> softmax 4 class -> Top-1
신규: 3채널 -> sigmoid 5 class + 5 mono stems
```

대신 과적합을 개선한 **원본 WAV**는 새 학습의 source library로 재사용한다.

| 기존 데이터 | 새 stem |
|---|---|
| gunshot | `gun` |
| drone | `drone` |
| speech | `external_speech` |
| 검수된 background | `residual` |
| 사용자 본인 발화의 새 녹음 | `self_voice` |

source는 16 kHz mono PCM16 WAV와 `class`, `source_id`, `split_group` metadata가 필요하다. log-mel 특징이나 checkpoint만으로는 stem 분리 학습을 시작할 수 없다.

## 추천 로드맵

> 이 로드맵은 권장 순서다. 현재 Top-1 구현 방식, 실제 3채널 녹음, Pi 5 측정 결과가 더 적절한 방향을 보이면 모델 세부 구조와 순서는 조정해도 된다. 단, packet 계약과 측정 기록은 변경 전후 비교 가능하게 유지한다.

| 단계 | 작업 | 완료 증거 |
|---|---|---|
| 0. 전송 기준 확정 | flash된 ESP32의 baud, 16 kHz, 320 sample, 3채널 순서와 SPK0 왕복을 측정 | packet loss/resync, 실제 baud, frame 길이 기록 |
| 1. Top-1 baseline 재현 | 정제된 4-class 데이터로 `joeun` CNN을 재학습하고 Pi live inference를 실행 | weight, split 정보, validation/test 결과, Pi 추론 ms |
| 2. 새 데이터 준비 | 기존 원본 WAV import, self voice와 residual 수집, 3채널 동기화 기록 | source manifest, split group, 동기화 측정 결과 |
| 3. offline stem 학습 | `AI stem`으로 3입력 synthetic mixture를 만들고 multi-task checkpoint 학습 | checkpoint, validation loss, 예제 stem 청취 결과 |
| 4. 후보 비교 | Top-1, 2입력 baseline, 3입력 후보를 같은 test set에서 비교 | detection, self leak, communication leak, stem 품질 표 |
| 5. Pi streaming 연결 | 검증된 checkpoint를 SPK0 출력에 연결 | CPU, RAM, model ms, serial 왕복, 전체 지연 |
| 6. 실환경 보정 | 점프선 후 헤드셋 3채널 데이터로 fine-tuning 및 gain 정책 조정 | 실제 청취 평가, 최종 test 결과, 정책값 |

## 단계별 구현 우선순위

1. `joeun`의 baseline을 먼저 정상화한다. 새 구조의 성능을 주장하려면 비교 대상이 필요하다.
2. Phase 0에서 baud 불일치를 해소한다. 16 kHz 3채널 PCM16과 SPK0 반환은 대역폭 여유가 작을 수 있으므로 추측으로 고정하지 않는다.
3. synthetic 데이터는 새 구조의 코드와 loss를 검증하는 첫 단계다. 실제 헤드셋 성능의 대체 증거로 사용하지 않는다.
4. Pi에서 첫 모델을 연결할 때는 untrained/random checkpoint를 speaker에 보내지 않는다. 측정된 checkpoint와 limiter를 사용한다.

## Codex가 보고할 결과 형식

각 단계가 끝날 때 아래를 짧게 기록한다.

```text
단계:
사용한 commit / 명령:
입력 데이터와 split:
측정값: packet loss, inference ms, CPU/RAM, 평가 지표
결과:
실패 또는 위험:
다음 단계로 가기 전 필요한 결정:
```
