# 시흥 20 m 전이중 음성 통신 검증 방법론 — 2026-09-07

> 상태: 시험 방법론. 이 문서는 특정 LTE·HaLow 부품, 유심, 안테나 또는 PCB를 승인하지 않는다.
>
> 현재 우선순위: 수치 합격선을 먼저 확정하지 않는다. [LTE·HaLow 부품 선정 게이트](lte-halow-part-selection-gate-2026-09-07.md)에서 한국용 부품과 carrier를 먼저 좁힌 뒤, 이 문서의 측정 항목을 사용한다.
>
> 정지선: 부품 identity·공급·Pi 5 host 지원과 한국 RF 조건을 확인하기 전에는 회로도, PCB layout, Gerber, 발주 BOM/CPL과 5대 부품 주문을 확정하지 않는다.

## 1. 이번에 고정한 요구

사용자가 말한 전이중은 다음 동작이다.

1. 사용자가 버튼을 한 번 눌러 통화 세션을 시작한다.
2. 연결된 동안 두 사용자는 PTT 교대 없이 동시에 말하고 들을 수 있다.
3. 버튼을 다시 누르거나 종료 동작을 하면 세션이 끝난다.

이를 이 문서에서는 **사용자 체감 전이중 음성**이라고 부른다. 무선 칩이 같은 순간에 같은 채널로 송신과 수신을 수행하는 RF 전이중을 요구하는 것이 아니다. Wi-Fi/HaLow 매체가 패킷을 번갈아 전송하더라도 양방향 음성의 지연과 손실이 충분히 작고 한쪽 송신 중 반대쪽 음성이 막히지 않으면 제품 요구를 만족할 수 있다.

LTE와 HaLow의 목표 경로는 다음과 같다.

```text
LTE 경로
단말 A ⇄ LTE ⇄ 중앙 relay server ⇄ LTE/인터넷 ⇄ 단말 B

HaLow 로컬 경로
단말 A ⇄ HaLow local IP link ⇄ 단말 B
```

기존의 `최대 10초/전체 32 KB 이하` store-and-forward 음성 메시지는 연결 실패 시 보조 기능이나 별도 메시지 기능으로 유지할 수 있다. 그러나 파일을 양방향으로 주고받는 것만으로 전이중 통화 가능성을 증명하지 않는다.

## 2. 검증 질문과 판정 단위

### 핵심 질문

> 한국 시흥의 실제 시연 동선에서 20 m 떨어진 두 단말이 LTE 중앙 서버 경로와 HaLow 로컬 IP 경로 각각으로 사용자 체감 전이중 음성 통화를 안정적으로 유지할 수 있는가?

### 판정 단위

부품 하나가 아니라 아래 전체 조합을 하나의 후보로 기록하고 판정한다.

```text
Raspberry Pi 5 8 GB
+ 실제 배포 OS/kernel
+ host interface와 cable/harness
+ carrier/module exact P/N·revision
+ driver/firmware
+ LTE SIM·APN 또는 HaLow BCF/channel/BW/output 설정
+ antenna·pigtail·connector
+ 실제 enclosure 장착 방향
+ 5 V/3.3 V 전원 경로
+ codec·packetization·jitter buffer
```

현재 부품 1순위 결정 후보는 LTE `WM-300V/EC21-KL`, HaLow `WHM110A + WHMxx0A EVB`다. `BK-A7670E`와 `Wio-WM6108`은 비교 후보로 내렸다. 상세 근거는 부품 선정 게이트를 따른다.

## 3. 측정 항목과 추후 합격선

### 3.1 현재 고정할 수 있는 기본 게이트

현재는 G0·G1·G2·G7을 **기본 기능 게이트**로 사용한다. G3는 20 m 요구 자체를 확인하는 항목이고, G4~G6의 숫자 합격선은 실제 요구와 시연 시간을 정한 뒤 사용자 승인을 받아 고정한다.

| 게이트 | 필수 조건 | 판정 근거 |
|---|---|---|
| G0 합법 설정 | 한국에서 시험 가능한 주파수·출력·안테나 조건과 BCF/모듈 적용 범위를 서면 확인 | 시험기관·제조사 문서, exact 설정 hash |
| G1 Pi 5 동작 | target OS에서 부팅, interface 생성, 연속 재연결이 되고 kernel fault/module reset이 없음 | system log, driver/firmware version |
| G2 동시 양방향 | 같은 시간 구간에 A→B와 B→A 음성 packet이 모두 지속적으로 전달됨 | 양단 packet capture와 sequence/timestamp log |
| G3 시흥 20 m | 실제 시연 동선 20 m에서 전이중 시험을 통과 | 거리·위치·방향 사진, run log |
| G4 음성 지연 | 각 방향 mouth-to-ear 지연을 측정한다. 합격선 미정 | 동기화된 녹음 또는 cross-correlation |
| G5 손실·끊김 | 각 방향 media packet loss와 연속 음성 공백을 측정한다. 합격선 미정 | RTP/application log와 수신 녹음 |
| G6 지속성 | 두 방향 활성 상태의 세션 중단·modem reset·Pi brownout을 기록한다. 시험 시간·합격선 미정 | server/단말/power log |
| G7 double-talk | 두 사람이 동시에 말하는 구간에도 어느 한 방향이 mute 또는 PTT처럼 차단되지 않음 | 독립 시험음·문장 수신 녹음 |

ITU-T G.114와 일반 VoIP 수치는 결과를 해석하는 참고값으로만 둔다. 기존 300 ms, 1%, 500 ms, 30분 수치는 삭제하지 않고 **시험 시작용 관찰값**으로 보관하되 현재 부품의 합격·불합격을 자동 판정하지 않는다.

### 3.2 보조 성능 지표

필수 게이트를 모두 통과한 후보끼리만 다음 값으로 우선순위를 정한다.

- 양방향 one-way 지연의 median/P95/P99와 jitter
- packet loss, late discard, reorder, duplicate와 Opus PLC/FEC 발생량
- 20 m에서 RSSI, LTE RSRP/RSRQ/SINR, HaLow MCS/channel width와 retry
- 통화 시작시간, 강제 link loss 뒤 복구시간
- 30분 시험의 5 V 최저값, peak/average current, module·regulator 온도
- 안테나 방향·사람 몸 가림·케이스 장착 전후의 여유도
- exact carrier의 크기, 공급 지속성, 교체성, JLC baseboard 조립 적합성 및 총비용

Quectel이 표시하는 `32.5 Mbps`는 8 MHz 조건의 이론적 최대 PHY rate이므로 합격 기준으로 사용하지 않는다. 실제 한국 설정과 MAC 재전송, host bus, driver, antenna 및 application packetization을 포함한 양방향 결과를 사용한다.

## 4. 고정할 시험 프로파일

### 4.1 음성 packet 프로파일

전이중 시험의 시작 프로파일은 다음과 같다.

| 항목 | 시작값 | 이유 |
|---|---|---|
| 입력 | AI 필터 후 16 kHz mono PCM | 현재 제품 오디오 경계 유지 |
| codec | Opus voice | 기존 선택 유지 |
| frame/packet 시간 | 20 ms | RFC 7587의 기본 `ptime`이며 지연·header overhead 비교의 기준점 |
| codec bitrate | 방향당 16~20 kbit/s부터 시작 | RFC 7587의 20 ms wideband speech 권장 구간 |
| 전송 | 양방향 동시, sequence와 send/receive timestamp 포함 | 반이중 차단·손실·지연 판정에 필요 |
| DTX | 1차 시험 OFF, 2차 시험 ON | 연속 부하 기준을 먼저 확보한 뒤 실제 무음 절감 효과를 비교 |
| 암호화 | 실제 배포 후보와 동일 | 암호화 overhead와 CPU 부하를 시험에 포함 |

`20 ms`, `16~20 kbit/s`는 시작 비교값이며 최종 소프트웨어 확정값이 아니다. 모든 후보에 동일하게 적용한 뒤 10/20/40 ms와 bitrate 변화가 지연·손실에 미치는 영향을 별도 sweep한다. WebRTC는 사용하지 않아도 되며, RTP/UDP 또는 프로젝트 전용 transport 중 선택한 실제 배포 경로로 재시험한다.

### 4.2 버튼 동작

```text
IDLE
  └─ 버튼 1회 → DISCOVER/CONNECT
                   └─ 연결 성공 → FULL_DUPLEX_STREAMING
                                      ├─ 양쪽 mic capture 계속
                                      ├─ 양쪽 receive/playback 계속
                                      └─ 종료 버튼/link failure → END/RECOVER
```

버튼을 누르고 있는 동안만 송신하는 PTT 동작은 전이중 합격으로 인정하지 않는다.

## 5. 시험 환경

### 5.1 필요한 단말 수

최종 전이중 승인에는 동일한 목표 구성의 단말 두 대가 필요하다.

- HaLow: module/carrier와 antenna가 각각 두 세트
- LTE: 실제 단말↔server↔실제 단말 시험에는 modem과 활성 data SIM이 각각 두 세트
- Raspberry Pi 5 8 GB 두 대가 원칙이다. 초기 network spike는 다른 Linux host로 대체할 수 있지만 최종 승인은 Pi 5 두 대로 반복한다.

한 대와 server echo만 사용한 시험은 uplink/downlink 기능 확인에는 쓸 수 있지만 두 사용자 전이중 통화의 최종 증거는 아니다.

### 5.2 거리·장애물 시나리오

| ID | 환경 | 목적 | 최종 판정 사용 |
|---|---|---|---|
| S0 | 실내 bench 1~2 m | software·driver·audio 경로 분리 | 사전 게이트 |
| S1 | 시흥 20 m LOS | 기본 link margin 확인 | 필수 |
| S2 | 실제 시연 동선 20 m | 벽·문·사람·장비를 포함한 제품 조건 | **최우선 필수** |
| S3 | S2에서 사람 몸으로 antenna를 가리거나 방향을 90°/180° 변경 | 착용·취급 변화의 여유 확인 | 권고 |
| S4 | 최종 enclosure와 실제 pigtail/antenna 위치 | 케이스 detuning·cable loss 반영 | PCB 승인 전 필수 |

20 m는 추정하지 않고 레이저 거리계 또는 줄자로 endpoint antenna 사이를 측정한다. endpoint 높이, antenna 방향, 문 개폐, 사람 수, 시간대와 LTE 신호 지표를 run마다 기록한다. S2 위치는 평면도나 사진으로 재현 가능하게 남긴다.

### 5.3 반복 조건

- S1과 S2는 최소 서로 다른 세 시간대에 반복한다.
- 각 조건은 우선 30분 연속 full-duplex log를 수집한다. 30분은 비교용 시작값이며 최종 합격선이 아니다.
- 각 run 전후에 cold boot와 interface 재생성 결과를 기록한다.
- LTE는 같은 위치에서 후보 통신사·SIM을 순차 비교하되 antenna와 software를 바꾸지 않는다.
- HaLow antenna 비교 시 module, BCF, channel, BW, output과 위치를 고정한다.

## 6. 계층별 시험 절차

상위 단계가 실패하면 다음 단계로 넘어가지 않고 먼저 실패 계층을 분리한다.

### 단계 0 — identity·합법성

1. carrier 앞·뒷면, module marking, PCB revision과 판매 option을 촬영한다.
2. firmware·driver·BCF 파일의 version과 SHA-256을 기록한다.
3. HaLow의 한국 시험 대역, channel width, output, antenna gain과 EIRP 조건을 제조사 또는 지정 시험기관에 확인한다.
4. LTE는 module 지원 band와 SIM의 APN·IMEI/TAC/단말 등록 조건을 확인한다.

한국용 설정과 시험 권한이 불분명하면 시흥 현장 RF 송신을 시작하지 않는다. 해외용 `US915` 또는 `EU868` 판매 옵션을 한국에서 사용 가능한 설정으로 추정하지 않는다.

### 단계 1 — host·network bring-up

1. Pi 5 target image에서 cold boot, driver load, firmware/BCF load와 IP interface 생성을 확인한다.
2. LTE는 server까지, HaLow는 상대 단말까지 ping과 단방향 packet 전송을 확인한다.
3. 전원을 껐다 켜고 interface 재생성·재접속을 반복해 실패율과 시간을 기록한다.
4. kernel, USB/SPI, modem/firmware log를 동일 시계로 수집한다.

### 단계 2 — 합성 동시 양방향 부하

1. `iperf3 --bidir` 등으로 두 방향을 동시에 송수신해 기본 throughput headroom을 확인한다.
2. TCP 최고속도만 보지 않고 UDP에서 실제 media rate와 그 2배 부하를 각각 시험한다.
3. 각 방향 bitrate, loss와 jitter를 따로 저장한다.

이 단계는 link가 양방향 부하를 버티는지 찾는 시험이지 음성 전이중 합격 증거가 아니다.

### 단계 3 — Opus packet loop

1. 서로 다른 prerecorded mono 음성을 A와 B에서 동시에 입력한다.
2. 20 ms Opus packet에 sequence와 timestamp를 붙여 연속 전송한다.
3. 양단에서 송신 원본, packet log와 수신 decode 출력을 각각 저장한다.
4. A만 말하기, B만 말하기, 둘이 동시에 말하기, 양쪽 무음 뒤 동시 재개를 포함한다.
5. 한쪽 송신이 시작될 때 반대 방향 packet이나 audio가 멈추면 G2/G7 실패다.

### 단계 4 — 실제 오디오와 double-talk

1. 먼저 headphone 또는 electrical loopback으로 acoustic echo를 제거해 network·codec만 판정한다.
2. 이후 최종 mic/speaker/headset과 AI 필터를 연결해 같은 시험을 반복한다.
3. 두 사용자가 동시에 다른 문장을 읽고 양쪽 수신 녹음에 두 stream이 독립적으로 유지되는지 확인한다.
4. echo, howl, clipping 또는 noise suppression이 상대 음성을 지우는 문제는 RF 실패가 아니라 audio/AEC 실패로 분리한다.

### 단계 5 — 시흥 20 m 현장

1. S1→S2→S3 순서로 LTE와 HaLow를 따로 시험한다.
2. LTE는 두 단말이 중앙 server relay를 통해 같은 double-talk sequence를 수행한다.
3. HaLow는 인터넷을 차단하고 local IP 경로만 남긴 뒤 같은 sequence를 수행한다.
4. 30분 run 동안 packet, audio, RF 지표, power와 system log를 함께 수집한다.
5. 실패 구간의 timestamp를 모든 log와 맞춰 root cause를 분류한다.

### 단계 6 — 전원·케이스 회귀시험

1. 실제 X1200 공유 5 V와 목표 cable/harness로 S2 시험을 반복한다.
2. LTE와 HaLow는 제품 정책대로 각각 활성화해 시험하고, 전환 시 brownout·재부팅을 확인한다.
3. 최종 enclosure, 두 panel antenna와 사람이 장비를 착용·잡은 상태에서 다시 측정한다.

## 7. LTE 유심 검증표

통신사 이름만으로 합격시키지 않고 시흥 현장 결과를 사용한다.

| 항목 | 기록값 |
|---|---|
| 통신사·요금제·SIM 종류 |  |
| modem exact model/suffix/firmware |  |
| APN·인증 방식 |  |
| IMEI/TAC 또는 단말 등록 결과 |  |
| server region·public endpoint |  |
| RSRP/RSRQ/SINR 및 LTE band/cell |  |
| A→B/B→A latency·jitter·loss |  |
| 30분 full-duplex 결과 |  |
| 재부팅·망복귀 결과 |  |
| antenna·pigtail·케이스 |  |
| 합격/실패와 원인 |  |

스마트폰의 수신 막대나 speed test는 site survey 참고자료일 뿐 modem+SIM+antenna 조합의 승인 자료로 사용하지 않는다.

## 8. HaLow 안테나 검증표

| 항목 | 기록값 |
|---|---|
| carrier/module exact P/N·revision |  |
| driver/firmware/BCF hash |  |
| AP/STA 역할과 network topology |  |
| channel·bandwidth·output 설정 |  |
| antenna P/N·정격 대역·gain |  |
| pigtail P/N·길이·connector |  |
| 설치 높이·방향·body blocking |  |
| RSSI/MCS/retry |  |
| A→B/B→A latency·jitter·loss |  |
| 30분 full-duplex/double-talk 결과 |  |
| 케이스 장착 전후 차이 |  |
| 합격/실패와 원인 |  |

안테나 gain을 높인다는 이유만으로 우선하지 않는다. 국내 허용 EIRP, 케이블 손실, 케이스 장착 후 20 m 양방향 margin과 기구 적합성을 함께 판정한다.

## 9. 실패 원인 분류

| 코드 | 계층 | 예시 | 다음 조치 |
|---|---|---|---|
| F-RF | 공중 링크·안테나 | 낮은 RSSI, retry 증가, 방향/몸 가림에만 실패 | antenna·pigtail·배치·합법 범위 내 RF 설정 비교 |
| F-HOST | Pi bus·driver | SPI timeout, firmware load 실패, interface 소실 | carrier/interface/driver 후보 변경 |
| F-LTE | 유심·망 등록 | attach/APN/IMEI 실패, cell 복귀 실패 | SIM·통신사·module suffix 비교 |
| F-SRV | server/Internet | relay queue, region latency, session loss | server 위치·relay software·transport 수정 |
| F-MEDIA | codec/jitter | late discard, buffer underrun, packetization 지연 | frame·bitrate·FEC·jitter buffer 조정 |
| F-AUDIO | mic/speaker/AEC | double-talk suppression, echo, clipping | audio pipeline/AEC 수정; RF 부품 탈락 근거로 쓰지 않음 |
| F-PWR | 전원 | modem reset, Pi undervoltage, rail droop | 전원 source·cable·regulator 재검토 |

## 10. 부품 선정 규칙

1. G0·G1·G2·G7 기본 기능 게이트를 통과하지 못한 조합은 크기·가격·LCSC 재고가 좋아도 PCB 후보로 승인하지 않는다.
2. G3~G6은 같은 조건의 측정값을 확보한 뒤 사용자와 합격선을 정한다. 현재는 이 수치가 없다는 이유로 부품 shortlist 작업을 멈추지 않는다.
3. LTE carrier, SIM과 antenna는 시험에 사용한 exact suffix·revision·P/N을 유지한다.
4. HaLow carrier, firmware/BCF와 antenna도 시험한 조합을 그대로 회로도 입력 후보로 넘긴다.
5. carrier 시험 결과를 같은 칩의 raw LGA 또는 다른 AliExpress board에 자동 이식하지 않는다.
6. SPI가 실패하면 RF 성능 실패인지 host bus/driver 실패인지 먼저 분리한다. 후자라면 SDIO/USB carrier를 비교하되 사용자 결정 없이 PCB interface를 바꾸지 않는다.

## 11. 이번 단계에서 필요한 준비물과 아직 하지 않을 일

### 시험 준비물 후보

- Raspberry Pi 5 8 GB 두 대와 동일 OS image 저장장치
- LTE 1순위 carrier 두 세트와 국내 data SIM 두 장
- HaLow 1순위 carrier/EVB 두 세트와 동일 antenna/pigtail 두 세트
- 실제 배포 후보와 같은 지역의 중앙 relay server
- 양단 packet/system/audio/power log 수집 수단
- 거리 측정 도구, endpoint 삼각대 또는 실제 장착물, 위치·방향 기록용 카메라

이 목록은 **구매 승인 목록이 아니다**. exact 상품 identity, 국내 시험 가능성 및 시험 수량을 별도의 시험구매 결정 패킷에서 확정한다.

### 아직 하지 않을 일

- 사용자 승인과 공급사 답변 없이 `WM-300V`, `WHM110A EVB` 또는 다른 모듈을 주문부품으로 고정
- 5대분 부품 주문
- carrier socket·GPIO pinout·antenna footprint 확정
- KiCad 회로도·PCB layout·Gerber·JLC BOM/CPL 생성

## 12. 다음 산출물

이 방법론 다음에는 아래 순서로 진행한다.

1. LTE·HaLow 1순위와 2순위 선택
2. 공급사에서 exact carrier revision, Pi 5 software, SIM/KC와 antenna 범위를 확인한 **시험구매 결정 패킷**
3. run ID 기반 시험 기록표와 log directory 규칙
4. 두 단말·server용 full-duplex network/media 시험 도구
5. 현장 결과와 합격 조합 보고서
6. 합격 조합만 사용한 회로도 입력용 BOM 후보

## 근거 문서

- [RFC 7587 — RTP Payload Format for the Opus Speech and Audio Codec](https://www.rfc-editor.org/info/rfc7587/): 20 ms 기본 `ptime`, wideband speech의 권장 bitrate 구간과 packetization 근거
- [ITU-T G.114 — One-way transmission time](https://www.itu.int/rec/T-REC-G.114): conversational voice one-way delay 판정 참고
- [ESnet iperf3 documentation](https://software.es.net/iperf/invoking.html): `--bidir` 동시 양방향 network 부하 시험 근거
- [M2MNet WM-300V](https://www.m2mnet.net/products/read.jsp?code=202103154e420758b7&no=12): EC21-KL, SKT/KC, 5 V·USB·SIM·MCX 통합 LTE carrier 근거
- [SJIT WHM110A 자료와 KC 필증](https://github.com/Support-SJI/WiFi_Halow/tree/main/WHM110A): 한국형 WHM110A identity와 인증 근거
- [Newracom NRC7394 host software](https://github.com/newracom/nrc7394_sw_pkg): Linux host driver, Raspberry Pi 절차와 release 근거
- [Quectel FGH100M product](https://www.quectel.com/product/wi-fi-halow-fgh100m/): 802.11ah, 850~950 MHz, channel width와 이론 PHY 수치
- [Seeed Wio-WM6108 product](https://www.seeedstudio.com/Wio-WM6108-Wi-Fi-HaLow-mini-PCIe-Module-p-6394.html): exact SKU와 판매 variant 확인용. 판매 페이지의 US/EU option은 한국 적합성 근거가 아님
- [전파법 제58조의2](https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1030240791): 방송통신기자재 적합성평가 법적 확인 출발점
