# 16 kHz / 921600 오디오 경로 위험 기록

## 현재 작업 기준

오늘의 코드 호환 기준은 아래와 같다. 이 문서는 해당 값이 실제 장비에서 충분하다고 증명하는 문서가 아니다.

| 항목 | 현재 기준 |
|---|---:|
| 입력 | `ambient_left`, `ambient_right`, `voice` 3채널 PCM16 |
| M3C0 / SPK0 sample rate | 16,000 Hz |
| frame | 채널당 320 samples, 20 ms |
| serial baud | 921,600 |
| ESP32 출력 | SPK0 mono 16 kHz, 양쪽 헤드셋 스피커 복제 |

## 계산상 위험

`M3C0` 입력 packet은 header 8 bytes와 PCM payload `320 x 3 x 2 = 1,920 bytes`로, packet당 1,928 bytes다. 20 ms마다 보내면 초당 50개다.

```text
입력: 1,928 bytes x 50 = 96,400 bytes/s
UART 8N1 기준 입력 필요량: 약 964,000 bps
```

`SPK0` 반환 packet은 header 8 bytes와 mono PCM payload `320 x 2 = 640 bytes`로, packet당 648 bytes다.

```text
출력: 648 bytes x 50 = 32,400 bytes/s
UART 8N1 기준 출력 필요량: 약 324,000 bps
양방향 합계: 약 1,288,000 bps + DBG0 및 운용 여유
```

따라서 16 kHz PCM16 3입력과 16 kHz SPK0 반환을 동시에 사용하는 경우, 921600 baud는 계산상 여유가 없다. 이 위험은 코드 변경만으로 해결되지 않는다.

## 지연 위험

편도 헤드셋 출력 지연은 다음 합이다.

```text
입력 frame 수집
+ M3C0 serial 전송
+ Pi ring buffer / STFT
+ 모델 추론
+ stem gain / limiter
+ SPK0 serial 전송
+ ESP32 speaker queue / I2S 출력
```

20 ms는 transport block 길이일 뿐 전체 지연이 아니다. 모델 추론과 gain 처리 시간은 반드시 별도 timer로 기록한다. 총성 onset 감쇠 성능은 causal 처리만으로는 첫 일부가 통과할 수 있으며, look-ahead buffer를 쓰면 전체 주변음 지연이 증가한다.

## 다음 장비 만남에서 검증할 항목

- [ ] M3C0 입력만 10분 실행: `missing=0`, parser resync, ESP32 heap, 실제 audio/wall-clock 비율
- [ ] M3C0와 SPK0 loopback을 동시에 10분 실행: speaker queue overflow, underrun, packet sequence 누락
- [ ] Pi의 STFT, 모델 추론, gain/limiter, SPK0 write를 각각 `p50/p95/p99`로 기록
- [ ] 마이크 입력 시각부터 헤드셋 출력까지의 실제 end-to-end 지연 측정
- [ ] 30~60분 연속 실행: CPU, Pi 온도, ESP32 heap, 출력 끊김 확인

## 대응 후보

이 문서의 위험이 실제로 재현되면, 다음 중 하나를 별도 결정한다.

1. 16 kHz / 320 samples는 유지하고 baud를 높인다.
2. 8 kHz / 160 samples로 돌아가 모델과 transport를 함께 다시 맞춘다.
3. PCM16 대신 압축 transport를 도입한다.

현재는 어느 대응안도 적용하지 않는다. 실제 Raspberry Pi loopback 측정 전까지 16 kHz / 921600은 호환 구현 기준이자 검증 가설이다.
