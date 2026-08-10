# 1번 carrier MVP 주변 부품 및 리스크 재점검

## 핵심 결론

현재 선 연결로 성공한 구조를 PCB로 옮기는 것이 1차 목표라면, 첫 carrier board는 `raw PCM5102A/PAM8403 IC 직접 실장`보다 `ESP32 개발보드 + INMP441 커넥터 + PCM5102A/PAM8403 모듈 커넥터` 방식이 더 안전하다.

이유는 간단하다. 이미 소리가 났던 검증된 모듈의 주변 회로를 그대로 쓰고, PCB는 지저분한 점퍼선을 정리하는 역할에 집중하기 때문이다. raw IC 직접 실장은 보드는 깔끔해지지만, DAC charge pump, amp input, class-D speaker 출력, decoupling 배치가 새 실패 원인이 될 수 있다.

## 후보 비교

| 후보 | 구성 | 현재 성공품 대비 성능 저하 위험 | 장점 | 판단 |
|---|---|---:|---|---|
| A. 모듈 carrier | ESP32-WROOM-32D 개발보드, INMP441 5P, PCM5102A 모듈, PAM8403 모듈 | 낮음 | 현재 성공 배선과 가장 유사, DRC 0 달성 쉬움, 납땜 리스크 낮음 | 1차 주문 추천 |
| B. raw PCM/PAM carrier | ESP32 개발보드, raw PCM5102A, raw PAM8403 | 중간 | 모듈이 줄어 기구적으로 깔끔함 | 2차 주문 후보 |
| C. ESP32-S3 full custom | ESP32-S3-MINI, USB-C, buck, raw PCM/PAM | 높음 | 최종 제품형에 가까움 | 1번 검증 후 진행 |

## 주변 부품 체크

| 영역 | 부품 | 권장 상태 | 빠지거나 틀렸을 때 증상 |
|---|---|---|---|
| INMP441 전원 | 0.1uF capacitor | 각 5P 커넥터 근처에 권장 | 긴 선에서 clock 동작 시 잡음 증가, 입력값 흔들림 |
| INMP441 전원 | 1uF capacitor | 각 mic rail 또는 3개 공통 rail에 권장 | 순간 전류 변화에 약해짐 |
| INMP441 SD | 100k pulldown | `AMB_SD`, `VOICE_SD`에 권장 | SD line idle 구간이 떠서 이상 샘플 또는 틱 노이즈 가능 |
| I2S clock | 22R series resistor | BCLK/WS/DOUT 시작점 근처 DNP footprint 권장 | 긴 선에서 ringing, EMI, 고주파성 잡음 가능 |
| 3V3 rail | 선택 jumper | 개발보드 3V3와 carrier 3V3를 선택 가능하게 유지 | 두 3.3V regulator가 서로 싸우거나 전압 불안정 |
| 5V rail | 100uF 이상 bulk capacitor | PAM8403 module 전원 근처 권장 | 스피커 출력 순간에 brownout, 고주파음, 팝 노이즈 |
| 5V rail | 0.1uF capacitor | PAM8403 module 전원 근처 권장 | 고주파 전원 잡음 증가 |
| DAC to AMP input | 100k pulldown | PAM input 쪽에 권장 | 입력이 뜨면 무음 상태에서도 삐 소리 또는 험 가능 |
| speaker output | 굵은 differential routing | `SPK_PLUS`, `SPK_MINUS_NOT_GND`를 나란히 배치 | class-D 출력 잡음 증가, SPK-를 GND로 오해할 위험 |

## 3V3 전원 판단

INMP441 3개와 PCM5102A 모듈 정도는 전류가 크지 않다. 따라서 짧은 MVP 테스트에서는 ESP32 개발보드 3V3 pin에서 공급해도 동작 가능성이 높다.

다만 개발보드 3V3 regulator의 여유는 보드 제품마다 다르고, ESP32가 Wi-Fi를 쓰거나 주변 회로가 늘어나면 여유가 줄어든다. carrier에는 다음 기준을 남긴다.

- 기본 MVP: ESP32 개발보드 3V3 사용
- 불안정 증상 발생 시: carrier 3V3 regulator 옵션으로 전환
- 두 3V3 전원은 동시에 직접 연결하지 않음

## 출력 노이즈 리스크

지금 들리는 고주파음은 코드 볼륨과 별개로 남았으므로, analog input floating, PAM8403 전원 decoupling 부족, class-D speaker 출력 배선, GND return, 모듈 자체 노이즈 중 하나일 가능성이 크다.

carrier board에서 줄일 수 있는 항목은 다음과 같다.

- PAM8403 5V/GND 바로 옆에 bulk capacitor와 0.1uF capacitor 배치
- 사용하지 않는 PAM input은 GND 기준으로 고정
- PCM LOUT에서 PAM LIN까지 짧게 routing
- speaker 선은 mic/I2S 선과 멀리 떨어뜨림
- `SPK_MINUS_NOT_GND`를 GND plane에 연결하지 않음

## 1차 제작 결정

1차 carrier board는 모듈 carrier 방식으로 DRC 0을 우선 달성한다. raw PCM5102A/PAM8403 직접 실장은 현재 성공품보다 성능이 떨어질 새 변수를 늘리므로 2차 제작으로 미룬다.
