# 통신 보드 문서 안내

## 현재 읽을 문서

다음 작업은 [LTE-only v0.1 설계 방향·작업 인계](../surface-mount/docs/lte-only-v0.1-direction-and-handoff-2026-09-07.md)에서 시작한다.

현재 방향은 `SIM7600E-H/C5338795` 직접 실장 후보를 사용하는 약 85 × 56 mm LTE-only 보드다. 전원은 X1200의 남는 `5V OUT XH2.54-2P`, Pi 연결은 USB 2.0, 안테나는 MAIN U.FL에서 panel SMA로 빼는 구성을 권장한다. exact BOM과 KiCad는 아직 승인 전이다.

## 문서 분류

| 문서 | 역할 | 현재 상태 |
|---|---|---|
| [LTE-only v0.1 설계 방향·작업 인계](../surface-mount/docs/lte-only-v0.1-direction-and-handoff-2026-09-07.md) | 최신 방향, 전원, 비용, 다음 작업 | **현재 기준** |
| [통신 보드 조사·결정 인계](communication-board-context-2026-09-07.md) | LTE+HaLow를 함께 검토하던 전체 맥락 | 이전 단계 기록 |
| [LTE·HaLow 부품 선정 게이트](lte-halow-part-selection-gate-2026-09-07.md) | direct SMT와 carrier 비교 기준 | 로컬 무선 재개 시 사용 |
| [시흥 20m 전이중 검증 방법론](siheung-20m-full-duplex-validation-method-2026-09-07.md) | 두 Pi의 전이중 통신 시험 | LTE 시험에도 일부 재사용 |
| [시흥 학교 성공 우선 LTE 재조사](siheung-school-first-lte-research-2026-09-07.md) | LTE 후보 비교 | SIM7600E-H 선정 근거 |
| [적층 로컬 무선 후보 정정](compact-stacked-local-radio-correction-2026-09-07.md) | 소형 local radio 비교 | v0.1 보류 |
| [1~5km 로컬 무선 확장 조사](one-to-five-km-local-radio-broad-search-2026-09-07.md) | 장거리 제품 잠재력 조사 | 후속 제품 연구 |

## 폴더 역할

- `../surface-mount/docs/`: JLCPCB 직접 실장 조사와 현재 LTE-only 설계 문서
- `../surface-mount/hardware/`: 승인 후 생성할 KiCad 원본
- `../surface-mount/fabrication/`: 승인 후 생성할 Gerber·BOM·CPL·검증 결과
- `../carrier/`: 완성 모듈을 별도 장착하는 방식의 조사 기록. 현재 v0.1에서는 보류
- 이 폴더: 구조에 공통인 요구, 조사와 시험 방법
