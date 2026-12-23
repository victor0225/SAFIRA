# SAFIRA Raspberry Pi 5 오디오 AI 벤치마크 체크리스트

## 목적

다음 만남에서 Raspberry Pi 5 8GB에 모델을 넣었을 때, 정확도만이 아니라 실제 사용 가능한 지연과 안정성을 같은 기준으로 기록한다.

## 테스트 전 준비

- [ ] Raspberry Pi 5 8GB, OS 버전, CPU governor, 냉각 방식 기록
- [ ] ESP32 firmware commit 또는 파일 버전 기록
- [ ] serial port, baud rate `921600`, 16 kHz/320-sample `M3C0`/`SPK0` 규격 확인
- [ ] 모델 파일 형식, runtime version, thread 수 기록
- [ ] 테스트 audio set과 정답 label을 Pi와 PC에 동일하게 보관
- [ ] Pi 시간과 로그 시작 시각을 맞춤

## 측정할 파이프라인

```text
M3C0 수신
-> 3채널 ring buffer
-> STFT / model inference / iSTFT
-> stem gain mixer / limiter
-> SPK0 전송
-> ESP32 speaker queue / DAC
```

각 단계의 시작/종료 timestamp와 M3C0 sequence를 로그에 남긴다. sequence 누락, out-of-order, 재동기화 바이트도 같이 기록한다.

## 필수 지표

| 범주 | 기록값 |
|---|---|
| 모델 시간 | 추론 p50/p95/p99, STFT/iSTFT 시간, real-time factor |
| 전체 지연 | M3C0 수신부터 SPK0 write까지 p50/p95/p99 |
| 전송 안정성 | packet 누락, resync, speaker queue overflow, underrun |
| 시스템 | CPU, RAM, 온도, throttling 여부 |
| 오디오 | clipping 수, 무음 출력, click/pop, 출력 RMS/peak |
| AI 품질 | class별 감지 성능, stem 분리 품질, self/external 누설 |

## 실행 순서

1. **브리지 baseline**: 모델 없이 기존 `ambient`, `voice`, `mix` loopback으로 10분 실행한다.
2. **오프라인 추론**: Pi에서 저장 WAV를 입력해 PC와 같은 결과가 나오는지 확인한다.
3. **실시간 추론**: 20 ms M3C0 stream을 받으며 모델을 실행하고 SPK0를 되돌린다.
4. **짧은 이벤트**: 총성 계열처럼 짧은 소리에서 감지와 gain 반응 지연을 기록한다.
5. **연속 소리**: 외부 말소리와 드론 계열에서 gain 안정성과 펌핑을 확인한다.
6. **지속 실행**: 30분, 가능하면 60분 연속으로 온도와 drop을 측정한다.
7. **모델 비교**: B0/B1/B2/B3와 FP32/INT8 후보를 같은 16 kHz transport 조건에서 비교한다.

## 통과 기준

구체적인 수치는 초기 baseline 측정 뒤 정한다. 다만 다음은 즉시 탈락 조건이다.

- 오디오 처리 속도가 입력 속도를 못 따라가 backlog가 지속 증가함
- packet drop 또는 speaker underrun이 지속 발생함
- 장시간 실행에서 thermal throttling으로 지연이 계속 악화됨
- 총성 감지 또는 사용자/외부 음성 분리 품질이 baseline보다 명확히 낮아짐
- gain 변화 때 clipping 또는 지속적인 클릭이 발생함

## 다음 만남의 산출물

- 모델별 benchmark CSV 또는 표
- 3채널 원본, 5개 stem, 통신 출력, 헤드셋 출력의 짧은 예시 WAV
- sequence/지연/CPU/온도 로그
- 16 kHz/921600 transport의 지속 동작 결과와 대역폭 위험 판단
