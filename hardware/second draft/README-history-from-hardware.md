# SAFIRA hardware 설계 번호 체계

## 현재 번호 체계

| 번호 | 이름 | 핵심 구조 | 제작 우선순위 |
|---:|---|---|---:|
| 1 | MVP module carrier | ESP32 개발보드, PCM5102A 모듈, PAM8403 모듈을 header/socket에 꽂고 마이크/스피커는 하네스로 연결 | 최우선 |
| 2 | WROOM-32D raw audio carrier | ESP32 개발보드는 carrier에 꽂고 PCM5102A/PAM8403 및 주변 회로는 PCB에 직접 실장 | 2차 |
| 3 | ESP32-S3 full custom | ESP32-S3-MINI, USB-C, 전원부, PCM/PAM까지 모두 직접 실장 | 3차 |

## 왜 이렇게 나누는가

1번은 지금 선 연결로 테스트 성공한 구조와 가장 가깝다. 따라서 주문 후 작동하지 않거나, 출력 잡음이 늘거나, 전원 문제가 생길 가능성을 가장 낮춘다.

2번은 보드는 더 깔끔해지지만 DAC와 amplifier 주변 회로 품질이 새 실패 원인이 될 수 있다.

3번은 최종 제품형에 가까우나 USB, RF, 전원, assembly 위험이 모두 들어가므로 MVP 첫 제작으로는 부담이 크다.

## 기존 폴더와의 관계

- `01-wroom32d-carrier`: 이전 1번 초안. 새 체계에서는 2번 후보의 참고 자료로 취급한다.
- `02-esp32s3-full-custom`: 이전 2번 초안. 새 체계에서는 3번 후보의 참고 자료로 취급한다.
- `01-mvp-module-carrier`: 새 1번 기준 폴더다.
- `02-wroom32d-raw-audio-carrier`: 새 2번 기준 폴더다.
- `03-esp32s3-full-custom`: 새 3번 기준 폴더다.

## 문서 품질 기준

Markdown 문서를 생성하거나 수정한 뒤에는 부적절한 이중 물음표와 깨진 대체 문자가 남아 있지 않은지 검사한다.
