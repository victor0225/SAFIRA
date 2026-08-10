# Second Draft: PCB 설계안

## 설계안 구분

| 번호 | 폴더 | 목적 | 현재 상태 |
|---|---|---|---|
| 01 | `01-mvp-module-carrier` | 검증한 모듈을 소켓에 꽂는 제작 우선안 | V7 stereo layout, KiCad DRC 0건 |
| 02 | `02-wroom32d-raw-audio-carrier` | ESP32 개발보드는 socket, PCM/PAM은 raw IC로 직접 실장 | 비교안, 주문 보류 |
| 03 | `03-esp32s3-full-custom` | ESP32-S3, USB-C, power, DAC, amp까지 한 보드에 직접 실장 | 다음 단계, 주문 보류 |

## 자료 위치 원칙

- 각 설계안의 `legacy-numbering`은 번호를 재정의하기 전의 회로도 문서다.
- `legacy-layout-from-hardware`는 이전 KiCad layout 원본이다. 현재 주문 대상으로 해석하지 않는다.
- KiCad format probe와 기타 파일은 `archive-kicad-probes`에 보관한다.
- 지금 주문을 검토할 보드는 01번의 V7뿐이다.
