# 1~5 km 로컬 무선 후보 확장 조사 — 2026-09-07

> 상태: 부품 선정 전 조사·결정 패킷. 로컬 무선 부품, 회로도, PCB, Gerber와 주문 BOM은 확정하지 않는다.
>
> **우선순위 정정:** P0는 시흥 학교 실제 시연 동선에서의 성공이다. 1~5 km는 제품화 잠재력을 설명하기 위한 P1 조사 범위이며, 현재 시제품 부품의 P0 합격조건이 아니다. LTE 최신 판정은 [시흥 학교 성공 우선 LTE 재조사](siheung-school-first-lte-research-2026-09-07.md)를 따른다.
>
> 제품 가능성 요구: 로컬 링크는 HaLow로 제한하지 않고, 두 Raspberry Pi 5 사이의 사용자 체감 전이중 음성과 32 KB 이하 메시지를 1~5 km에서 전달할 수 있는 방법을 조사한다.
>
> **2026-09-07 기구 조건 정정:** 사용자가 공유기 크기의 외장 장비를 제외하고 SAFIRA 위에 약 85 × 56 mm 통신 보드 한 층을 추가하는 방향을 확정했다. 따라서 이 문서의 `EAP215-Bridge KIT`는 거리 비교 기준일 뿐 실제 후보에서 탈락한다. 최신 소형 후보 판정은 [85 × 56 mm 적층 통신 보드용 로컬 무선 후보 정정](compact-stacked-local-radio-correction-2026-09-07.md)이 우선한다.

## 1. 한 장 결론

현재 근거로는 `1~5 km`를 하나의 조건으로 묶어 부품을 고르면 안 된다. 결과는 설치 방식에 따라 갈린다.

| 시나리오 | 현재 가장 근거가 강한 경로 | 결론 |
|---|---|---|
| 두 지점이 고정되고 서로 보이며 안테나 방향을 맞출 수 있음 | TP-Link `EAP215-Bridge KIT` 2대 한 세트, Pi와 Ethernet 연결 | 공식 한국 페이지가 최대 5 km, KC, 자동 페어링과 3× GbE를 명시하지만 공유기급 외장 장비다. **사용자 기구 조건으로 탈락**했다. |
| 양쪽 사용자가 이동하고 안테나 방향을 계속 맞출 수 없음 | SystemBase `uHaLow` 2개 | 국내 제조·구매·KC와 1.5 km LOS 근거가 있지만 길이 89 mm라 새 적층 보드 외곽을 넘는다. **기구 조건으로 탈락했고 5 km 근거도 없다.** |
| 85 × 56 mm PCB에 JLC가 RF 모듈까지 실장 | 확정 후보 없음 | E51 Wi-SUN, E35 FSK, FGH100M, SA618F30 모두 한국 사용·JLC 실재고·Pi 소프트웨어·목표 거리 중 하나 이상이 비어 있다. 재제작 불가 조건으로 발주할 수 없다. |
| 차세대 direct SMT 연구 | Nordic `nRF9151-LACA-R`의 DECT NR+ | 음성·저지연·km급 거리라는 기술 방향은 가장 가깝다. 그러나 한국에서 겹치는 주파수의 사용조건, Band 4 양산 리비전, KC, Pi host 구조와 JLC 재고가 닫히지 않아 **이번 PCB 발주 후보는 아니다.** |

따라서 지금 확정할 수 있는 것은 특정 RF 부품이 아니라 다음 구조다.

```text
고정·지향성 허용
Pi 5 ─ Ethernet ─ EAP215 )))))) 1~5 km LOS (((((( EAP215 ─ Ethernet ─ Pi 5

이동·무지향성 필요
Pi 5 ─ USB COM ─ uHaLow )))) 최대 1.5 km LOS 표기 (((( uHaLow ─ USB COM ─ Pi 5
                          5 km를 충족하는 검증 후보는 아직 없음
```

`EAP215-Bridge KIT`의 5 km와 867 Mbps는 같은 의미가 아니다. 867 Mbps는 PHY 최대치이고 5 km는 장애물이 없는 개방 환경에서의 제품 시험 범위다. 제조사도 실제 범위·처리량을 보장하지 않으며 간섭, 장애물, 날씨와 설치 상태에 따라 달라진다고 명시한다.

## 2. 이번 조사에서 유지한 요구

- 양단 host는 확보된 Raspberry Pi 5 8 GB 두 대다.
- 로컬 링크는 LTE 장애 시에도 동작해야 하므로 LTE망을 우회 경로로 계산하지 않는다.
- 버튼은 PTT가 아니라 통화 세션 시작·종료다. 연결 중에는 양쪽 Opus 음성이 동시에 흐를 수 있어야 한다.
- 애플리케이션 전이중은 RF가 같은 순간에 송수신하는 물리 전이중과 다르다. Wi-Fi처럼 반이중 매체여도 양방향 packet을 충분히 빠르게 교환하면 요구를 만족할 수 있다.
- 한 방향 Opus 16~20 kbit/s를 가정하면 양방향 payload만 32~40 kbit/s이고 여기에 packet header, jitter buffer, 재전송 여유가 필요하다.
- 32 KB 이하 store-and-forward 메시지 전송과 실시간 양방향 음성은 별도 검증한다.
- 거리 표기는 `도심·부분 NLOS 1 km`와 `개방·가시선 LOS 5 km`로 분리한다. LOS 결과를 건물·사람·나무가 있는 시흥 환경의 보장으로 바꾸지 않는다.
- 한국에서 사용할 수 있다는 근거와 LCSC/JLC에서 살 수 있다는 근거는 별개다.

## 3. 전체 후보 비교

| 후보 | 공식 거리·속도 근거 | Host/양방향 적합성 | 한국·조달 | 85 × 56 mm/JLC | 현재 판정 |
|---|---|---|---|---|---|
| TP-Link `EAP215-Bridge KIT` | 최대 5 km LOS 성격의 실외 시험, Wi-Fi 5 PHY 최대 867 Mbps | 3× GbE. Pi에서는 일반 IP/Ethernet이므로 양방향 Opus 여유가 가장 큼 | 한국 공식 제품, KC 표기, 국내 즉시 구매 경로 다수 | 한 유닛 약 79 × 60 × 224 mm 이상, 최대 11.5 W. PCB 밖 별도 장비 | **기구 조건 탈락·비교 기준만 유지** |
| SystemBase `uHaLow` | 최대 1.5 km LOS, 무선 최대 1.5 Mbps 표기 | USB 2.0 COM. TCP server/client·UDP 모드는 확인됐으나 Pi 5/Linux driver와 두 uHaLow 직접 양방향 운용은 서면 확인 필요 | `R-R-STB-uHaLowV10`, 국내 제조·재고 판매. 2026-09-07 확인가 약 144,500~165,000원/개 | 25.1 × 89 × 11.5 mm, 외장 carrier. PCB 안에는 안 들어감 | **89 mm 외곽으로 기구 탈락** |
| SJIT `WHM110A` | 한국 대역·KC 자료는 있으나 1~5 km exact 제품 시험 근거 부족 | Pi 40-pin SPI EVB 자료가 있으나 Pi 5 exact image/driver/BDF 미확정 | 국내 공급사 문의형 | 모듈 자체는 14 × 17.5 mm SMD. EVB 대신 consign/direct SMT 검토 필요 | **소형 한국형 1순위 조사 후보로 상승** |
| Quectel `FGH100MABMD` | HaLow 고속 PHY 자료는 있으나 한국 exact BCF에서 1~5 km 실측 근거 없음 | SPI/SDIO 가능. Pi 5 SPI 성공 조합 미확정 | LCSC/JLC 재고가 있어도 한국 BCF/KC가 없음 | 13 × 13 mm LGA로 면적은 유리 | **재제작 불가 direct SMT에는 부적합** |
| EBYTE `E51-900NW16S(BR/NR)` Wi-SUN | 2.5 km는 3.5 dBi 안테나, 높이 2 m, **10 kbit/s** 조건. EBYTE의 3.6 Mbps 소개 문구와 50~2400 kbit/s 세부 표기가 달라 최고 속도는 미확정 | UART. Linux Wi-SUN 자체는 Pi 경로가 있으나 exact EBYTE firmware/API와 높은 속도에서의 거리 근거가 없음 | LCSC 각 1개 수준, exact KC 없음 | SMD 20 × 20 mm. 2026-09-07 JLC 부품 검색 0건 | 연구 후보, 첫 PCB 제외 |
| EBYTE `E35-2G4T27SX` proprietary FSK | 3.5 km는 개방·5 dBi·안테나 높이 1.5 m·250 kbit/s 조건. 공식 페이지 안에서 `T27SX`/`T30SX`와 20/27 dBm 표기가 충돌해 출력 사양은 미확정 | UART, 48-byte packet. 자체 fragmentation·재전송·양방향 scheduling 필요 | LCSC `C52160449` 94개·1개 약 $6.03. exact KC 없음 | SMD 20 × 14 mm. JLC 검색 0건 | 성능 실험 후보지만 한국 시연·one-shot 제외 |
| G-NiceRF `SA618F30-U` | 제조사 자료가 3 km 개방, full-duplex voice/data, I2S/analog audio, 최대 1 W급을 표기 | 음성 목적에는 가장 직접적. 그러나 PTT pin 설명과 full-duplex 표기가 함께 있어 exact 운용을 확인해야 함 | LCSC `C19632386`, 약 $75 참조가·재고 0. 410~480 MHz 기본형의 한국 사용 근거 없음 | SMD 모듈이나 exact JLC 가용재고 미확정 | **기술적으로 흥미롭지만 한국 시연용 탈락** |
| Nordic `nRF9151-LACA-R` DECT NR+ | 장거리 profile 자료는 5 km 초과 LOS를 제시하지만, 업계 측정 답변은 약 2 km 개방·300 m 도심이고 Nordic은 일반적으로 1~3 km급으로 설명 | 표준 자체는 audio/data·저지연·IPv6를 지원. 그러나 이것은 Pi용 modem peripheral이 아니라 Cortex-M33 application processor가 있는 SiP라서 Pi 연결 firmware/bridge를 별도 개발해야 함 | LCSC `C42236596`; 2026-09-07 JLC 공개재고 0·pre-order. 한국과 겹치는 대역은 있으나 continuous audio에 적용 가능한 exact 무선설비 분류·KC 없음 | LGA-113, 12.1 × 11.1 mm. 크기는 가능하지만 RF/reference design·firmware·인증을 모두 새로 닫아야 함 | **가장 유망한 차세대 연구 후보지만 이번 one-shot 제외** |
| Semtech `SX1262` LoRa | LoRa 최대 62.5 kbit/s, FSK 최대 300 kbit/s. 먼 거리 설정일수록 속도 저하 | LoRa 장거리 모드에는 양방향 32~40 kbit/s Opus와 overhead 여유가 부족. native IP도 아님 | 한국용 923 MHz 개발 키트 P/N은 있으나 이것이 완제품 KC를 뜻하지 않음 | IC/모듈 선택 가능하지만 RF와 protocol 개발 필요 | **음성 링크에서 제외** |
| Digi `XBee-PRO 900HP` | 200 kbit/s에서 6.5 km LOS, 10 kbit/s에서 14 km 표기 | UART/SPI, proprietary network | 공식 승인 목록에 미국·캐나다·호주·브라질·싱가포르만 있고 한국 없음 | 모듈형 | 한국 후보에서 제외 |

## 4. 고정·지향성 5 km 경로 — 기구 탈락 비교군

### 4.1 EAP215-Bridge KIT가 거리 비교 기준이었던 이유

TP-Link 한국 공식 페이지와 한국용 데이터시트는 다음을 동시에 제시한다.

- 제품 한 KIT에 사전 설정된 무선 브리지 두 대가 포함되고 자동 페어링한다.
- 최대 5 km 전송 거리와 5 GHz 867 Mbps PHY를 표기한다.
- 3개의 기가비트 Ethernet 포트, 12 V DC/24 V passive PoE/리비전에 따른 802.3af PoE를 지원한다.
- 11~14 dBi급 내장 이중편파 지향성 MIMO 안테나와 약 35~43° 빔 폭을 사용한다.
- 한국 페이지에 KC 인증이 명시되어 있고 국내 판매점에서 KIT 단위로 구매할 수 있다.

이 경로는 Pi 5의 Ethernet에 연결되므로 RF driver, SPI strap, BCF, USB modem driver를 통신 PCB에서 해결하지 않는다. 일반 UDP/TCP/IP를 그대로 쓸 수 있어 32 KB 메시지와 양방향 Opus 처리량 위험도 가장 낮다.

반대로 다음 제한은 구조적이다.

- 한 유닛이 Pi 크기보다 크고 PCB나 기존 케이스에 넣을 수 없다.
- 두 안테나가 서로 보이고 방향이 맞아야 한다. 사용자가 몸을 돌리거나 이동하는 착용형 링크에는 맞지 않는다.
- 각 지점에 약 11.5 W급 별도 전원과 Ethernet 케이블 경로가 필요하다.
- 공식 5 km는 실제 시흥 시연 동선의 보장이 아니다. 설치 전 경로의 Fresnel zone, 고도, 건물·수목과 5 GHz 혼잡도를 봐야 한다.

근거: [TP-Link 한국 EAP215-Bridge KIT 제품 페이지](https://www.tp-link.com/kr/business-networking/omada-wifi-wireless-bridge/eap215-bridge-kit/v2/), [EAP215-Bridge KIT v3/v3.20 한국 데이터시트](https://static.tp-link.com/upload/product-overview/2025/202508/20250827/Datasheet_EAP215-Bridge%20KIT%20v3%20v3.20_KR_%EC%B5%9C%EC%A2%85_250827.pdf), [국내 컴퓨존 판매 페이지](https://www.compuzone.co.kr/product/product_detail.htm?ProductNo=1292088)

## 5. 이동·무지향성 경로

### 5.1 uHaLow의 정확한 위치

`uHaLow`는 현재 국내에서 빠르게 구할 수 있는 compact 후보 중 증거가 가장 많이 닫혀 있다.

| 항목 | 확인값 |
|---|---|
| 제조사·모델 | SystemBase `uHaLow` |
| 무선 | IEEE 802.11ah, 921.5~922.5 MHz USN1 |
| 공식 거리 | 최대 1.5 km, LOS |
| 속도 | 판매·제조사 해외 페이지 기준 무선 최대 1.5 Mbps |
| Host | USB 2.0, 상품명과 판매 사양은 `USB(COM Port)` |
| 안테나 | 2.5 dBi RP-SMA dipole 포함 |
| 전원 | USB 5 V 500 mA 입력 표기, 소비전력 최대 0.4 W |
| 크기 | 25.1 × 89 × 11.5 mm |
| KC | `R-R-STB-uHaLowV10` |
| 국내 가격 | 2026-09-07 확인 시 약 144,500~165,000원/개. 가격·재고·배송일은 주문 시점 재확인 |

다만 `USB 2.0`이라는 말만 보고 Linux network interface로 판단하면 안 된다. 공식 FAQ는 uHaLow 상대 장비에 COM Redirector, TCP Server, TCP Client와 UDP 동작 모드가 있음을 설명하지만, 공개 제품 페이지는 Raspberry Pi OS/Linux driver와 두 uHaLow만으로 구성하는 exact 절차를 제시하지 않는다. 따라서 아래 네 질문에 제조사가 서면으로 `예`라고 답하기 전에는 2개 주문 후보로 확정하지 않는다.

1. Raspberry Pi 5, Raspberry Pi OS 64-bit에서 별도 proprietary driver 없이 어떤 `/dev/tty*` 장치로 인식되는가?
2. 두 uHaLow를 각각 Pi 5에 USB로 연결하여 peer-to-peer 1:1 UDP 또는 transparent serial 양방향 통신이 가능한가?
3. 양방향 합계 100 kbit/s 이상의 연속 user payload를 30분 유지할 수 있는가?
4. KC `R-R-STB-uHaLowV10` 범위 안에서 동봉 2.5 dBi 안테나 외의 안테나를 쓸 수 있는가?

여기서 `100 kbit/s`는 최종 합격선이 아니라, 양방향 16~20 kbit/s Opus와 header·재전송에 최소 2배 안팎의 여유를 두기 위한 공급사 질의용 screening 수치다.

근거: [SystemBase uHaLow 공식 페이지](https://sysbas.com/usb-to-halow/?idx=12), [SystemBase HaLow 운용 모드 FAQ](https://sysbas.com/faq/?bmode=view&category=57k7w5Z8AO&idx=171687227&q=YToyOntzOjEyOiJrZXl3b3JkX3R5cGUiO3M6MzoiYWxsIjtzOjQ6InBhZ2UiO2k6MTt9&t=board), [컴퓨존 제품·KC·전력·크기 정보](https://www.compuzone.co.kr/product/product_detail.htm?ProductNo=1188978), [SystemBase 공식 쇼핑몰](https://www.sysbasmall.com/)

### 5.2 DECT NR+는 왜 유망하지만 지금 못 쓰는가

DECT NR+는 이번 확장 검색에서 `이동형·전이중 음성·km급 거리`와 기술 방향이 가장 가까운 표준이다. DECT Forum은 audio/data, IPv6, 1 ms까지의 낮은 device-to-device 지연과 사설망을 설명한다. 장거리 profile 자료에는 1.1 Mbps MAC와 5 km 초과 LOS가 함께 제시되어 있어 Opus 처리량 가능성도 있다.

그러나 5 km는 현재 한국용 `nRF9151` 완제품의 보장값이 아니다. 같은 DECT Forum의 현장 측정 답변은 약 2 km 개방·300 m 도심이고, Nordic도 NR+를 일반적으로 1~3 km급 기술로 설명한다. 따라서 장거리 profile의 이론·시연 조건을 시흥 이동형 5 km 합격 근거로 사용할 수 없다.

더 큰 차단조건은 한국 대역과 양산 부품이다.

- 국가법령정보센터의 현행 `신고하지 아니하고 개설할 수 있는 무선국용 무선설비의 기술기준`에는 1788.478~1791.950 MHz USN 설비가 있으나 실효복사전력 100 mW 이하와 채널별 1시간당 점유시간 0.1% 이하가 명시되어 있다. 이 USN 조건으로는 연속 양방향 음성을 운용할 수 없다.
- 1786.750~1791.950 MHz 코드없는 전화기 기술기준도 별도로 존재하지만 고정장치·휴대장치 구조와 세부 조건이 있다. NR+ 데이터 장치를 이 분류로 적합인증할 수 있는지는 공식 확인되지 않았다.
- Nordic 문서는 한국 인접 주파수에 해당할 가능성이 있는 DECT NR+ Band 4를 현재 `nRF9151 LACA A0`에서 R&D 평가용으로만 지원하고, `A0AB` SiP가 추후 qualification될 것이라고 적는다.
- 공개 DECT PHY 문서는 해당 firmware를 Nordic 영업·지원 경로로 받아야 한다고 명시한다. 공개 패키지만으로 재현되는 Pi 연결 제품이 아니다.
- `nRF9151`은 USB/SPI modem을 Pi에 붙이는 구조가 아니라 자체 Cortex-M33, flash/RAM과 RF modem을 가진 programmable SiP다. Pi 5에서 쓸 UART/USB/IP bridge firmware와 업데이트·복구 경로를 별도로 설계해야 한다.
- 2026-09-07 JLC exact 검색에서 `C42236596` 공개재고는 0, pre-order 예상 70일이었고 다른 reel/consign 항목도 재고 0이었다. 공개재고 one-stop 5대 조건을 통과하지 못한다.

즉 `nRF9151 DECT NR+`는 다음 리비전의 연구 우선순위는 높지만, 이번 한 번의 PCB에서 성공시킬 부품으로 선택하면 안 된다. 한국용 양산 Band 4 SiP, exact KC/무선설비 분류, Nordic 또는 module vendor의 완성 protocol stack과 Pi bridge, JLC 실재고가 모두 생기면 재평가한다.

근거: [DECT Forum NR+ 기술 개요](https://www.dect.org/technologies/nr/), [DECT Forum 장거리 profile 자료](https://www.dect.org/userfiles/file/A.%20Current%20Documents/NRplus/DF_NRplus-2024-Webinar1.pdf), [DECT Forum 실제 거리 답변](https://www.dect.org/blog/dect-nr-standard-upper-layers-technology/), [Nordic nRF9151 제품 사양](https://docs.nordicsemi.com/r/bundle/ps_nrf9151/page/nrf9151_html5_keyfeatures.html), [Nordic DECT PHY와 Band 4 리비전 주의](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrfxlib/nrf_modem/doc/dectphy.html), [한국 신고 없이 개설 가능한 무선설비 기술기준](https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2100000257020&chrClsCd=), [LCSC nRF9151-LACA-R](https://www.lcsc.com/product-detail/C42236596.html), [JLC nRF9151 assembly 항목](https://jlcpcb.com/partdetail/JLCPCBAssembly-NRF9151_LACAR/C9900168116)

### 5.3 이동형 5 km는 현재 공백

소형 무지향 안테나, 낮은 소비전력, 한국 사용 근거, Pi 5 양방향 데이터와 5 km를 동시에 만족하는 완성품이나 direct SMT 모듈은 이번 조사에서 찾지 못했다. `최대 5 km`라는 문구가 있는 raw radio는 있었지만 다음 중 하나 이상이 빠졌다.

- 5 km가 최고 감도·최저 속도에서만 성립해 실시간 양방향 음성에 쓸 수 없음
- 한국 대역·출력·안테나 조합과 exact KC가 없음
- Pi 5/Linux의 공개 driver 또는 transparent interface가 없음
- LCSC 등록만 있고 JLC 조립 재고가 없거나 5대분 재고가 없음
- 5 km가 지향성 고이득 안테나·고정 설치 조건이라 착용형 조건과 다름

## 6. Direct SMT 후보의 JLC/LCSC 판정

재고와 가격은 2026-09-07 확인 시점의 snapshot이다. LCSC retail 재고와 JLC assembly 재고는 서로 다른 pool이므로 `LCSC 등록`을 `JLC가 붙여서 배송`으로 해석하지 않는다.

| Exact MPN | LCSC 번호·확인 재고/가격 | Package | JLC 조립 검색 | 결정 |
|---|---|---|---|---|
| EBYTE `E51-900NW16S(BR)` | `C52160453`, 1개, 약 $9.01 | SMD 20 × 20 mm | exact 검색 0건 | 5대에 필요한 수량 미달이며 2.5 km가 10 kbit/s 조건. 제외 |
| EBYTE `E51-900NW16S(NR)` | `C52160454`, 1개, 약 $9.01 | SMD 20 × 20 mm | exact 검색 0건 | BR와 함께 양단 5세트를 만들 수 없음. 제외 |
| EBYTE `E35-2G4T27SX` | `C52160449`, 94개, 약 $6.03 | SMD 20 × 14 mm | exact 검색 0건 | LCSC 수량은 있으나 JLC one-stop과 한국 RF 근거가 없음 |
| Silicon Labs `EFR32FG25B212F1920IM56-B` | `C6547531`, 참조가 약 $12.95 | QFN-56 7 × 7 mm | exact 검색 0건 | raw SoC RF/reference design/firmware/certification 위험이 너무 큼 |
| G-NiceRF `SA618F30-U` | `C19632386`, 재고 0, 참조가 약 $75.04 | SMD voice module | exact JLC 가용재고 미확정 | full-duplex voice 3 km는 매력적이나 한국 기본 주파수·KC와 재고가 없음 |
| Nordic `nRF9151-LACA-R` | `C42236596`, LCSC 등록·현재 재고 없음 | LGA-113 12.1 × 11.1 mm | 공개재고 0, pre-order 약 70일; 대체 reel도 0·약 110일 | Band 4 양산 qualification·한국 continuous audio 인증 경로·Pi bridge가 없으므로 제외 |

`E51`과 `E35`는 제조사·판매 페이지 내부 수치가 완전히 일치하지 않으므로 해당 최고 속도와 송신 출력은 BOM 값이 아니라 `미확정`이다. 거리 시험에 명시된 조건만 비교표에 사용했다.

JLC 검색 결과가 0건인 부품은 Global Sourcing이나 consign으로 넣을 가능성이 있더라도 사용자가 요구한 `공개재고 one-stop PCBA`로 계산하지 않는다.

근거: [LCSC E51 BR](https://www.lcsc.com/product-detail/C52160453.html), [LCSC E51 NR](https://www.lcsc.com/product-image/C52160454.html), [LCSC E35](https://www.lcsc.com/product-image/C52160449.html), [LCSC EFR32FG25](https://www.lcsc.com/product-detail/C6547531.html), [LCSC SA618F30-U](https://www.lcsc.com/product-detail/V-Audio-Modules_G-NiceRF-SA618F30-U_C19632386.html), [JLCPCB 부품 검색](https://jlcpcb.com/parts/componentSearch)

## 7. 거리 숫자와 음성 성능을 같은 것으로 보면 안 되는 이유

이론상 payload 전송시간만 계산해도 후보의 용도가 갈린다. 실제 시간은 framing, MAC, ACK, retry와 채널 점유 때문에 더 길다.

| raw rate | 32 KiB 전송의 이론 최단시간 | 양방향 Opus 판단 |
|---:|---:|---|
| 10 kbit/s | 약 26.2초 | E51의 2.5 km 시험 지점. 한 방향 16~20 kbit/s Opus에도 부족 |
| 62.5 kbit/s | 약 4.2초 | SX1262 LoRa 최고치. 두 방향 payload 32~40 kbit/s 뒤 overhead·재전송 여유가 거의 없음 |
| 250 kbit/s | 약 1.05초 | E35 거리 시험 지점. raw rate는 가능성이 있으나 48-byte packet 약 683개로 쪼개고 양방향 reliability를 직접 구현해야 함 |
| 1.5 Mbit/s | 약 0.175초 | uHaLow 표기. 처리량은 충분해 보이지만 실제 USB COM goodput과 거리별 duplex 검증 필요 |
| 867 Mbit/s PHY | 약 0.0003초 | EAP215 PHY 이론치일 뿐 실제 5 km goodput이 아님. 그래도 Opus 요구와는 큰 차이가 있음 |

Wi-SUN FAN 1.1이 OFDM 최대 2.4 Mbps를 지원하고 Silicon Labs stack이 `KR` regulatory domain과 Raspberry Pi Linux border router를 제공한다는 사실도, E51 모듈이 한국에서 그 PHY로 합법 동작하고 2.5 km에서 그 속도를 유지한다는 증거는 아니다. E51 제조사 거리 시험은 10 kbit/s로 명시되어 있다.

근거: [EBYTE E51 공식 제품 사양](https://www.ebyte.com/product/2552.html), [EBYTE E35 공식 제품 사양](https://www.ebyte.com/product/2516.html), [Semtech SX1262 공식 사양](https://www.semtech.com/products/wireless-rf/lora-connect/sx1262), [Wi-SUN Alliance FAN 1.1 개요](https://wi-sun.org/wp-content/uploads/Wi-SUN-Overview-NAInterop-August-2025-r2.pdf), [Silicon Labs Raspberry Pi Linux border router](https://docs.silabs.com/wisun/2.11.0/wisun-linux-border-router/), [Silicon Labs KR regulatory domain API](https://docs.silabs.com/wisun/1.5/wisun-stack-api/sl-wisun-types)

## 8. 특수 후보: SA618F30을 바로 쓰지 않는 이유

`SA618F30-U`는 이번 확장 조사에서 유일하게 제조사가 `full duplex voice`, I2S/analog audio와 개방 3 km를 한 제품에 명시한 후보다. 3.3~5.5 V, 410~480 MHz 기본형, 송신 시 약 450~550 mA, 2채널 지연 80~120 ms도 공개되어 있어 기술 방향은 요구에 가깝다.

그러나 지금 발주 후보로는 사용할 수 없다.

- 기본 410~480 MHz/최대 약 1 W 조합의 한국 시연 합법성·exact KC가 없다.
- LCSC 재고가 0이고 exact JLC 조립 가용재고도 닫히지 않았다.
- 제조사 datasheet는 full-duplex voice를 말하면서 pin 표에서는 PTT low가 transmit, high/open이 receive라고 설명한다. 사용자 체감 동시 양방향이 exact firmware에서 어떻게 동작하는지 확인이 필요하다.
- 자체 codec 경로는 기존 Pi Opus/IP architecture를 바꾸므로 단순 부품 치환이 아니다.

즉, `전이중 3 km가 가능한 기술 예시`이지 `한국 시흥에서 바로 쓸 부품`은 아니다.

근거: [NiceRF SA618F30 공식 제품 페이지](https://www.nicerf.com/1w-long-range-full-duplex-wireless-audio-datasheet-sa618f30.html), [SA618F30 V1.1 공식 데이터시트](https://www.nicerf.com/upload/20250425/8336003e20cbddfa18cff8b347fe2ed3.pdf)

## 9. 기구 조건 정정 전 비교 아키텍처

### A. 5 km 시연이 최우선이고 고정 설치 가능 — 사용자 기구 조건으로 탈락

```text
각 Pi 5의 LTE 경로: 기존 SIM7600E 조건부 검토 유지
각 Pi 5의 local 경로: 내장 Ethernet ↔ EAP215-Bridge KIT 한쪽 유닛
통신 PCB: LTE와 전원/보호/연결만 담당하고 장거리 local RF는 넣지 않음
```

장점은 첫 시연 성공 근거, 국내 구매, KC, Linux driver 제거와 넉넉한 처리량이다. 단점은 큰 외장 장비, 지향성 설치, 별도 전원과 케이스 밖 배선이다.

### B. 이동형 외형이 최우선이고 1.5 km LOS로 목표를 낮출 수 있음

```text
각 Pi 5의 LTE 경로: 기존 SIM7600E 조건부 검토 유지
각 Pi 5의 local 경로: USB ↔ uHaLow ↔ RP-SMA dipole
통신 PCB: LTE + powered USB/harness만 담당할 수 있음
```

장점은 국내 KC·빠른 조달·낮은 전력이다. 단점은 1.5 km까지만 공식 근거가 있고 USB COM/Linux·양방향 goodput을 제조사가 확인해야 한다는 점이다.

### C. 이동형 5 km가 절대 조건

현재 후보로 PCB 발주하지 않는다. 외장 중계기 허용, 안테나 크기·출력 확대, 별도 주파수 이용조건 또는 local voice 대신 store-and-forward만 허용하는 식으로 시스템 조건을 다시 정해야 한다. 현 조건 그대로 raw E51/E35/SA618F30을 선택하는 것은 첫 PCB 한 번에 성공한다는 요구와 충돌한다.

## 10. 부품 주문 전 검증 항목

### EAP215-Bridge KIT 경로

- 구매할 exact hardware revision이 V3/V3.20인지와 한국 KC 표시 확인
- KIT에 브리지 두 대와 필요한 PoE/DC 전원장치가 모두 포함되는지 확인
- 시흥 두 지점 간 실제 LOS, 고도, Fresnel zone, 안테나 고정 방향 확인
- Pi 5 Ethernet 포트 점유가 가능한지와 케이스 케이블 출구 확인
- 각 지점 11.5 W급 전원을 배터리에서 낼지 별도 전원으로 낼지 추후 전원 결정

### uHaLow 경로

- SystemBase에 위 네 가지 Pi 5/Linux·peer-to-peer·100 kbit/s·안테나 질문을 서면 질의
- 같은 revision 두 개의 국내 재고와 배송일 확인
- KC 라벨과 동봉 안테나 P/N/gain 확인
- vendor 답변이 명확한 경우에만 두 Pi 5에서 1 m → 20 m → 1 km 단계 시험 계획 작성

### Direct SMT 재탐색 경로

- JLC 공개 assembly stock 10개 이상을 exact C-code로 확인
- 1 km NLOS와 5 km LOS 각각의 속도·안테나·높이·출력 조건이 적힌 공식 시험 문서 확보
- 한국 exact BCF/firmware/KC와 허용 안테나 조합 확보
- Pi 5 64-bit Linux의 exact driver, kernel version, host interface와 공개 성공 로그 확보
- DECT NR+ 재검토 시 `nRF9151 LACA A0AB`의 실제 양산·Band 4 qualification, 한국에서 continuous audio가 가능한 무선설비 분류와 exact KC를 먼저 확인
- 위 자료 중 하나라도 없으면 회로도 입력 금지

## 11. 사용자 기구 결정 결과

사용자는 공유기급 외장 장비를 제외하고 SAFIRA 기존 보드 위에 약 85 × 56 mm 통신 PCB 한 층을 추가하는 방향을 선택했다. 따라서 EAP215와 uHaLow 완제품은 실제 후보에서 제외하고 `WHM110A`, `WHM300A`, `FGH100MABMD`만 소형 후보로 후속 조사한다.

후속 판단은 [85 × 56 mm 적층 통신 보드용 로컬 무선 후보 정정](compact-stacked-local-radio-correction-2026-09-07.md)을 따른다. 부품, Pi 연결, 안테나와 전원 rail은 아직 확정하지 않는다.
