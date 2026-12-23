# SAFIRA 실시간 오디오 모니터 UI 상세 설명

## 전달 파일

- `SAFIRA_audio_monitor_GUI.py`: Raspberry Pi에서 바로 실행하는 Tkinter GUI
- `SAFIRA_UI_상세설명.md`: 화면 배치와 실제 데이터 연결 규격

GUI는 Python 표준 라이브러리인 Tkinter만 사용한다. React, Node.js, 웹 서버는 필요하지 않는다. 실행 직후에는 연결 여부를 확인할 수 있도록 `DEMO` 예시 파형이 움직이며, 실제 데이터를 넣으면 자동으로 `LIVE` 표시로 전환할 수 있다.

## 전체 화면 구조

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ SAFIRA · AI AUDIO MONITOR                         실시간 입력       LIVE     │
├──────────────────────────────────────────────────────────────────────────────┤
│                                      │                                       │
│  01 · INPUT                          │           분리       증폭 / 감쇄      │
│  원본 혼합음                          │  총소리   [파형]      [처리 후 파형]    │
│  [6초 원본 파형]        AI →          │  드론     [파형]      [처리 후 파형]    │
│                                      │  말소리   [파형]      [처리 후 파형]    │
│  16 kHz · 20 ms · 6 sec              │              * AI 처리 지연 +84 ms    │
├──────────────────────────────────────────────────────────────────────────────┤
│ LOCAL PROCESSING       새 파형은 왼쪽에서 시작해 오른쪽으로 이동      시각   │
└──────────────────────────────────────────────────────────────────────────────┘
```

기본 창 크기는 `1280×720`이고 최소 크기는 `1024×600`이다. Raspberry Pi 모니터에서는 `--fullscreen` 옵션을 권장한다.

## 영역별 표시 내용

### 상단 상태 표시줄

- 왼쪽: `SAFIRA · AI AUDIO MONITOR` 제품명
- 오른쪽 상태 문구:
  - `예시 파형 / DEMO`: 내장 예시 데이터가 표시되는 상태
  - `실시간 입력 / LIVE`: 외부 코드가 실제 frame을 전달하는 상태
  - `INPUT LOST`: 입력이 끊긴 상태

`DEMO`는 화면 확인용이며 AI가 실제로 작동한다는 뜻이 아니다.

### 왼쪽 원본 혼합음

- ESP32의 `ambient_left`, `ambient_right`를 평균한 원본 환경음을 표시한다.
- 총소리, 드론, 외부 말소리, 기타 환경음이 섞인 상태다.
- 사용자의 입 앞 마이크인 `voice` 채널은 원본 환경음에 포함하지 않는다.
- 파형 색상은 청록색이다.
- 아래에는 `16 kHz PCM16`, `20 ms frame`, `6 sec rolling`을 표시한다.

### 가운데 AI 흐름

왼쪽 원본이 AI 처리를 거쳐 오른쪽의 세 종류 소리로 분리된다는 의미로 `AI →`를 표시한다.

### 오른쪽 분리 및 증폭·감쇄

세로로 다음 세 행을 사용한다.

1. 총소리 `gun`
2. 드론 `drone`
3. 외부 말소리 `external_speech`

각 행의 구성은 동일하다.

- 왼쪽 작은 숫자: AI activity 점수를 백분율로 표시
- 가운데 `분리`: AI가 분리한 원본 stem 파형
- 오른쪽 `증폭 / 감쇄`: gain이 적용된 결과 파형
- 오른쪽 위 `×0.28` 같은 값: 해당 frame에 실제 적용된 gain

분리 파형은 밝은 회색, 처리 후 파형은 민트색으로 구분한다.

### 지연 표시

오른쪽 아래에 다음 형식으로 표시한다.

```text
* 원본 대비 AI 처리 지연 +84 ms
```

`captured_at_ms`부터 `processed_at_ms`까지의 실제 차이를 사용한다.

## 파형의 시간축 규칙

- 모든 그래프는 최근 6초만 유지한다.
- 새 frame은 그래프 왼쪽에서 생성된다.
- 시간이 지나면 파형이 오른쪽으로 이동한다.
- 생성 후 6초가 지나면 화면에서 제거된다.
- 원본은 `captured_at_ms`를 사용한다.
- 오른쪽 여섯 그래프는 모두 동일한 `processed_at_ms`를 사용한다.

따라서 원본과 AI 결과 사이의 처리 지연이 시간축에도 반영된다.

## Raspberry Pi에서 실행

Tkinter가 없다면 Raspberry Pi OS 또는 Ubuntu에서 먼저 설치한다.

```bash
sudo apt update
sudo apt install -y python3-tk
```

예시 파형으로 실행:

```bash
python3 SAFIRA_audio_monitor_GUI.py
```

전체 화면으로 실행:

```bash
python3 SAFIRA_audio_monitor_GUI.py --fullscreen
```

예시 파형 없이 빈 GUI로 실행:

```bash
python3 SAFIRA_audio_monitor_GUI.py --fullscreen --no-demo
```

전체 화면은 `Esc` 키로 해제한다.

## 실제 데이터 연결 방법

실제 AI·통신 코드는 `SafiraAudioMonitor.push_frame(payload)`를 호출한다. 다른 스레드에서 호출해도 GUI thread로 안전하게 전달된다.

```python
import threading

from SAFIRA_audio_monitor_GUI import SafiraAudioMonitor


gui = SafiraAudioMonitor(demo=False, fullscreen=True)


def audio_loop():
    while True:
        payload = receive_and_process_one_frame()
        gui.push_frame(payload)


threading.Thread(target=audio_loop, daemon=True).start()
gui.mainloop()
```

입력이 끊기면 다음을 호출한다.

```python
gui.set_input_lost()
```

## `push_frame()` 데이터 규격

```python
payload = {
    "mode": "LIVE",
    "captured_at_ms": 1000.0,
    "processed_at_ms": 1084.0,
    "latency_ms": 84.0,
    "activity": {
        "gun": 0.92,
        "drone": 0.46,
        "external_speech": 0.55,
    },
    "gain": {
        "gun": 0.28,
        "drone": 0.55,
        "external_speech": 1.35,
    },
    "waveforms": {
        "source": [[-0.4, 0.5], [-0.2, 0.3]],
        "gun": [[-0.8, 0.9], [-0.3, 0.4]],
        "gun_processed": [[-0.2, 0.25], [-0.1, 0.12]],
        "drone": [[-0.4, 0.4], [-0.35, 0.35]],
        "drone_processed": [[-0.2, 0.2], [-0.18, 0.18]],
        "external_speech": [[-0.3, 0.4], [-0.25, 0.35]],
        "external_speech_processed": [[-0.45, 0.6], [-0.38, 0.52]],
    },
}
```

### 값의 의미

| 필드 | 의미 |
|---|---|
| `mode` | 실제 입력은 `LIVE`, 예시는 `DEMO` |
| `captured_at_ms` | 원본 frame을 받은 Unix millisecond 시각 |
| `processed_at_ms` | AI 분리와 gain 처리가 끝난 Unix millisecond 시각 |
| `latency_ms` | 두 시각의 차이 |
| `activity` | 각 소리의 활동 점수, `0.0~1.0` |
| `gain` | 각 소리에 실제 적용된 배율 |
| `waveforms` | 원본 1개, 분리 3개, 처리 후 3개의 파형 |

각 waveform은 `[최솟값, 최댓값]` 묶음의 list다. 값의 범위는 `-1.0~1.0`을 권장한다. 20 ms frame당 8개 묶음을 전달하면 화면이 충분히 부드럽고 데이터 크기도 작다.

## 팀원 연결 체크리스트

- [ ] serial을 읽는 프로세스가 한 곳인지 확인
- [ ] 입력이 `16 kHz`, `PCM16`, `320 samples`, `20 ms`인지 확인
- [ ] 원본이 두 ambient 채널 평균인지 확인
- [ ] 오른쪽 여섯 파형에 하나의 `processed_at_ms`를 사용하는지 확인
- [ ] 실제 checkpoint가 없을 때 `LIVE`로 표시하지 않는지 확인
- [ ] serial 오류 시 `set_input_lost()`를 호출하는지 확인
- [ ] Raspberry Pi 해상도에서 `--fullscreen` 화면을 확인

## 아직 확정되지 않은 항목

- 총소리·드론·말소리의 최종 gain 값
- 실제 학습 checkpoint의 정확도
- Raspberry Pi에서의 실제 AI 처리 지연과 CPU 사용량
- 운영체제 부팅 시 GUI 자동 실행 방법

GUI는 이 값들을 표시할 준비만 되어 있으며, 실제 수치는 AI·통신 코드에서 전달해야 한다.
