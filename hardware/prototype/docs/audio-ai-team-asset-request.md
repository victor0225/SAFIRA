# SAFIRA AI 자산 요청 및 접수 기준

## 목적

팀원이 만든 기존 Top-1 모델을 폐기하지 않고, 새 3입력 `감지 -> 분리 -> gain 재합성` 구조에 재사용할 수 있는지 빠르게 판단한다. 이 문서를 그대로 팀원에게 보내고, 받은 자료는 아래 접수 순서대로 확인한다.

## 팀원에게 요청할 자료

### 1. 모델 입출력과 전처리

- 입력 오디오의 sample rate, channel 수, bit depth, 한 번에 넣는 길이와 hop 길이
- 입력이 raw waveform인지, STFT/log-mel/MFCC인지
- 정규화 방식과 silence 처리 방식
- 출력 클래스 순서와 각 출력값의 의미
- Top-1을 모델 내부에서 고르는지, 추론 코드에서 `argmax`로 고르는지

### 2. 모델 구조와 가중치

- 모델 코드 또는 구조 그림
- encoder와 classifier head의 구분 위치
- 마지막 activation: softmax, sigmoid 또는 없음
- parameter 수와 모델 파일 크기
- 학습된 weight 파일과 해당 파일을 여는 방법
- 현재 PC 추론 코드, 의존성 목록, export 형식(PyTorch/ONNX/TFLite 등)

### 3. 학습 방법과 과적합 상태

- loss, optimizer, learning rate, epoch, early stopping 사용 여부
- augmentation과 mixed-sound augmentation 사용 여부
- train/validation/test 분리 방식
- 클래스별 데이터 수와 음원 출처
- train/validation 성능 곡선 또는 마지막 epoch의 지표
- 과적합이라고 판단한 근거와 현재 변경 중인 항목

### 4. 원본 데이터와 라이선스

- 각 학습 파일의 경로, 클래스, sample rate, 길이를 알 수 있는 목록
- 원본 단독 음원인지, 이미 섞인 음원인지
- 총성, 말소리, 드론, unknown의 정의
- 재학습, 혼합 데이터 생성, 모델 배포에 사용 가능한지

## 자료를 받은 뒤의 판정표

| 받은 자산 | 재사용 방법 | 새로 필요한 작업 |
|---|---|---|
| 데이터 + 코드 + weight | 전처리/encoder를 새 감지부 초기값으로 활용 | 3채널 입력 fusion과 분리 decoder 추가 |
| 데이터 + weight | 기존 모델을 재현해 baseline으로 보존 | 구조를 다시 구현하거나 export 경로 확인 |
| 데이터만 | 단독 stem과 synthetic mixture 생성에 활용 | 새 감지/분리 모델을 처음부터 학습 |
| 코드 + weight만 | Top-1 baseline과 teacher 후보로 활용 | 분리 정답을 위한 별도 데이터 확보 |
| 결과 표나 화면만 | 성능 비교 참고 | 학습 및 구조 재사용 불가 |

## 접수 완료 기준

아래 네 가지를 실제로 실행하거나 열어볼 수 있으면 접수 완료다.

- 입력 WAV 하나를 넣어 4개 class score와 Top-1 결과를 재현한다.
- weight 파일과 정확히 맞는 모델 코드 또는 export 모델을 확인한다.
- 학습 데이터의 클래스별 개수와 train/validation/test 분리를 확인한다.
- 과적합 지표가 어떤 평가 세트에서 나온 것인지 확인한다.

## 팀원에게 보낼 짧은 요청문

```text
기존 Top-1 모델을 3입력 multi-label 감지와 분리 모델의 baseline/초기값으로 재사용하려고 합니다.
학습 데이터 전체를 바로 받기 전에도 괜찮으니, 먼저 입력 규격·전처리·모델 구조·마지막 activation·loss·train/val/test 분리·과적합 근거·weight와 추론 코드를 공유해 주세요.
특히 Top-1을 어디에서 결정하는지와 현재 weight를 재현하는 실행 방법이 중요합니다.
```
