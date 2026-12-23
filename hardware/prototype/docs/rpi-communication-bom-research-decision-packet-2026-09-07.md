# Raspberry Pi 통신 보드: LCSC/JLCPCB 부품 조사·결정 패킷

> 조사 기준일: 2026-09-07 (KST)
> 문서 상태: **회로도 전 후보 패킷 — 발주 BOM 아님**
> 금지 상태: 이 문서만으로 KiCad 심볼·풋프린트 확정, PCB 변경, Gerber 생성 또는 주문을 진행하지 않는다.
>
> 후속 요구 우선순위: 현장 수치 합격선보다 LTE·HaLow 부품 선정이 먼저다. 최신 shortlist와 근거는 [LTE·HaLow 부품 선정 게이트](../../communication/docs/lte-halow-part-selection-gate-2026-09-07.md)가 이 문서의 기존 A7670E/FGH100M 우선 표현보다 우선한다. 이 문서의 비동기 32 KB 메시지 전용 표현은 보조 store-and-forward 기능에만 적용한다.

## 2026-09-07 부품 선정 업데이트

- Raspberry Pi 5 8 GB 두 대는 확보됐다.
- 구현 구조는 `LCSC/JLCPCB direct SMT`와 `국내 조달 carrier`를 동등한 두 분기로 비교하며 아직 전체 1순위를 정하지 않았다.
- direct SMT 분기의 선두는 LTE `A7670E-LASC/C46467016`, HaLow `FGH100MABMD/C23509203`이다. JLC에서 핵심 모듈까지 한 번에 실장되어 오는 것이 가장 원하는 결과지만 주문 시점 실제 재고·assembly eligibility, exact footprint/reference design, 한국 유심·BCF/KC와 Pi 5 실기가 모두 닫혀야 한다.
- carrier 분기의 선두는 LTE `WM-300V/EC21-KL`, HaLow `WHM110A(WSWHM110A00) + WHMxx0A EVB`다. 이 분기는 국내 재고·가격·배송일, 동일 revision 두 세트의 빠른 확보, 완성 보드 상태의 Pi 5·유심·RF 선행 시험과 교체 가능성을 우선 평가한다.
- carrier는 별도 구매·수동 장착, direct SMT는 승인된 RF 모듈과 주변 SMD까지 JLC 조립 대상이다. LTE와 HaLow가 서로 다른 분기를 선택하는 혼합 구성도 허용한다.
- 정확한 주문 identity는 두 분기 증거 비교와 사용자 선택 뒤에만 고정한다.

## 0. 판정 규칙과 결론

이 문서는 다음 두 문서의 제품 범위를 유지한다.

- `rpi-communication-function-overview-2026-09-07.md`
- `rpi-communication-parts-decision-2026-09-07.md`

판정은 다음처럼 구분한다.

| 표기 | 뜻 |
|---|---|
| 확인 | 제조사 자료와 LCSC/JLCPCB 정보가 현재 후보에 대해 일치한다. 그래도 주문 시점 재고·가격은 다시 확인한다. |
| 조건부 | 기능·조달 후보로는 타당하지만, 하드웨어 리비전·드라이버·기구·국내 적합성 중 하나가 남아 있다. |
| 미확정 | 자료가 없거나 서로 충돌한다. 회로 값·풋프린트·주문 수량을 확정하지 않는다. |

현재 결론은 다음과 같다.

1. SIMCom `A7670E-LASC` / `C46467016`은 LCSC 조달과 JLCPCB SMT 조립 등록이 확인된 **direct SMT 분기 선두**다. 2026-09-07 확인 시점 JLC 라이브 페이지에는 56개, Extended, Economic/Standard가 표시됐다. 다만 이 수량은 주문 시점 정보가 아니며, exact 모듈 하드웨어 리비전·공식 회로·한국 유심 attach가 닫히기 전에는 생산용으로 고정하지 않는다.
2. Quectel `FGH100MABMD` / `C23509203`도 LCSC/JLCPCB 직접 페이지에서 조달·SMT 조립이 확인된 **direct SMT 분기 선두**다. 2026-09-07 확인 시점 JLC 라이브 페이지에는 39개, Extended, Economic/Standard, MSL 3가 표시됐다. 판정은 **조달·JLC 등록 확인 / 국내 사용·Pi 5 SPI·reference design 미확정**이다.
3. direct A7670E-LASC branch의 LTE 전원은 3.8 V, 순간 2 A를 기준으로 설계해야 한다. `TPS54308DDCR`은 3 A 조달 후보지만, TI의 공개 예제는 5 V→3.8 V 설계가 아니므로 외부 L/C/피드백 저항은 아직 BOM에 넣지 않는다. LTE 통합 carrier를 택하면 이 회로는 baseboard BOM에서 제외하고 carrier의 5 V input transient를 검증한다.
4. direct FGH100MABMD branch의 HaLow 전원은 별도 3.3 V 레일과 1.5 A 공급 능력이 기준이다. `AP63203WU-7`과 데이터시트의 3.3 V 권장 부품값은 근거 있는 후보지만, carrier를 택하면 해당 carrier의 3.3 V 또는 3.3 V+5 V 입력 규격으로 교체한다.
5. 최대 10초·32 KB 이하 메시지는 보조 store-and-forward 기능의 기준이며 전이중 통화 합격 근거가 아니다. 32.5 Mbps는 8 MHz 채널에서의 이론적 PHY 최대치이며 한국 채널, MAC 오버헤드, 재전송, host bus와 드라이버를 포함한 실제 동시 양방향 Opus 성능이 아니다.
6. 대상 호스트는 **Raspberry Pi 5 8 GB**로 고정한다. HaLow는 사용자의 **SPI 1순위**를 유지하지만 아직 기술 승인된 선택은 아니다. Quectel의 2026 Linux guide는 FGH100M 계열을 SDIO 경로로 설명하고, 공개 Morse driver에는 SPI 구현이 있으나 Raspberry Pi 4+FGH100M-H의 미해결 SPI 초기화 실패 사례가 있다. exact FGH100M 핀·strap과 Pi 5 실기 검증을 통과해야만 SPI를 확정한다.
7. Raspberry Pi 5에는 active cooler가 이미 장착되어 있으므로 통신 보드나 Wio-WM6108을 40-pin GPIO 위에 HAT처럼 직접 꽂지 않는다. **별도 GPIO header/ribbon/harness + LTE용 USB 2.0 cable**을 우선한다. 현재 ESP32는 Pi GPIO를 사용하지 않고 USB로 연결되므로 SPI와 직접 GPIO 충돌은 없지만, X1200의 I2C 사용은 전체 pin inventory에 남긴다.
8. 안테나는 **U.FL → pigtail → panel SMA 두 개**를 LTE와 HaLow용으로 각각 사용하고, 케이스의 서로 반대쪽 측면으로 빼는 안을 고정한다. 케이스 구멍의 최종 위치 조정은 사용자 기구 작업으로 남긴다.
9. 현재 UPS는 Geekworm/Suptronics `X1200 v1.2`다. 제조사는 단일 `UPS output: 5.1 V ±5%, Max 5 A`와 XH 출력 2개를 표기하지만 포고/XH 각 포트에 5 A씩 제공한다고 명시하지 않는다. 따라서 보수적으로 포고핀과 XH가 공유하는 시스템 총 출력으로 판정하고, 포고핀을 통신 보드용 독립 전원으로 간주하지 않는다.
10. 시제품 수량은 **5대**다. carrier 분기에서는 JLC에 baseboard의 조립 가능한 SMD만 맡기고 GPIO harness connector, carrier/socket, 패널 SMA/pigtail 등 기구·PTH 부품은 수동 조립한다. direct SMT 분기에서는 승인된 두 RF LGA와 주변 SMD까지 JLC 조립 대상으로 삼는다. 어느 분기도 아직 발주 BOM은 아니다.
11. 실제 배터리는 Coms `LB200`, 3.7 V/2000 mAh, 보호회로 내장 18650 두 개다. DeviceMart는 이를 X1200 추천 배터리로 연결하지만 X1200 제조사는 보호회로 내장 셀을 사용하지 말라고 명시한다. 최대 연속 방전전류와 보호회로 차단전류도 공개되지 않아 배터리 운용 위험으로 기록하되, **현재 통신 보드 부품 조사·조립 판정의 차단 조건으로 쓰지 않는다.**
12. 전이중 통화 중에는 `음성 capture + AI 처리 + Opus encode/decode + 한 radio의 송수신`이 겹친다. LTE가 정상일 때 HaLow radio를 동시에 사용하지 않는 정책은 유지하지만, Pi/AI와 활성 radio 부하는 더 이상 순차라고 가정하지 않는다. LTE 2 A peak와 HaLow 1.5 A source-capability의 동시합은 비정상 중첩 상한으로 남기고, 정상 전원시험은 `Pi/AI + LTE full-duplex`와 `Pi/AI + HaLow full-duplex`를 각각 연속 30분 측정한다.
13. 통신 PCB를 다시 만들 여유가 없으므로 `FGH100MABMD` direct LGA는 공식 pin/strap/reference design, 한국 BCF/KC 경로와 Pi 5 목표 OS의 SPI 성공 근거를 닫은 경우에만 선택한다. carrier schematic과 최신 guide의 충돌이 해소되지 않으면 direct SMT 분기는 보류한다.
14. HaLow carrier 분기는 **교체 가능한 검증 완료 carrier/daughterboard**를 사용한다. 이는 LGA land pattern, RF matching, module power와 불량 교체 위험을 메인 PCB에서 분리하지만, Linux driver·BCF·KC·실제 carrier pin map 문제까지 해결하지는 않는다. 국내에서 받은 exact carrier를 Pi 5와 목표 OS에서 먼저 통과시킨 뒤에만 그 connector를 메인 PCB에 고정한다.
15. 사용자 제시 AliExpress 상품 `1005008708241205`는 carrier 접근의 사례로 기록한다. 그러나 조사 환경에서 상품명·옵션·회로도·핀맵을 읽지 못했으므로 exact 제품 identity와 적합성은 **미확정**이다. 외형 사진만 보고 Seeed/Heltec 또는 특정 FGH/MM6108 module로 추정하지 않는다.
16. LTE carrier 분기에서는 `modem + 전원 + USB + USIM + RF`가 통합된 교체형 보드를 우선한다. **USIM 소켓만 별도 daughterboard로 분리하는 안은 기본 권고가 아니다.** direct SMT 분기에서는 SIMCom 공식 권장대로 USIM 보호·필터를 socket 가까이에 둔 회로 전체를 함께 검증한다.
17. LTE `BK-A7670E`와 HaLow `Wio-WM6108`은 carrier 비교 후보다. exact suffix/revision·국내 재고·배송·판매 옵션·국내 설정과 Pi 5 실기 근거가 확보되면 다시 순위를 올릴 수 있다.
18. 기구 1순위는 **선정 게이트를 통과한** LTE·HaLow를 약 85 × 56 mm의 단일 통신 PCB에 함께 수용하는 것이다. direct SMT이면 핵심 모듈을 직접 실장하고, carrier이면 baseboard가 두 carrier를 지지한다. 같은 면에 들어가지 않으면 mezzanine 또는 side wing을 2순위로 검토한다. 공간만으로 구조를 결정하지 않는다.
19. 버튼은 누르는 동안 송신하는 PTT가 아니라 통화 세션 시작·종료다. LTE는 중앙 relay server, HaLow는 local IP로 양방향 20 ms Opus stream과 double-talk을 검증한다.

## 1. 권장 아키텍처 한 장 요약

```text
                                  중앙 relay server
                                         ⇅
                               LTE 양방향 media session
┌────────────── Raspberry Pi 5 8 GB ─────┴─────────────────┐
│ AI 필터 mono PCM ⇄ 20 ms Opus encode/decode ⇄ jitter buffer│
│ 보조 기능: 최대 10초/32 KB 이하 store-and-forward outbox  │
│                                                         │
│ USB 2.0 host ── 별도 짧은 USB 케이블 ──────────────┐     │
│ 40-pin GPIO ── 별도 harness ── HaLow SPI ──────┐  │     │
└─────────────────────────────────────────────────┼──┼─────┘
                                                  │  │
┌────────────── 약 85 × 56 mm 통신 PCB ───────────┼──┼─────┐
│                                                 │  │     │
│ 보호된 5 V 입력                                 │  │     │
│   ├─ LTE: direct SMT 또는 검증된 carrier ◀────────┘     │
│   │       └─ 독립 LTE 안테나                             │
│   └─ HaLow: direct SMT 또는 검증된 carrier ◀──────┘     │
│           └─ 독립 HaLow 안테나                          │
│                                                           │
│ 연속된 공통 GND plane, 두 전원 변환부와 RF 경로는 물리 분리 │
└───────────────────────────────────────────────────────────┘
```

시험 시작 구조는 LTE를 USB 네트워크 장치로, HaLow를 SPI carrier 장치로 두는 것이다. 단, 어느 module/carrier도 아래 Gate B와 시흥 20 m G0~G7 시험을 통과하기 전에는 확정하지 않는다. 40-pin 헤더에는 USB D+/D−가 없으므로 LTE USB는 별도 케이블 또는 Pi 모델에 종속적인 별도 접속이 필요하다. 초기 보드는 LTE와 HaLow 안테나를 공유하지 않는다.

프로젝트의 기존 전원·기구 맥락을 합치면 다음과 같다.

```text
X1200 v1.2 (85 × 56 mm, Pi 아래층, 보수적 시스템 총 5.1 V / 최대 5 A 판정)
├─ pogo → Raspberry Pi 5 8 GB
│          └─ USB → 기존 ESP32
├─ XH 5 V 출력 → 기존 오디오 carrier의 PCM/PAM
└─ 남은 XH 5 V 출력 → 통신 PCB의 v0.1 입력, 독립 5 A 출력은 아님

권장 v0.1 bring-up
X1200의 남은 XH 5 V 출력 → 통신 PCB 5 V 입력
공통 GND + USB D+/D−를 Pi와 연결
별도 5 V 입력은 공유전원 시험 실패 때만 같은 입력 connector에 대체 연결
```

따라서 X1200의 남은 XH 출력을 시제품 기본 전원으로 사용한다. 포고핀은 X1200이 Pi를 감지하고 전원을 공급하는 기존 접점이므로 추가 전원 하네스 연결점으로 쓰지 않는다. 통신 PCB에는 5 V 입력을 하나만 두고, 공유전원 시험이 실패할 때 그 connector의 cable/source만 별도 5 V로 바꾼다. 두 source를 동시에 연결하지 않는다. 근거: [X1200 공식 Wiki](https://wiki.geekworm.com/X1200), [Suptronics X1200 v1.2](https://suptronics.com/Raspberrypi/Power_mgmt/x1200-v1.2.html), [DeviceMart X1200 v1.2](https://www.devicemart.co.kr/goods/view?no=15379132), [Raspberry Pi 전원 문서](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply)

배터리에는 별도 충돌이 있다. DeviceMart X1200 페이지는 상품번호 `10889448`을 추천하지만, 해당 제품은 Coms `LB200` 보호회로 내장 2000 mAh 셀이고 X1200 공식 FAQ는 보호회로 내장 셀이 방전전류를 제한하므로 사용하지 말라고 한다. 제조사는 Samsung 35E, Panasonic NCR18650B 등 고품질 **비보호** 셀을 예로 든다. 이 차이는 battery-mode 최종 시험 전에만 해소하며, 아래 RF module과 BOM 조사는 계속한다. 근거: [DeviceMart LB200](https://www.devicemart.co.kr/goods/view?no=10889448), [DeviceMart X1200의 LB200 추천 표기](https://www.devicemart.co.kr/goods/view?no=15379132), [X1200 공식 battery FAQ](https://wiki.geekworm.com/X1200)

현재 회로도 진입 조건은 다음 네 가지다. JLC 등록·재고 확인만으로 이 조건을 대신할 수 없다.

- 시험할 exact LTE/HaLow carrier의 P/N·suffix·revision·pin map·전원·connector drawing을 고정할 것
- Raspberry Pi 5 8 GB 두 대와 실제 배포 OS에서 부팅·재연결·동시 양방향 Opus·double-talk 시험을 통과할 것
- LTE는 국내 data SIM과 중앙 relay server를 거쳐, HaLow는 인터넷을 끈 local IP로 시흥 실제 시연 동선 20 m 시험을 통과할 것
- 한국용 주파수/BCF·antenna/EIRP와 적합성평가 경로를 제조사 및 시험기관이 서면으로 확인할 것

## 2. 필수 부품 / 선택 부품 / 불필요 부품

| 분류 | 부품군 | 판정 이유 |
|---|---|---|
| 조건부 필수 | 현장 검증을 통과한 LTE carrier | 중앙 relay server로 가는 전이중 주 통신 경로다. `BK-A7670E`를 포함한 후보 중 전원·USB·USIM·U.FL과 20 m 서버 경로를 통과한 exact board를 선정한다. |
| carrier 포함 또는 direct branch 필수 | LTE 벌크·고주파 디커플링, TVS/비드 | carrier가 공식 회로와 실측으로 2 A 순간전류를 감당하면 메인 PCB에 중복하지 않는다. direct branch에서만 개별 BOM으로 유지한다. |
| LTE carrier에 통합 권고 | Nano/Micro-SIM socket과 SIM ESD·필터 | socket만 별도 carrier로 떼지 않는다. exact LTE carrier가 포함한 card 크기와 case access를 고정한다. |
| carrier 포함 또는 메인 PCB 필수 | USB 2.0와 ESD/시험점 | carrier의 USB receptacle을 cable로 쓸지 baseboard connector로 직접 연결할지 exact product에 따라 정한다. |
| carrier 포함 또는 메인 PCB 필수 | PWRKEY/RESET 제어 | carrier가 자동부팅·button/header를 어떻게 노출하는지 실물로 확인하고, 필요한 신호만 메인 PCB에 연결한다. |
| 조건부 필수 | 현장 검증을 통과한 교체형 HaLow carrier와 carrier 규격 전원부 | LTE 장애 시 20 m local IP 전이중 폴백이다. `Wio-WM6108`을 포함한 exact carrier를 먼저 비교한다. carrier에 따라 3.3 V만 또는 3.3 V+5 V가 필요하므로 일반화하지 않는다. |
| 조건부 필수 | 검증된 carrier의 SPI/USB와 RESET/IRQ 등 실제 노출 신호 | 호스트 초기화와 복구에 필요하다. carrier schematic·pin map에 없는 WAKE/BUSY를 임의로 connector에 가정하지 않는다. |
| 필수 | LTE/HaLow 각각의 50 Ω RF 경로, π 매칭 풋프린트, 안테나 커넥터 | 두 독립 안테나를 실제 튜닝·시험할 수 있게 한다. |
| 필수 | Pi 접속 커넥터/하네스와 별도 LTE USB 연결 | GPIO 버스와 LTE USB를 동시에 제공해야 한다. |
| 필수 | 5 V 입력 보호, 전원·리셋·버스 시험점 | 전원 방식과 커넥터가 정해진 뒤 정확한 부품을 선정한다. |
| 필수 | 단일 연속 GND plane과 각 buck의 짧은 전류 루프 | GND를 LTE/HaLow로 쪼개면 USB·SPI·RF 귀환 경로가 악화될 수 있다. |
| 선택 | LTE STATUS/NETLIGHT 및 HaLow 상태 LED | 시험점과 소프트웨어 로그가 있으면 기능 필수품은 아니다. LED와 저항 풋프린트를 DNP로 둘 수 있다. |
| 선택 | LTE UART 로그, RF TVS | 디버그·ESD 정책에 따라 실장한다. RF TVS는 초저용량 조건을 만족해야 한다. 최신 FGH guide는 JTAG_TRST의 10 kΩ pull-down이 내부에 있다고 하므로 외부 중복 저항은 제외한다. |
| 조건부 필수 | FGH 미사용 GPIO1~9의 10 kΩ pull-down | 최신 guide의 요구다. 실제로 사용하지 않는 GPIO에만 실장하고 RESERVED pin에는 연결하지 않는다. |
| 실험 전용 | FGH100MABMD direct LGA와 전용 3.3 V 전원부 | LCSC/JLC 조달성은 좋지만 no-respin 요구에 비해 pin/strap·driver·RF·rework 위험이 크다. carrier branch가 검증되지 않았을 때 자동 복귀하지 않는다. |
| 선택 | 안테나 커넥터 직결 SMA | 기구가 확정된 경우에만 U.FL 대안이다. v0.1 배치 위험은 더 크다. |
| 불필요 | 통신 PCB의 추가 오디오 DAC/코덱/스피커 앰프/마이크 | 오디오 capture/playback, AI, Opus와 AEC는 Raspberry Pi 및 기존 오디오 경로가 맡고 통신 PCB는 IP 연결만 제공한다. |
| 불필요 | GPS/GNSS, LoRa | v0.1 기능 정의에 없다. A7670 파생 기능 표기 때문에 회로에 추가하지 않는다. |
| v0.1 불필요 / 대안 분기 | USB 허브 | FGH100M은 USB 장치가 아니므로 현재 LTE+FGH100M 조합에는 넣지 않는다. 공간 문제를 USB 허브로 해결하려면 HaLow를 MM8108 계열 USB 모듈/어댑터로 바꾸는 별도 아키텍처가 되며, LCSC/JLC 일괄 조달 목표도 다시 검증해야 한다. |
| 불필요 | NAT traversal/WebRTC/IPv6 직접 P2P용 추가 하드웨어 | LTE 전이중은 중앙 relay server를 사용하고 HaLow는 local IP를 사용하므로 전이중 기능이 이들 추가 하드웨어를 요구하지 않는다. |
| 불필요 | 단일 안테나 RF 스위치 | 두 무선의 RF 위험과 튜닝 복잡도를 늘리므로 v0.1 범위 밖이다. |

## 3. 핵심 모듈의 조달·조립 판정

### 3.1 시점성 재고·가격 스냅샷

아래 수치는 2026-09-07에 보인 페이지/검색 캐시의 스냅샷이다. 주문 가능성이나 견적을 보장하지 않으며, JLCPCB BOM 업로드 시점의 실시간 수치가 최종이다.

| MPN / LCSC | 관측 재고·가격 | 조립 생태계 판정 |
|---|---|---|
| SIMCom `A7670E-LASC` / `C46467016` | JLC 라이브 페이지 56개/주문 가능 56개, 1개 USD 7.2512, 10개 USD 7.0758 | `Extended`, SMT, Economic/Standard, 최소 1개. JLC가 조립 지원을 명시한다. |
| Quectel `FGH100MABMD` / `C23509203` | JLC 라이브 페이지 39개/주문 가능 38개, 1개 USD 13.0697, 10개 USD 12.3810 | `Extended`, SMT, Economic/Standard, MSL 3, 최소 1개. JLC가 조립 지원을 명시한다. |
| TI `TPS54308DDCR` / `C168839` | JLC 캐시 3,445개, 1개 USD 0.6171 | `Extended`, SMT 등록 확인. 5 V→3.8 V 부품값은 미확정. |
| Diodes `AP63203WU-7` / `C780769` | LCSC 캐시 약 13,568개, 1개 약 USD 1.239 | `Extended`, SMT, Economic/Standard 등록 확인. |
| KEMET `T598D337M006ATE025` / `C561882` | JLC 캐시 302개, 1개 USD 1.4364 | `Extended`, SMT, Economic/Standard, MSL 3; fixture 표시 확인. |

### 3.2 데이터시트·패키지 충돌

| 부품 | 일치하는 정보 | 충돌 또는 빈칸 | 판정 |
|---|---|---|---|
| A7670E-LASC | 24 × 24 mm, 3.4~4.2 V, LTE Cat-1, USB 2.0, B1/B3/B5/B7/B8/B20 | 제조사 계열 문서는 높이 2.3 mm, LCSC는 약 2.4 mm로 표기한다. `C46467016`의 정확한 HW revision/control drawing이 명시되지 않는다. | 모듈 후보 확인, **풋프린트·핀맵 미확정** |
| FGH100MABMD | 13 × 13 × 2.2 mm, 40-pin LGA, 3.0~3.6 V, SPI/SDIO, 850~950 MHz | 제조사 자료의 확장 온도 -40 °C와 JLC의 동작 온도 -30 °C 표기는 정의가 다를 수 있어 exact ordering-code 문서로 교차 확인해야 한다. | 모듈·JLC 조립 확인, **환경등급·국내 사용·Pi 연동 미확정** |

근거: [SIMCom A7670 제품](https://www.simcom.com/product/A7670X.html), [A7670 계열 Hardware Design V1.03](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf), [LCSC A7670E-LASC](https://www.lcsc.com/product-detail/C46467016.html), [JLCPCB A7670E-LASC](https://jlcpcb.com/partdetail/48581775-A7670ELASC/C46467016), [Quectel FGH100M 제품·공식 문서 목록](https://www.quectel.com/product/wi-fi-halow-fgh100m/), [FGH100M Specification V1.0](https://quectel.com/content/uploads/2024/03/Quectel_FGH100M_Short-Range_Module_Specification_V1.0-1.pdf), [LCSC FGH100MABMD](https://www.lcsc.com/product-detail/C23509203.html), [JLCPCB FGH100MABMD](https://jlcpcb.com/partdetail/Quectel-FGH100MABMD/C23509203)

### 3.3 교체형 HaLow carrier 후보와 no-respin 판정

아래 carrier는 LCSC/JLC 조립품이 아니라 별도 구매·수동 장착 후보다. 가격과 재고는 2026-09-07 조회 스냅샷이며 주문 시점에 달라질 수 있다.

| 후보 | 무선 IC/module·interface | 크기·전원 | 확인된 장점 | 남은 위험과 판정 |
|---|---|---|---|---|
| Seeed `Wio-WM6108` mini-PCIe, SKU `109990565` | `FGH100M-H`, SPI | 약 50 × 30 mm, mini-PCIe의 3.3 V 입력; carrier가 onboard boost로 FEM 5 V 생성 | 표준화된 교체형 기구, 공식 schematic 공개, U.FL 포함. 조회 시 USD 14.90·재고 있음 | 공식 Pi 문서는 Pi 4+OpenWrt 중심이며 US 902~928 MHz 안내다. Pi 5/목표 OS와 KR BCF 미확정. **시흥 20 m 전이중 비교 시작 후보** |
| Seeed `Wio-WM6180`, SKU `109100041` | `FGH100M-H`, SPI | 약 42 × 25 mm, 3.3 V와 5 V를 모두 요구 | 작고 공식 schematic 공개, U.FL 포함. 조회 시 USD 14.90·재고 있음 | 3.3 V만 주면 firmware/RX는 가능해도 정격 TX가 아니며, 공개 schematic의 CS/strap이 최신 일반 guide와 충돌. 별도 mezzanine connector 표준도 직접 정해야 함. **조건부** |
| Heltec `HT-HC01P`/`HC01P V2` mini-PCIe | Morse `MM6108`, SPI | 약 50.95 × 30 × 3.75 mm, 3.3 V | 교체형, pin map/BCF/firmware 자료와 863~870/902~928 variant 제공 | 판매·재고 변동, Pi 5 공식 성공 근거와 국내 적합성 미확정. variant 혼용 금지. **조건부** |
| Gateworks `GW16167` | Morse `MM8108`, USB 2.0, M.2 2230 E-key | 약 22 × 30 × 3.5 mm, 3.3 V, MMCX | SPI pin/strap을 메인 PCB에서 제거하고 교체 가능. 현재 제3자 Pi 5 OpenWrt build에서 USB branch 동작 사례가 있음 | 고가·별도 견적, LCSC/JLC 외 구매, Raspberry Pi OS는 kernel patch/build 가능성이 있으며 turnkey 아님. **SPI 시험 실패 시 하드웨어 fallback** |
| Heltec `HT-HC02` | ESP32-S3+MM6108, UART AT/transparent, STA | 약 32 × 15 × 2.7 mm, 3.3 V ≥500 mA, 1.27 mm castellated | Linux HaLow kernel driver를 Pi에서 분리할 가능성, UART 115200 8N1 | AT 1회 payload 512 B, STA-only라 별도 AP 없이 Pi 간 중계 요구를 충족하지 못할 수 있음. 교체형 socket도 별도 설계 필요. **요구사항 검증 전 비권고** |
| AliExpress `1005008708241205` | 미확정 | 미확정 | 사용자가 제시한 carrier 방식 후보 | 페이지 내용에 접근하지 못해 상품명·선택 옵션·실장 module·region·pin map·전원을 확인하지 못함. **스크린샷/판매자 문서 전 BOM 후보 아님** |

Seeed WM6108 회로도는 mini-PCIe의 45/47/49/51번을 각각 SCK/MISO/MOSI/CS로 쓰고 onboard `TPS613222`로 3.3 V에서 FEM용 5 V를 만든다. 반면 WM6180 V2/V3 schematic은 FGH pin 19 `DATA2`를 SPI_CS, pin 20 `DATA3`를 47 kΩ pull-up으로 사용한다. 최신 43-page Quectel HW guide와 Quectel forum은 pin 20 `DATA3`를 CS로 설명하므로 이 차이를 단순 오기로 처리하지 않는다. module·firmware·carrier revision 조합 차이일 수 있으며 exact carrier schematic을 회로 기준으로 삼아야 한다.

최신 Quectel guide는 SPI를 CLK pin 24, MOSI pin 23, MISO pin 25, IRQ pin 26, CS pin 20으로 정의하고 최대 50 MHz에서 DMA 사용 시 표준 처리량을 최대 25 Mbps로 설명한다. 8-byte buffer·DMA 미사용 예시는 약 2 Mbps이므로 `32.5 Mbps PHY`와 host SPI goodput을 구분한다. 평균 Opus bitrate가 낮더라도 전이중은 작은 packet의 지속적인 동시 양방향 처리, scheduling, latency·jitter와 reconnect 안정성을 요구하므로 별도 시험한다.

근거: [FGH100M 최신 HW guide 검색본](https://device.report/m/56a3a4c499c659deda8560ce09aaa9d208a2060a528f31784d25fc73f8087bda.pdf), [Quectel FGH100M-J SPI 답변](https://forums.quectel.com/t/inquiries-about-fgh100m-j/52305), [Seeed WM6180 V2 schematic](https://files.seeedstudio.com/wiki/wifi_halow/res/WI-FI_HALOW_FGH100M_EXT01_V20_SCH_PDF_240815.pdf), [Seeed WM6180 V3 schematic](https://files.seeedstudio.com/wiki/wifi_halow/res/WI-FI_HALOW_FGH100M_EXT01_V30_SCH_20241107.pdf), [Seeed WM6180 wiki](https://wiki.seeedstudio.com/getting_started_with_wifi_halow_module_for_xiao/), [Seeed WM6108 product](https://www.seeedstudio.com/Wio-WM6108-Wi-Fi-HaLow-mini-PCIe-Module-p-6394.html), [Seeed WM6108 schematic](https://files.seeedstudio.com/wiki/wifi_halow/res/Wio-WM6108_V30_SCH_20241107.pdf), [Seeed WM6108 Pi guide](https://wiki.seeedstudio.com/getting_started_with_wifi_halow_mini_pcie_module/), [Heltec HC01P V2](https://heltec.org/project/hc01p-v2/), [Heltec HC01P resources](https://resource.heltec.cn/download/HT-HC01P), [Gateworks GW16167](https://www.gateworks.com/products/wireless-options/gw16167-mm8108-802-11ah-halow-wifi-m2-card/), [Heltec HC02](https://heltec.org/project/ht-hc02/)

### 3.4 교체형 LTE carrier 후보와 USIM 분리 판정

| 후보 | 포함 기능 | 크기·전원·연결 | 장점 | 약점·판정 |
|---|---|---|---|---|
| Waveshare `A7670E Cat-1 HAT`, P/N `20049` | A7670E, 전원, SIM socket, USB, LTE U.FL, PWRKEY, LED, UART level translator | 65 × 30.5 mm, 5 V, Pi 40-pin+별도 USB cable | 공식 schematic과 Raspberry Pi/Linux 사용 안내가 있고 한 장으로 LTE 위험 대부분을 제거. 조회 가격 £22.34 | exact module suffix가 공개 page에서 분명하지 않고 오디오 회로 등 불필요 기능과 40-pin 점유·높이가 큼. HaLow carrier와 같은 평면에 놓기 어려움. **기능 검증용 1순위** |
| ANDTech `BK-A7670E` breakout | A7670E, 5→module power, Nano-SIM, USB, LTE IPEX, PWRKEY/SLEEP/UART header, LED | 37 × 37 mm, 5~10 V·5 V 권장, input 2 A 요구, 7-pin 2.54 mm | ESP32 DevKit처럼 baseboard에 꽂거나 standoff로 고정하기 쉽고, LTE+SIM 전체를 교체 가능 | exact ordering suffix와 board revision을 구매 옵션/marking으로 고정해야 하며 USB와 2.54 mm header의 동시전원 금지 조건을 확인해야 함. **시흥 LTE 전이중 비교 시작 후보** |
| `CC-MCore-A7670E-LASE` | A7670E-LASE, regulator, Micro-SIM, USB, U.FL/IPEX, UART header | 약 44.45 × 31.75 × 12.44 mm, 5~16 V, 23-pin 2.54 mm | 완전한 plug-in core board, USB ECM/RNDIS/PPP 표기 | 높고 판매처별 board revision·문서가 불명확. LASC가 아니라 LASE. **공급자 고정 전 조건부** |
| SIMCom `A7670E-LASE PCIEA` / ANDTech `A7670E-LASE-PCIE` | A7670E-LASE와 onboard low-input DC-DC, USB·USIM·UART·reset을 mini-PCIe로 노출 | 50.8 × 30 × 4.7 mm, 3.0~3.6 V·3.3 V typical, peak 2 A, mini-PCIe | SIMCom 44-page PCIEA HW guide가 있어 pin/power 근거가 가장 강하고 module 교체가 표준적 | SIM socket, ESD/filter, 300~400 µF bulk, 3.3 V/2 A source가 baseboard에 남음. LASC가 아니라 LASE이며 LCSC/JLC 등록을 확인하지 못함. **전문적이지만 custom baseboard 부담이 더 큼** |
| A7670E-LASC direct LGA `C46467016` | module만 | 24 × 24 mm, 3.8 V/2 A, USB·SIM·RF 전부 baseboard | 가장 작고 LCSC/JLC 조립 가능 | 전원/SIM/USB/RF/land pattern 위험이 모두 메인 PCB에 남음. **direct SMT 분기 선두, 근거 게이트 통과 전 보류** |

Waveshare HAT schematic에는 `SPX29302` 전원, 330 µF+100 µF×2 bulk, SIM socket과 ESD, USB, LTE antenna path, PWRKEY 회로가 포함된다. 이는 carrier가 실제로 direct-LGA 외부 회로를 흡수한다는 근거다. BK-A7670E manual도 37 × 37 mm, 5 V 권장·2 A 입력, Nano-SIM, USB, LTE IPEX와 7-pin header를 명시한다. 다만 두 carrier 모두 판매 page의 `A7670E`라는 이름만 보고 `A7670E-LASC/C46467016`과 동일하다고 간주하지 않는다.

USIM socket만 독립 daughterboard로 만드는 안은 기본 제외한다. SIMCom HW guide는 USIM ESD·주변 회로를 socket 가까이에 둘 것을 요구한다. 따라서 LTE carrier가 socket을 포함하면 그대로 사용하고, PCIEA처럼 USIM pins만 내보내는 card를 선택했을 때만 baseboard edge에 socket+ESD+22 Ω/optional filter를 한 구역으로 배치한다.

근거: [Waveshare A7670E HAT product](https://www.waveshare.com/a7670e-cat-1-hat.htm), [Waveshare A7670E HAT wiki](https://www.waveshare.com/wiki/A7670E_Cat-1_HAT), [Waveshare A7670X HAT schematic](https://files.waveshare.com/upload/d/de/A7670X_Cat-1_HAT.pdf), [ANDTech BK-A7670E product](https://www.and-global.com/list_29/735.html), [ANDTech BK-A7670 manual](https://www.and-global.com/static/upload/file/20250609/1749462636708107.pdf), [A7670E-LASE-PCIE product](https://www.and-global.com/list_23/567.html), [SIMCom A7670X PCIEA Hardware Design V1.00](https://atta.szlcsc.com/upload/public/pdf/source/20260124/FD3B28B4B9DD484F503908DA18E9063A.pdf), [SIMCom A7670 family HW Design—USIM guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf)

### 3.5 두 통신부를 합친 v0.1 구조 후보

| 구조 | LTE | HaLow | 85 × 56 mm/기구 | 판정 |
|---|---|---|---|---|
| R0 기능검증 stack | Waveshare A7670E HAT | WM6108+공식/검증 HAT 또는 USB MM8108 kit | 두 board를 같은 평면에 넣지 않고 Pi stack/별도 cable로 시험 | 회로 제작 전 기능을 가장 빨리 닫는 조합. **첫 실기 권고** |
| R1 single plug-in baseboard | 현장 합격 LTE carrier; BK-A7670E는 시작 후보 | 현장 합격 HaLow carrier; Wio-WM6108은 시작 후보 | 회전 배치한 raw rectangle은 들어갈 수 있지만 GPIO harness connector·carrier socket/standoff·SIM·USB·U.FL keepout 포함 1:1 검증 필요 | **기구 사용자 1순위**. 성능 합격 부품을 한 baseboard가 지지 |
| R2 standardized-slot baseboard | A7670E-LASE PCIEA 50.8 × 30 | M.2 2230 MM8108 22 × 30 | raw card 합계 폭 약 72.8 mm로 같은 평면 가능성이 있으나 socket·retention·40-pin이 남음 | documentation과 교체성은 좋지만 SIM/전원/custom USB routing 부담이 큼 |
| R3 dual mini-PCIe | A7670E PCIEA 50.8 × 30 | WM6108/HC01P 약 50 × 30 | 85 × 56 mm 같은 평면 불가 | mezzanine 높이를 감수할 때만. v0.1 비권고 |
| R4 direct SMT | A7670E-LASC/C46467016 | FGH100MABMD/C23509203 | 두 LGA와 주변 회로를 85 × 56 mm 한 장에 JLC 조립 | **direct SMT 목표안**. 공식 회로·국내 동작·Pi 5·JLC 주문 게이트를 모두 통과할 때만 선택 |

R0는 최종 기구가 아니라 **메인 PCB에 넣을 인터페이스를 증명하는 시험 구성**이다. R1이 한 면에서 성립하지 않으면 BK-A7670E 또는 Wio-WM6108 중 하나를 mezzanine으로 올리거나 side wing/별도 소형 보드로 빼는 구성을 2순위로 비교한다. R1/R2로 넘어갈 때는 시험에 사용한 것과 동일한 module suffix, carrier revision, firmware/BCF와 connector를 유지한다. 기능시험용 HAT에서 성공했다고 다른 소형 AliExpress carrier가 동등하다고 보지 않는다.

## 4. 근거 있는 BOM 후보

### 4.1 핵심·전원 부품

| 상태 | 제조사 P/N | LCSC | 패키지 | 역할·근거 값 | JLCPCB 조립 가능성 | 근거 |
|---|---|---|---|---|---|---|
| 조건부 핵심 | SIMCom `A7670E-LASC` | `C46467016` | SMD/LCC+LGA, 24 × 24 mm | direct SMT 분기 선두, 3.8 V nominal. 공식 전원·SIM·USB·RF 회로와 국내 SIM attach 필요 | Extended SMT, Economic/Standard 확인. 주문 시점 재고와 exact land pattern 고정은 보류 | [SIMCom](https://www.simcom.com/product/A7670X.html), [LCSC](https://www.lcsc.com/product-detail/C46467016.html), [JLC](https://jlcpcb.com/partdetail/48581775-A7670ELASC/C46467016) |
| 조건부 | TI `TPS54308DDCR` | `C168839` | SOT-23-6 | LTE 3.8 V buck 후보, 3 A 정격. 5 V→3.8 V L/C/R은 TI 계산 전 미확정 | Extended SMT 확인 | [TI 제품](https://www.ti.com/product/TPS54308), [데이터시트](https://www.ti.com/lit/ds/symlink/tps54308.pdf), [JLC](https://jlcpcb.com/partdetail/TexasInstruments-TPS54308DDCR/C168839) |
| 조건부 | KEMET `T598D337M006ATE025` | `C561882` | CASE-D-7343 | 330 µF, 6.3 V, 25 mΩ polymer tantalum. A7670의 외부 bulk 최소 300 µF 조건을 충족시키는 후보 | Extended SMT, Economic/Standard, MSL3; fixture 표시 | [LCSC/JLC](https://jlcpcb.com/partdetail/KEMET-T598D337M006ATE025/C561882), [데이터시트](https://datasheet.lcsc.com/lcsc/2006190015_KEMET-T598D337M006ATE025_C561882.pdf) |
| 조건부 핵심 | Quectel `FGH100MABMD` | `C23509203` | 40-pin LGA, SMD 13 × 13 × 2.2 mm | direct SMT 분기 선두. 한국 BCF/KC, Pi 5 SPI와 최신 reference design 확인 필요 | Extended SMT, Economic/Standard, MSL3, 확인 시점 39개. 주문 시점 재고와 생산 사용은 보류 | [Quectel](https://www.quectel.com/product/wi-fi-halow-fgh100m/), [LCSC](https://www.lcsc.com/product-detail/C23509203.html), [JLC](https://jlcpcb.com/partdetail/Quectel-FGH100MABMD/C23509203) |
| 조건부 | Diodes `AP63203WU-7` | `C780769` | TSOT-23-6 | HaLow fixed 3.3 V/2 A buck 후보 | Extended SMT, Economic/Standard 확인 | [Diodes](https://www.diodes.com/part/view/AP63203), [JLC](https://jlcpcb.com/partdetail/DiodesInc-AP63203WU7/C780769) |
| 조건부 | cjiang `FNR5040S3R9NT` | `C167962` | SMD 5 × 5 mm | AP63203 3.3 V 공식 표의 3.9 µH 후보. 3.7 A rated, 4 A saturation, 35 mΩ로 데이터시트의 ≥2.7 A·<100 mΩ 조건을 만족 | SMT Economic/Standard 등록 확인 | [JLC](https://jlcpcb.com/partdetail/179345-FNR5040S3R9NT/C167962) |
| 조건부 | Samsung `CL21A106KAYNNNE` | `C15850` | 0805 | AP63203 입력 10 µF/25 V X5R | Basic SMT 확인 | [JLC](https://jlcpcb.com/partdetail/CL21A106KAYNNNE/C15850) |
| 조건부 | CCTC `TCC0805X5R226K100FT` | `C380336` | 0805 | AP63203 출력 22 µF/10 V X5R, 2개 | Extended SMT 확인 | [JLC](https://jlcpcb.com/partdetail/CCTC-TCC0805X5R226K100FT/C380336) |
| 조건부 | Samsung `CL10B104KB8NNNC` | `C1591` | 0603 | AP63203 bootstrap 및 FGH local 100 nF 후보 | SMT 등록 확인 | [JLC](https://jlcpcb.com/partdetail/CL10B104KB8NNNC/C1591) |
| 조건부 | Samsung `CL10A105KA8NNNC` | `C5673` | 0603 | FGH local 1 µF 후보 | SMT 등록 확인 | [JLC](https://jlcpcb.com/partdetail/CL10A105KA8NNNC/C5673) |
| 조건부 | Samsung `CL21A476MQYNNNE` | `C16780` | 0805 | FGH VBAT 인접 47 µF 후보. VDD_FEM 쪽 사용·수량은 최신 reference design으로 재확인하며, 3.3 V DC-bias에서 유효용량을 확인해야 함 | Basic SMT 확인 | [JLC](https://jlcpcb.com/partdetail/17464-CL21A476MQYNNNE/C16780) |

AP63203의 3.3 V 데이터시트 표가 제시하는 조합은 `L=3.9 µH`, `Cin=10 µF`, `Cout=2 × 22 µF`, `Cboot=100 nF`다. 이는 regulator 쪽 근거이며, FGH100M의 최신 reference design과 실제 동적 부하 시험을 대신하지 않는다.

LTE의 5 V→3.8 V 변환은 아직 같은 수준으로 확정되지 않았다. SIMCom의 A7670 계열 guide는 9 V 미만 입력에서 LDO를 권장하고, 제시한 switching 예제는 `LM2596-ADJ`, 100 µH, MBR360, 330 µF 조합으로 현재 5 V 구조에 그대로 옮길 수 없다. 반면 TPS54308 datasheet는 계산식과 8 V 이상 예제를 제공하지만 exact 5 V→3.8 V BOM은 제공하지 않는다. 따라서 TPS54308은 **IC 후보만 유지**하고 TI WEBENCH/공식 계산·실기 transient 시험 전 L/C/R을 발주 BOM에 넣지 않는다.

`FGH100MHAAMD` / `C53961956`은 JLC에서 조립·재고가 확인되는 별도 `FGH100M-H` 후보지만 현재 BOM의 자동 대체품이 아니다. 이 부품은 902~928 MHz, 최대 27 dBm 계열이고 별도 `VDD_FEM` 5 V 조건이 있어 `FGH100MABMD`의 3.3 V 전원·BCF·인증 판단을 그대로 재사용할 수 없다. 한국 규제와 Quectel 지원 근거 없이 재고 편의만으로 대체하지 않는다. 근거: [Quectel FGH100M-H](https://www.quectel.com/product/wi-fi-halow-fgh100m-h/), [JLCPCB FGH100MHAAMD/C53961956](https://jlcpcb.com/partdetail/Quectel-FGH100MHAAMD/C53961956)

위 `AP63203WU-7` 이하 HaLow 3.3 V 부품들은 direct-LGA branch의 근거 있는 후보이며 carrier branch에 자동 적용하지 않는다. WM6108/HC01P mini-PCIe는 carrier의 3.3 V 입력 규격과 peak current를, WM6180은 3.3 V와 5 V 두 rail을, MM8108 M.2는 해당 card의 3.3 V 요구를 각각 다시 계산한다. carrier 자체와 socket/standoff는 JLC 조립 BOM이 아니라 별도 구매·수동 조립 BOM으로 분리한다.

### 4.2 LTE 주변 부품과 아직 고정하지 않는 값

| 상태 | 제조사 P/N / 값 | LCSC | 패키지 | 역할·선정 근거 | JLCPCB | 근거 |
|---|---|---|---|---|---|---|
| 조건부 | WILLSEMI `ESD56151W05-2/TR` | `C915918` | SOD-323 | A7670 VBAT TVS 후보. SIMCom 권고 목록의 `ESD56151W05` 계열 | Extended SMT 등록 확인, 주문 재고 재확인 | [JLC](https://jlcpcb.com/partdetail/989833-TVS_5V_145A_820us/C915918), [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |
| 선택 | Murata `BLM21PG300SN1D` | `C16903` | 0805 | VBAT 노이즈용 30 Ω@100 MHz ferrite 후보. 공식 권고 P/N 중 하나 | SMT 등록·재고 확인, 실제 전류/온도 검증 필요 | [LCSC](https://www.lcsc.com/product-detail/C16903.html), [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |
| 미확정 | 100 µF ×2 | 미선정 | 미선정 | SIMCom Figure 7의 module-near bulk 값. 별도 330 µF polymer와 중복 실장할지, 이를 대체할지는 유효용량/ESR 검토 후 결정 | 미확정 | [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |
| 확인 후보 | Samsung `CL10A105KA8NNNC`, `CL10B104KB8NNNC`, `CL10C330JB8NNNC`, `CL10C100JB8NNNC` | `C5673`, `C1591`, `C1663`, `C1634` | 0603 | SIMCom Figure 7의 1 µF, 100 nF, 33 pF, 10 pF. pF 부품은 C0G | Basic/SMT 등록 확인 | [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf), [JLC 33 pF](https://jlcpcb.com/partdetail/SamsungElectroMechanics-CL10C330JB8NNNC/C1663), [JLC 10 pF](https://jlcpcb.com/partdetail/C1634) |
| 조건부 | MUP `C7802-02` | `C20624830` | SMD Nano-SIM, 약 1.4 mm 높이 | Nano-SIM socket 후보. detect switch의 실제 pin mapping과 삽입 방향을 도면으로 재검증해야 함 | Extended SMT Economic/Standard 등록 확인 | [JLC](https://jlcpcb.com/partdetail/MUP-NanoSIM/C20624830), [도면](https://datasheet.lcsc.com/datasheet/pdf/437dfcc089a5d6c8906645d045a16bbd.pdf?productCode=C20624830) |
| 확인 후보 | ST `ESDA6V1W5` | `C48677` | SOT-323-5 | SIM ESD. SIMCom이 지명한 소자와 정확히 일치 | SMT Economic/Standard 등록 확인 | [LCSC](https://www.lcsc.com/product-detail/Diodes-ESD_STMicroelectronics_ESDA6V1W5_ESDA6V1W5_C48677.html), [JLC](https://jlcpcb.com/partdetail/STMicroelectronics-ESDA6V1W5/C48677) |
| 확인 후보 | UNI-ROYAL `0603WAF220JT5E` ×3 | `C23345` | 0603 | USIM RST/CLK/DATA 직렬 22 Ω. 값은 SIMCom 공식 guide에서 확인 | Basic SMT 확인 | [JLC](https://jlcpcb.com/partdetail/C23345), [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |
| 확인 후보, DNP | Samsung `CL10C220JB8NNNC` ×3 | `C1653` | 0603 | USIM RST/CLK/DATA 선택 실장 22 pF 필터. 기본 DNP | Basic SMT 확인 | [LCSC](https://www.lcsc.com/product-detail/C1653.html), [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |
| 확인 후보 | Samsung `CL10B104KB8NNNC` + `CL10C330JB8NNNC` | `C1591`, `C1663` | 0603 | USIM_VDD 100 nF + 33 pF. DATA는 모듈 내부 4.7 kΩ pull-up이 있어 외부 pull-up을 추가하지 않음 | Basic/SMT 확인 | [JLC 100 nF](https://jlcpcb.com/partdetail/CL10B104KB8NNNC/C1591), [JLC 33 pF](https://jlcpcb.com/partdetail/SamsungElectroMechanics-CL10C330JB8NNNC/C1663), [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |
| 확인 후보 | WILLSEMI `ESD73011N-2/TR` | `C506104` | DFN1006-2L | USB D+/D− 저용량 ESD 후보, 1 channel/0.4 pF이므로 2개 사용 | SMT Economic/Standard 등록 확인 | [LCSC](https://www.lcsc.com/product-detail/TVS_WILLSEMI-Will-Semicon-ESD73011N-2-TR_C506104.html), [JLC](https://jlcpcb.com/partdetail/WILLSEMI_Will_Semicon-ESD73011N_2TR/C506104) |
| 확인 후보 | UNI-ROYAL `0603WAF0000T5E` ×2 | `C21189` | 0603 | USB D+/D− series tuning/분리 0 Ω. USB 90 Ω ±10% differential, ESD C<1 pF | Basic SMT 확인 | [JLC](https://jlcpcb.com/partdetail/C21189), [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |
| 조건부 | JSCJ `MMBT3904 (hFE 100–300)` | `C20526` | SOT-23 | PWRKEY와 RESET의 NPN open-collector 후보, 2개 | Basic SMT 등록 확인 | [LCSC](https://www.lcsc.com/product-detail/C20526.html), [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |
| 확인 후보 | UNI-ROYAL `0603WAF4701T5E` ×2 + `0603WAF4702T5E` ×2 | `C23162`, `C25819` | 0603 | NPN base 4.7 kΩ/base-emitter 47 kΩ. PWRKEY active-low: power-on ≥50 ms, power-off ≥2.5 s. RESET emergency pulse ≥2 s, typ. 2.5 s | Basic SMT 확인 | [JLC 4.7 kΩ](https://jlcpcb.com/partdetail/0603WAF4701T5E/C23162), [JLC 47 kΩ](https://jlcpcb.com/partdetail/0603WAF4702T5E/C25819), [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |
| 조건부 확인 후보 | UNI-ROYAL `0603WAF1001T5E` + `0603WAF0000T5E` | `C21190`, `C21189` | 0603 | PWRKEY 1 kΩ series + RESET 0 Ω series. SIMCom Figure 10/13 값이며 exact A7670E-LASC revision에서 다시 대조 | Basic SMT 확인 | [JLC 1 kΩ](https://jlcpcb.com/partdetail/C21190), [JLC 0 Ω](https://jlcpcb.com/partdetail/C21189), [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |
| 선택 | PWRKEY pin ESD TVS | 미선정 | 미선정 | SIMCom은 module pin 인접 TVS를 권장하지만 큰 junction capacitance는 auto-power-on 위험이 있어 exact P/N을 임의 선정하지 않음 | 미확정/DNP 후보 | [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |
| 조건부 | HRS `U.FL-R-SMT(01)` | `C434812` | SMD U.FL | LTE 안테나 connector 후보, 50 Ω. 구형 `C88373`은 NRND 여부 때문에 우선하지 않음 | Extended SMT Economic/Standard 등록 확인 | [JLC](https://jlcpcb.com/partdetail/HRS_Hirose-U_FL_R_SMT_01/C434812) |
| 미확정 | LTE π matching: C1 DNP / R1 0 Ω / C2 DNP / R2 0 Ω | 미선정 | 0201 또는 0402, layout에서 결정 | SIMCom 권장 reserve network. RF 시험 전 임의 L/C를 넣지 않음. RF trace <20 mm 목표 | exact MPN 미선정 | [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |

`USBLC6-2SC6` 같은 약 3.5 pF급 USB 보호소자는 A7670 guide의 `<1 pF` 조건을 만족하지 않으므로 이 BOM에서 제외한다. PWRKEY와 RESET에는 100 nF를 넘는 외부 capacitor를 임의로 추가하지 않고, 두 신호를 동시에 low로 구동하지 않는다.

### 4.3 HaLow 주변 부품과 신호 조건

| 상태 | 제조사 P/N / 값 | LCSC | 패키지 | 역할·선정 근거 | JLCPCB | 근거 |
|---|---|---|---|---|---|---|
| 조건부 | `CL21A476MQYNNNE` + `CL10A105KA8NNNC` + `CL10B104KB8NNNC` | `C16780`, `C5673`, `C1591` | 0805 + 0603 + 0603 | 최신 HW guide가 VBAT pin 근처에 요구하는 47 µF + 1 µF + 100 nF 후보. VDD_FEM 쪽 수량은 최신 reference design으로 재확인 | SMT 등록 확인 | [FGH100M HW guide 검색본](https://device.report/m/56a3a4c499c659deda8560ce09aaa9d208a2060a528f31784d25fc73f8087bda.pdf) |
| 미확정 | UNI-ROYAL `0603WAF0000T5E` | `C21189` | 0603 | VBAT/VDD_FEM 분리·측정용 0 Ω 후보. 최신 reference design에서 위치와 population 재확인 | Basic SMT, 값은 확인·사용 여부 미확정 | [JLC](https://jlcpcb.com/partdetail/C21189), [FGH100M HW guide 검색본](https://device.report/m/56a3a4c499c659deda8560ce09aaa9d208a2060a528f31784d25fc73f8087bda.pdf) |
| 미확정 | UNI-ROYAL `0603WAF4702T5E` | `C25819` | 0603 | SPI DATA2 47 kΩ pull-up 후보. 최신 검색본은 pin 19를 지목하지만 Seeed carrier는 pin 19/20의 CS·47 kΩ 역할이 반대로 보여 exact module/firmware 확인 전 실장 금지 | Basic SMT, 위치 미확정 | [JLC](https://jlcpcb.com/partdetail/0603WAF4702T5E/C25819), [FGH100M HW guide 검색본](https://device.report/m/56a3a4c499c659deda8560ce09aaa9d208a2060a528f31784d25fc73f8087bda.pdf), [Seeed carrier schematic](https://files.seeedstudio.com/wiki/wifi_halow/res/WI-FI_HALOW_FGH100M_EXT01_V30_SCH_20241107.pdf) |
| 확인 후보 | UNI-ROYAL `0603WAF1002T5E` | `C25804` | 0603 | BUSY 10 kΩ pull-down. 최신 guide가 pin 10에 명시했다. power-save를 쓰면 host input으로 연결하고, 쓰지 않으면 host 연결은 생략 가능 | Basic SMT 확인 | [JLC](https://jlcpcb.com/partdetail/C25804), [FGH100M HW guide 검색본](https://device.report/m/56a3a4c499c659deda8560ce09aaa9d208a2060a528f31784d25fc73f8087bda.pdf) |
| 조건부 확인 후보 | UNI-ROYAL `0603WAF1002T5E` | `C25804` | 0603 | power-save를 쓰지 않을 때 WAKEUP_IN을 VBAT에 pull-up하는 10 kΩ. power policy 결정 후 실장 | Basic SMT 확인 | [JLC](https://jlcpcb.com/partdetail/C25804), [FGH100M HW guide 검색본](https://device.report/m/56a3a4c499c659deda8560ce09aaa9d208a2060a528f31784d25fc73f8087bda.pdf) |
| H2 조건부 확인 후보 | UNI-ROYAL `0603WAF1002T5E` ×6 | `C25804` | 0603 | SDIO CLK/CMD/DATA0..3 pull-up reserve. 최신 guide 범위는 10~100 kΩ이고 권장값은 10 kΩ다. SPI 분기 BOM에는 자동 실장하지 않는다 | Basic SMT 확인 | [JLC](https://jlcpcb.com/partdetail/C25804), [FGH100M HW guide 검색본](https://device.report/m/56a3a4c499c659deda8560ce09aaa9d208a2060a528f31784d25fc73f8087bda.pdf) |
| 조건부 확인 후보 | UNI-ROYAL `0603WAF1002T5E`, 사용하지 않는 GPIO 수량만큼 | `C25804` | 0603 | 최신 guide는 미사용 GPIO1~9를 GND로 10 kΩ pull-down하라고 한다. 실제 사용하는 pin은 제외하고 RESERVED pin에는 적용하지 않는다 | Basic SMT 확인 | [JLC](https://jlcpcb.com/partdetail/C25804), [FGH100M HW guide 검색본](https://device.report/m/56a3a4c499c659deda8560ce09aaa9d208a2060a528f31784d25fc73f8087bda.pdf) |
| 조건부 | HRS `U.FL-R-SMT(01)` | `C434812` | SMD U.FL | HaLow 안테나 connector 후보. LTE와 별도 1개 사용 | Extended SMT Economic/Standard 등록 확인 | [JLC](https://jlcpcb.com/partdetail/HRS_Hirose-U_FL_R_SMT_01/C434812) |
| 미확정 | HaLow π match: shunt DNP / series 0 Ω / shunt DNP | 미선정 | 0201 또는 0402, layout에서 결정 | 50 Ω ANT_WIFI 경로 tuning reserve. 실측 전 임의 L/C 금지 | exact MPN 미선정 | [FGH100M HW guide mirror](https://device.report/m/56a3a4c499c659deda8560ce09aaa9d208a2060a528f31784d25fc73f8087bda.pdf) |
| 선택 | RF TVS, Cpar <0.05 pF | 미선정 | 미선정 | guide의 초저용량 조건을 만족하는 소자를 찾을 때만 실장. 기본 DNP | 미확정 | [FGH100M HW guide mirror](https://device.report/m/56a3a4c499c659deda8560ce09aaa9d208a2060a528f31784d25fc73f8087bda.pdf) |

FGH100M의 `VBAT`, `VDD_FEM`, `VDDIO`는 모두 3.3 V를 쓰는 안을 권장하되 `VDDIO ≤ VBAT`를 지킨다. 최신 guide의 3.3 V I/O 한계는 `VIH ≥ 2.31 V`, `VIL ≤ 0.99 V`, `VOH ≥ 2.97 V`, `VOL ≤ 0.33 V`다. Pi 5 RP1 GPIO는 3.3 V이므로 정적 논리 레벨에는 별도 level shifter가 필요하지 않다고 판정한다. 다만 power-off back-drive, reset 중 high-Z, Pi boot pull state와 overshoot는 별도 실측한다. 최신 guide는 JTAG_TRST에 내부 10 kΩ pull-down이 있다고 명시하므로 외부 JTAG pull-down은 현재 BOM에 중복 실장하지 않는다.

### 4.4 공통 커넥터·보호·시험 부품

| 상태 | 제조사 P/N | LCSC | 패키지 | 역할 | 조립/선정 판정 | 근거 |
|---|---|---|---|---|---|---|
| M1 비채택 비교 | BOOMELE `2.54-2*20PFemale longPC104` | `C35165` | 2 × 20 PTH, 2.54 mm, body 8.3 mm, long-tail 12.3 mm | Pi 직결 stacking 비교 후보 | active cooler 때문에 통신 보드를 Pi GPIO 위에 직접 꽂지 않기로 했다. 자동 BOM 편입 금지 | [JLC](https://jlcpcb.com/partdetail/36136-2_54_220PPC104/C35165) |
| M2 필수·미확정 | GPIO ribbon/harness 양단 connector | 미선정 | 미선정 | Pi 5의 SPI/control/GND를 떨어져 있는 통신 baseboard로 연결 | 필요한 pin만 쓰는 keyed harness와 40-pin breakout 중 실물 배치·signal integrity 시험 후 결정. 출처 없는 P/N은 BOM에 넣지 않음 | — |
| P1 후보 | JST `B2B-XH-A(LF)(SN)` | `C158012` | 1 × 2 PTH, 2.5 mm, XH | X1200 남은 XH 출력과 연결할 통신 보드 5 V 입력. 3 A 정격은 직렬화한 LTE 경로 계산 1.79 A와 HaLow 경로 1.20 A보다 높다. | Extended, JLC 조립 지원. 5대는 수동 실장 우선. mating housing `XHP-2`와 terminal/cable AWG·길이는 실물 X1200 harness와 함께 확인 | [JST XH](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf), [JLC](https://jlcpcb.com/partdetail/Jst_SalesAmerica-B2B_XH_A_LF_SN/C158012) |
| P2 대안 | JST `B2P-VH(LF)(SN)` | `C160315` | 1 × 2 PTH, 3.96 mm, VH | 별도 5 V source로 바꿀 때의 10 A 정격 대안 | JLC Extended, wave soldering 등록. 5대는 수동 실장 우선. mating housing `VHR-2N`=`C157900`, AWG18~22 contact `SVH-21T-P1.1`=`C160349` | [JST VH](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf), [JLC](https://jlcpcb.com/partdetail/C160315) |
| 미확정 | fuse/eFuse 또는 resettable fuse | 미선정 | 미선정 | 5 V 과전류/단락 보호 | connector 정격, 목표 5 V 전류와 inrush 시험 후 선정 | — |
| 미확정 | reverse-current/reverse-polarity protection | 미선정 | 미선정 | 별도 전원과 Pi/USB 사이 역급전 방지 | 전원 토폴로지 결정 전 값·P/N 금지 | — |
| 미확정 | 5 V input TVS 및 bulk capacitor | 미선정 | 미선정 | 케이블 ESD/서지 및 두 buck 동적 부하 대응 | connector/cable/전원 어댑터 규격 뒤 선정 | — |
| L1/M2 조건부 | Amphenol ICC `10118193-0001LF` | `C132562` | SMD right-angle Micro-B, USB 2.0, 5P | baseboard에서 LTE USB를 종단해야 할 때의 후보 | BK-A7670E 자체 USB connector를 Pi와 직접 연결할 수 있으면 baseboard에는 불필요하다. exact carrier revision과 cable 경로 확인 전 BOM 편입 금지 | [LCSC](https://www.lcsc.com/product-detail/USB-Connectors_Amphenol_10118193-0001LF_10118193-0001LF_C132562.html), [JLC](https://jlcpcb.com/partdetail/AmphenolICC-101181930001LF/C132562) |
| 필수, P/N 불필요 | test pads | custom footprint | 1.0~1.5 mm pad 후보 | `5V_IN`, `3V8`, `3V3`, GND, PWRKEY, RESET, USB_BOOT, VBUS, D+, D−, FGH RESET/WAKE/BUSY/IRQ/버스 | ICT/수동 probe 접근성을 placement 단계에서 검증 | — |
| 선택 | status LED + resistor | 미선정 | 0603 후보 | 전원/링크 상태를 현장에서 빠르게 보기 위한 DNP 옵션 | 필수 기능이 아니며 RF/전력/면적을 우선. A7670 STATUS는 1.8 V이므로 Pi 3.3 V에 직결 금지 | [A7670 HW guide](https://files.waveshare.com/wiki/A7670E-Cat-1-GNSS-HAT/A7672X_A7670X_Series_Hardware_Design_V1.03.pdf) |

전원 입력 connector 근거: [JST XH series 공식 3 A 사양](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf), [JLCPCB B2B-XH-A / C158012](https://jlcpcb.com/partdetail/Jst_SalesAmerica-B2B_XH_A_LF_SN/C158012), [JST VH series 공식 사양](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf), [JLCPCB B2P-VH / C160315](https://jlcpcb.com/partdetail/C160315), [LCSC VHR-2N / C157900](https://www.lcsc.com/product-detail/Housings-Wire-To-Board-Wire-To-Wire_JST-VHR-2N_C157900.html), [LCSC SVH-21T-P1.1 / C160349](https://lcsc.com/product-detail/Housing-Contact_JST-SVH-21T-P1-1_C160349.html)

## 5. 레퍼런스 회로에서 확인된 전기 조건

### 5.1 A7670E-LASC

- VBAT 3.4~4.2 V, nominal 3.8 V.
- 전원은 2 A peak를 공급해야 하며 peak 때 VBAT droop는 300 mV 이내가 목표다.
- 3.8 V/330 µF 조건으로 송신 burst 시험이 제시되어 있다. 2 A를 공급할 수 있어도 외부 총 bulk는 최소 300 µF이며, 공급 능력이 부족한 경우 guide는 600 µF 이상을 제시하지만 이는 약한 regulator를 허용한다는 뜻이 아니다.
- 모듈 근처 Figure 7 값은 100 µF ×2, 1 µF, 100 nF, 33 pF, 10 pF다. MLCC의 DC-bias, polymer capacitor tolerance와 ESR을 포함한 **유효** 총용량을 검증한다.
- VBAT main trace는 guide 기준 최소 3 mm다. 실제 4-layer copper weight와 plane/via를 포함해 계산한다.
- PWRKEY는 내부 50 kΩ로 VBAT에 pull-up된 active-low다. NPN base 4.7 kΩ, base-emitter 47 kΩ 회로를 따른다.
- RESET은 비상 복구용이다. PWRKEY와 동시에 low로 만들지 않는다.
- USB D+/D−는 90 Ω ±10% differential, 0 Ω series footprint, ESD parasitic capacitance <1 pF를 지킨다. USB_BOOT는 normal boot에서 low가 되지 않게 한다.
- USIM 신호는 1.8/3.0 V다. RST/CLK/DATA 각 22 Ω, 선택 22 pF_NM, USIM_VDD 100 nF+33 pF를 사용한다. DATA의 외부 pull-up은 추가하지 않는다.
- LTE RF는 50 Ω, module-to-matching trace <20 mm를 목표로 하고 `C-shunt / 0 Ω-series / C-shunt / 0 Ω-series` reserve를 둔다. 실측 전 C는 DNP다.

### 5.2 FGH100MABMD

- VBAT 3.0~3.6 V, nominal 3.3 V. VDD_FEM과 VDDIO도 3.3 V 후보이며 `VDDIO ≤ VBAT` 조건을 지킨다.
- 최신 guide는 공급원이 최대 1.5 A를 지원하도록 요구한다. 최신 915 MHz 표의 worst typical 합은 `IVDD_FEM 120 mA + IVBAT 58 mA = 178 mA`지만, typical TX 전류로 regulator 용량을 줄이지 않는다.
- 최신 guide가 VBAT pin 근처에 명시한 값은 47 µF + 1 µF + 100 nF다. VDD_FEM 배선과 series 0 Ω를 포함한 최종 수량은 Quectel 최신 reference design 획득 전 고정하지 않는다.
- 최신 공개 검색본에서는 SPI mode의 pin 19 `DATA2`를 47 kΩ로 pull-up하고 pin 20 `DATA3`를 CS로 사용한다. 그러나 Seeed FGH100M carrier 회로는 pin 19를 CS, pin 20을 47 kΩ pull-up으로 사용한다. 이 충돌 때문에 SPI pin map과 strap은 **미확정**이며 Quectel의 exact module/firmware용 회신 없이는 회로도로 넘기지 않는다. `BUSY`는 10 kΩ pull-down, power-save를 쓰지 않을 때 `WAKEUP_IN`은 10 kΩ로 VBAT에 pull-up하는 최신 guide 조건을 후보로 둔다.
- Quectel 제품 페이지가 현재 나열하는 Linux guide V2.1과 공개 확인 가능한 released V2.0(2026-03-05)은 FGH100M 계열의 Linux 호스트 경로를 **SDIO**로 설명하고 RK3568 예제를 사용한다. 공개 Morse driver에는 `spi.c`와 `CONFIG_MORSE_SPI` 경로가 있지만, 이것만으로 Raspberry Pi 5 지원을 보증하지 않는다.
- Raspberry Pi 4 + FGH100M-H에서 firmware/BCF/DT는 로드되지만 SPI write가 `EPROTO`로 실패한 공개 미해결 사례가 있다. 대상 모듈과 Pi 세대가 정확히 같지는 않으므로 “SPI 불가”의 증거는 아니지만, Pi 5에서 EVB 통과 전 SPI를 회로도 기본값으로 확정하지 않는 근거다.
- 공개 Morse 기준 timing 후보는 WAKE high 뒤 bus 사용까지 ≥10 ms, VBAT 후 reset assertion까지 ≥50 µs, RESET low ≥1 ms, boot 약 6 ms 이내다. 최신 Quectel HW guide에서 확인되는 것은 RESET_N active-low까지이므로 이 시간값은 아직 Quectel 보증값으로 승격하지 않는다.
- 최신 guide의 VDDIO 전기 조건은 `VIH ≥ 0.7×VDDIO`, `VIL ≤ 0.3×VDDIO`, `VOH ≥ 0.9×VDDIO`, `VOL ≤ 0.1×VDDIO`다. VDDIO=3.3 V에서 각각 2.31 V, 0.99 V, 2.97 V, 0.33 V이며 Pi 5의 3.3 V GPIO와 정적 레벨은 호환된다. level shifter는 기본 BOM에서 제외하고 boot/reset/back-power 파형으로 최종 확인한다.
- ANT_WIFI는 50 Ω이고 850~950 MHz antenna, VSWR ≤2, cable loss <1 dB 후보 조건을 따른다. RF ESD를 쓰려면 Cpar <0.05 pF 조건을 만족해야 한다.

전기·Linux 경로 근거: [Quectel FGH100M 공식 문서 목록](https://www.quectel.com/product/wi-fi-halow-fgh100m/), [FGH100M 최신 HW guide 검색본](https://device.report/m/56a3a4c499c659deda8560ce09aaa9d208a2060a528f31784d25fc73f8087bda.pdf), [FGH100M Series Linux guide V2.0 공개본](https://device.report/m/76d7b8a00c4892df60cfd3ff2b18ea6417e34e954dcc95e8a03c925f8b2c7135.pdf), [Raspberry Pi RP1 peripherals](https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008370-DS-1-rp1-peripherals.pdf), [Morse Micro 공개 driver](https://github.com/MorseMicro/morse_driver), [Pi 4 SPI 초기화 미해결 사례](https://github.com/MorseMicro/morse_driver/issues/9)

## 6. 전원 레일별 전류 예산 초안

| 레일 | 부하 | 제조사 근거 | 설계 용량 | 비고 |
|---|---|---|---|---|
| 3.8 V | A7670E-LASC | 2.0 A peak, LTE TX typical 약 0.52~0.60 A | 최소 2.0 A dynamic, 3 A buck 후보 | 7.6 W peak. regulator transient/thermal과 bulk를 같이 시험 |
| 3.3 V | direct FGH100MABMD 또는 선택 carrier | direct module은 공급원 max 1.5 A 지원 요구, 915 MHz typical worst 약 0.178 A. carrier는 onboard FEM/boost에 따라 다름 | direct branch는 1.5 A source capability. carrier branch는 exact datasheet로 재산정 | WM6180은 별도 5 V도 필요하며 WM6108은 3.3 V에서 onboard boost를 사용하므로 같은 부하로 간주하지 않음 |
| 5 V common | 보호·LED·제어 | 아직 exact BOM 없음 | 0.10 A engineering allowance | 제조사 수치가 아니라 초기 예산용 가정 |

5 V 입력을 두 buck 모두 90% 효율이라고 가정한 보드 단독 계산은 다음과 같다.

```text
LTE:    3.8 V × 2.0 A / 0.90 / 5 V = 1.69 A
HaLow:  3.3 V × 1.5 A / 0.90 / 5 V = 1.10 A
common engineering allowance          = 0.10 A
합계                                    = 2.89 A
25% 설계 여유                           = 약 3.61 A @ 5 V
```

위 3.61 A는 direct FGH100MABMD branch의 임시 상한이며 P1 connector의 정상 연속전류 요구로 사용하지 않는다. carrier가 정해지면 HaLow 항은 carrier 입력 rail 기준으로 교체한다. P1의 실제 기능 요구는 한 번에 LTE 또는 HaLow 한 경로를 공급하는 것이므로, 3 A 정격 XH connector를 후보로 두고 cable drop과 순간 저전압을 실측한다. 3.61 A는 두 regulator의 source capability가 firmware 오류 등으로 겹치는 비정상 상태를 검토하거나 P2 전용입력을 선정할 때만 참고한다.

정상 운용은 두 무선 송신과 AI 처리를 직렬화한다. 이 정책을 적용한 통신 PCB 쪽 상한 후보는 LTE 송신 시 약 `1.69 A + 공통 0.10 A = 1.79 A @ 5 V`, HaLow source-capability만 따로 검증할 때 약 `1.10 A + 공통 0.10 A = 1.20 A @ 5 V`다. 이는 여전히 regulator 효율 가정이 들어간 예산이며 실측값은 아니지만, X1200 XH 공유전원을 먼저 시험할 근거로 사용한다. LTE attach/keepalive와 HaLow receive, 새 음성 입력이 겹칠 수 있으므로 software scheduler와 retry 상태는 별도로 기록한다.

### 6.1 X1200을 포함한 실제 시스템 판정

| 경로 | 현재 상태 | 전원 판단 |
|---|---|---|
| X1200 → pogo → Raspberry Pi 5 8 GB | 사용 중 | X1200 시스템 총 5 A 안에 포함된다. Pi 5 공식 권장 입력 자체가 5 V/5 A이고 실제 소비는 AI 부하·USB 주변기기에 따라 달라진다. |
| Pi USB → ESP32 | 사용 중 | Pi 5의 USB 출력 예산에 포함되고, 결국 같은 X1200 총 출력에서 공급된다. |
| X1200 XH #1 → 기존 오디오 carrier PCM/PAM | 저장소의 현재 설계 | 스피커 출력 레벨에 따라 동적 부하가 변한다. 실제 최대 볼륨 전류가 아직 시스템 합산 측정값으로 고정되지 않았다. |
| X1200 XH #2 → 새 통신 PCB | 사용자가 제안한 후보 | 물리적으로 시험 가능하지만 별도 5 A 출력이 아니다. LTE burst와 Pi AI/오디오 부하가 겹치면 저전압·재부팅 위험이 있다. |
| 별도 5 V source → 같은 통신 PCB 입력 | 공유전원 실패 시 fallback | 전원 용량과 장애 원인을 분리할 수 있다. X1200 source와 동시에 연결하지 않는다. |
| X1200 battery → Coms LB200 ×2 | 현재 사용 셀 | 배터리 적합성은 별도 위험으로 기록하되, 현재 통신 PCB의 P/N·핀맵·조립 조사를 막지 않는다. |

결론은 **통신 보드를 포고핀에 별도 배선하라는 뜻이 아니며, 같은 5 V rail을 나눠 쓰더라도 새 보드용 독립 source로 계산할 수 없다는 것**이다. P1 공유전원 가능 여부는 계산만으로 막지 않고 실제 전이중 동작을 아래처럼 재현해 판정한다.

1. X1200 어댑터 연결 상태에서 `양방향 capture + AI + Opus encode/decode + LTE server relay`를 30분 연속 수행한다.
2. LTE 장애를 강제로 만들고 같은 부하를 `HaLow local IP full-duplex`로 반복한다. LTE와 HaLow radio를 의도적으로 동시에 활성화하지 않는다.
3. ESP32와 목표 음량의 오디오는 실제 사용 상태로 유지하고, LTE keepalive/retry 또는 HaLow retry와 AI/audio 부하의 중첩을 로그로 남긴다.
4. 각 경로에서 X1200 XH와 Pi 5 V rail의 최저 전압, `vcgencmd get_throttled`, PMIC `EXT5V_V`, 무선 모듈 reset 여부를 기록한다.
5. 어댑터 상태에서 30분 반복 시험을 먼저 통과시킨다. 배터리 상태 시험은 별도 battery 적합성 확인 뒤 같은 순서로 수행하되, 그 확인은 현재 부품 조사를 막지 않는다.

LB200 두 개의 합산 용량은 병렬이라면 명목상 약 4 Ah가 될 수 있지만, 용량(Ah)은 순간 방전전류(A) 능력과 별개다. 이 문제는 배터리 운용 검증 항목으로만 남기고 다음 모듈·BOM 조사와 분리한다.

Raspberry Pi 문서상 Pi 5의 USB 주변기기 출력은 5 A급 전원 인식 시에도 총 1.6 A 한도이며, 이 예산은 fan header와 공유된다. 따라서 LTE 3.8 V 주전원을 Pi USB VBUS에서 만들지 않는다. 근거: [Raspberry Pi 5 전원/USB 한도](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply), [Raspberry Pi back-powering 주의](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#back-powering)

## 7. Raspberry Pi ↔ LTE ↔ HaLow 신호 연결 초안

### 7.1 LTE

| Raspberry Pi 쪽 | 통신 PCB | A7670 계열 candidate pin | 조건 |
|---|---|---|---|
| USB host VBUS | VBUS sense + ESD/TP | USB_VBUS pin 24 후보 | 모듈 3.8 V 전원이 아님. 별도 보드 전원 사용 시 역급전 차단 필요 |
| USB D+ | 0 Ω option + <1 pF ESD + TP | USB_DP pin 27 후보 | 90 Ω ±10% pair |
| USB D− | 0 Ω option + <1 pF ESD + TP | USB_DM pin 28 후보 | D+와 길이/귀환 경로 관리 |
| spare GPIO | 4.7 kΩ → NPN open collector | PWRKEY pin 1 후보 | active-low, Pi와 모듈 전압 직접 연결하지 않음 |
| spare GPIO | 4.7 kΩ → NPN open collector | RESET pin 16 후보 | emergency only |
| 선택 GPIO/TP | level translation 또는 TP | STATUS pin 66 후보 | 1.8 V output, Pi 3.3 V direct input 금지 |
| TP only 권고 | UART level translation 미실장 후보 | UART_LOG_TX candidate | 정확한 I/O 전압 확인 전 Pi 직결 금지 |

위 pin 번호는 A7672X/A7670X family HW Design V1.03의 124-pin 변형 후보를 따른다. `C46467016`의 exact hardware revision 확인 전 KiCad pin map으로 고정하지 않는다.

### 7.2 HaLow SPI 우선 검증안

아래 표는 **raw FGH100MABMD 최신 guide 기준의 실험 배선**이지 최종 메인 PCB 배선이 아니다. 교체형 carrier를 선택하면 carrier connector의 공식 pin map으로 표 전체를 대체한다.

| Pi 40-pin 후보 | Pi GPIO | FGH100M pin / 기능 | 추가 조건 |
|---|---|---|---|
| physical 23 | GPIO11 / SPI0 SCLK | pin 24 SDIO_CLK / SPI_CLK | 3.3 V VDDIO, bus speed는 driver 기준으로 시작 |
| physical 19 | GPIO10 / SPI0 MOSI | pin 23 SDIO_CMD / SPI_MOSI | 50 Ω ±10% single-ended routing 후보 |
| physical 21 | GPIO9 / SPI0 MISO | pin 25 SDIO_DATA0 / SPI_MISO | power-off back-drive 확인 |
| physical 24 | GPIO8 / SPI0 CE0 | pin 20 SDIO_DATA3 / SPI_CS **최신 guide 후보** | Seeed carrier는 pin 19를 CS로 써 충돌함. Quectel 회신 전 미확정 |
| physical 22 후보 | GPIO25 | pin 26 SDIO_DATA1 / SPI_IRQ | exact IRQ polarity/driver DT 확인 |
| physical 18 후보 | GPIO24 | pin 8 RESET_N | active-low |
| physical 16 후보 | GPIO23 | pin 6 WAKEUP_IN | host output |
| physical 15 후보 | GPIO22 | pin 10 BUSY | host input + 10 kΩ pull-down |
| module local | — | pin 19 SDIO_DATA2 **최신 guide 후보** | 47 kΩ pull-up 후보. Seeed carrier는 이 pin을 CS로 써 충돌함 |

GPIO22~25 제어 pin 배정은 임시다. 현재 ESP32는 Pi와 USB로 연결되어 Pi GPIO를 별도로 쓰지 않으므로 직접 충돌은 없다. X1200은 40-pin header 자체를 점유하지 않지만 pogo를 통해 Pi의 I2C pin 3/5와 주소 `0x36`을 사용하므로, SPI0 GPIO8~11과 임시 GPIO22~25는 별도 pin inventory·부팅 상태를 확인한 뒤 확정한다. 근거: [X1200 공식 Wiki](https://wiki.geekworm.com/X1200)

### 7.3 HaLow SDIO 대안

| 기능 | FGH100M pin | H2 회로 조건 |
|---|---|---|
| SDIO_CLK | 24 | 50 Ω ±10% single-ended, 10 kΩ pull-up reserve |
| SDIO_CMD | 23 | 50 Ω ±10% single-ended, 10 kΩ pull-up reserve |
| SDIO_DATA0 | 25 | 50 Ω ±10% single-ended, 10 kΩ pull-up reserve |
| SDIO_DATA1 | 26 | 50 Ω ±10% single-ended, 10 kΩ pull-up reserve |
| SDIO_DATA2 | 19 | 50 Ω ±10% single-ended, 10 kΩ pull-up reserve |
| SDIO_DATA3 | 20 | 50 Ω ±10% single-ended, 10 kΩ pull-up reserve |

Pi의 secondary SDIO pinmux, Device Tree overlay, 사용 가능한 GPIO는 Pi 모델·커널에 따라 확인해야 한다. 최신 Quectel guide의 pull-up 허용 범위는 10~100 kΩ, 권장값은 10 kΩ이며 host-side bus load는 15 pF 미만이어야 한다. 공개 Morse driver에는 SPI와 SDIO 양쪽 구현이 있지만, Quectel의 현재 Linux guide는 SDIO/RK3568 경로를 명시하므로 SDIO의 vendor 문서 근거가 더 강하다. 반면 exact Pi 5+FGH100MABMD 조합의 생산 검증 근거는 양쪽 모두 없다.

근거: [Raspberry Pi GPIO 문서](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html), [Morse driver Kconfig](https://github.com/MorseMicro/morse_driver/blob/main/Kconfig), [Morse Linux porting guide](https://www.morsemicro.com/resources/appnotes/MM_APPNOTE-24_Linux_Porting_Guide.pdf), [Pi 4 SPI 실패 사례—동일 제품 증명은 아님](https://github.com/MorseMicro/morse_driver/issues/9)

### 7.4 교체형 carrier 연결 원칙

| carrier branch | Pi와의 데이터 경로 | 메인 PCB가 제공할 것 | PCB 고정 전 증거 |
|---|---|---|---|
| WM6108/HC01P mini-PCIe SPI | Pi SPI + IRQ/RESET 후보 | exact mini-PCIe socket, 3.3 V, GND, U.FL service clearance, mounting | 구매품 pin map/revision, Pi 5 target OS cold-boot, AP/STA와 시흥 20 m 동시 양방향 Opus·double-talk |
| WM6180 board-to-board/harness SPI | Pi SPI + IRQ/RESET 후보 | exact connector/harness, 3.3 V와 5 V, GND | V2/V3 schematic과 실물 revision 일치, dual-rail sequence, CS pin 실측 |
| GW16167/MM8108 M.2 USB | Pi USB 2.0 | M.2 E-key socket 또는 검증된 USB carrier, 3.3 V, PERST/enable if required | Pi 5 target OS driver/firmware, USB enumerate/reconnect, connector mechanical drawing |
| UART AT carrier | Pi UART 또는 USB-UART | 3.3 V, UART, RESET/BOOT if exposed | 투명 모드의 동시 양방향 latency·jitter, STA/AP/relay topology가 전이중 기능 요구를 만족하는지 확인 |

Pi 5 관련 공개 근거는 아직 branch 선택을 확정할 수준이 아니다. 현재 제3자 Pi 5 OpenWrt build에서는 MM8108 USB card가 동작하지만 Seeed MM6108 SPI HAT은 bind되지 않는다고 보고하며, 같은 Pi 4+FGH100M-H 하드웨어도 OpenWrt에서는 동작하고 Debian/Ubuntu에서는 첫 SPI firmware write가 실패했다는 사례가 있다. 이는 하드웨어 carrier만 같으면 OS를 바꿔도 된다는 가정을 반박한다. [Pi 5 OpenWrt/MM8108·MM6108 상태](https://github.com/buildwithparallel/openwrt-morse-rpi5), [Pi 4 동일 하드웨어의 OS별 SPI 차이](https://community.morsemicro.com/t/mm6108-fgh100m-h-on-raspberry-pi-4-first-spi-bulk-write-cmd53-fn-2-addr-0x0-never-acked-on-debian-ubuntu-works-on-openwrt-with-identical-everything/1975), [MM8108 Pi 5 Raspberry Pi OS 논의](https://community.morsemicro.com/t/mm8108-ekh19-wi-fi-halow-usb-network-adapter-evaluation-kit-usage/1025)

## 8. 85 × 56 mm 배치 위험 분석

보드의 raw area는 약 4,760 mm²이고 두 RF 모듈 몸체는 A7670 576 mm², FGH100M 169 mm²다. 몸체 면적만 보면 들어가지만, 실제 위험은 keepout과 connector다.

| 위험 | 영향 | 완화/검증 |
|---|---|---|
| 별도 GPIO ribbon/harness connector와 cable 굴곡 | RF connector, LTE USB cable, SIM 삽입 공간과 충돌하고 긴 SPI 배선은 signal integrity를 악화할 수 있음 | keyed connector 위치·cable 길이·GND interleave를 실물 carrier와 함께 먼저 고정하고 SPI clock별 검증 |
| LTE RF trace <20 mm와 U.FL edge 배치 | module·matching·U.FL의 순서가 고정됨 | LTE zone을 한쪽 짧은 edge에 둠 |
| HaLow U.FL, matching, 3 mm rework clearance | 작은 모듈보다 실제 zone이 커짐 | LTE와 반대 edge에 배치하고 rework keepout 확보 |
| 330 µF CASE-D bulk와 두 buck inductor | 면적·높이·열·자기장 영향 | 각 모듈 전원 pin 바로 근처, RF/clock에서 분리 |
| Nano-SIM 삽입 방향 | Pi USB/Ethernet port 또는 enclosure 벽과 충돌 | card insertion envelope까지 3D 확인 |
| bottom-side 부품 | Pi 보드, standoff, 케이스와 충돌 | HAT 간격이 정해지기 전 bottom population 금지 |
| 두 외부 안테나 케이블 굴곡 | U.FL 파손·RF 손실·조립성 저하 | pigtail 최소 굴곡 반경과 strain relief 정의 |
| edge SMA 직접 실장 | 큰 edge/높이/기계 하중, Pi port 간섭 | v0.1은 U.FL + panel SMA를 우선 권고 |
| LTE burst와 두 buck switch node | HaLow 수신 감도·USB/SPI 무결성 저하 | 4-layer, 연속 GND, 짧은 hot loop, switch node copper 최소화 |
| 기존 4층 stack 위 통신 보드 추가 | X1200/Pi/active cooler/오디오 carrier와 동일 85 × 56 mm 외형이 중첩되고 높이·냉각·접근성이 악화 | 통신 PCB를 기존 carrier와 별도 층으로 둘지, 기능을 합칠지 기구 CAD에서 결정. 이번 조사에서는 합판/PCB 수정 금지 |
| 케이스 좌우 panel SMA 두 개 | 외부 돌출·너트 체결·pigtail 간섭 | LTE/HaLow를 반대 측면에 두고 사용자 조정용 홀 중심, washer·너트 envelope와 케이블 굴곡을 3D로 넘김 |
| Pi 5 active cooler와 통신 보드 | GPIO 직결/HAT stacking은 냉각·높이 간섭 때문에 비채택 | 통신 보드는 별도 고정하고 GPIO ribbon/harness 및 LTE USB cable로 연결 |
| Wio-WM6108 약 50 × 30 mm와 socket/standoff | raw 13 × 13 mm LGA보다 면적·높이는 커지지만 교체·재작업 가능. GPIO harness connector, BK-A7670E 37 × 37 mm, SIM/USB/U.FL envelope와 평면 충돌 가능 | BK-A7670E와 Wio-WM6108 실물을 먼저 확보해 1:1 출력/3D 측정. 한 baseboard의 같은 평면을 1순위로 검증하고, 실패할 때만 mezzanine 또는 side wing을 2순위로 결정 |
| WM6180 약 42 × 25 mm dual-rail carrier | 더 작지만 3.3 V+5 V, 비표준 connector/harness와 U.FL 방향을 새로 고정해야 함 | 실물 revision·connector mating drawing·pigtail 굴곡을 확인한 뒤만 footprint 작성 |
| M.2 2230 USB carrier 약 22 × 30 mm | RF card는 작지만 E-key socket, retention screw, MMCX/U.FL 변환과 USB routing 공간 필요 | full socket/keepout 높이를 계산하고 Pi 5 target OS 시험을 먼저 통과 |
| Waveshare LTE HAT 65 × 30.5 mm | 85 × 56 mm 외형 안에는 들어가지만 40-pin과 상부 면적을 크게 점유하여 mini-PCIe HaLow와 같은 평면 배치가 사실상 어려움 | 독립 stack layer/기능 시험판으로 사용. 통합 baseboard 기준품이면 전체 높이 CAD를 먼저 고정 |
| BK-A7670E 37 × 37 mm 또는 CC-MCore 44.45 × 31.75 mm | 작은 HaLow carrier와 이론상 같은 85 × 56 mm 평면에 배치 가능하지만 USB·SIM 삽입·U.FL·header keepout을 더하면 여유가 급감 | 실물 1:1 외곽/connector envelope로 배치 성립을 확인하고, board가 edge 밖으로 overhang할 수 있는지도 케이스 기준으로 결정 |
| LTE PCIEA 50.8 × 30 mm + HaLow mini-PCIe 50 × 30 mm | 두 full-size card는 85 × 56 mm 같은 평면에 나란히 들어가지 않음 | 한 장을 mezzanine으로 올리거나 HaLow를 M.2 2230/WM6180로 줄여야 함 |

현재 기구 1순위는 **시흥 20 m 전이중 시험을 통과한 LTE·HaLow carrier를 한 85 × 56 mm 통신 baseboard에 장착하는 것**이다. BK-A7670E와 Wio-WM6108의 외곽은 시작 후보의 배치 envelope로만 사용하며, 같은 평면에 들어가는지는 실물 선행검증 없이는 보장할 수 없다. 같은 평면이 성립하지 않을 때만 carrier 하나를 mezzanine으로 올리거나 side wing으로 빼는 2순위 분기로 간다. mezzanine은 평면 면적을 줄이지만 stack 높이·냉각·U.FL 작업성이 악화한다. 기존 오디오 carrier까지 포함한 stack 전체 케이스 적합성도 미확정이다. 권장 기능 구역은 LTE carrier·SIM 접근, HaLow carrier socket, 두 RF 출구, GPIO harness/USB cable, power input의 다섯 구역이다. GND plane은 나누지 않고, noisy power/RF/clock의 배치와 귀환 경로만 분리한다. 케이스 외벽 홀은 사용자가 조정할 수 있으므로 PCB 단계에서는 두 pigtail 출구와 service loop만 고정한다.

## 9. 아직 확정할 수 없는 위험 목록

| 위험 | 현재 사실 | 필요한 증거 |
|---|---|---|
| 한국 HaLow 주파수 분류 | 국내 기술기준에는 917~923.5 MHz 및 925~931 MHz USN 항목이 있으나 FGH100M/802.11ah가 어느 조건으로 시험되는지 자체 판단할 수 없음 | RRA 지정 시험기관의 시험항목·출력·LBT·대역폭 서면 판정 |
| 한국용 BCF | Quectel 공개 답변상 AAMD 기본은 EU, ABMD 기본은 AU다. 한국용 BCF는 별도 제공이 필요함 | Quectel이 제공한 KR BCF 파일명·버전·SHA-256, module ordering code, 허용 channel/BW/EIRP |
| KC/적합성평가 | LCSC 등록, FCC/CE 표기는 KC가 아니다. 공개 자료에서 두 모듈의 KC를 확인하지 못함 | 모듈 또는 완제품의 적합성평가 경로와 시험소 견적 |
| 완제품 EMC/SAR | 모듈 인증이 있어도 Pi, power, enclosure, antenna 조합은 별도 영향을 받음 | 최종 antenna gain/cable/enclosure 조건으로 pre-scan 및 본시험 |
| LTE carrier 등록 | B1/B3 지원은 한국 통신사 attach를 보장하지 않음 | exact M2M/data SIM, APN, IMEI/TAC 정책으로 각 통신사 실기 시험 |
| LTE carrier identity | Waveshare는 page에서 exact A7670 suffix가 불명확하고 BK/CC-MCore는 판매 옵션에 LASE/FASE/LASC가 섞일 수 있음 | 구매 전 exact option과 marking 사진을 받고, 실물 `ATI`, firmware, USB VID/PID, band capability를 기록 |
| LTE carrier의 동시전원 | breakout/HAT은 5 V header와 USB VBUS가 내부에서 연결되거나 사용법상 동시 입력이 금지될 수 있음 | schematic으로 power-path를 확인하고 X1200 5 V와 Pi USB VBUS의 역급전을 차단. 한 source만 연결해 load-step 시험 |
| Linux LTE | USB/RNDIS/ECM 표기는 Pi 커널에서 자동 동작을 보장하지 않음 | target OS/kernel에서 enumerate, reconnect, suspend, AT/PPP/ECM 중 실제 경로 확인 |
| LTE 5 V→3.8 V regulator | SIMCom은 9 V 미만 입력에 LDO를 권장하지만 프로젝트는 효율 때문에 buck을 우선한다. TPS54308의 공개 예제는 exact 5 V→3.8 V가 아님 | TI 공식 계산/WEBENCH와 load-step·LTE burst 시험으로 L/C/FB/thermal을 확정. 실패하면 3 A LDO 또는 다른 low-VIN buck으로 재결정 |
| Linux HaLow | Quectel의 현재 Linux guide는 SDIO/RK3568 경로이고 공개 Morse driver는 SPI도 포함하지만 exact Pi 5+FGH100MABMD 공개 검증이 없음. Pi 4+FGH100M-H SPI 초기화 실패 이슈도 미해결 | exact kernel/driver/firmware/DT로 SPI EVB cold boot 100회, reconnect, sleep/wake 시험. 실패 시 SDIO 분기로 재결정 |
| HaLow SPI pin/strap 충돌 | 최신 Quectel guide 검색본은 pin 20=CS, pin 19=47 kΩ pull-up으로 설명하지만 Seeed carrier schematic은 반대로 연결함 | Quectel에 exact `FGH100MABMD` HW/firmware 조합의 pin map과 mode-entry sequence를 서면 확인 |
| carrier가 driver 문제를 해결한다는 오해 | carrier는 LGA/RF/power/rework 위험은 낮추지만 같은 MM6108/FGH 계열의 Pi kernel driver·firmware·BCF 의존성은 남는다. Pi 5 공개 OpenWrt 사례에서는 MM8108 USB는 동작하지만 MM6108 SPI HAT은 아직 bind되지 않음 | 실제 배포 OS image를 고정하고 구매 carrier를 먼저 Pi 5에서 시험. 통과 전 메인 PCB connector 금지 |
| carrier revision·pin map | WM6180 공개 V2/V3 schematic은 최신 일반 FGH guide와 CS/strap이 반대다. AliExpress 링크 제품은 정확한 상품 identity를 확인하지 못함 | 판매자에게 exact P/N, revision, module marking, schematic, pin map, 전원, region/BCF를 받아 실물과 대조 |
| HaLow topology | HT-HC02 같은 UART AT carrier는 STA-only일 수 있어 별도 AP 없이 주변 Pi 간 중계 요구를 충족하지 못할 수 있음 | AP/STA 동시성, relay topology, link-loss recovery를 실제 펌웨어로 확인 |
| 실제 HaLow 성능 | 32.5 Mbps는 8 MHz PHY 이론값. 한국에서는 허용 channel/BW가 다를 수 있고 양방향 application 성능은 더 낮음 | 한국 BCF로 RSSI/MCS/retry와 동시 양방향 Opus의 latency·jitter·loss·double-talk을 시흥 20 m에서 측정 |
| supply continuity | 조사 시점 JLC 재고는 A7670 56개, FGH100MABMD 39개지만 실시간 변동 | 5대+BOM 손실 여유 수량을 BOM 업로드 당일 reserve하고, exact MPN이 바뀌면 재승인 |
| assembly 품질 | 두 LGA module과 bulk capacitor는 reflow, MSL, pin-1/rotation, fixture 위험이 있음 | JLC BOM/CPL review, baking 조건, stencil, X-ray/AOI 가능 여부 확인 |

한국 관련 근거: [국가법령정보센터—신고 없이 개설 가능한 무선국 기술기준](https://www.law.go.kr/admRulLsInfoP.do?admRulSeq=2100000274462), [적합성평가대상기자재 고시](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000271324&chrClsCd=010201), [전파법 제58조의2](https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1030240791), [RRA 적합성평가 FAQ](https://www.rra.go.kr/ko/notice/D_e_faq2_1.do?fa_category=compt&fa_type=e), [Quectel FGH100M BCF 답변](https://forums.quectel.com/t/fgh100m-openwrt-23-05/53987), [Morse firmware/BCF 저장소](https://github.com/MorseMicro/morse-firmware), [Quectel BCF 폴더](https://github.com/MorseMicro/morse-firmware/tree/main/bcf/quectel)

LTE 등록 참고: [KT IMEI 확인](https://shop.kt.com/m/direct/checkimei.do)

## 10. 부품 주문 전에 필요한 검증 항목

### Gate A — 문서·부품 identity

- [ ] LCSC/JLC에 실제 예약할 `C46467016`의 top marking, lot, HW revision, 2D control drawing과 SIMCom guide revision을 하나로 묶는다.
- [ ] A7670 pin count, pad geometry, pin-1, module height를 실물/공식 drawing으로 교차 확인한다.
- [ ] Quectel에서 FGH100MABMD 최신 Hardware Design, Reference Design, Linux guide, EVB schematic을 받는다.
- [x] JLC 라이브 상세 페이지에서 FGH100MABMD/C23509203의 SMT, Economic/Standard, MSL3, 현재 재고를 확인했다.
- [ ] FGH100MABMD의 공식 40-pin land pattern, stencil·reflow 조건과 JLC EasyEDA footprint를 서로 비교하고 BOM upload에서 rotation을 확인한다.
- [ ] 최신 Quectel reference design으로 VBAT/VDD_FEM의 0 Ω link와 decoupling 수량, SPI mode-entry strap을 확인한다. 검색 가능한 HW guide 수치만으로 reference design을 대체하지 않는다.
- [ ] 모든 exact MPN의 LCSC/JLC stock, price, Basic/Extended, Economic/Standard, feeder/fixture 비용을 같은 날 캡처한다.
- [ ] AliExpress `1005008708241205`의 상품명·구매 옵션·앞뒷면 사진·실장 module marking·region·connector와 판매자 schematic/pin map을 확보한다. 확인 전 특정 carrier로 간주하지 않는다.
- [ ] direct SMT 분기는 제조사 데이터시트·reference design·land pattern과 LCSC/JLC MPN·package·footprint가 하나라도 다르면 `미확정`으로 되돌린다.
- [ ] carrier 분기는 국내 판매처의 동일 revision 두 세트 재고·단가·배송일을 확인하고, 구매 실물의 PCB revision과 공개 schematic revision을 대조하며 mini-PCIe/M.2/board-to-board connector의 exact 제조사 P/N·mating height·mounting drawing을 고정한다.

### Gate B — Raspberry Pi 실기

- [x] 대상 모델을 Raspberry Pi 5 8 GB로 고정한다.
- [ ] Raspberry Pi OS image, kernel, Morse driver commit, firmware와 BCF hash를 고정한다.
- [ ] carrier 분기가 빠르게 조달 가능하면 exact carrier 두 세트를 Raspberry Pi 5의 **실제 AI 프로그램 배포 OS image**에서 먼저 cold boot하고 driver load, IP interface 생성, AP/STA를 확인한다. 이 시험은 carrier connector 채택 근거이자 같은 modem/module 계열 direct SMT의 software·망·RF 사전 근거로 사용하되, direct 회로 자체의 전원·pin·layout 검증을 대신하지 않는다.
- [ ] SPI carrier가 실패하면 메인 PCB를 설계하기 전에 USB-native MM8108 carrier를 같은 OS에서 시험한다. USB도 실패하면 UART/network bridge가 Pi-to-Pi relay 요구를 충족하는지 재평가하며, direct LGA로 자동 회귀하지 않는다.
- [ ] 20 ms Opus packet의 각 방향 latency P50/P95/P99, jitter, loss, late discard, reconnect와 30분 double-talk을 측정한다. 보조 32 KB 메시지는 별도 1000회 전달 시험으로 분리한다.
- [ ] VDDIO=3.3 V에서 RESET/WAKE/BUSY/IRQ와 bus 신호가 FGH 한계 `VIH ≥2.31 V`, `VIL ≤0.99 V`, `VOH ≥2.97 V`, `VOL ≤0.33 V`를 지키는지와 overshoot·power-off back-drive를 측정한다.
- [ ] LTE USB enumerate, modem reconnect, 중앙 relay server의 동시 uplink/downlink Opus, 보조 outbox와 전원 cycle을 target Pi 두 대에서 확인한다.

### Gate C — 전원

- [ ] TI 공식 계산 또는 WEBENCH로 5 V→3.8 V/2 A TPS54308 설계를 생성하고 L/C/FB/compensation을 검증한다.
- [ ] LTE TX burst에서 A7670 pin의 최저 VBAT, regulator switch node, inductor current/temperature를 측정하고 droop ≤300 mV를 확인한다.
- [ ] 330 µF와 MLCC의 tolerance/DC-bias/ESR를 포함한 유효용량을 계산한다.
- [ ] AP63203 3.3 V rail에서 FGH cold boot/TX/sleep-wake와 inductor/IC thermal을 측정한다.
- [ ] P1 X1200 공유전원에서 USB VBUS 역급전, brownout, XH cable/connector drop을 시험한다. P1이 실패할 때만 P2 dedicated source로 같은 시험을 반복한다.
- [ ] `capture/AI/Opus encode·decode + LTE full-duplex`와 `LTE 장애 + HaLow full-duplex`를 각각 30분 반복하고, LTE와 HaLow radio는 동시에 활성화되지 않는지 로그로 확인한다.
- [ ] 어댑터 연결 상태에서 XH 및 Pi 5 V 최저 전압, `get_throttled`, `EXT5V_V`, reset과 30분 열평형을 기록한다. battery-mode 반복은 배터리 적합성 확인 뒤 별도 수행한다.
- [ ] LB200 보호회로 셀과 X1200의 제조사 지침 충돌을 DeviceMart/Suptronics에 서면 확인한다. 해소되지 않으면 X1200이 권장한 동일 모델·동일 상태의 고품질 비보호 셀 2개로 교체한 뒤 battery-mode 시험을 시작한다.
- [ ] 배터리 교체 시 두 셀의 모델, 제조 로트, 초기 전압과 내부저항을 맞추고 극성·외관 손상·절연 상태를 확인한다. 서로 다른 셀이나 새 셀/헌 셀을 섞지 않는다.

### Gate D — RF·기구·국내 적합성

- [ ] exact Pi, standoff, enclosure, Nano-SIM 삽입, USB cable, 두 pigtail을 포함한 3D interference check를 한다.
- [ ] 선택 carrier 실물, socket, retention screw/standoff, mating height와 removal envelope를 포함한 1:1/3D interference check를 한다.
- [ ] LTE broadband antenna와 HaLow 920 MHz antenna의 datasheet, cable loss, connector mating cycle, strain relief를 고정한다.
- [ ] 두 antenna의 isolation과 enclosure 장착 후 S11/VSWR를 VNA로 측정하고 π matching을 튜닝한다.
- [ ] LTE와 HaLow panel SMA를 케이스의 반대쪽 측면에 배치하고, washer/너트 및 pigtail 굴곡 envelope를 확인한다.
- [ ] Quectel과 시험기관에서 한국용 BCF, channel/BW/output/LBT 조건과 KC 경로를 서면으로 받는다.
- [ ] 국내 LTE SIM/APN/IMEI 등록을 최소 목표 통신사에서 실기로 확인한다.
- [ ] direct SMT LTE를 선택하려면 최종 exact A7670E 계열과 동등한 modem identity·firmware·band 조건에서 국내 SIM attach를 입증하고, carrier 결과를 전용 회로로 전이할 수 있는지 문서화한다.
- [ ] direct SMT HaLow를 선택하려면 exact FGH100M용 한국 BCF·RF 조건과 Pi 5 SPI/reset/interrupt/power sequence의 성공 근거를 확보한다.

### Gate E — JLCPCB 발주 직전

- [ ] [JLCPCB component matching guide](https://jlcpcb.com/help/article/component-matching-guidelines-for-pcba-orders)에 따라 BOM MPN/LCSC/package가 일치하는지 확인한다.
- [ ] LGA pin-1/rotation, U.FL orientation, SIM insertion direction, tantalum polarity를 CPL과 3D에서 재확인한다.
- [ ] carrier connector는 실물 mating test와 continuity jig로 pin 1, keying, power pin, SPI/USB pin을 검증한다. carrier를 뺀 상태에서 전원 rail과 host GPIO가 안전한지도 확인한다.
- [ ] DNP 부품과 tuning value를 BOM/CPL에 명확히 구분한다.
- [ ] MSL3 module/capacitor의 baking·보관 조건과 fixture surcharge를 확인한다.
- [ ] 시제품 PCB/PCBA 수량은 5대로 견적한다. 5대 모두를 처음부터 완전 실장할지, 1대 선행 실장 후 나머지 4대를 진행할 수 있는지 JLC 공정·비용을 확인한다.
- [ ] carrier 분기의 JLC 실장 범위는 baseboard의 조립 가능한 SMD regulator/passive/ESD/connector로 제한한다. 별도 구매 carrier, carrier socket이 PTH이면 해당 socket, GPIO harness connector, panel SMA/pigtail, PTH 전원 connector는 수동 조립한다.
- [ ] direct SMT 분기는 A7670E/FGH LGA를 포함한 exact BOM/CPL을 JLC에 업로드해 실제 매칭·재고·rotation·assembly warning과 견적을 확인한다. 승인 전에는 주문하지 않는다.
- [ ] FGH100M이 JLC 실장 불가이면 40-pin LGA를 사용자 수동 납땜 대상으로 자동 전환하지 않는다. 부품 consign/대체 모듈/외부 SMT 조립 중 하나를 다시 결정한다.
- [ ] 5대 전량은 양산으로 간주하지 않고 power/RF bring-up lot로 관리하며, 양산 BOM은 시험 통과 후 별도로 승인한다.

## 11. 회로도 전 사용자 결정 게이트

아래 선택 전에는 최종 BOM, KiCad symbol/footprint와 schematic을 확정하지 않는다.

### 11.1 2026-09-07 사용자 입력 반영 상태

| 항목 | 반영 상태 | 현재 해석 |
|---|---|---|
| 호스트 | **고정** | Raspberry Pi 5 8 GB |
| HaLow bus | **H1 사용자 우선·기술 미승인** | SPI 우선. exact carrier와 Pi 5 target OS 실기 통과 뒤에만 승인한다. 실패하면 no-respin 관점에서 H3 USB-native를 먼저 비교하고 H2 SDIO는 별도 승인한다. |
| module 구조 | **미확정 / 두 분기 비교** | LTE와 HaLow 각각 `LCSC/JLC direct SMT`와 `국내 조달 carrier`를 동등하게 비교한다. direct SMT는 JLC 일괄조립·국내 동작·공식 회로가 닫힐 때, carrier는 국내에서 빠르게 두 세트를 받아 선행 실증할 수 있을 때 우세하다. 한 PCB 통합이 기구 1순위이며 필요하면 mezzanine 또는 side wing을 2순위로 검토한다. |
| USB hub | **기본 제외·H3에서만 재검토** | Pi 5의 남는 USB port를 먼저 쓰고, LTE와 HaLow를 둘 다 USB-native로 결정해 내부 cable을 하나로 줄일 필요가 있을 때만 powered hub branch를 검토한다. custom hub 자체가 새 실패 지점이므로 자동 추가하지 않는다. |
| 전원 | **P1 시험 시작 선택** | X1200의 남은 XH 출력을 사용한다. 전이중 통화 중 Pi/AI/audio와 활성 radio 부하는 겹치며, LTE와 HaLow radio만 상호배타적으로 운용한다. 실패 시 같은 입력 connector를 별도 5 V source로 바꾸는 P2가 fallback이다. |
| 안테나 | **A1 선택** | U.FL+pigtail+panel SMA 두 개를 케이스 반대 측면으로 뺀다. |
| Pi 연결 | **M2 사용자 선택** | Pi 5 active cooler 때문에 통신 보드를 40-pin 위에 직접 꽂지 않는다. SPI/control은 별도 GPIO ribbon/harness, LTE는 별도 USB cable로 연결한다. exact connector와 cable 길이는 실물 배치·SPI 시험 뒤 고정한다. |
| 케이스 | **사용자 조정 가능** | PCB는 Pi 외형/홀과 pigtail 출구만 지키고 panel hole 최종 수정은 사용자가 맡는다. |
| LTE 통신사 | **hardware 중립** | 특정 통신사 종속 회로는 넣지 않는다. 발주 전 최소 한 국내 data SIM으로 attach/APN/IMEI 실기를 통과한다. |
| 시제품/조립 | **5대 / 구조 미확정** | direct SMT이면 승인된 A7670E-LASC·FGH100MABMD와 주변 SMD까지 JLC 조립, carrier이면 baseboard SMD만 JLC 조립하고 RF carrier는 국내 별도 구매·수동 장착한다. |
| 배터리 | **별도 운용 검증** | 현재 Coms LB200 보호회로 셀 ×2. X1200 공식 지침과 충돌하지만 통신 BOM 조사를 막지 않고 battery-mode 시험 전에만 해소한다. |

| 코드 | 선택 | 장점 | 비용·위험 | 현재 권고 |
|---|---|---|---|---|
| H1 | HaLow SPI | Pi SPI0가 명확하고 signal 수가 적다. 기존 v0.1 방향을 유지한다. | vendor 최신 Linux guide가 SDIO 중심이고, exact Pi 5+FGH 공개 성공 근거가 없으며 Pi 4 계열 공개 실패 사례가 있다. SPI strap/IRQ/driver를 직접 입증해야 한다. | **EVB 시험을 통과할 때만 H1** |
| H2 | HaLow SDIO | Quectel 현재 Linux guide와 Morse driver 경로가 더 강하다. 처리량 여유가 크다. | 6-bit bus와 pull-up, Pi secondary SDIO pinmux/overlay·GPIO 충돌 검증이 필요하다. | H1 실패 시 사용자 승인 후 H2 |
| H3 | HaLow USB-native MM8108 carrier/dongle | SPI CS/strap과 Pi GPIO pinmux를 메인 PCB에서 제거하고 module 교체가 쉽다. | LCSC/JLC 밖 조달, 가격, Raspberry Pi OS kernel build와 KR BCF/KC는 여전히 남는다. | no-respin 우선이면 H1 실기 실패 후 **H2보다 먼저 검토** |
| L1 | LTE+USIM 통합 carrier | 3.8 V regulator, bulk, SIM, ESD, USB, RF를 검증된 board에 묶어 메인 PCB 실패 면적을 크게 줄인다. | exact module suffix·board revision·크기와 국내 재고·배송을 실물로 고정해야 함 | **carrier 분기 후보**. 현재 선두 WM-300V/EC21-KL, BK-A7670E 비교 가능 |
| L2 | LTE PCIEA card + baseboard SIM/power | 표준 52-pin socket으로 LTE module 교체가 쉽고 SIMCom PCIEA guide가 명확하다. | 3.3 V/2 A, bulk, SIM socket/ESD와 USB routing은 메인 PCB에 남고 50.8 × 30 mm를 차지 | 장기 구조 후보, v0.1은 L1보다 후순위 |
| L3 | A7670E-LASC direct LGA | 최소 면적·LCSC/JLC 일괄조립 | 한 번 제작에 power/SIM/USB/RF/footprint 위험이 모두 결합 | **direct SMT 분기 선두**. 공식 회로·JLC·국내 SIM gate 통과 시 선택 |
| S1 | SIM socket을 LTE carrier에 포함 | SIM 보호회로와 socket이 짧게 묶이고 carrier 전체 교체 가능 | SIM access 방향이 carrier 기구를 제한 | **권고** |
| S2 | 별도 SIM daughterboard | case edge에 SIM tray만 자유롭게 배치 가능 | connector·배선·ESD·접촉 고장 지점 증가 | LTE PCIEA를 택하고 접근성상 불가피할 때만 |
| P1 | X1200 XH 5 V shared | 배터리 백업과 기존 전원 구조를 유지하고 별도 어댑터를 줄인다. | 전체 5 A 공유이며 케이블 drop/brownout 실측이 필요하다. | **v0.1 시제품 사용자 선택**. LTE/HaLow/AI 고부하를 직렬화 |
| P2 | 보드 전용 5 V source | LTE burst를 Pi와 분리해 고장 분리가 쉽다. | 별도 어댑터가 필요하고 배터리 백업이 분리된다. | P1 실측 실패 시 fallback |
| A1 | U.FL + pigtail + 외부/panel SMA | PCB edge 자유도와 enclosure antenna 배치가 좋고 두 RF zone을 분리하기 쉽다. | 케이블 손실, U.FL 취급과 strain relief가 필요하다. | **v0.1 A1 권고** |
| A2 | PCB edge SMA | 케이블 부품을 줄이고 안테나 교체가 단순하다. | 85 × 56 mm edge, Pi port, 기계 하중, RF placement 제약이 크다. | enclosure가 먼저 확정된 경우만 A2 |
| M1 | HAT형 2 × 20 long-tail stacking + 별도 짧은 USB 2.0 cable | SPI/control의 층간 연결이 단순하다. | active cooler와 높이·냉각 간섭이 생긴다. | **비채택** |
| M2 | 통신 보드 별도 고정 + GPIO ribbon/harness + USB cable | active cooler를 유지하고 enclosure·antenna/SIM 배치 자유도를 확보한다. | connector·cable·조립 공정과 긴 SPI 배선의 신호 무결성 위험이 늘어난다. | **v0.1 사용자 선택** |
| M3 | Pi port에 직접 꽂는 board-edge USB + 별도 GPIO 접속 | 외부 USB cable을 줄일 수 있다. | Pi 모델/port 위치에 강하게 종속되고 edge 하중·공차가 커진다. | v0.1 비권고 |

현재 P1 전원 시작안과 M2 별도 harness 구조는 유지한다. RF 구조는 확정하지 않았으며, direct SMT 선두 `A7670E-LASC + FGH100MABMD`와 carrier 선두 `WM-300V/EC21-KL + WHM110A/WHMxx0A EVB`를 동일 기능 기준으로 비교한다. carrier 실기는 빠른 위험 제거 수단이고, direct SMT는 JLC 일괄조립과 면적의 목표안이다. LTE와 HaLow의 혼합 선택도 허용한다. 같은 평면 배치가 실패하면 mezzanine 또는 side wing을 검토하며 어느 분기도 자동 fallback으로 삼지 않는다.

## 12. 최종 정지선

현재 단계에서 발주 가능한 생산 BOM은 없다. 특히 다음은 **미확정**이므로 회로도에 값과 footprint를 고정하지 않는다.

- direct LTE 분기의 `C46467016` exact A7670 hardware revision과 공식 land pattern 대조
- direct LTE 분기의 TPS54308 5 V→3.8 V inductor, input/output capacitor, feedback resistor
- direct HaLow 분기의 FGH100M 최신 reference design에 따른 decoupling 수량과 SPI/SDIO strap
- WHM110A용 board data/firmware, KC antenna 범위와 최종기기 적합성평가 경로
- 5 V input fuse/eFuse·역전류·TVS 값과 X1200 cable 사양. P1 connector 후보는 `B2B-XH-A/C158012`
- Pi 5 GPIO breakout/ribbon/harness의 exact connector·pinout·길이·GND 배치, LTE USB cable 경로, WM-300V Mini-SIM insertion 방향
- X1200 공유전원용 cable/connector 정격과 Pi/AI/audio+활성 radio 전이중 30분 실측
- direct SMT 분기의 두 RF LGA module 주문 당일 재고·rotation·fixture와 5대 실제 견적
- RF matching L/C 값
- WM-300V의 exact PCB revision·30-pin mating connector·USB/SIM 방향, SKT 개통 조건과 5 V load-step 결과
- WHMxx0A EVB의 exact revision·외곽·KR1 board data·Pi 5 target OS 실기 결과
- AliExpress `1005008708241205`의 상품명·옵션·앞뒷면 사진·판매자 pin map

이 문서 다음 단계는 LTE와 HaLow 각각의 `direct SMT / carrier` 비교표를 완성하는 것이다. LCSC/JLC·모듈 제조사에는 direct SMT의 stock/assembly/reference design/한국 동작을, 국내 carrier 공급사에는 exact revision·두 세트 재고·배송·Pi 5 software·SIM/KC·antenna 범위를 확인한다. 그 결과로 구조 선택과 필요한 경우 시험용 두 세트의 **시험구매 결정 패킷**을 사용자에게 제시한다. 승인 전에는 socket·header·mounting hole을 KiCad에 넣거나 PCB, Gerber와 5대 주문으로 진행하지 않는다.

LB200/X1200 지침 충돌은 별도의 battery-mode 승인 항목이며, 위 회로도 전 정지선에는 포함하지 않는다.
