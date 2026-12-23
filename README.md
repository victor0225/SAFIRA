# SAFIRA

총성은 줄이고 드론 소리는 키우는, 온디바이스 AI 기반 군용 선택적 노이즈 캔슬링 헤드셋 시제품

한국공학대학교 전자공학과 온디바이스AI 경진대회 출품작 (2026)

## 해결하려는 문제

기존 군용 헤드셋은 소리 크기로만 구분해서, 총성·드론·사람 음성이 동시에 들리면 필요한 소리를 전달하기 어렵습니다.

## 동작 구조

```text
마이크 3개 → ESP32 → Raspberry Pi 5 (소리 분리·크기 조절) → ESP32 → DAC(PCM5102A) → 앰프(PAM8403) → 헤드셋
                          │
                          └ 입 마이크 음성 → WireGuard/UDP → 상대 장치
```

## 폴더 구성

| 폴더 | 내용 | 원본 저장소 |
|---|---|---|
| [`hardware/`](hardware/README.md) | ESP32 펌웨어, PCB, LTE 보드 조사, AI 최종 기록 | Soohyun |
| [`ai-audio/`](ai-audio/README.md) | 소리 분류 AI 학습과 실시간 실행 | joeun |
| [`communication/`](communication/README.md) | 양방향 음성 통신, AI 연결부, 모니터 화면 | Minseong |

처음 본다면 이 순서를 권합니다.

1. [최종 AI 기능과 성능](hardware/AI%20stem/final-records/final-ai-capabilities-and-results.md)
2. [ESP32 펌웨어](hardware/prototype/cods/esp32_inmp3_usb_speaker_bridge_platformio/README.md)와 [PCB 설계안](hardware/second%20draft/README.md)
3. [통신과 음성 연결](communication/README.md)

세 폴더는 개발 시기가 달라 일부 값이 다릅니다. 예를 들어 `ai-audio`의 초기 문서에는 ESP32 통신 속도가 2,000,000 baud로 적혀 있지만, 최종 구성은 1,000,000 baud입니다.

## 팀

- 팀장: 케이스·ESP32 PCB·헤드셋, 막바지 AI 인수
- 팀원 2명: AI 학습, 장치 간 통신

## 결과와 한계

- 합성 음원 평가에서 분리 품질(SI-SDR) 개선 중앙값: 총 +8.58 dB, 드론 +5.84 dB
- 총 감지는 재현율 95.5%, 정밀도 54.2%로 오경보가 많음
- 최종 구성의 양방향 통신, 전체 지연, 청력 보호 성능은 검증하지 못함
- 최종 AI 모델과 실행 코드는 장비 반납 때 삭제되어, 이 저장소만으로 최종본을 재현할 수 없음

## 옮겨 온 방식

`hardware`와 `ai-audio`는 원본의 커밋 기록까지 가져왔습니다. `communication`은 이전 기록에 남은 내부 네트워크 정보를 빼기 위해 최종 파일만 가져왔고, 코드 속 내부 주소는 예시 주소(`10.77.0.x`)로 바꿨습니다.
