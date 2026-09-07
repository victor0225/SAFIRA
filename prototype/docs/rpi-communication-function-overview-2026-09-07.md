# Raspberry Pi 통신 보드: 하려는 기능 정리

> **2026-09-07 최신 v0.1 방향:** 첫 PCB 성공 가능성을 높이기 위해 로컬 무선 폴백을 후속으로 미루고 LTE-only 보드를 1순위로 준비한다. 이 문서의 LTE+HaLow 기능 정의는 제품 확장 요구로 보존하며, 현재 하드웨어 작업 기준은 [LTE-only v0.1 설계 방향·작업 인계](../../communication/surface-mount/docs/lte-only-v0.1-direction-and-handoff-2026-09-07.md)를 따른다.

## 한 문장 정의

이 보드는 Raspberry Pi의 AI 필터가 만든 **사용자 음성**을, 평소에는 LTE와 중앙 relay server로 멀리 전달하고 LTE가 없을 때에는 Wi-Fi HaLow local IP로 가까운 기기와 사용자 체감 전이중 통화가 가능하게 하는 통신 보드다.

이 문서는 회로도나 PCB 레이아웃을 정하기 전에, **무엇을 만들려는지**를 사람 눈높이에서 고정한다. 부품의 정확한 후보와 이유는 별도 문서인 `rpi-communication-parts-decision-2026-09-07.md`에 둔다.

## 이미 있는 기능과 새 보드의 경계

현재 프로젝트의 오디오 흐름은 다음과 같다.

```text
헤드셋 마이크 3개
→ ESP32
→ Raspberry Pi
→ AI 처리
```

Raspberry Pi는 입 앞 마이크를 참조해 사용자 본인 음성을 정제하고, 총성·드론·배경음·외부 화자를 낮춘 통신용 음성을 만든다. 이 통신 보드는 그 결과를 **전달**할 뿐, AI 분리나 오디오 코덱을 다시 구현하지 않는다.

현재 `joeun` 저장소에는 환경음을 분류하는 구현이 먼저 존재한다. 그러나 이 문서가 고정하는 제품 요구는 **나중에 AI 필터가 정제된 mono 사용자 음성 PCM을 출력한다**는 것이다. 통신 보드와 통신 소프트웨어는 이 최종 출력만 받는 구조로 만든다. 즉 환경음 분류 결과를 통신용 음성 정화 결과로 혼동하지 않는다.

따라서 이번 통신 PCB에는 마이크, 스피커 앰프, PCM DAC, AI 가속기, GPS를 기본으로 넣지 않는다.

## 2026-09-07 후속 요구 정정

- 최우선 시연 기능은 PTT 교대가 아니라 **사용자 체감 전이중 음성 통화**다.
- 버튼은 누르는 동안만 송신하는 PTT가 아니라 통화 세션 시작·종료에 사용한다.
- LTE는 중앙 relay server를 통해, HaLow는 local IP link를 통해 양쪽 음성을 동시에 전달한다.
- `BK-A7670E`, `Wio-WM6108`을 포함한 모든 부품은 시흥 실제 시연 동선 20 m 시험 전에는 후보일 뿐이다.
- 기존 최대 10초·32 KB 이하 store-and-forward 음성 메시지는 보조 기능으로 유지할 수 있지만 전이중 합격 근거가 아니다.
- 20 m는 학교 시연 거리이고 로컬 무선의 제품 목표 거리는 아니다. HaLow 부품은 옥외 가시거리 500 m~1 km 잠재력을 공식 RF 수치·link budget·인접 계열 실증으로 설명할 수 있어야 한다.

세부 판정은 [시흥 20 m 전이중 음성 통신 검증 방법론](../../communication/docs/siheung-20m-full-duplex-validation-method-2026-09-07.md)을 따른다.

## 사용자가 경험하는 두 가지 통신 모드

### 1. 평상시: LTE 서버 중계 전이중 통화

LTE가 정상일 때 두 단말은 중앙 relay server를 통해 통화 세션을 만든다.

```text
단말 A: AI 정제 음성 → 짧은 Opus frame → LTE uplink
                                          ↓
                                  중앙 relay server
                                          ↓
단말 B: 재생 ← jitter buffer ← LTE/인터넷 downlink

동시에 반대 방향 B → server → A도 계속 동작
```

LTE는 기지국과 인터넷을 쓰므로 떨어진 장소의 기기에도 연결할 수 있다. 이 경로가 제품의 **주 통신 경로**다. NAT traversal이나 Pi 간 직접 P2P는 사용하지 않고, server가 session·relay·재연결을 담당한다.

### 2. LTE가 없거나 약할 때: HaLow 로컬 전이중 폴백

LTE를 사용할 수 없을 때 사용자가 버튼을 한 번 눌러 가까운 Raspberry Pi와 local call session을 시작한다.

```text
단말 A ⇄ 짧은 Opus packet의 동시 양방향 흐름 ⇄ Wi-Fi HaLow local IP ⇄ 단말 B
```

HaLow는 일반 2.4 GHz Wi-Fi보다 낮은 Sub-1 GHz 대역을 이용하는 Wi-Fi 계열이다. 그래서 일반 Wi-Fi보다 넓은 범위와 장애물 통과 가능성을 기대할 수 있지만, 실제 거리는 건물·사람·지형·안테나·국내 전파 설정에 따라 달라진다.

이 폴백의 시연 필수 목표는 두 사용자가 PTT 없이 동시에 말하고 들을 수 있는 **사용자 체감 전이중 통화**다. HaLow의 이론 PHY 속도나 단방향 파일 전송 결과가 아니라 실제 20 m 양방향 지연·jitter·loss·double-talk로 시연 성공을 판단한다. 별도로 부품 선정 때에는 옥외 가시거리 500 m~1 km로 확장할 RF 잠재력 근거를 요구한다.

통신용 음성은 원본 PCM이 아니라 AI로 정제된 사용자 음성만 짧은 Opus frame으로 압축한다. 연결 실패 시의 별도 store-and-forward 기능에는 기존 최대 10초·전체 32 KB 이하 목표를 적용할 수 있다.

## 왜 LTE와 HaLow를 함께 쓰는가

두 무선은 경쟁 관계가 아니라 역할이 다르다.

| 질문 | LTE | Wi-Fi HaLow |
|---|---|---|
| 멀리 있는 상대에게 보낼 수 있나? | 가능, 인터넷과 서버를 경유 | 가까운 네트워크 범위 안에서만 가능 |
| 음성 메시지를 보내기 좋은가? | 좋음 | 짧은 음성 메시지에 사용 가능 |
| 기지국·유심·인터넷이 필요한가? | 필요 | 필요하지 않음 |
| 이번 프로젝트에서의 역할 | server 중계 전이중 주 경로 | LTE 장애 시 local IP 전이중 폴백 |

따라서 이 제품은 "두 개의 인터넷"을 넣는 것이 아니라, LTE가 끊기면 HaLow local IP로 **전이중 음성 세션을 계속 제공**하는 구조다. 첫 학교 시연은 20 m이지만 장거리 제품 잠재력은 500 m~1 km를 별도로 본다.

## 보드와 Raspberry Pi의 관계

목표 보드 크기는 Raspberry Pi와 비슷한 약 85 × 56 mm다. 보드는 Raspberry Pi의 계산 능력을 대체하지 않는다.

```text
ESP32: 마이크 데이터를 Raspberry Pi로 전송
Raspberry Pi: AI 처리, Opus encode/decode, jitter buffer, 통화 session·전송 정책, 서버 통신
통신 PCB: LTE와 HaLow 무선 연결
중앙 서버: 사용자/기기 식별, 메시지 저장·전달, 알림
```

Raspberry Pi 안에서는 ESP32 직렬 포트를 여는 프로그램을 하나만 둔다. 이 수신기가 3채널 오디오를 AI 필터로 전달하고, 통화 중에는 최종 정제 mono PCM을 전이중 media pipeline에 연속 공급한다. 보조 store-and-forward 기능이 필요하면 같은 정제 출력을 별도 메시지 recorder에도 분기한다. 여러 프로그램이 같은 직렬 포트를 각각 열지 않는다.

## 이번 보드에서 하지 않는 것

- 같은 RF 채널에서 동시 송신·수신하는 별도 RF 전이중 무전기 설계
- LTE Pi 간 직접 P2P, NAT traversal, IPv6 우선 전환
- LoRa 기반 음성 전송
- 단일 안테나 공유와 RF 스위치
- 자체 기지국 구축
- GPS 기반 위치 분석
- AI 모델 추론이나 오디오 재합성

이들은 후속 확장 후보일 수 있지만, 이번 통신 보드가 성공했는지를 판단하는 데 필수는 아니다.

## 성공 기준

- 두 Raspberry Pi가 LTE 중앙 relay server 경로에서 동시에 말하고 들을 수 있다.
- LTE가 끊긴 조건에서 버튼으로 HaLow local call을 시작하고 시흥 실제 시연 동선 20 m에서 동시에 말하고 들을 수 있다.
- 선택한 HaLow 모듈은 한국 운용조건에서 옥외 가시거리 500 m~1 km 잠재력을 설명할 공식 RF 수치와 계산·실증 보조근거가 있다.
- 각 경로가 30분 동시 양방향 시험에서 지연·손실·끊김·double-talk 합격선을 만족한다.
- 별도 store-and-forward 기능을 유지한다면 LTE 재연결 뒤 outbox 메시지가 중복 없이 전달된다.
- LTE와 HaLow의 실패 원인을 서로 구분할 수 있다.
- 보드가 약 85 × 56 mm 안에 들어가며, LTE 송신 시 전원 부족으로 Raspberry Pi나 모뎀이 재시작하지 않는다.

## 현재 확정과 보류

### 확정

- LTE가 주 통신 경로다.
- LTE는 중앙 relay server를 통한 사용자 체감 전이중 음성의 주 경로다. NAT traversal과 IPv6 직접 P2P는 v0.1 범위 밖이다.
- HaLow는 버튼으로 session을 시작하는 local IP 사용자 체감 전이중 폴백이다.
- Raspberry Pi가 AI 처리와 메시지 압축을 맡는다.
- 초기 보드는 LTE와 HaLow에 독립 안테나를 사용한다.
- JLCPCB 조립을 염두에 두고 LCSC 조달 가능 부품을 우선한다.
- 정확한 LTE·HaLow module/carrier, SIM과 antenna는 시흥 20 m 시험 전에는 확정하지 않는다.

### 회로도 전에 검증할 항목

- HaLow 모듈의 한국 사용 대역·인증·재고
- Raspberry Pi와 HaLow 모듈을 SDIO로 연결할지 SPI로 연결할지
- LTE 전원 입력 방식과 전체 전류 예산
- Nano-SIM 소켓, 안테나 커넥터, 케이스 형태
- 실제 두 기기 사이 HaLow 동시 양방향 Opus와 double-talk 성능

## 결정 문장

> Raspberry Pi 통신 보드는 LTE 중앙 relay server를 사용자 체감 전이중 음성의 주 경로로 사용하고, LTE 장애 시 Wi-Fi HaLow local IP를 사용한다. 첫 시흥 학교 시연은 20 m에서 성공해야 하며, 로컬 RF 부품은 옥외 가시거리 500 m~1 km 제품 잠재력 근거도 가져야 한다. 정확한 부품은 조달·한국 설정·Pi 5 software와 두 거리층의 근거를 확인한 뒤 확정한다.
