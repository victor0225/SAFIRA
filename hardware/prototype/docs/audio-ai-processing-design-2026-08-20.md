# SAFIRA 오디오 AI 처리 설계

## 상태

이 문서는 현재까지의 합의를 기록한 설계 기준이다. 실제 헤드셋 조립 후 얻는 3채널 녹음으로 성능을 검증하기 전까지, 모델의 정확도 수치와 최종 배포 모델은 확정하지 않는다.

### 확정된 방향

- Raspberry Pi 5 8GB에서 모든 AI 추론과 오디오 재합성을 수행한다.
- ESP32와 Pi 사이의 현재 `M3C0`/`SPK0` PCM16 20 ms 전송 규격은 유지한다.
- 단일 Top-1 분류가 아니라, 감지, 분리, gain 재합성을 분리한다.
- 입 앞 마이크의 사용자 음성은 원격 Raspberry Pi와의 통신용으로 정제한다.
- 귀 커버 주변음에서는 총성, 외부 말소리, 드론, 잔여음을 분리해 헤드셋 출력에 반영한다.
- 최종 후보는 입 앞 마이크를 사용자 음성 참조로 쓰는 3입력 multi-task 모델이다.

### 실제 장비로 검증할 가설

- 사용자 목소리가 귀 커버 L/R 마이크에 얼마나 새어 들어오는가.
- 입 앞 마이크가 사용자 목소리를 외부 음성보다 충분히 크게 담는가.
- 세 채널의 시간 오프셋과 장시간 드리프트가 어느 정도인가.
- 16 kHz / 921600 baud transport가 3입력과 SPK0 반환을 동시에 안정적으로 처리하는가.
- 3입력 참조 모델이 2입력 stereo 모델보다 자기 음성 제거와 외부 음성 분리에서 실제로 우수한가.

## 현재 오디오 전송 기반

현재 ESP32 브리지는 다음 형식으로 Raspberry Pi에 입력을 보낸다.

```text
M3C0
- 16 kHz
- PCM16
- 20 ms = 채널당 320 samples
- 3채널 순서: ambient_left, ambient_right, voice
```

Pi는 처리 결과를 다음 형식으로 ESP32에 되돌린다.

```text
SPK0
- 16 kHz
- PCM16
- 20 ms = 320 samples
- mono 1채널
```

ESP32는 Pi에서 받은 mono `SPK0`를 PCM5102A/PAM8403을 거쳐 헤드셋 양쪽 스피커에 같은 신호로 출력한다. 현재 수신 코드의 `unpack_channels()`와 `make_speaker_payload()` 사이가 AI 파이프라인 삽입 지점이다.

## 물리 마이크와 신호 역할

| 물리 입력 | 위치 | 주 역할 |
|---|---|---|
| `ambient_left` | 헤드셋 왼쪽 귀 커버 | 왼쪽 주변 환경음 |
| `ambient_right` | 헤드셋 오른쪽 귀 커버 | 오른쪽 주변 환경음 |
| `voice` | 사용자 입 앞 | 사용자 본인 음성 중심의 근접 입력 |

세 채널은 같은 소리를 중복 기록하는 배열이 아니다. L/R은 stereo 주변음이고, `voice`는 사용자 음성 식별과 통신 정제에 쓰는 참조 입력이다.

L/R은 같은 I2S stereo 입력이므로 공간 특징을 사용할 수 있다. `voice`는 별도 I2S 경로의 16 kHz 사용자 음성 참조이므로, 3채널을 순수한 빔포밍 배열로 취급하지 않는다. 대신 사용자 음성 참조와 조건 입력으로 활용한다.

## 현재 Top-1 분류기의 한계와 재활용

현재 모델은 `총성 / 말소리 / 드론 / unknown` 중 하나를 고르는 Top-1 분류기다. 일반적으로 마지막 층이 `softmax`라면 네 점수의 합이 1이 되므로, 그 값은 소리별 음량 비율이 아니라 모델의 경쟁적 확신도다.

따라서 현재 모델 하나만으로는 겹친 소리에서 총성만 줄이고 말소리만 남길 수 없다. 예를 들어 입력 파형이 `x = gun + speech`라면, 총성과 말소리가 각각 존재한다는 점수만 알아서는 `0.15 * gun + 0.50 * speech`를 만들 수 없다. 각 파형의 추정치가 필요하다.

### 재활용 가능한 자산

- 기존 총성, 말소리, 드론, unknown 원본 학습 음원
- 현재 모델의 log-mel 또는 파형 특징 추출부 인코더 가중치
- 현재 추론 코드의 오디오 전처리와 배포 형식
- Top-1 모델을 이용한 초기 감지 baseline

### 교체 또는 추가할 부분

- `softmax` Top-1 출력층을 독립 `sigmoid` multi-label 감지 헤드로 교체한다.
- 겹친 음원이 포함된 데이터로 다시 학습한다.
- 클래스별 파형을 복원하는 분리 디코더를 새로 학습한다.
- 사용자 본인 음성과 외부 음성을 별도의 목표로 정의한다.

현재 Top-1 모델은 감지 인코더의 초기값이나 비교 baseline으로는 가치가 크지만, 분리 기능을 자동으로 갖게 하지는 않는다.

## 목표 처리 구조

```text
M3C0 20 ms 3채널 입력
  -> Pi ring buffer
  -> 3입력 reference-conditioned multi-task 모델
       감지 헤드: 어떤 소리가 활성화됐는지
       분리 헤드: 소리별 stem 파형 생성
  -> 통신 경로와 헤드셋 경로로 분기
  -> gain mixer + limiter
  -> SPK0 mono 20 ms 출력
```

### 감지부

감지부는 매 구간마다 다음 클래스의 독립 활성 점수를 출력한다.

```text
self_voice
external_speech
gun
drone
residual
```

`Top-1`이나 고정 `Top-2`를 모델의 최종 출력으로 사용하지 않는다. 다섯 점수를 모두 받고, 임계값과 히스테리시스로 활성 stem을 정한다. 화면에 보이는 비율은 감지 확률과 분리 stem 에너지 비율을 분리해 표시한다.

### 분리부

분리부는 입력 신호에서 다음 가상 stem을 만든다.

```text
self_voice_hat
external_speech_hat
gun_hat
drone_hat
residual_hat
```

STFT 기반 모델이라면 각 stem용 시간-주파수 mask를 예측하고, mask를 기준 스펙트럼에 적용한 뒤 inverse STFT로 파형을 복원한다. `residual_hat`은 알지 못하는 모든 소리를 하나의 정밀 클래스처럼 맞히려 하기보다, 알려진 target stem을 제외한 나머지를 보존하는 출력으로 둔다.

### 통신 경로

```text
self_voice_hat
  -> 음성 정제, 음성 구간 제어, 통신용 gain
  -> 다른 Raspberry Pi로 전송
```

목표는 입 앞 마이크에 섞여 들어오는 총성, 드론, 배경음, 외부 화자를 낮추고 사용자 본인 음성만 통신에 보내는 것이다. 이 기능은 target speaker extraction 또는 personalized speech enhancement 문제에 해당한다.

### 헤드셋 출력 경로

```text
external_speech_hat * gain_external_speech
+ gun_hat            * gain_gun
+ drone_hat          * gain_drone
+ residual_hat       * gain_residual
+ 선택적 self_voice_hat * sidetone_gain
  -> limiter
  -> SPK0 mono
```

`self_voice_hat`의 헤드셋 sidetone 포함 여부와 gain은 사용자 정책으로 둔다. 원격 통신 전송과 헤드셋 출력은 서로 다른 경로이며, 한 경로의 gain이 다른 경로의 원본 음성을 바꾸지 않는다.

### gain 알고리즘

gain은 AI가 아니라 결정론적 오디오 알고리즘이다. 사용자가 정한 정책을 stem별로 곱한 뒤 합산한다.

```text
output = sum(stem_gain[c] * stem_hat[c])
```

갑작스러운 gain 변화로 생기는 클릭을 막기 위해 attack/release 엔벨로프를 둔다.

- 총성: 빠른 감소와 짧은 복귀
- 외부 말소리: 중간 속도 변화
- 드론과 residual: 느린 변화
- 최종 합산 뒤: limiter로 clipping 방지

정확한 시간 상수와 추론 간격은 Pi 5 실측 지연으로 정한다. 총성 처리를 몇 초마다만 갱신하면 짧은 충격음을 놓칠 수 있으므로, 감지와 출력은 짧은 오디오 블록 단위로 계속 처리하고 gain 변화만 부드럽게 만든다.

## 모델 선택

### 최종 후보: 3입력 reference-conditioned multi-task STFT ResUNet

```text
입력: ambient_left, ambient_right, voice

공유 STFT 인코더
  -> voice 참조 조건화(FiLM 또는 유사한 feature fusion)
  -> 감지 헤드: 5개 sigmoid 활성 점수
  -> 분리 헤드: 5개 stem mask
```

이 모델은 감지와 분리를 함께 수행한다.

- L/R은 주변 공간의 stereo 특징을 제공한다.
- `voice`는 사용자 본인 음성을 식별하는 참조 신호다.
- 모델은 `self_voice_hat`을 통신 경로로, `external_speech_hat`을 주변음 경로로 구분하는 것을 학습한다.
- 분리 결과가 파형으로 나오므로, 클래스별 gain 제어와 UI 파형 검증이 가능하다.

이 모델을 추천하는 이유는 세 마이크가 같은 신호를 담기 때문이 아니라, 입 앞 마이크가 사용자 본인 음성을 구분하는 매우 강한 단서이기 때문이다.

### 비교 baseline: 2입력 stereo multi-task STFT ResUNet

```text
입력: ambient_left, ambient_right
출력: speech, gun, drone, residual
```

2입력 모델은 작고 빠르며 L/R stereo 환경 분리에 집중한다. 하지만 사용자 목소리가 L/R에도 유입되면, 외부 말소리와 사용자 말소리를 안정적으로 구분하기 어렵다. 실제 헤드셋 데이터로 2입력과 3입력을 비교해야 한다.

### 참고 및 비교 후보

| 후보 | 용도 | 채택 판단 |
|---|---|---|
| 현재 Top-1 모델을 multi-label로 전환 | 감지 baseline, 기존 인코더 재활용 | 필요 |
| 3입력 multi-task STFT ResUNet | 감지 + stem 분리 + self/external 음성 구분 | 최종 주력 후보 |
| 2입력 stereo ResUNet | 단순하고 빠른 baseline | 반드시 비교 |
| Causal Conv-TasNet 계열 | 낮은 지연 분리 경쟁 후보 | Pi 5 실측에서 우수할 때만 고려 |
| VoiceFilter-Lite / SpeakerBeam 계열 | 통신용 사용자 음성 추출 설계 참고 | 그대로 채택하지 않고 참고 |
| AudioSep, Demucs 같은 대형 범용 모델 | 오프라인 품질 비교 | Pi 5 실시간 배포 모델로는 제외 |

## 헤드셋 완성 후 데이터 수집과 학습

모델 최종 학습은 실제 헤드셋을 조립한 뒤에 진행한다. 점퍼선 배선 데이터는 전송 경로 검증에는 유용하지만, 착용 위치의 차폐, 반사, 사용자 음성 누설, 머리 움직임을 대체하지 못한다.

### 먼저 수행할 측정

1. 세 마이크가 동시에 기록하는지 `M3C0` sequence와 시작 마커로 확인한다.
2. 손뼉, 클릭, 시험 신호로 L/R/M의 시작 오프셋을 측정한다.
3. 수 분 이상 녹음해 채널 간 드리프트를 samples 단위로 기록한다.
4. 사용자가 말할 때 L/R과 M 각각의 RMS, SNR, 스펙트럼을 비교한다.
5. 총성, 드론, 외부 화자가 M에 얼마나 섞이는지 기록한다.

### 학습 데이터 구성

동일한 헤드셋, 마이크 위치, 샘플레이트로 아래 단독 녹음을 먼저 확보한다.

- 사용자 본인 음성만
- 외부 화자 음성만: 거리, 방향, 성별, 화자 수를 바꾼다.
- 총성 계열 소리만
- 드론 계열 소리만
- 일반 배경음과 unknown 소리만

각 단독 3채널 녹음을 시간과 음량을 바꿔 합성하면, 각 마이크 위치의 음향 전달 특성을 유지한 혼합 학습 데이터를 만들 수 있다. 이후 실제 겹침 상황 녹음도 추가해 합성 데이터와 실제 데이터의 차이를 줄인다.

```text
X_L/R/M = self + external_speech + gun + drone + residual
```

학습/검증/평가 세트는 단순히 음원 조각을 섞어 나누지 않는다. 사람, 공간, 날, 장비 위치가 한 세트에 겹치지 않도록 나눠 실제 일반화 성능을 측정한다.

### 정답 레이블

| 항목 | 정답 |
|---|---|
| 감지 | self_voice, external_speech, gun, drone의 시간별 활성 여부 |
| 분리 | `self_voice_hat`, `external_speech_hat`, `gun_hat`, `drone_hat`, `residual_hat`의 목표 파형 |
| 통신 | 사용자 음성 보존, 외부 화자와 비음성 억제 |
| 출력 | stem별 목표 gain과 최종 합산 파형 |

### 학습 손실

- 감지: multi-label binary cross-entropy 또는 불균형을 고려한 focal loss
- 분리: SI-SDR와 multi-resolution STFT loss의 조합
- 화자 구분: `self_voice_hat`의 사용자 음성 보존과 외부 화자 누설 억제를 명시적으로 측정
- 선택 사항: 사용자 음성 임베딩 일관성 손실

사용자 개인 기기라면 다수 사용자로 일반 학습한 뒤, 해당 사용자의 짧은 음성 녹음으로 개인화 파인튜닝하는 방식을 평가한다.

## Raspberry Pi 5 배포 기준

Pi 5 8GB는 메모리보다 지속 CPU 부하, 지연 변동, 발열이 더 큰 제약이다. 따라서 모델은 Raspberry Pi 5의 실제 냉각 상태에서 평가한다.

- 학습: 개발 PC 또는 서버에서 PyTorch 기반으로 수행
- 배포: ONNX Runtime ARM64 또는 동등한 ARM CPU 런타임
- 비교: FP32와 INT8 양자화 모델을 같은 평가셋에서 비교
- 원칙: INT8이 빠르더라도 총성 재현율, 자기/외부 음성 분리, 분리 품질이 떨어지면 채택하지 않는다.
- 지속성: 30~60분 연속 실행에서 thermal throttling, 메모리 증가, speaker underrun, packet drop을 기록한다.

## 성능 선택과 증명 기준

최종 모델은 평균 정확도 하나로 고르지 않는다. 아래 항목을 모두 통과한 후보 중 최상위를 채택한다.

| 범주 | 측정 항목 |
|---|---|
| 총성 안전성 | 총성 재현율, 오탐률, 짧은 총성의 감지 지연 |
| 다중 소리 감지 | 클래스별 precision, recall, F1, 겹침 구간 성능 |
| 자기/외부 음성 구분 | 통신 출력의 외부 화자 누설, 주변음 출력의 자기 음성 누설 |
| 분리 품질 | SI-SDR, ESTOI, 청취 평가, 총성/드론 잔존 정도 |
| gain 정확도 | 지정 gain이 각 stem과 최종 파형에 적용된 오차 |
| 실시간성 | end-to-end p50/p95/p99 지연, real-time factor, backlog |
| 안정성 | packet sequence 누락, 출력 무음, CPU/RAM, 온도와 throttling |

정확도는 최우선이지만, Pi가 실시간보다 느려 backlog가 쌓이는 모델은 채택하지 않는다. 구체적인 합격 수치는 실제 사용 시나리오와 초기 baseline을 얻은 뒤 팀이 확정한다.

## 파형 UI와 운영 기록

UI는 모델의 설명용 화면이 아니라 성능 검증 도구다. 최근 5~10초의 ring buffer를 유지하고 화면 폭에 맞춰 min/max peak로 압축한다.

표시 대상은 다음과 같다.

```text
원본: ambient_left, ambient_right, voice
분리: self_voice_hat, external_speech_hat, gun_hat, drone_hat, residual_hat
출력: 통신 전송 파형, 헤드셋 최종 mono 파형
지표: 감지 점수, stem 에너지 비율, gain, 지연, sequence 누락, CPU/RAM/온도
```

## 단계별 실행 순서

- [ ] 헤드셋 완성 상태에서 3채널 동기화, 오프셋, 드리프트, SNR 측정
- [ ] 기존 Top-1 모델의 입력 형식, 인코더, loss, 학습 데이터 확인
- [ ] 기존 모델을 multi-label 감지 baseline으로 전환하고 혼합음 평가셋 구성
- [ ] 2입력 stereo 분리 baseline 학습 및 Pi 5 지연 측정
- [ ] 3입력 reference-conditioned 분리 모델 학습 및 2입력 대비 자기/외부 음성 누설 비교
- [ ] 통신용 `self_voice_hat`과 헤드셋용 environment stem을 실제 경로에 연결
- [ ] FP32/INT8, 모델 크기, 추론 주기, gain attack/release를 Pi 5에서 비교
- [ ] UI 파형과 성능 로그로 최종 모델 선정 근거를 기록

## 결정 문장

SAFIRA의 최종 오디오 AI는 Raspberry Pi 5에서 실행되는 3입력 reference-conditioned multi-task STFT ResUNet을 주력 후보로 한다. 이 모델은 L/R 주변음과 입 앞 사용자 음성 참조를 받아 `self_voice`, `external_speech`, `gun`, `drone`, `residual`을 감지하고 stem으로 분리한다. `self_voice`는 원격 통신으로 보내고, 나머지 stem은 사용자 정책 기반 gain mixer와 limiter를 거쳐 헤드셋에 출력한다. 기존 Top-1 모델은 데이터와 인코더를 재활용한 multi-label 감지 baseline으로 사용하며, 실제 헤드셋 3채널 데이터와 Raspberry Pi 5 실측 결과로 최종 모델을 선정한다.

## 참고 자료

- [ESP32 3채널 브리지 README](../cods/esp32_inmp3_usb_speaker_bridge_platformio/README.md)
- [Raspberry Pi PCM16 수신 도구](../cods/esp32_inmp3_usb_speaker_bridge_platformio/tools/raspi_pcm16_stream.py)
- [VoiceFilter: Targeted Voice Separation](https://www.isca-archive.org/interspeech_2019/wang19h_interspeech.pdf)
- [VoiceFilter-Lite: Streaming On-Device Targeted Voice Separation](https://google.github.io/speaker-id/publications/VoiceFilter-Lite/)
- [SpeakerBeam: Target Speaker Extraction](https://arxiv.org/abs/2001.08378)
- [DCASE sound event detection and separation evaluation](https://dcase.community/challenge2020/task-sound-event-detection-and-separation-in-domestic-environments)
- [Raspberry Pi 5 product information](https://www.raspberrypi.com/products/raspberry-pi-5/)
- [ONNX Runtime performance tuning](https://onnxruntime.ai/docs/performance/tune-performance/)
