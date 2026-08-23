# SAFIRA AI 구조 선택 이유

## 한 줄 요약

SAFIRA의 목표는 소리 이름 하나를 고르는 것이 아니라, 겹친 소리를 각각 다른 크기로 다시 들려주는 것이다. 그래서 기존 Top-1 분류기 대신 `동시 감지 + stem 분리 + gain 제어` 구조를 사용한다.

## 기존 Top-1으로는 부족한 이유

현재 팀 모델은 `gun / speech / drone / unknown` 중 하나를 고른다. 이 방식은 단독 소리에서는 유용하고, 앞으로도 비교 기준인 baseline으로 보존한다.

하지만 아래 상황을 해결하지 못한다.

```text
입력 = 총성 + 외부 말소리 + 드론

Top-1 결과 = "speech"
```

이 결과만으로는 총성만 15%로 낮추고, 외부 말소리는 50%로 유지하며, 드론은 30%로 조절할 수 없다. Top-1의 softmax 점수는 각 소리의 실제 음량 비율이나 파형이 아니라, 클래스 중 하나를 고르기 위한 경쟁적 확신도이기 때문이다.

## 선택한 처리 구조

```text
3채널 입력
  -> multi-label 감지: 어떤 종류의 소리가 동시에 있는지 점수화
  -> stem 분리: 종류별 mono 파형 추정
  -> 결정론적 gain mixer: stem별 정책 gain, attack/release, limiter
  -> 헤드셋 출력 및 사용자 음성 통신 경로
```

모델의 최종 출력은 아래 다섯 종류다.

| 출력 | 의미 | 사용 |
|---|---|---|
| `self_voice` | 사용자 본인 음성 | 통신 경로 |
| `external_speech` | 외부 사람 음성 | 헤드셋 |
| `gun` | 총성 계열 | 헤드셋 |
| `drone` | 드론 계열 | 헤드셋 |
| `residual` | 목표 외 환경음 | 헤드셋 |

각 출력에는 두 종류의 결과가 있다.

- 활동 점수: 해당 소리가 현재 존재할 가능성
- stem 파형: 해당 소리만 추정한 시간 영역 파형

gain은 AI가 임의로 결정하지 않는다. 팀이 정한 정책값에 활동 점수를 반영하고, 이후 오디오 알고리즘이 부드럽게 변화시킨다.

```text
target_gain[stem] = activity_score[stem] * policy_gain[stem]
headset = sum(stem_hat * smoothed_target_gain)
```

예를 들어 `gun`의 활동 점수가 `0.4`이고 정책 gain이 `0.15`이면 총성 stem의 목표 gain은 `0.06`이다. 최종 정책값은 실측 뒤 정한다.

## 기존 팀 작업은 어떻게 이어지는가

기존 Top-1 모델의 weight를 새 모델에 그대로 덮어쓰지는 않는다. 입력과 출력이 다르기 때문이다.

```text
기존: 1채널 -> softmax 4 class -> Top-1
신규: 3채널 -> sigmoid 5 class + 5개 stem 파형
```

대신 기존 작업은 아래처럼 계승한다.

| 기존 자산 | 새 구조에서의 용도 |
|---|---|
| 과적합을 개선한 gun 원본 WAV | `gun` stem 재료 |
| 과적합을 개선한 drone 원본 WAV | `drone` stem 재료 |
| 과적합을 개선한 speech 원본 WAV | `external_speech` stem 재료 |
| unknown 원본 WAV | 검수 후 `residual` 재료 |
| 기존 전처리·평가 결과 | baseline 및 데이터 품질 기준 |
| 기존 Top-1 모델 | 단독음 및 혼합음 비교 baseline |

원본 WAV들을 복사해 기존 모델에 다시 넣는 방식이 아니다. 새 학습 도구가 원본을 source library로 읽어 서로 겹치게 만들고, 그 과정에서 3채널 입력과 다섯 정답 stem을 자동 생성한다.

## 지금 결정해야 할 것

1. 팀원이 넘길 수 있는 것이 원본 WAV인지 확인한다. log-mel 특징이나 기존 weight만으로는 stem 학습을 시작할 수 없다.
2. 기존 `unknown` 자료에서 gun, drone, speech가 섞인 파일을 제외하고 `residual`로 쓸 범위를 정한다.
3. 사용자 본인 발화 `self_voice`와 실제 3채널 동시 녹음을 언제, 어떤 조건으로 수집할지 정한다.
4. 실제 실험 전에 쓸 임시 gain 정책과, 최종 채택 평가 기준을 정한다.

## 모델 채택 판단

이 구조는 아직 정확도가 증명된 최종 모델이 아니다. 실제 헤드셋 3채널 test set에서 아래를 기존 Top-1 및 2입력 baseline과 비교해야 한다.

- 겹친 소리에서 `gun`, `drone`, `external_speech` 감지 재현율
- 사용자 음성이 헤드셋에 남는 정도와 외부 음성이 통신에 새는 정도
- stem 분리 품질
- Raspberry Pi 5의 처리 시간, 메모리, 전체 왕복 지연

최종 선택은 이 실측 결과를 기준으로 한다.
