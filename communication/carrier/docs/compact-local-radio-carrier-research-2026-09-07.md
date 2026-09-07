# 국내 조달 로컬 무선 캐리어 재조사 — 2026-09-07

> 상태: 부품 선정용 조사 결과. KiCad 수정, 회로도·PCB·Gerber 작성, 부품 주문과 5대 발주는 아직 승인하지 않는다.
>
> 조회 시점: 2026-09-07 KST. 가격·판매 페이지·JLC 재고는 조회 시점의 화면 정보이며 실제 재고 예약이나 납기 보증이 아니다.

## 한 장 결론

시흥 학교 20 m 시연과 500 m~1 km 제품 잠재력을 함께 보고, 로컬 무선을 **국내에서 별도 구매해 완성 PCB에 장착하는 캐리어 방식**으로 바꾸면 현재 1순위는 다음과 같다.

| 역할 | 1순위 | 연결 | 판단 |
|---|---|---|---|
| LTE 주 경로 | SIMCom `SIM7600E-H`, JLC/LCSC `C5338795` 직접 SMT | Raspberry Pi 5 USB 2.0 | 기존 2차 조사 결론 유지. 2026-09-07 JLC 공개 페이지에 조립용 수량 203개·US$33.0277/개가 표시되지만 주문 시 재확인 필요 |
| 로컬 폴백 | SystemBase `uHaLow` 완제품 2대 | Pi의 USB COM port, 무선 구간은 1:1 TCP/UDP | **캐리어 분기 새 1순위**. 한국 대역·KC·국내 구매·1.5 km LOS·낮은 전력이 한 제품에 겹침 |
| 로컬 예비안 | SystemBase `eHaLow/Br` 완제품 2대 | Pi Ethernet | USB 직렬 경로가 요구 처리량을 못 낼 때의 기능 예비안. 크기·12 V·가격 때문에 기구 1순위가 될 수 없음 |

권장 개념 구조는 다음과 같다.

```text
Raspberry Pi 5 A/B
├─ USB 2.0 ─ 통신 PCB의 SIM7600E-H ─ LTE MAIN 안테나 ─ 중앙 relay server
└─ 별도 USB ─ SystemBase uHaLow ─ 제조사 안테나/연장선 ─ 상대 uHaLow

uHaLow A: Soft AP + TCP/UDP endpoint
uHaLow B: Infrastructure + TCP/UDP peer
```

`uHaLow`는 일반 Linux Wi-Fi 랜카드처럼 `wlan` 인터페이스를 제공하는 제품이 아니라 **USB COM ↔ HaLow TCP/UDP 변환기**다. 따라서 무선 구간은 IP이지만 Pi 프로그램은 USB serial payload를 읽고 써야 한다. 이 변경을 받아들이면 Pi 5의 HaLow SPI driver, BCF, reset/EIRQ와 RF layout 위험을 로컬 캐리어 내부로 밀어낼 수 있다.

현재 공개 근거만으로는 5 km를 약속할 수 없다. 이 조합이 방어할 수 있는 표현은 `시흥 20 m 시연 우선, 제조사 기준 개활지 LOS 최대 1.5 km, 별도 field test로 500 m~1 km 제품 잠재력 확인`이다.

## 이번 조사 방법

후보는 다음 순서로 탈락시켰다.

1. 국내에서 완제품 또는 개발보드 형태로 2대 이상 구할 수 있는가.
2. 한국용 921.5~922.5 MHz 설정 또는 정확한 한국형 SKU가 있는가.
3. KC 번호 또는 그에 준하는 국내 운용 근거가 exact 제품에 붙어 있는가.
4. 두 단말만으로 AP/STA 또는 동등한 1:1 양방향 link를 만들 수 있는가.
5. 이론 PHY가 아니라 Opus 양방향 stream에 필요한 실제 transport가 있는가.
6. Raspberry Pi 5 active cooler와 충돌하지 않고 USB/Ethernet/harness로 떨어뜨릴 수 있는가.
7. 85 × 56 mm 적층 영역에 완전히 들어가거나, 사용자가 허용한 소폭 돌출·별도 층으로 수용 가능한가.
8. 제조사·국내 판매처가 재고, firmware, 안테나와 기술 지원 질문에 답할 수 있는가.

JLC가 이 로컬 캐리어를 실장해 줄 필요는 없다. JLC에는 PCB와 일반 SMD를 맡기고, `uHaLow`는 국내에서 별도 구매해 USB와 기구물로 결합한다.

## 후보 비교

| 후보 | 한국 운용 근거 | 직접 양단 구성 | Pi 연결 | 크기·전원 | 조달 | 판정 |
|---|---|---|---|---|---|---|
| SystemBase `uHaLow` | 921.5~922.5 MHz USN1, KC `R-R-STB-uHaLowV10` | 공식 사양에 Peer-to-Peer, Infrastructure/Soft AP, TCP Server/Client·UDP | USB 2.0 Full-Speed COM | 25.1 × 89 × 11.5 mm, USB 5 V 500 mA 정격, 실제 최대 0.4 W | 국내 복수 판매처 | **1순위** |
| SystemBase `eHaLow/Br` | 921.5~922.5 MHz USN1, 제조사 KC 표기 | 제조사 FAQ에 2대 직접 1:1 구성 명시 | 10/100 Ethernet | 75.8 × 82.6 × 28.4 mm, 12~48 V, 최대 1.44 W | 국내 판매 | **기능 예비안** |
| SmartILS `HaLow Node-E` | 921.5~922.5 MHz, KC 표기 | Node-Gateway 구조가 중심이며 Node-E 2대 직접 연결은 공개 확인 안 됨 | Ethernet | 크기 비공개, 전원 표기가 5 V와 12 V adapter로 혼재 | 견적·문의만 확인 | 보류 |
| ALFA `AHPI7292S EVK-KR` | 제조사에 exact `EVK-KR: 922 MHz` SKU 있음 | AP/STA software 계열 | Pi 40-pin SPI | 65 × 56 × 10.3 mm급 HAT | 국내 판매품은 주로 `915 MHz US`이고 품절·해외발주 | 기술 예비안, 빠른 국내 조달 탈락 |
| Newracom `NRC7394 EVK` | 공식 software에 `K1/K2` 한국 domain | AP/STA 가능 | Pi 40-pin SPI | 완성 EVK | 구매 문의 방식, exact 국내 재고·KC 미확인 | 기술 예비안 |
| Morse Micro `MM8108-RD09/RD17` | 2026-08 USB reference design 공개 | AP/STA 계열 | USB | dongle reference design | 한국 SKU·KC·국내 판매 미확인 | 차기 재조사 |
| Wio-WM6108·범용 915 MHz USB/mini-PCIe | 판매 SKU가 US/EU 중심 | 제품별 상이 | SPI/USB | 소형 가능 | 국내 페이지가 있어도 KR exact SKU 아님 | 탈락 |

### HaLow 밖까지 넓힌 결과

- 일반 2.4/5 GHz 장거리 bridge는 수 km 공식 제품이 있지만 `TP-Link EAP215-Bridge KIT`처럼 안테나와 enclosure가 공유기급이라 SAFIRA 적층 구조에서 탈락한다.
- LoRa, 단순 Sub-GHz FSK와 Wi-SUN carrier는 거리는 길지만 연속 양방향 Opus를 뒷받침할 공개 goodput·latency·Linux IP 경로가 부족하다.
- DECT NR+는 양방향 음성 잠재력은 있으나 한국 Band 4 양산 carrier, KC와 국내 즉시 조달 조합을 찾지 못했다.
- 따라서 `HaLow가 필수`라서가 아니라, **한국형 compact carrier·수백 m 이상 거리·양방향 data transport가 동시에 겹치는 후보가 현재 HaLow 제품군뿐**이라 `uHaLow`가 남았다.

## 1순위: SystemBase `uHaLow`

### exact 제품과 공식 성능

| 항목 | 확인값 | 의미 |
|---|---|---|
| 제조사 / 모델 | SystemBase `uHaLow` | 한국 제조사의 완성 converter |
| host | USB 2.0 Full-Speed, USB COM port | Pi GPIO·SPI 불필요 |
| 무선 | IEEE 802.11ah, 921.5~922.5 MHz USN1 | 한국형 주파수 제품 |
| topology | Peer-to-Peer, 1:1 Infrastructure/Soft AP | 양단에 같은 제품 2대 배치 가능성이 높음 |
| protocol | TCP Server/Client, UDP | 양방향 byte transport 구성 가능 |
| 무선 속도 | 최대 1.5 Mbps | 제품 최대치이며 실제 application goodput 아님 |
| 거리 | 최대 1.5 km LOS | 장애물 없는 조건. 학교 실내 또는 5 km 보증이 아님 |
| 보안 | WPA2-PSK | 시연용 1:1 link 보안 |
| 안테나 | 800~960 MHz, 평균 2.5 dBi RP-SMA dipole 제공 | 임의 고이득 안테나로 교체하기 전에 KC 범위 확인 필요 |
| 전원 | USB VBUS 5 V, 500 mA port rating | PCB 전원 rail보다 Pi USB port 부하로 보는 것이 우선 |
| 소비전력 | 최대 0.4 W, 동작 0.285 W, 대기 0.23 W | 최대 소비 기준 약 80 mA@5 V이지만 connector budget은 500 mA를 유지 |
| 외형 | 25.1 × 89 × 11.5 mm | 85 mm board보다 길이 4 mm 초과; 측면 또는 상부 bracket 필요 |
| 인증 | KC 표기, 국내 판매처 exact 번호 `R-R-STB-uHaLowV10` | `LCSC 등록`과 다른 한국 운용 근거 |

근거:

- [SystemBase uHaLow 공식 제품 페이지](https://sysbas.com/usb-to-halow/?idx=12)
- [SystemBase 일본 법인 상세 사양](https://www.sysbas.jp/jpn/products/product_detail.html?f_ref=44&f_uid=142)
- [SystemBase 제품별 전원·소비전력 FAQ](https://sysbas.com/faq/?bmode=view&idx=172258766)
- [BuyKorea의 SystemBase uHaLow 상세](https://buykorea.org/ec/prd/selectGoodsDetail.do?goodsSn=3694049)
- [국내 판매처의 exact KC 번호](https://esysmall.com/goods/goods_view.php?goodsNo=1000008977)

### 전이중 요구 해석

Wi-Fi HaLow radio가 같은 채널에서 같은 순간에 송신과 수신을 수행하는 물리 RF full-duplex라는 뜻은 아니다. SAFIRA가 요구하는 것은 A와 B가 동시에 말할 때 양방향 Opus packet 흐름이 계속 유지되는 **application-level full-duplex**다.

`uHaLow`의 TCP connection과 USB serial은 구조상 양방향 data path를 만들 수 있고, 공식 사양에는 TCP Server/Client와 UDP가 있다. 예상 음성 부하는 20 ms packet 기준 양방향 합계 약 0.1 Mbps 안팎으로 1.5 Mbps 표기보다 작다. 그러나 제조사는 `동시 양방향 지속 goodput`, serial packetization, buffer와 latency를 공개하지 않았다.

따라서 현재 판정은 다음과 같다.

- `단방향 센서 전용이라 탈락`시킬 근거는 없다.
- `전이중 Opus가 이미 증명됨`이라고 말할 근거도 없다.
- 구매 전 제조사의 서면 답변을 받고, PCB와 무관하게 두 Pi에 USB로 직접 연결해 양방향 stream을 먼저 측정할 수 있다.

### Raspberry Pi 5 사용성

SystemBase는 ARM PC 관련 FAQ에서 Linux에는 USB-to-serial driver가 kernel에 포함되어 바로 사용할 수 있다고 설명한다. 이는 Pi 5에서 exact `uHaLow` VID/PID를 시험한 문서는 아니므로 다음처럼 구분한다.

| 항목 | 상태 |
|---|---|
| Linux USB serial 일반 지원 | 제조사 공개 근거 있음 |
| Pi 5 8 GB + Raspberry Pi OS 64-bit exact 인식 | 미확정, VID/PID와 `/dev/tty*` 확인 필요 |
| 설정 유틸리티 | `HaLowConfig`와 `TestView`는 Windows용으로 공개됨 |
| 배포 방식 | Windows에서 두 unit을 설정한 뒤 Pi에서는 serial data만 운용하는 경로가 가장 안전 |

[SystemBase ARM/Linux USB-to-serial FAQ](https://sysbas.com/faq/?bmode=view&idx=173015720)

### 국내 구매 가능성

| 판매처 | 2026-09-07 표시 | 재고 판정 |
|---|---|---|
| 이시스몰 | 165,000원, 수량 선택·바로 구매 활성, 평균 배송 3일·배송 가능일 2일 표기 | **주문 UI는 활성**, 실제 2~5개 보유 수량은 비공개 |
| 컴퓨존 | 144,500원 표시, 구매 버튼 활성 | 거래처 발송 문구. 실제 즉시 출고 수량은 비공개 |
| EXATEK | 165,000원, 국내 택배 3~7일 | 수량 UI는 있으나 실제 재고 수량 비공개 |
| SystemBase 공식몰 | 165,000원 | exact 상세 페이지에는 `SOLD OUT` 표시 |
| RFtown | 165,000원 | `SOLD OUT` 표시 |

근거:

- [이시스몰 uHaLow](https://esysmall.com/goods/goods_view.php?goodsNo=1000008977)
- [컴퓨존 uHaLow](https://www.compuzone.co.kr/product/product_detail.htm?ProductNo=1188978)
- [EXATEK uHaLow](https://exatek.co.kr/product/systembaseuhalow-usbcom-port-to-wifi-halow/2749/)
- [SystemBase 공식몰 uHaLow](https://sysbasmall.com/product/detail.html?product_no=479)
- [RFtown uHaLow](https://rftown.com/product/systembase-%EC%8B%9C%EC%8A%A4%ED%85%9C%EB%B2%A0%EC%9D%B4%EC%8A%A4-uhalow-usb-to-wifi-halow-%EC%BB%A8%EB%B2%84%ED%84%B0/14182/)

양단 시연의 최소 수량은 2개다. 고장·배송 편차용 spare를 포함하면 3개가 안전하지만, 5대 PCB 전부에 즉시 하나씩 구매할 필요는 없다. 표시 가격 기준 장비비는 2개 약 289,000~330,000원, 3개 약 433,500~495,000원이며 배송·연장선은 별도다.

### 판매 정보 충돌

이시스몰 짧은 설명에는 `DC 5~12 V, 1 A와 5 V adapter`가 적혀 있지만, SystemBase 공식 사양과 같은 판매 페이지의 제품명은 `USB 5 V 500 mA`다. 캐리어 전원 설계에는 제조사 공식 `USB VBUS 5 V, 500 mA`만 사용하고 12 V 입력은 **오류 가능성이 있어 미확정**으로 남긴다.

## 거리 판단

### 20 m 시흥 학교

exact 학교 동선의 벽, 계단, 인체 차폐와 안테나 방향을 알 수 없으므로 `무조건 된다`고 보증할 수는 없다. 다만 exact 한국 대역·제조사 안테나·공식 1.5 km LOS 제품이고, 별도 2026년 dongle급 HaLow field study에서도 NLOS 경계가 약 120 m로 관측되었다. 따라서 20 m에서는 RF 거리보다 USB serial integration, 설정, antenna 배치가 더 큰 위험이다.

이 field study는 `uHaLow` exact 제품 시험이 아니며 보조 근거로만 사용한다.

[2026 Wi-Fi HaLow dongle field characterization](https://arxiv.org/abs/2605.17349)

### 500 m~1 km 제품 잠재력

- SystemBase의 exact 제품 공식 한계는 개활지 LOS 최대 1.5 km다.
- 국내 922.5 MHz NRC7292 EVK 실증은 도심 300/450/500 m에서 대부분 통신에 성공했고, 500 m에서 측정된 UDP throughput은 안테나 위치에 따라 약 0.24~1.05 Mbps였다.
- 이 국내 논문도 exact `uHaLow` 내부 radio와 동일하다는 증거는 아니므로, HaLow 기술·한국 대역의 거리 잠재력 보조자료로만 쓴다.
- 5 km는 이 후보의 공식 또는 실증 근거가 아니다. repeater·높은 안테나·지향성 안테나로 늘릴 수 있다는 가정은 v0.1 제품 사양에 넣지 않는다.

[국내 IEEE 802.11ah 922.5 MHz 300~500 m 실증](https://journal-home.s3.ap-northeast-2.amazonaws.com/site/2020kics/presentation/0449.pdf)

## 85 × 56 mm와 안테나 배치

`uHaLow` 외형 25.1 × 89 mm는 85 × 56 mm에 완전히 갇히지 않는다. 그러나 길이 초과는 4 mm이고, 사용자는 case hole과 side protrusion을 조정할 수 있다고 했다. 그래서 기구적으로는 다음 순서가 합리적이다.

1. 통신 PCB 위의 긴 변을 따라 `uHaLow`를 평행 배치하고 끝단을 약 4 mm 돌출한다.
2. carrier를 납땜하지 않고 clip/bracket과 짧은 USB extension으로 고정해 교체 가능하게 한다.
3. 공식몰이 판매하는 20 cm RP-SMA male-to-female 연장선을 사용해 로컬 안테나를 case 한쪽 면으로 옮긴다.
4. LTE U.FL-to-panel-SMA는 반대쪽 면으로 빼 두 antenna와 cable을 물리적으로 분리한다.

아직 제품의 exact 3D STEP, screw hole과 USB plug keepout을 확보하지 않았으므로 bracket과 hole 위치를 그리면 안 된다. `89 mm라 탈락`하던 과거 판정은 사용자가 소폭 돌출과 별도 층을 허용한 현재 carrier 조건에서는 더 이상 유효하지 않다.

## USB hub 판단

`uHaLow`를 쓰면 HaLow SPI는 사라지고 LTE와 로컬이 모두 USB 장치가 된다. 선택지는 두 가지다.

| 연결 | 장점 | 단점 | 현재 권고 |
|---|---|---|---|
| Pi USB 2포트에 LTE와 uHaLow를 각각 연결 | custom hub 회로가 없어 첫 PCB 위험이 가장 낮음 | 케이블 2개, Pi port 2개 사용 | **v0.1 우선** |
| PCB에 2-port USB hub를 실장하고 Pi에는 cable 1개 | 배선과 외형 정리가 쉬움 | hub IC·clock·ESD·power switch·USB layout가 추가되고 새 실패점이 생김 | 기구상 cable 1개가 꼭 필요할 때만 |

Raspberry Pi 5에는 USB host port가 있으므로 기능상 hub가 필수는 아니다. `USB hub를 넣으면 무조건 면적이 널널해진다`고 볼 수 없으며, GPIO harness를 없애는 대신 PCB 부품과 USB routing은 늘어난다.

## 예비안: `eHaLow/Br`

`eHaLow/Br` 두 대는 하나를 Infrastructure, 다른 하나를 Soft AP로 설정해 PC 또는 network equipment를 직접 1:1 연결할 수 있다고 제조사 FAQ가 명시한다. Pi에는 일반 Ethernet으로 보이므로 SAFIRA software가 UDP socket을 그대로 쓰기에는 가장 쉽다.

하지만 단말당 75.8 × 82.6 × 28.4 mm이고 12~48 V를 요구하며, 국내 표시가 약 242,000원/대다. PCB 폭 56 mm보다 약 20 mm 넓고 두께도 28.4 mm라 `Raspberry Pi board급 한 층` 요구에 불리하다. 또한 국내 판매처가 eHaLow/Br의 KC 번호를 `uHaLowV10`으로 잘못 표시한 사례가 있어 exact 인증번호도 다시 받아야 한다.

따라서 `uHaLow의 USB serial path가 Opus 요구를 못 만족할 때만` 예비안으로 둔다.

- [SystemBase eHaLow/Br 공식 제품](https://en.sysbas.com/ethernet-to-halow/?idx=14)
- [SystemBase eHaLow/Br 2대 직접 1:1 구성 FAQ](https://sysbas.com/faq/?bmode=view&idx=171687195)
- [EXATEK eHaLow/Br 국내 판매](https://exatek.co.kr/product/systembase-ehalowbr-ethernet-%EB%AC%B4%EC%84%A0%EC%BB%A8%EB%B2%84%ED%84%B0/2747/)

## LTE와 합친 단일 조합

로컬 carrier를 바꿔도 LTE의 기존 2차 결론은 유지한다.

| 항목 | 상태 |
|---|---|
| LTE exact module | SIMCom `SIM7600E-H` |
| JLC/LCSC | `C5338795`, JLC Extended SMD 30 × 30 mm, MSL 3 |
| 2026-09-07 표시 | JLC 조립용 available 203, US$33.0277/개; LCSC 554개, US$50.2136/개 |
| 한국 사용 근거 | Raspberry Pi 4 + exact SIM7600E-H HAT + LG U+ USIM의 RNDIS·DHCP·ping 공개 실사용 1건 |
| 남은 위험 | 2026년 현재 LG U+ 모뎀용 회선의 IMEI/TAC 개통 허용, phase-out/EOL, 자체 PCB 전원·SIM·USB·RF reference 회로 |

- [JLCPCB SIM7600E-H C5338795](https://jlcpcb.com/partdetail/SIM7600E-H/C5338795)
- [LCSC SIM7600E-H C5338795](https://www.lcsc.com/product-detail/RF-Modules_SIMCom-Wireless-Solutions-SIM7600E-H_C5338795.html)
- [국내 Raspberry Pi + SIM7600E-H + LG U+ 접속 기록](https://blog.dailylime.kr/raspberry-pi-x-lte-hat-raspberry-pi-4-model-b%EC%97%90-lte-hat-sim7600e-h-4g-hat%EC%9D%84-%EC%B6%94%EA%B0%80%ED%95%B4%EC%84%9C-lte%EB%A5%BC-%EC%8D%A8%EB%B3%B4%EC%9E%90/)
- [LG U+ 모바일인터넷 공식 안내](https://www.lguplus.com/biz/all/telecom/wireless/mobile-internet/B000000131)

`SIM7600E-H + uHaLow`는 현재 찾은 것 중 `JLC 조립 가능한 LTE`와 `한국형 국내 구매 로컬 carrier`를 결합한 가장 현실적인 한 케이스다. 이것은 최종 BOM 승인이 아니라 다음 서면 검증 대상으로 좁힌 것이다.

## 구매 전에 제조사에 확인할 문장

SystemBase 또는 국내 판매처에는 아래 내용을 exact `uHaLow`, 동일 hardware/firmware revision 기준으로 한 번에 묻는다.

1. `uHaLow` 2대만으로 별도 HaLowGate 없이 한 대 Soft AP·한 대 Infrastructure의 1:1 TCP 또는 UDP 양방향 통신이 가능한가.
2. Raspberry Pi 5, Raspberry Pi OS 64-bit Bookworm에서 표준 kernel USB serial driver로 인식되는가. VID/PID와 생성되는 device node는 무엇인가.
3. 동일 connection에서 양쪽이 동시에 연속 송수신할 수 있는가. 지속 양방향 binary throughput, 최대 serial rate와 권장 baud는 얼마인가.
4. UDP mode의 serial-to-packet 기준, 최대 payload, packet timeout, buffer 크기와 overflow 동작은 무엇인가.
5. `0x00`을 포함한 임의 binary payload가 변형 없이 전달되는가.
6. 제공 안테나와 공식 20 cm RP-SMA 연장 cable 조합이 KC `R-R-STB-uHaLowV10` 범위에 포함되는가.
7. 동일 revision 2개 또는 spare 포함 3개의 실재고, 결제 후 출고일과 최신 firmware/HaLowConfig version은 무엇인가.

`예`, exact 수치, manual 또는 시험 로그로 답을 받은 항목만 확정 근거로 올린다. 영업 답변의 `가능할 것`은 통과로 보지 않는다.

## 별도 구매 뒤 PCB 전에 가능한 확인

carrier 방식의 가장 큰 장점은 PCB 없이 Pi 5 두 대에 직접 꽂아 핵심 link를 검증할 수 있다는 점이다. 주문 승인이 나면 다음 순서로 확인한다.

- [ ] Windows `HaLowConfig`에서 한 대 Soft AP, 한 대 Infrastructure로 설정한다.
- [ ] Pi 5 두 대에서 `lsusb`, kernel log와 `/dev/tty*`로 exact enumeration을 기록한다.
- [ ] 임의 binary와 sequence/timestamp를 양방향 동시에 흘려 packet loss, latency, jitter, reset과 reconnect를 기록한다.
- [ ] 같은 data path에 실제 20 ms Opus packet 두 방향을 올려 double-talk를 녹음한다.
- [ ] 실내 1 m bench 뒤 시흥 실제 동선 20 m에서 같은 test를 반복한다.
- [ ] 제품 잠재력 자료는 옥외 LOS 100/500/1000 m를 별도 단계로 측정한다.
- [ ] USB hub를 넣기 전 direct 2-cable 구성을 먼저 통과시킨다.

숫자 합격선은 사용자가 아직 정하지 않았으므로 이 문서는 임의 threshold를 만들지 않는다. 먼저 raw measurement와 통화 녹음을 수집하고, 시연에서 허용 가능한 끊김·지연을 사용자와 정한 뒤 합격선을 고정한다.

## 현재 정지선

현재 조사로 다음까지만 결정할 수 있다.

> 로컬 RF carrier의 공개 근거 1순위는 SystemBase `uHaLow` 2대다. 20 m 시흥 시연과 500 m~1 km 잠재력에 필요한 한국 대역·KC·1:1 mode·국내 조달 근거가 가장 많이 닫혀 있다. 다만 Pi에 native IP NIC가 아니라 USB serial endpoint로 붙으며, 동시 양방향 Opus와 exact Pi 5 인식은 제조사 답변과 별도 carrier 시험 전에는 확정하지 않는다.

아직 확정하지 않는 항목:

- `uHaLow` 최종 구매와 수량 2/3/5
- Pi USB 2포트 직접 연결 대 온보드 USB hub
- carrier bracket, USB connector와 mounting hole
- local RP-SMA extension과 LTE U.FL/panel SMA exact P/N
- Pi/통신 PCB의 5 V 전원 방식과 전체 배터리 시간
- LTE와 local 전체 BOM·회로도·PCB·Gerber
