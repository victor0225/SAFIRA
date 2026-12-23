# SAFIRA hardware evidence matrix

## 목적

이 문서는 1번 WROOM-32D carrier board와 2번 ESP32-S3 full custom board에 들어가는 주요 부품의 역할, 선택 이유, 주변 부품 필요성, 제작 리스크를 한 번에 보기 위한 근거 표다.

## 판단 기준

- 현재 선 연결로 성공한 `INMP441 3개 + ESP32-WROOM-32D 개발보드 + PCM5102A + PAM8403 + 스피커` 구조보다 성능이 떨어지지 않아야 한다.
- 첫 PCB는 기능 검증이 목적이므로, raw IC 직접 실장보다 검증된 모듈을 carrier에 연결하는 방식이 더 안전하다.
- JLCPCB/LCSC 재고와 assembly 가능 여부는 주문 시점에 바뀔 수 있으므로 BOM 업로드 화면에서 최종 재확인한다.

## 부품 근거 표

| 부품 | 역할 | 현재 판단 | 필수 주변 부품 또는 주의사항 | 리스크 |
|---|---|---|---|---|
| ESP32-WROOM-32D 개발보드 | USB serial, I2S mic input, I2S speaker output | 1번 MVP 확정 | female header/socket, GPIO 실크, 3V3 선택 jumper | 개발보드별 pinout 차이 |
| ESP32-S3-MINI-1-N8 | full custom MCU 후보 | 2번 보류 | 3.3V regulator, EN/BOOT/RESET, USB-C, antenna keepout | 첫 제작 실패 리스크 높음 |
| INMP441 module | 주변음 2개, 사용자 음성 1개 | 확정 | 5P connector, 0.1uF/1uF decoupling option, SD pulldown option | 긴 선에서 clock ringing 또는 ground noise |
| PCM5102A module | I2S to analog audio | 1번은 module 사용 권장 | BCK, LRCK, DIN, 3V3, GND, LOUT | raw IC 직접 실장은 charge pump cap과 control pin 처리 필요 |
| PAM8403 module | speaker amplifier | 1번은 module 사용 권장 | 5V bulk cap, input pulldown option, SPK- not GND 실크 | class-D 출력 노이즈, 전원 부족 시 고주파음 |
| TLV62569 | 3.3V buck regulator | 2번 full custom용 | inductor, FB resistor, input/output capacitor, short SW node | layout 실패 시 노이즈와 brownout |
| USBLC6-2SC6 | USB ESD 보호 | 2번 full custom용 optional | USB-C 근처 배치, D+/D- 방향 확인 | footprint 방향 실수 |
| XH2.54 5P | INMP441 하네스 | 확정 | pin 1 실크, SEL은 마이크 쪽 고정 | 커넥터 방향 뒤집힘 |
| XH2.54 2P | speaker connector | 확정 | `SPK_MINUS_NOT_GND` 실크 | SPK-를 GND로 오해하면 amp 손상 가능 |

## 1번 carrier board 권장안

1번 첫 제작은 raw PCM5102A/PAM8403 IC를 보드에 직접 올리는 방식보다, 현재 테스트에 가까운 모듈 carrier 방식이 더 안전하다.

| 후보 | 구조 | 장점 | 단점 | 판단 |
|---|---|---|---|---|
| A | ESP32 개발보드 + INMP441 5P + PCM/PAM module connector | 현재 성공 배선과 가장 가까움, DRC와 납땜 리스크 낮음 | 모듈이 남아 기구적으로 덜 깔끔함 | MVP 추천 |
| B | ESP32 개발보드 + raw PCM5102A + raw PAM8403 | 보드가 깔끔함 | analog/class-D layout 리스크 증가 | 2차 제작 후보 |
| C | ESP32-S3 full custom | 최종 제품형에 가까움 | USB, RF, 전원, assembly 리스크 큼 | 나중 단계 |

## 주문 전 근거 확보 방법

- 각 IC는 데이터시트의 typical application 회로와 pinout을 회로도 옆에 체크한다.
- JLCPCB에서는 BOM 업로드 후 assembly 가능 여부와 대체 부품 권장 여부를 확인한다.
- 첫 주문 전에는 Gerber viewer에서 pin 1, connector 방향, SPK+/SPK- 실크를 눈으로 확인한다.
- PCB가 오면 power-only bring-up, ESP32 USB 연결, I2S mic 입력, DAC tone 출력, loopback 순서로 확인한다.
