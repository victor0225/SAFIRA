# SAFIRA Top-1 모델 전환과 baseline 기준

## 목적

팀원의 현재 `gun / speech / drone / unknown` Top-1 분류 작업을 보존하고, 새 3입력 모델이 실제로 더 나은지 증명할 비교 기준으로 사용한다.

## 보존 원칙

- 기존 모델의 코드, weight, 전처리, 데이터 버전, 평가 결과를 별도 baseline으로 보존한다.
- 기존 softmax 출력층을 바로 수정하거나 덮어쓰지 않는다.
- 기존 모델 성능은 원본 test set과 새로 만든 mixed-sound test set에서 각각 기록한다.
- 새 모델이 나와도 Top-1 baseline은 배포 후보가 아니라 비교 기준으로 유지한다.

## 전환 구조

```text
기존 Top-1
  1채널 입력
  -> encoder
  -> softmax 4 classes
  -> argmax Top-1

새 주력 모델
  3채널 입력: ambient_left, ambient_right, mouth_reference
  -> 공유 STFT encoder + mouth reference fusion
  -> sigmoid multi-label head: self_voice, external_speech, gun, drone, residual
  -> separation decoder: 5개 mono stem
```

Top-1 점수는 class별 음량 비율이 아니다. 따라서 `gun=40%, speech=40%`처럼 보이는 score만으로는 각각의 파형 gain을 독립적으로 바꿀 수 없다. gain mixer에는 분리된 stem이 필요하다.

## 재사용 순서

1. 기존 추론을 재현해 Top-1 결과와 inference 시간을 기록한다.
2. 기존 전처리와 encoder가 재사용 가능한지 확인한다.
3. 가능하면 3채널의 각 채널에 공유 encoder 초기값을 적용하고, channel fusion 이후의 새 head는 새로 학습한다.
4. multi-label 감지 head는 softmax 대신 sigmoid를 사용한다.
5. separation decoder는 5개 stem 정답을 이용해 별도로 학습한다.
6. 기존 모델을 pseudo-label 생성기로 쓸 수는 있지만, pseudo-label만으로 최종 정확도를 증명하지 않는다.

## baseline 비교 모델

| 모델 | 입력 | 출력 | 목적 |
|---|---|---|---|
| B0 기존 Top-1 | 기존 규격 | 4 class Top-1 | 팀원 모델 재현 |
| B1 multi-label 감지 | 기존 또는 3채널 | target class score | 겹친 소리 감지 개선 확인 |
| B2 2입력 분리 | ambient L/R | external speech, gun, drone, residual | 단순 stereo 기준선 |
| B3 3입력 주력 | ambient L/R + mouth reference | 5개 stem과 감지 score | self/external 음성 분리 검증 |

## 합격 판단

- B3는 B2보다 사용자 음성이 헤드셋 출력에 새는 정도와 외부 화자가 통신으로 새는 정도가 낮아야 한다.
- B3는 B0보다 혼합 구간의 gun/drone/external speech 감지 재현율이 낮아지면 안 된다.
- 품질이 같거나 좋아도 Raspberry Pi 5에서 real-time factor가 1 미만이 아니면 배포 후보가 될 수 없다.
- 실제 헤드셋 test set으로 비교하기 전에는 어느 모델도 최종 채택하지 않는다.
