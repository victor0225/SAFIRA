# Raspberry Pi 통신 보드: 필요한 부품과 선정 근거

> **2026-09-07 최신 v0.1 방향:** LTE-only 직접 실장 보드를 우선하며, exact LTE module의 조건부 선두는 `SIM7600E-H/C5338795`다. 전원은 X1200의 남는 `5V OUT XH2.54-2P`, Pi 연결은 USB 2.0, RF는 MAIN 안테나 한 개다. 아래 LTE+HaLow 후보표는 조사 이력이며, 현재 회로도 전 기준은 [LTE-only v0.1 설계 방향·작업 인계](../../communication/surface-mount/docs/lte-only-v0.1-direction-and-handoff-2026-09-07.md)가 우선한다.

## 이 문서의 목적

이 문서는 "PCB에 무엇을 넣을 것인가"를 회로도보다 먼저 합의하기 위한 문서다. 여기의 부품은 **구매·발주 확정 BOM이 아니라 검증된 후보 목록**이다.

부품이 실제로 LCSC에서 조달된다는 사실만으로 회로도에 바로 넣지는 않는다. 정확한 부품번호, 패키지, 데이터시트 권장 회로, 재고, 한국 전파 규정, Raspberry Pi 드라이버를 확인한 뒤에만 확정한다.

> 2026-09-07 최종 후속 판정: 구현 구조는 아직 확정하지 않는다. `A7670E-LASC/FGH100MABMD`는 LCSC/JLCPCB direct SMT 분기의 선두 후보이고, `WM-300V/EC21-KL`과 `WHM110A + WHMxx0A EVB`는 국내 조달 carrier 분기의 선두 후보다. 두 분기의 현재 우선순위와 채택 게이트는 [LTE·HaLow 부품 선정 게이트](../../communication/docs/lte-halow-part-selection-gate-2026-09-07.md)가 이 문서의 과거 단일 후보 표현보다 우선한다.

> 로컬 RF 최신 정정: 시흥 학교 20 m는 시연 목표이고, HaLow 부품은 별도로 옥외 가시거리 500 m~1 km 제품 잠재력 근거를 가져야 한다. [HaLow 500 m~1 km SPI 모듈 재조사](../../communication/surface-mount/docs/halow-500m-1km-spi-module-research-2026-09-07.md)의 `WHM110A + native SPI` 조건부 1순위와 `FGH100MABMD` 한국 BCF 탈락 판정이 이 문서의 과거 HaLow 순위보다 우선한다.

## 부품 선정에 영향을 주는 통신 전제

2026-09-07 후속 요구에 따라 최우선 시연 목표는 Raspberry Pi의 AI 필터가 만든 **16 kHz mono 사용자 음성의 사용자 체감 전이중 통화**다. 버튼은 PTT가 아니라 통화 세션 시작·종료에 사용한다. 정확한 부품은 [시흥 20 m 전이중 음성 통신 검증 방법론](../../communication/docs/siheung-20m-full-duplex-validation-method-2026-09-07.md)을 통과한 뒤 확정한다.

| 항목 | v0.1 전제 | 부품 선정에 주는 의미 |
|---|---|---|
| 필수 통화 | 양쪽이 동시에 말하고 듣는 continuous Opus stream | 단방향 파일 전송이나 이론 PHY rate로 모듈을 승인하지 않는다. |
| session | 버튼 1회로 시작·종료, PTT 아님 | 통화 중 양방향 capture·송신·수신·재생을 계속 유지해야 한다. |
| 주 경로 | LTE + 중앙 relay server | Pi 간 직접 P2P, NAT traversal, IPv6는 모듈 선정의 선행 조건이 아니다. |
| 폴백 | LTE 불가 시 HaLow local IP full-duplex session | host bus·driver·RF link가 20 m 동시 양방향 지연·손실 기준을 만족해야 한다. |
| 보조 메시지 | 최대 10초, 전체 32 KB 이하 store-and-forward | 연결 실패 시 별도 기능으로 유지할 수 있으나 전이중 합격 근거가 아니다. |

따라서 SPI/SDIO 선택은 32 KB 파일 크기로 결정하지 않는다. 실제 Pi 5 driver, 동시 양방향 Opus, 국내용 주파수 설정, 재연결과 20 m 공중 링크 시험으로 결정한다.

## 가장 중요한 구조 변경

처음에는 LTE 모뎀과 HaLow 모듈을 모두 USB 장치로 두고 USB 허브 하나에 연결하는 안을 검토했다.

하지만 JLCPCB/LCSC 조달을 우선하면 HaLow 후보가 바뀐다.

| 구분 | 초기 후보 | LCSC 우선 후보 | 의미 |
|---|---|---|---|
| HaLow | Morse Micro `MM8108-MF15457` | Quectel `FGH100MABMD` | MM8108은 USB 지원이 장점이지만 LCSC 조달 후보가 아니다. FGH100M은 LCSC에서 확인됐지만 SDIO/SPI 연결을 사용한다. |
| Pi 연결 | USB 허브 | LTE는 USB, HaLow는 SDIO 또는 SPI | `USB2512B` 허브는 HaLow용으로는 필수가 아니다. |

따라서 이번 문서의 기본 후보는 다음과 같다.

```text
Raspberry Pi
├─ USB 2.0 → LTE 모뎀 A7670E-LASC
└─ SDIO 또는 SPI → Wi-Fi HaLow FGH100MABMD
```

HaLow를 USB로 써야 한다면 MM8108 같은 외부 조달 부품을 허용해야 한다. 반대로 JLCPCB+LCSC 일괄 조달을 우선한다면 FGH100M과 SDIO/SPI 방식을 검증해야 한다. 두 기준을 동시에 만족한다고 가정하면 안 된다.

## 핵심 모듈 후보

| 역할 | 우선 후보 | LCSC 번호 | 부품이 주장하는 기능 | 왜 필요한가 | 상태 |
|---|---|---|---|---|---|
| LTE 인터넷 | SIMCom `A7670E-LASC` | `C46467016` | LTE Cat-1, LTE FDD B1/B3/B5/B7/B8/B20, USB 2.0, SIM, UART, 3.4~4.2 V | 데이터 유심으로 LTE 인터넷에 붙어 중앙 서버와 음성 메시지를 주고받는다. | **유력 후보** |
| HaLow 로컬망 | Quectel `FGH100MABMD` | `C23509203` | IEEE 802.11ah, 850~950 MHz, 최대 PHY 32.5 Mbps, SDIO/SPI, 3.3 V, 13×13 mm | LoRa보다 큰 음성 메시지를 보내고, 일반 Wi-Fi보다 긴 로컬 링크를 목표로 한다. | **유력 후보, 인터페이스·국내 사용 검증 필요** |
| LTE 전원 | TI `TPS54308DDCR` | `C168839` | 4.5~28 V 입력, 가변 출력, 3 A 동기식 buck | 5 V 입력을 A7670의 약 3.8 V 전원으로 낮추고 LTE 송신 순간 전류를 공급한다. | **유력 후보** |
| HaLow 전원 | 3.3 V buck 또는 LDO | 미선정 | 5 V에서 안정적인 3.3 V 생성 | FGH100M의 `VBAT`, `VDDIO`에 안정적인 전원을 공급한다. | **전원 설계 뒤 확정** |
| Nano-SIM 소켓 | 미선정 | 미선정 | 유심 장착 | A7670이 데이터 유심을 읽고 LTE 망에 등록하는 물리 인터페이스다. | **패키지·케이스와 함께 확정** |

### LTE 모듈: A7670E-LASC

`A7670E-LASC`는 이번 기획에 맞는 이유가 명확하다.

- Raspberry Pi가 USB로 데이터 모뎀처럼 다룰 수 있다.
- Cat-1 속도는 짧은 Opus 음성 메시지 전송에 충분하다.
- LCSC에 `C46467016`으로 올라와 있고, 24 × 24 mm 모듈이다.
- 지원 표기에 한국에서 중요한 LTE B1/B3가 포함된다.

하지만 "지원 밴드가 있다"는 것과 "모든 국내 유심·통신사에서 문제없이 쓴다"는 것은 다르다. 실제 유심 등록과 Raspberry Pi USB 네트워크 인식은 반드시 시제품으로 검증한다.

참고: [LCSC A7670E-LASC](https://www.lcsc.com/fr/product-detail/C46467016.html), [SIMCom A7670 제품 페이지](https://www.simcom.com/product/A7670X.html)

### HaLow 모듈: FGH100MABMD

`FGH100MABMD`는 LCSC에서 찾을 수 있는 13 × 13 mm Wi-Fi HaLow 모듈이다. 850~950 MHz 대역, 최대 PHY 32.5 Mbps, SDIO와 SPI 인터페이스를 제공한다고 명시되어 있다.

이 부품이 필요한 이유는 LTE를 대체하려는 것이 아니라, LTE가 없을 때도 가까운 기기끼리 필터링된 짧은 음성 파일을 IP 기반 무선 링크로 전달하기 위해서다.

주의할 점도 분명하다.

- 이 부품은 USB 인터페이스가 없다. 따라서 USB 허브 안의 HaLow 장치가 아니라 Raspberry Pi GPIO를 통한 SDIO 또는 SPI 장치가 된다.
- LCSC의 재고와 제조사 인증 표기는 국내 KC 인증 또는 한국 주파수 설정을 보장하지 않는다.
- `FGH100MABMD`의 정확한 850~950 MHz 설정, 한국의 허용 채널, 안테나 조건은 제조사 자료와 국내 전파 규정을 기준으로 따로 확인해야 한다.
- "1 km" 같은 거리는 제조사 설명의 이상적 조건이며, 이 프로젝트의 보장 성능이 아니다.

#### Raspberry Pi 연결 권고: v0.1은 SPI

`FGH100MABMD`는 SDIO와 SPI를 모두 지원한다. 85 × 56 mm 보드에서는 둘 다 배선할 수 있다. SPI가 신호 수가 약간 적어 면적을 절약하기는 하지만, 결정적인 차이는 면적이 아니라 개발 난이도다.

| 항목 | SPI | SDIO |
|---|---|---|
| Raspberry Pi 연결선 | SCLK, MOSI, MISO, CS와 제어선 | CLK, CMD, DATA 0~3과 제어선 |
| 보드 면적 | 조금 더 단순 | 조금 더 많은 배선이 필요하지만 85 × 56 mm에 충분히 들어감 |
| 이번 목표 | 동시 양방향 Opus와 driver 안정성을 먼저 실측 | 처리량·driver 경로가 SPI보다 확실할 때 유리 |
| 소프트웨어 | FGH100M의 SPI Linux 드라이버와 Device Tree 검증 필요 | SDIO Linux 드라이버와 Pi SDIO 핀 재배치 검증 필요 |

현재 사용자의 시작 방향은 SPI지만 기술적으로 확정하지 않는다. 전이중 음성은 평균 bitrate가 낮아도 작은 packet을 계속 양방향으로 처리하므로 throughput 숫자뿐 아니라 driver scheduling, latency, jitter와 reconnect가 중요하다. 회로도를 확정하기 전 Raspberry Pi와 실제 carrier로 다음을 검증해야 한다.

- Linux에서 SPI 드라이버가 정상 로드되는가.
- 두 Pi 사이에서 20 ms Opus packet을 양방향 동시에 안정적으로 주고받는가.
- 시흥 실제 시연 동선 20 m에서 한쪽 송신 중 반대 방향 음성이 막히지 않는가.
- 전송 중 재연결·재부팅이 발생하지 않는가.

Quectel 자료는 FGH100M의 SPI 모드와 Linux 드라이버를 안내한다. Raspberry Pi에서도 SPI 사용 자체는 기본 지원되지만, 모듈 전용 드라이버와 Device Tree 설정은 별도 검증 대상이다.

참고: [LCSC FGH100MABMD](https://www.lcsc.com/ko/product-detail/C23509203.html), [Quectel FGH100M 제품 페이지](https://www.quectel.com/product/wi-fi-halow-fgh100m/), [Quectel FGH100M 사양서](https://quectel.com/content/uploads/2024/03/Quectel_FGH100M_Short-Range_Module_Specification_V1.0-1.pdf?wpId=114760)

## 왜 USB2512B는 기본 부품에서 뺐는가

`USB2512B`는 2포트 USB 2.0 허브로, LTE와 HaLow가 모두 USB일 때에는 적절한 부품이다. 하지만 LCSC 우선 HaLow 후보인 FGH100M은 USB가 아니라 SDIO/SPI를 사용한다.

따라서 현재 구조에서는 USB2512B를 넣어도 연결할 대상이 LTE 하나뿐이라 불필요하다. 부품 하나를 줄이는 편이 더 낫다.

USB2512B는 다음 경우에만 다시 후보가 된다.

- HaLow 모듈을 USB형 MM8108 계열로 변경한다.
- LTE 외에 USB 카메라·저장장치 등 보드 내부 USB 장치가 추가된다.

## 전원부: 왜 가장 중요하고 부품이 많은가

### LTE 3.8 V 전원

A7670은 LTE 송신 순간에 큰 전류를 요구한다. 전원이 순간적으로 3.4 V 아래로 떨어지면 모뎀이 꺼지거나 재등록을 반복할 수 있다. 그래서 전원부는 단순한 "5 V를 연결하는 선"이 아니다.

필요한 부품군은 다음과 같다.

| 부품군 | 역할 | 현재 근거 |
|---|---|---|
| 3 A급 buck converter | 5 V를 약 3.8 V로 변환 | `TPS54308DDCR` 후보 |
| 인덕터 | buck converter가 전압을 안정적으로 변환하도록 에너지를 저장 | 값은 선택한 buck의 공식 레퍼런스 회로를 따른다. |
| 입력·출력 캐패시터 | 송신 순간의 전압 하락과 스위칭 노이즈를 줄임 | A7670 공식 권장 회로를 따른다. |
| 벌크 캐패시터 | LTE 송신 순간의 전류를 가까이에서 공급 | A7670은 2 A 피크 공급 시에도 총 300 µF 이상을 권장한다. |
| TVS 다이오드 | 외부 전원 서지로부터 모뎀을 보호 | A7670 권장 회로를 따른다. |
| 페라이트 비드 | 전원 노이즈가 RF·다른 회로로 퍼지는 것을 줄임 | A7670 권장 회로를 따른다. |

`TPS54308DDCR`은 3 A급 buck이지만, 실제 3.8 V 출력 저항값·인덕터·입출력 캐패시터는 이 부품의 데이터시트 계산 및 레퍼런스 회로를 그대로 사용해야 한다. 아직 "3.8 V에 맞춘 부품값"을 임의로 BOM에 넣지 않는다.

참고: [LCSC TPS54308DDCR](https://www.lcsc.com/product-detail/DC-DC-Converters_TI_TPS54308DDCR_TPS54308DDCR_C168839.html), [TI TPS54308](https://www.ti.com/product/TPS54308)

### HaLow 3.3 V 전원

FGH100M은 `VBAT 3.0~3.6 V`, `VDDIO 1.8~3.6 V`를 사용한다. Raspberry Pi의 3.3 V 핀에서 직접 공급할지, 보드에서 전용 3.3 V buck을 만들지는 전류 예산과 Pi 전원 구조를 확인한 뒤 정한다.

현재 권고는 **전용 3.3 V buck을 보드에 두는 것**이다. HaLow 송수신 전류 변동과 Pi의 다른 3.3 V 부하를 분리할 수 있기 때문이다. 정확한 IC와 캐패시터·인덕터 값은 FGH100M 레퍼런스 회로를 확인한 뒤 확정한다.

## LTE 주변 부품

| 부품군 | 왜 필요한가 | 확정 방식 |
|---|---|---|
| Nano-SIM 소켓 | 데이터 유심을 A7670의 SIM 신호에 연결 | A7670 공식 회로와 케이스 구조에 맞춰 선정 |
| SIM ESD 보호 | 사람이 유심을 만질 때 생기는 정전기로부터 SIM 입력을 보호 | SIMCom 권장 회로 기반 |
| SIM 직렬 저항·캐패시터 | SIM clock/data 신호의 반사·노이즈를 줄임 | A7670 권장 값 사용 |
| PWRKEY 제어 회로 | Raspberry Pi가 LTE 모뎀을 안전하게 켜고 끌 수 있게 함 | A7670 PWRKEY 권장 회로 사용 |
| RESET 회로 | 비정상 상태에서 모뎀을 재시작 | A7670 권장 회로 사용 |
| USB ESD 보호 | Pi와 A7670 사이 USB 신호를 정전기에서 보호 | USB 2.0용 저용량 ESD 소자 선정 |
| USB 테스트 포인트·0 Ω 점퍼 | 조립 후 USB 통신·펌웨어 업데이트를 점검 | A7670 권장 사항 |
| LTE 안테나 커넥터 | 모뎀과 외부 광대역 LTE 안테나 연결 | U.FL 또는 SMA를 케이스와 함께 확정 |

## HaLow 주변 부품

| 부품군 | 왜 필요한가 | 확정 방식 |
|---|---|---|
| 3.3 V 디커플링 캐패시터 | HaLow 전원 변동·고주파 노이즈를 줄임 | FGH100M 권장 회로 값 사용 |
| SDIO pull-up 저항 | SDIO 데이터·명령선의 안정된 논리 레벨 유지 | 제조사 권장은 10~100 kΩ, 기본 후보 10 kΩ |
| SDIO 직렬 저항 풋프린트 | 배선 길이로 인한 반사 문제가 생겼을 때 조정 | 초기에는 0 Ω 또는 미실장 선택 풋프린트 |
| RESET/BUSY/WAKE 신호 | Pi가 HaLow 모듈을 초기화하고 상태를 읽음 | Pi 드라이버·모드 선택 뒤 확정 |
| HaLow 안테나 커넥터 | 920 MHz 부근 외부 안테나 연결 | U.FL 또는 SMA와 50 Ω RF 경로 |
| RF 매칭 풋프린트 | 안테나·케이스에 따라 필요한 임피던스 조정 | 제조사 reference design대로 확보 |

FGH100M의 SDIO 권장사항에는 data/cmd pull-up 저항, 50 Ω 배선, RF·DC/DC·클록과의 거리 확보가 포함된다. 이는 회로도와 레이아웃 단계에서 반드시 반영한다.

## 안테나는 왜 두 개인가

LTE와 HaLow는 모두 전파를 쓰지만, 사용하는 대역·송수신 조건·모듈의 RF 회로가 다르다. 첫 보드에서는 다음처럼 분리한다.

```text
A7670E-LASC → LTE 광대역 안테나
FGH100M     → 920 MHz 부근 HaLow 안테나
```

안테나 하나를 RF 스위치로 공유하는 것은 가능할 수 있지만, 추가 부품·RF 검증·고장 원인을 늘린다. 따라서 첫 보드의 성공 기준에는 넣지 않는다.

## 회로도 전에 확정해야 할 네 가지

1. **HaLow 인터페이스:** SPI부터 시험하되 Pi 5의 동시 양방향 Opus, 20 m double-talk와 driver 안정성을 통과해야 회로도로 확정한다. 실패 계층이 host bus/driver이면 SDIO 또는 USB carrier를 사용자 승인 후 비교한다.
2. **전원 입력:** 보드가 외부 5 V를 직접 받을지, Raspberry Pi와 하나의 고전류 5 V 전원을 공유할지.
3. **커넥터:** 안테나를 U.FL 피그테일로 케이스 밖 SMA에 뺄지, PCB 가장자리에 SMA를 직접 둘지.
4. **국내 적합성:** FGH100MABMD의 한국 대역·출력·인증 가능 여부. 이 항목은 LCSC 재고와 별개다.

## 지금 주문해도 되는 것과 아닌 것

### 시험구매 결정 패킷 뒤에만 주문 검토 가능

- exact P/N·revision이 확인된 LTE carrier 두 세트와 국내 data SIM 두 장 이상
- exact P/N·revision과 한국 시험 설정이 확인된 HaLow carrier 두 세트
- 정격 대역·gain·pigtail이 확인된 비교 antenna 두 세트 이상

현재 1순위 결정 후보는 `WM-300V/EC21-KL`과 `WHM110A + WHMxx0A EVB`다. `BK-A7670E`, `Wio-WM6108`, A7670E-LASC와 FGH100MABMD는 비교 후보이며 발주 1순위가 아니다.

### 아직 주문하지 말아야 하는 것

- FGH100M 주변 저항·캐패시터의 확정 BOM
- LTE buck의 인덕터·피드백 저항·입출력 캐패시터
- SIM 소켓
- U.FL/SMA 커넥터와 안테나
- RF 매칭 L/C

이 부품들은 인터페이스·전원·케이스·안테나 위치를 먼저 확정하지 않으면 다시 주문하거나 PCB를 재제작할 가능성이 크다.

## 결정 문장

> LTE·HaLow의 기술·carrier 방향을 먼저 선택한다. 공급사 문서로 exact revision·Pi 5 software·SIM/KC·antenna 범위를 확인한 뒤 시험용 두 세트를 정하고, 시흥의 LTE 중앙 relay server와 HaLow local IP 전이중 시험을 거쳐 회로도 입력용 connector와 BOM을 승인한다.
