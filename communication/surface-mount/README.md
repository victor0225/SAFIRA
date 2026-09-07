# 표면실장 방식 통신 보드

LTE와 Wi-Fi HaLow 핵심 모듈 및 주변 SMD를 LCSC에서 조달하고 JLCPCB에서 한 번에 실장하는 경로다. 현재 통신 보드 조사의 우선 작업 경로다.

## 현재 후보

| 역할 | 후보 | LCSC | 상태 |
|---|---|---|---|
| LTE | SIMCom `A7670E-LASC` | `C46467016` | direct SMT 분기 선두, 국내 유심·hardware revision·주문 시점 조립성 미확정 |
| HaLow/JLC 재고 | Quectel `FGH100MABMD` | `C23509203` | JLC 실장은 가능하나 한국 BCF/KC와 Pi 5 SPI 때문에 검증용 조건부 |
| HaLow/한국 대안 | SJIT `WHM110A` | 없음 | KC 확인, JLC consign·Pi 5 driver·board data 미확정 |

## 작업 원칙

- LCSC 등록과 JLCPCB 실제 조립 가능성을 구분한다.
- JLCPCB 조립 가능성과 한국에서의 합법 사용·실제 동작을 구분한다.
- 제조사 최신 공식 문서에 없는 외부 부품값은 BOM 후보로 확정하지 않는다.
- 재고·가격·조립 옵션은 확인 날짜를 기록하고 주문 직전에 다시 확인한다.
- 데이터시트, LCSC/JLC 정보와 footprint가 다르면 `미확정`으로 판정한다.
- 회로도·PCB·Gerber·부품 주문은 별도 사용자 결정 전까지 진행하지 않는다.

조사 진행 순서는 [표면실장 부품 확정 조사 방법론](docs/direct-smt-part-selection-methodology-2026-09-07.md)을 따른다.

1차 조사 결과와 회로도 입력 차단조건은 [표면실장 부품 1차 조사·결정 패킷](docs/direct-smt-first-pass-decision-packet-2026-09-07.md)에 정리했다.
