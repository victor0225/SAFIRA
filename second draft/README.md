# Second Draft: PCB 설계안

## 설계안 구분

| 번호 | 폴더 | 목적 | 현재 상태 |
|---|---|---|---|
| 01 | `01-mvp-module-carrier` | 기존 양면/중간 module carrier 후보 | 보관, 주문 보류 |
| 02 | `02-wroom32d-raw-audio-carrier` | ESP32 개발보드는 socket, PCM/PAM은 raw IC로 직접 실장 | 비교안, 주문 보류 |
| 03 | `03-esp32s3-full-custom` | ESP32-S3, USB-C, 전원부, PCM/PAM까지 직접 실장 | 다음 단계, 주문 보류 |
| 04 | `04-rpi-stack-single-side-module-carrier` | Raspberry Pi 적층형, module socket 단면 실장 carrier | 현재 제작 우선안, DRC 0 |

## 현재 주문 후보

지금 주문을 검토할 보드는 04번이다.

- 부품은 한쪽 면에만 실장한다.
- 현재 안전판은 85 x 56 mm, 4-layer DRC 0 파일이다.
- 기능상 2-layer로도 가능하지만, 04번의 2-layer 축소판은 zone/unconnected 검토가 남아 주문 파일에서 제외한다.

## 자료 위치 원칙

- 각 설계안의 `legacy-numbering`은 번호를 재정의하기 전의 회로도 문서다.
- `legacy-layout-from-hardware`는 이전 KiCad layout 원본이다. 현재 주문 대상으로 해석하지 않는다.
- KiCad format probe와 기타 파일은 `archive-kicad-probes`에 보관한다.
