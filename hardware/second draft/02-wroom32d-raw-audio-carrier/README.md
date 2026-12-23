# 2번 WROOM-32D raw audio carrier

## 목표

ESP32-WROOM-32D 개발보드는 carrier 위 socket에 꽂고, PCM5102A와 PAM8403 및 주변 회로는 carrier PCB에 직접 실장하는 안이다.

## 1번과의 차이

| 항목 | 1번 MVP module carrier | 2번 raw audio carrier |
|---|---|---|
| ESP32 | 개발보드 socket | 개발보드 socket |
| PCM5102A | 모듈 socket | raw IC 직접 실장 |
| PAM8403 | 모듈 socket | raw IC 직접 실장 |
| 리스크 | 낮음 | 중간 |
| 목적 | 빠른 MVP 검증 | 보드 정리와 소형화 |

## 참고할 기존 파일

이전 `hardware/01-wroom32d-carrier` 폴더가 이 안의 출발점이다. 다만 그 layout은 DRC violation이 많았으므로 바로 주문하면 안 된다.

## 주문 전 추가 검토

- PCM5102A charge pump capacitor, LDOO capacitor, control pin 처리
- PAM8403 MUTE/SHDN/VREF/input/output 주변 회로
- analog line과 class-D speaker output 간 거리
- 5V bulk capacitor 위치
- GND return과 high-current speaker loop
