# LTE·로컬 통신 원 케이스 2차 재조사 — 2026-09-07

> 상태: **단일 조건부 RF 모듈 조합 선정 / 로컬 host interface 미정 / 최종 BOM·회로 확정 전 / 발주 금지**
>
> 확인 시점: 2026-09-07 KST. 재고·가격은 조회 시점 정보이며 예약 재고가 아니다.
>
> 이 문서는 1차 조사 뒤 추가된 `한국 실제 LTE 접속 사례`, `JLC 선주문·consign 약관`, `WHM110A의 SPI·USB bridge·UART 선택 가능성`을 반영한다. LTE 후보 순위와 원 케이스 판단에서는 앞선 문서보다 이 문서를 우선한다.
>
> **사용자 정정:** `SPI 우선`은 설계 확정이 아니라 조사 순서다. native SPI를 먼저 검토하되 USB 방식이 Pi 5 연결·기구·성공 가능성에 더 유리하면 변경할 수 있다.

## 1. 결론 한 장 요약

현재 한 조합만 밀어야 한다면 다음이 가장 방어 가능하다.

| 역할 | exact 부품·경로 | 선정 이유 | 현재 상태 |
|---|---|---|---|
| LTE | SIMCom `SIM7600E-H`, JLC `C5338795` + LG U+ 모뎀용 LTE 회선 | JLC 실재고·SMT, 공식 Linux USB/RNDIS, Raspberry Pi와 LG U+ USIM의 exact 국내 접속 기록이 한 모델에 겹침 | **조건부 1순위** |
| 로컬 | SJIT `WHM110A`, P/N `WSWHM110A00`, SJIT 국내 구매 후 JLC consign | exact 한국형/KC, 14 × 17.5 mm SMD, AP/STA·SPI·UART, KOR1 채널 자료가 공개됨 | **조건부 1순위** |
| Pi 5 연결 | LTE는 USB 2.0. WHM110A는 native SPI부터 조사하고 FT232H USB-SPI·USB-UART를 비교 | active cooler와 GPIO 제약, Pi 5 RP1 driver 위험, PCB 면적과 케이블 수를 비교한 뒤 선택 | **미정** |
| 안테나 | LTE MAIN 1개 + WHM110A 1개, 각각 독립 RF chain | 사용자 요구와 exact 상용 LTE HAT의 단일 LTE 안테나 실제 사용 사례에 맞음 | exact 커넥터·안테나는 미선정 |

권장 구조는 다음과 같다.

```text
Raspberry Pi 5 8 GB
├─ USB 2.0 ─ SIM7600E-H ─ LTE MAIN ─ U.FL/pigtail ─ panel SMA
│                         └─ Nano-SIM: LG U+ 모뎀용 LTE 회선
└─ WHM110A host 후보 ──── WHM110A ─ local RF ─ U.FL/pigtail ─ panel SMA
   ├─ A. native SPI0 + EIRQ                  ← 먼저 조사
   ├─ B. USB ─ FT232H ─ SPI + EIRQ          ← Pi 5 SPI 위험 우회
   └─ C. USB-UART 또는 Pi UART + RTS/CTS    ← standalone AT firmware 조건

5 V input
├─ 전용 LTE VBAT rail 3.8 V급, 2 A transient 설계
└─ 전용 WHM110A 3.3 V rail
```

이 조합은 **완전히 JLC 공개재고만 쓰는 one-stop은 아니다.** LTE는 JLC 재고품이고, WHM110A는 국내 제조사에서 확보해 JLC에 customer-supplied/consign으로 입고해야 한다. JLC가 exact 포장과 리플로 실장을 서면 수락하면 두 모듈을 한 PCB에 실장한 완성 PCBA를 받을 수 있다.

순수 JLC 공개재고 조합인 `SIM7600E-H + FGH100MABMD`는 만들기 쉽지만, FGH100MABMD의 한국 KC·KR BCF·Pi 5 SPI 근거가 닫히지 않아 시흥 학교 원 케이스로 채택하지 않는다.

## 2. 왜 LTE는 SIM7600E-H인가

### 2.1 exact 부품과 JLC 상태

| 항목 | 확인 결과 |
|---|---|
| 제조사 P/N | SIMCom `SIM7600E-H` |
| JLC/LCSC 번호 | `C5338795` |
| 공식 package | LCC, 87 pins, 30.0 × 30.0 × 2.9 mm |
| 공식 band | LTE FDD B1/B3/B5/B7/B8/B20, WCDMA B1/B5/B8, GSM 900/1800 |
| 공급 전압 | 3.4–4.2 V, typ. 3.8 V |
| host | USB, UART 등; Linux USB driver, RNDIS/ECM/NDIS 지원 |
| JLC 조립 | Extended, SMT Assembly, Economic/Standard, fixture 필요, MSL 3 |
| JLC 재고 | in stock 147, 주문 가능 146, min 1 |
| JLC 가격 | 1개 US$27.3310, 10개 US$26.6437 |

JLC 상세 페이지의 `Package` 필드는 `-`로 비어 있지만, 공식 SIMCom 자료는 87-pin LCC이고 JLC는 SMT와 EasyEDA library를 제공한다. 따라서 **JLC footprint를 공식 SIMCom land pattern과 pad-by-pad 대조하기 전에는 회로도 부품과 footprint를 확정하지 않는다.**

근거:

- [SIMCom SIM7600X-H 공식 제품·문서 목록](https://en.simcom.com/product/SIM7600X-H.html)
- [JLCPCB SIM7600E-H C5338795](https://jlcpcb.com/partdetail/SIM7600E-H/C5338795)
- [SIM7600 Series Hardware Design V1.09](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/4998/SIM7600_Series_Hardware_Design.pdf)

### 2.2 한국에서 실제로 붙은 한 사례

국내 사용자는 Raspberry Pi 4, Waveshare `SIM7600E-H 4G HAT`, LG U+ LTE USIM을 USB로 연결해 다음을 공개했다.

- USB `ttyUSB` enumeration
- `AT+CUSBPIDSWITCH=9011,1,1`로 RNDIS 전환
- APN profile 초기화와 `AT+CFUN` 재등록
- `dhclient`로 IP 할당
- LG U+ 망에서 실제 ping 성공
- 개통 때 모뎀의 IMEI를 LG U+에 직접 알려 등록

이는 통신사 인증서가 아니라 **exact 모델 국내 실사용 1건**이다. 사용자가 허용한 `한 건의 확실한 작동 근거`에는 해당하지만, Pi 4용 완성 HAT 성공이 Pi 5용 자체 PCB의 전원·USB·RF 설계를 자동 보증하지는 않는다.

현재 LG U+ 공식 `U+모바일인터넷`은 개인·기업 가입과 LTE 요금제를 안내하며, 내장형/외장형 모뎀을 이용한 M2M 전용기기용이라고 명시한다. 따라서 임의의 휴대전화 USIM 이동보다 `모뎀 IMEI 등록 + 모뎀용 회선` 경로를 쓴다.

근거:

- [국내 Raspberry Pi + SIM7600E-H + LG U+ 실제 접속 기록](https://blog.dailylime.kr/473/)
- [LG U+ 모바일인터넷 공식 안내](https://www.lguplus.com/biz/all/telecom/wireless/mobile-internet/B000000131)
- [Waveshare SIM7600E-H 4G HAT](https://www.waveshare.com/product/sim7600e-h-4g-hat.htm)

### 2.3 남는 LTE 위험

- SIMCom 공식 인증표에는 SIM7600E-H의 KC 또는 한국 통신사 인증이 표시되지 않는다. 이번 선정은 사용자의 지시에 따라 LTE KC gate를 잠시 내리고 exact 국내 attach 사례를 우선한 결과다.
- 2021년의 성공 사례이므로, 주문 전에 LG U+가 현재 `SIM7600E-H` IMEI/TAC를 모뎀용 회선으로 개통해 주는지 확인해야 한다.
- SIM7600E-H 일부 P/N에는 phase-out/EOL 공지가 있다. 현재 JLC 재고는 5대 시제품에 충분하지만 장기 양산 기본 부품으로는 부적합할 수 있다.
- 모듈은 MAIN/AUX/GNSS RF port를 가지며 diversity를 지원한다. 초기 보드는 사용자 조건대로 LTE MAIN 1개만 사용하되, exact 상용 HAT의 단일 LTE 안테나 구성과 제조사 guide를 다시 대조한다.
- 공식 hardware design의 3.8 V rail, 2 A peak, bulk/decoupling, PWRKEY/RESET, USIM, USB 보호값만 사용한다. A7670E나 EG916Q의 회로값을 복사하지 않는다.

[SIM7600E-H phase-out 공지](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6534/3781_EOL_SIM7600E-H.pdf)

## 3. 왜 로컬은 WHM110A인가

### 3.1 exact 한국형 소형 모듈

| 항목 | 확인 결과 |
|---|---|
| 제조사 | SJIT |
| 제품명 / P/N | `WHM110A` / `WSWHM110A00` |
| silicon | Newracom NRC7394 계열 |
| 크기 | 14 × 17.5 × 2.5 mm, SMD PAD |
| 지역 설정 | KOR1, 한국 USN1 low-power |
| 공개 채널 | 921.5 MHz/1 MHz/10 dBm, 922.5 MHz/1 MHz/14 dBm |
| 최대 PHY 표기 | 최대 15 Mbps. 실제 IP goodput이 아님 |
| host | SPI와 UART, AP/STA |
| 전원 | VBATT/VDD_IO 3.3 V, 데이터시트 TX 최대전류 약 252 mA |
| KC | `R-R-sJh-WHM110A`, 2023-11-28, USN1 |
| LCSC/JLC 공개재고 | 없음 |

`FGH100MABMD`보다 WHM110A가 나은 이유는 `한국 exact module + 한국 firmware/channel + KC`가 한 제조사 자료에 모이기 때문이다. LCSC 등록은 없지만, 시흥에서의 합법·기능 성공 가능성은 훨씬 높다.

근거:

- [SJIT WHM110A 공식 제품 정보](https://sjit.company/product/iot-smart_iot-wifi_modules/)
- [WHM110A 공식 데이터시트 R04](https://github.com/Support-SJI/WiFi_Halow/blob/main/WHM110A/1.DataSheet/DS_WHM110A_HaLow_KOR_Low_Power_R04_240119.pdf)
- [WHM110A 적합등록 인증서](https://github.com/Support-SJI/WiFi_Halow/blob/main/WHM110A/2.Certification/%EC%9D%B8%EC%A6%9D%EC%84%9C_WHM110A.PDF)
- [현행 신고 없이 개설 가능한 무선국 기술기준](https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2100000274462)

### 3.2 Pi 5 host interface 비교 — 아직 미정

Newracom host package는 NRC7394의 SPI, AP/STA, hostapd/wpa_supplicant를 제공하며 2026-03-27 v1.3.2에서 Linux kernel 6.9 이상 호환 수정을 추가했다. 그러나 공개 Raspberry Pi setup은 Pi 4 중심이며 Pi 5의 RP1 SPI에서 WHM110A가 성공한 exact 공개 기록은 찾지 못했다. 그래서 native SPI는 `첫 조사안`이지 `확정안`이 아니다.

현재 비교할 경로는 세 가지다.

1. `native SPI`: bridge IC가 없어 PCB 면적·부품수·전력은 가장 작다. 대신 Pi 5 RP1 SPI, Device Tree와 kernel driver가 직접 맞아야 한다.
2. `FT232H USB-SPI`: Newracom host package가 공식 지원하는 USB-SPI 경로다. Pi 5 GPIO/SPI overlay 의존을 줄이지만 FT232H, clock·USB 보호·connector와 관련 면적이 추가된다.
3. `UART standalone`: WHM110A에 SJIT용 KOR1 AT firmware를 넣을 수 있을 때 Linux Wi-Fi driver를 우회한다. TCP/UDP socket·AP/STA 운용과 실제 양방향 처리량은 vendor firmware 기준으로 확인해야 한다.

Newracom standalone SDK는 UART AT firmware, AP/STA, TCP/UDP socket을 제공한다. 단, generic NRC7394 EVK firmware/BDF를 WHM110A에 넣으면 안 되며 SJIT가 제공한 **WHM110A용 KOR1 board data/firmware**를 써야 한다.

#### USB 허브를 넣으면 무엇이 널널해지는가

- Pi 5 GPIO와 40-pin harness는 여유가 생기고 active cooler 간섭을 피하기 쉽다.
- LTE와 HaLow를 일반 USB 장치처럼 분리할 수 있어 software/재연결 구조가 단순해질 가능성이 있다.
- 그러나 WHM110A 자체에는 native USB가 없으므로 `USB 허브만` 넣어서는 연결되지 않는다. downstream에 FT232H USB-SPI 또는 USB-UART bridge가 추가로 필요하다.
- 기존 가정처럼 통신 보드에 full 2 × 20 GPIO connector를 놓는 것과 비교하면, single USB uplink로 바꿔 큰 connector와 edge clearance를 제거할 수 있어 기구적으로 더 널널해질 수 있다.
- 반대로 필요한 신호만 담은 작은 SPI harness와 비교하면 PCB 회로 면적은 더 든다. hub IC, bridge IC, clock, ESD, decoupling과 USB differential routing이 추가되기 때문이다.
- Pi 5의 USB 포트 두 개를 각각 LTE와 HaLow bridge에 직접 연결할 수 있다면 온보드 hub가 없어도 된다. 케이블 두 개와 Pi 포트 두 개를 쓰는 대신 통신 PCB는 더 단순해진다.
- 온보드 2-port hub는 Pi와 통신 보드 사이를 USB cable 하나로 만들고 싶을 때만 가치가 있다. 이는 `공간 절약 부품`보다 `배선 정리 부품`에 가깝다.

따라서 현재 조사 순서는 `native SPI → FT232H USB-SPI를 Pi USB에 직접 연결 → 한 upstream cable이 꼭 필요할 때 온보드 hub 추가`다. UART standalone은 SJIT가 exact KOR1 firmware를 제공할 때 별도 비교한다. 아직 어느 경로도 회로에 고정하지 않는다.

근거:

- [Newracom NRC7394 Linux host package](https://github.com/newracom/nrc7394_sw_pkg)
- [v1.3.2 ChangeLog — kernel 6.9+ 수정](https://github.com/newracom/nrc7394_sw_pkg/blob/master/package/ChangeLog)
- [Newracom NRC7394 standalone SDK](https://github.com/newracom/nrc7394_sdk)
- [NRC7394 AT command guide](https://github.com/newracom/nrc7394_sdk/blob/master/package/doc/UG-7394-006-AT_Command.pdf)

### 3.3 전이중과 거리 해석

- WHM110A/802.11ah radio는 같은 순간에 송신과 수신을 하는 물리 RF full-duplex가 아니다.
- AP와 STA가 airtime을 번갈아 쓰면서 양방향 IP packet을 운반하므로, 양쪽 Opus 송수신 queue를 분리하면 사용자가 동시에 말하고 듣는 **체감 전이중**을 구현할 수 있다.
- 16–20 kbit/s급 Opus 두 방향은 module의 PHY 표기보다 훨씬 작지만, 실제 jitter·loss·goodput은 firmware와 현장 시험 결과로 판단해야 한다.
- 보수적으로 10 dBm, -98 dBm 감도만 사용해도 922 MHz/20 m 자유공간 조건의 이상적 link margin은 약 50 dB다. 따라서 시흥 20 m에서는 거리 자체보다 firmware/BDF, 안테나, SPI/UART bring-up이 더 큰 실패 원인이다.
- 1–5 km는 P1 가능성 근거다. 같은 NRC7394/HaLow 계열의 1.5 km 및 3 km field 자료는 있으나, WHM110A/KOR1 exact 모듈의 5 km 보증은 없다. 제품 설명에는 `계열 기술의 확장 잠재력`으로만 쓴다.

근거: [Newracom 장거리 field 평가](https://newracom.com/blog/wifi-halow-for-long-range)

## 4. JLC가 실제로 무엇을 해 주는가

### 4.1 EC21-KL 선주문 질문의 답

`EC21KLFA-512-SKT / C6029645`를 PCBA BOM에 넣는다고 JLC가 자동으로 한 개를 빠르게 찾아와 조립해 주는 것은 아니다.

- 현재 public stock 0인 pre-order 부품이다.
- PCBA 주문 전에 부품 선주문과 선결제가 먼저다.
- JLC가 실제로 조달해 창고에 입고하고 My Parts Lib에 반영한 뒤에만 PCBA 주문에서 선택할 수 있다.
- 약관의 `18일`은 납기보증이 아니라 공급사 예상 lead time이 18일 이하면 JLC가 추가 확인 없이 구매를 계속한다는 기준이다.
- 실제 입고가 주문량보다 최대 2개 적을 수 있고, 여러 부품 중 일부 조달 실패 시 성공한 다른 부품 주문은 취소되지 않는다.
- JLC 페이지의 package `-`, wave soldering과 EC21 공식 LCC/reflow·3.8 V 자료가 충돌한다.

따라서 EC21-KL은 국내망 기준품으로는 좋지만, 5대 원샷의 빠른 JLC SMT 주력으로는 탈락한다.

근거:

- [JLC pre-order 약관](https://jlcpcb.com/help/article/pre-ordering-parts-terms-conditions)
- [JLC 자체 parts library 절차](https://jlcpcb.com/help/article/how-to-build-your-own-parts-library-in-jlcpcb)
- [JLC PCBA component matching 규정](https://jlcpcb.com/help/article/component-matching-guidelines-for-pcba-orders)
- [JLC EC21KLFA-512-SKT C6029645](https://jlcpcb.com/partdetail/Quectel-EC21KLFA_512SKT/C6029645)

### 4.2 이 조합의 실제 JLC 주문 흐름

```text
SIM7600E-H
└─ JLC public stock C5338795를 BOM에서 선택

WHM110A
└─ SJIT에서 exact P/N과 KOR1 firmware/BDF를 확보
   └─ 고객 또는 SJIT가 WHM110A를 JLC consign 주소로 발송
      └─ JLC 입고·검수·private inventory 반영 확인
         └─ PCB Gerber/BOM/CPL 업로드 후 두 모듈을 component matching에서 선택
            └─ JLC가 한 PCB에 SMT 조립
```

JLC consign 약관상 주의사항:

- loose part도 받을 수 있지만 추가 handling fee와 부품 상태 책임 제한이 있다.
- 실장 손실용 추가 수량이 필요하며 부족하면 5대 전량 제작을 보장하지 않는다.
- 해외 consign은 1–50개 부품 종류에 US$70 service fee + US$15 handling fee가 표기돼 있다. 세금·통관도 고객 책임이다.
- JLC는 consigned module의 기능을 조립 전후에 시험하지 않는다.
- 모든 부품이 창고에 들어오고 component matching에서 선택되기 전에는 생산을 진행하지 않는다.

[JLC consign 약관](https://jlcpcb.com/help/article/consignment-part-terms-conditions)

즉, 이 경로는 `JLC가 알아서 WHM110A를 구매`하는 것이 아니다. **국내에서 우리가 exact module을 확보해 JLC로 보내되, 최종 결과물은 두 RF 모듈이 실장된 PCBA로 받는 경로**다.

## 5. 85 × 56 mm 배치 위험

두 core module의 외형만 보면 한 장에 들어간다.

- SIM7600E-H: 30 × 30 mm
- WHM110A: 14 × 17.5 mm
- board envelope: 약 85 × 56 mm

하지만 면적을 결정하는 것은 모듈 외형 합계가 아니다.

- LTE 3.8 V buck과 유효 bulk capacitor
- Nano-SIM socket과 card 삽입 방향
- LTE MAIN RF와 local RF의 50 Ω routing·keepout·U.FL cable bend
- 두 antenna port 사이 격리
- Pi active cooler를 피하는 40-pin harness/USB 연결부
- 5 V input 보호, test point, reset/boot access
- SIM7600E-H fixture/rework courtyard와 WHM110A reflow courtyard

따라서 현재 판정은 `기하학적으로 한 장 배치 가능성이 높음`이지 `85 × 56 mm 확정`이 아니다. placement-only 검토에서 서로 반대쪽 board edge에 RF connector를 두고도 power/SIM/connector courtyard가 겹치지 않는지 확인해야 한다. 맞지 않을 때만 mezzanine이나 side wing을 2순위로 검토한다.

## 6. 대안 탈락 이유

| 후보 | 탈락 이유 |
|---|---|
| `EC21-KL` | 한국망 근거는 강하지만 JLC stock 0, pre-order 납기 비보장, package/조립 메타데이터 충돌 |
| `EG916Q-GL` | JLC 재고·크기·KC는 좋지만 exact 한국 통신사 attach 사례를 찾지 못함 |
| `SIM7600E` | 국내 SK7Mobile 사용 기록은 있으나 이번 재조사에서는 SIM7600E-H의 Pi+LG U+ 단계별 기록이 더 강함 |
| `A7670E-LASC` | 저렴하고 작지만 exact 국내망 attach·KC 근거가 없음 |
| `FGH100MABMD` | JLC 재고는 있으나 ABMD 기본 BCF가 AU이고 KR BCF·KC·Pi 5 SPI가 미확정 |
| `Wio-WM6108/MM610X` | 한국 KC·KR production BCF가 없거나 판매 모델의 region이 한국과 맞지 않음 |
| `WHM300A` | KR M.2 명칭은 있으나 exact 공개 데이터시트·pinout·인증서·소량 판매 근거가 없음 |
| `uHaLow` | 국내 KC·구매는 강하지만 길이 89 mm라 85 mm 적층 보드 외곽을 넘음 |

## 7. 발주 검토로 넘어가기 전 세 가지 서면 gate

### Gate A — SJIT

아래 네 항목을 exact `WSWHM110A00` 기준으로 받아야 한다.

1. 5대 PCBA와 JLC 실장 손실분을 충족할 소량 판매 가능 수량·납기·포장 형태
2. WHM110A용 최신 KOR1 board data, host firmware 및 standalone AT firmware
3. Pi 5/Raspberry Pi OS 64-bit에서 권장하는 native SPI mode/clock/EIRQ, FT232H USB-SPI와 UART/RTS/CTS 운용 절차
4. KC 범위에 포함되는 antenna P/N, 최대 gain과 connector/cable 조건

### Gate B — JLCPCB

1. 고객 제공 `WHM110A` tray/reel 또는 loose 소량을 14 × 17.5 mm SMD module로 실장 가능한지
2. 요구되는 attrition 수량, baking/MSL, X-ray, fixture와 overseas consign 총비용
3. 공식 SJIT land pattern과 CPL origin/rotation으로 실장할 수 있는지
4. `SIM7600E-H/C5338795`와 consigned WHM110A를 같은 PCBA order에서 함께 선택 가능한지

서로 다른 P/N이므로 약관의 `동일 P/N source 혼용 금지`에는 해당하지 않지만, 주문 계정에서 실제 component matching 가능 여부를 서면 확인한다.

### Gate C — LG U+

1. `SIM7600E-H`에서 읽은 15자리 IMEI/TAC로 U+모바일인터넷 또는 IoT LTE 회선 개통 가능 여부
2. 2회선 또는 5회선의 USIM, APN, CGNAT와 동시 outbound TCP/UDP 사용 가능 여부
3. 개통에 필요한 서류와 학교 시연 전 처리기간

세 gate가 모두 닫힌 뒤에만 exact footprint·전원 IC·passive BOM 후보를 확정한다.

## 8. 현재 정지선과 사용자 결정

이번 2차 재조사에서 허용되는 결론은 다음 한 문장이다.

> **5대 시흥 시연용 단일 RF 모듈 선두는 `SIM7600E-H/C5338795 direct JLC SMT + LG U+ 모뎀 회선`과 `WHM110A/WSWHM110A00 국내 조달 후 JLC consign`의 hybrid 한 장 PCB다. WHM110A host interface는 native SPI부터 조사하되 USB-SPI·UART까지 비교한 뒤 결정한다.**

아직 확정하지 않은 것:

- 5 V를 Pi와 공유할지 별도 입력으로 받을지
- WHM110A의 native SPI·FT232H USB-SPI·UART 중 host interface
- USB 사용 시 Pi USB 두 포트 직접 연결 대 온보드 2-port hub
- 선택한 interface의 mode-selection 회로와 exact passive 값
- LTE/HaLow antenna와 U.FL/SMA exact P/N
- Pi 40-pin harness와 USB physical connector 방식
- LTE buck, SIM socket, ESD, bulk capacitor 등 최종 BOM
- KiCad schematic, PCB layout, Gerber와 발주

다음 단계로 넘어가려면 사용자가 이 hybrid 조합을 `최종 검증 대상으로 승인`해야 한다. 승인은 부품 주문 승인이 아니며, 이후에도 세 vendor gate와 공식 reference design 대조를 통과하기 전에는 BOM·회로를 동결하지 않는다.
