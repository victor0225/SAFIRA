# 1번 MVP module carrier ERC notes

## 최종 검증 결과

- 실행 도구: KiCad CLI `10.0.3`
- 대상 회로도: `safira_mvp_module_carrier_final.kicad_sch`
- 보고서: `erc-report-final.txt`
- 결과: error 0개, warning 50개

## 남은 warning 분류

| 분류 | 개수 | 해석 | 다음 조치 |
|---|---:|---|---|
| `lib_symbol_issues` | 26 | 회로도 안에 `SAFIRA:*` custom symbol을 embedded로 넣었지만, 별도 global library table에는 등록하지 않아서 생긴 경고 | PCB layout 단계에서 project symbol library로 분리하거나 그대로 embedded symbol로 유지 |
| `endpoint_off_grid` | 17 | 사람이 보기 쉬운 배치 때문에 일부 symbol pin이 KiCad 기본 connection grid에서 벗어났다는 경고 | PCB layout 전 schematic 정리 단계에서 1.27mm grid로 재배치 |
| `isolated_pin_label` | 7 | `DEVKIT_5V_NC`, `REG_3V3_OPT`, `PCM_A3V3_TP`, `PCM_*_GND_OPT`처럼 의도적으로 test/option 처리한 net | 의도된 optional/test net으로 유지하되 PCB 주문 전 DNP 또는 jumper 처리 확정 |

## 실제 위험 확인

- `SPK_L_MINUS_NOT_GND`, `SPK_R_MINUS_NOT_GND`는 GND에 연결되어 있지 않다.
- ESP32 DevKitC J2 pin 19 `5V`는 `5V_IN`에 기본 직결되어 있지 않고 `DEVKIT_5V_NC`로 분리되어 있다.
- PAM8403 right channel은 socket으로 남겨 확장 가능하게 했고, 입력 `AMP_INR`에는 pulldown footprint를 둔다.
- PCM5102A `PCM_VIN`은 `JP_DAC_VIN`을 통해 기본 `5V_IN` 선택, option으로 `3V3_AUDIO` 선택 구조다.

## PCB layout 전에 해야 할 것

- ESP32 DevKitC 보드의 J2/J3 실제 header 간격, USB 방향, board outline을 실측한다.
- PCM5102A module의 6P main header와 back/control/output pin 구멍 위치를 실측한다.
- PAM8403 module의 input, power, speaker output pin 위치를 실측한다.
- KiCad schematic symbol을 실제 footprint 배치용 grid에 맞게 정리한 뒤 PCB update를 수행한다.
