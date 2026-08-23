# SAFIRA AI Stem

학습 전 단계에서 16 kHz 3입력 오디오 경로와 맞물리는 AI 코드 골격이다.

## 입력과 출력

- 입력: `ambient_left`, `ambient_right`, `mouth_reference`의 float32 waveform `[batch, 3, samples]`
- 활동 점수: `self_voice`, `external_speech`, `gun`, `drone`, `residual`
- 분리 stem: 위 다섯 class에 대응하는 mono waveform `[batch, 5, samples]`
- 헤드셋 출력: self voice를 제외한 stem에 gain envelope와 limiter를 적용한 mono PCM16

`MultiTaskSTFTModel`은 3입력 STFT encoder, mouth-reference conditioning, sigmoid 활동 점수 head, mask decoder를 제공한다. `self_voice_hat`은 mouth reference의 mask 추정치이고, 나머지 네 환경 stem은 L/R 평균의 softmax mask 추정치다. 따라서 네 환경 stem의 합은 ambient L/R 평균 파형과 일치한다.

## 안전한 기본 동작

학습된 model을 전달하지 않은 `StreamAudioPipeline`은 L/R ambient 평균만 PCM16 헤드셋 출력으로 통과시킨다. mouth channel은 헤드셋 fallback에 섞지 않고, 통신용 self voice 출력도 무음으로 둔다. 랜덤 초기화 model을 speaker에 사용하지 않는다.

학습된 model 경로에서는 `stem_gain_policy`로 클래스별 최대 gain을 둔다. 실제 목표 gain은 `activity_score * policy_gain`이며, gain mixer가 attack/release envelope와 최종 limiter를 적용한다. 정책값은 실측 및 안전 요구가 정해진 뒤 조정한다.

## 테스트

```bash
python -m unittest discover -s tests -v
```

PyTorch가 필요하다. 실제 학습, checkpoint loading, ESP32 flash, Raspberry Pi 실측은 이 폴더의 범위 밖이다.
