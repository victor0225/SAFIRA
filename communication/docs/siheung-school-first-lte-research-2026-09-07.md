# 시흥 학교 성공 우선 LTE 재조사 — 2026-09-07

> 상태: LTE 핵심 모듈 선정 전 조사·결정 기록. 회로도, PCB, Gerber, 발주 BOM과 부품 주문은 확정하지 않는다.

## 1. 이번 판단의 중심선

- **P0 시제품 목표:** 시흥 학교의 실제 시연 위치에서 Raspberry Pi 5 두 대가 각각 LTE 망에 접속하고, 중앙 relay server를 통해 양방향 음성을 안정적으로 주고받는다.
- **P1 제품 가능성:** 로컬 무선의 1~5 km 가능성은 제품 확장성을 설명하기 위한 자료다. 현재 LTE·로컬 부품을 고르는 P0 합격조건으로 올리지 않는다.
- LTE에서 두 단말 사이 20 m는 RF 링크 거리가 아니다. 각 단말에서 기지국까지의 수신 품질, USIM 개통·단말등록, 전원, 안테나와 Linux data call이 핵심이다.
- 초기 기능 문서의 10초 이하 Opus store-and-forward를 유지하되, 양단이 동시에 업로드·다운로드할 수 있어야 한다. 이를 여기서는 **사용자 체감 전이중**으로 부른다. LTE Cat 1의 이론상 10 Mbps DL/5 Mbps UL은 32 KB 메시지나 수십 kbps급 음성 두 방향에 충분하지만, 그 수치는 학교 현장의 지연·손실·attach 성공을 보장하지 않는다.

## 2. 질문에 대한 직접 답

**아니다. 제조사 파일을 열어 확인하는 것만 빠진 상태가 아니다.**

`SIM7600E_KC_Certificate_2020`이라는 파일명이 SIMCom 공식 다운로드 목록에 존재하는 것은 확인했다. 그러나 사이트 로그인이 필요해 인증서 본문의 인증번호·exact model·hardware revision은 확인하지 못했다. 더 중요한 점은 그 파일을 확인하더라도 아래 조건은 별도로 남는다는 것이다.

1. JLC가 실장하는 exact 주문코드와 실제 reel/top marking이 인증·hardware guide의 모델과 같은가
2. 선택 통신사가 그 모듈 IMEI/TAC를 OMD·IoT 단말로 등록해 data USIM을 개통해 주는가
3. 학교 위치에서 해당 통신사의 LTE가 안정적으로 잡히는가
4. Pi 5에서 USB 장치가 예상한 모드로 열리고 ECM/RNDIS/QMI 또는 PPP data call이 재부팅 후에도 자동 복구되는가
5. 5 V 입력에서 LTE 송신 피크를 견디는 전원·bulk·배선과 단일 LTE 안테나 구성이 reference design에 맞는가
6. Nano-SIM, ESD, USB 보호, PWRKEY/RESET과 50 Ω RF 경로가 exact module guide와 맞는가

KC는 합법 사용 판단에 중요하지만 **KC가 있다고 한국 통신사 attach와 학교 시연 성공까지 보장하는 것은 아니다.** 반대로 band가 겹치거나 국내 사용자 사례가 있어도 통신사 공식 개통 조건을 대신하지 못한다.

## 3. 결론 한 장 요약

현재 `JLC 공개재고 + JLC SMT + Pi/Linux + 한국 RF/통신사 근거 + 공개 reference design`을 모두 완전히 닫은 exact LTE 부품은 찾지 못했다.

| 분류 | 현재 선두 | 이유 | 남은 치명 조건 |
|---|---|---|---|
| JLC·크기·최신 Linux 선두 | Quectel `EG916QGLLC-N03-SNNSA`, `C22461901` | 26.5 × 22.5 mm, JLC stock 62, SMT, Linux 2.6~6.7, ECM/RNDIS, KC 표기, 단일 main LTE 안테나 | SKT/KT/LGU+ 인증·실제 attach 근거 없음. hardware/reference/footprint 원문은 Quectel 로그인 필요 |
| 공개 실장·Pi 보조근거 균형 | SIMCom `SIM7600E`, `C2995536` | JLC stock 39, SMT, 공식 Linux·ECM/RNDIS, exact SIM7600E 상용 Pi HAT 자료, 한국 적용지역 표기 | KC 원문 미열람, 국내 통신사 공식 승인 없음, 30 × 30 mm와 높은 조립 난이도 |
| 한국 통신사 확실성 선두 | Quectel `EC21-KL` 계열 | Quectel/M2MNet 자료에 한국형, KC, SKT·KT·LGU+ 또는 SKT/KT 인증 명시 | JLC exact `EC21KLFA-512-SKT/C6029645` stock 0, pre-order, package/전압/조립방식 메타데이터가 공식 자료와 충돌 |
| 저가·소형 도박 후보 | SIMCom `A7670E-LASC`, `C46467016` | 24 × 24 mm, JLC stock 56, SMT, 공식 Linux·USB와 reference 자료 | exact KC와 한국 통신사 attach 근거 없음. suffix/revision 고정 필요 |

따라서 지금은 한 부품을 “확정”할 단계가 아니다. **JLC 표면실장 기술 후보는 EG916Q-GL과 SIM7600E 두 개로 좁히고, EC21-KL은 국내망 성공 기준품으로 유지**한다. A7670E-LASC는 가격·면적을 위해 망 성공 근거를 포기해야 할 때만 선택하는 도박 후보다.

## 4. exact 후보 비교

재고·가격은 2026-09-07 JLC live page 확인값이며 주문 시 변한다. `stock`은 JLC 조립용 부품 재고이지 한국으로 단품 배송된다는 뜻이 아니다.

| 제조사 P/N | JLC/LCSC | package·조립 | 재고·1개 가격 | 한국 관련 근거 | Pi 5/Linux 근거 | 현재 판정 |
|---|---|---|---|---|---|---|
| Quectel `EG916QGLLC-N03-SNNSA` | `C22461901` | LGA/SMD, 126 pads, Extended, Standard only, MSL 3, X-ray required, EasyEDA symbol/footprint 있음 | stock 62, 주문가능 57, min 1, US$17.7252 | 공식 spec에 `Korea: KC`, B1/3/5/7/8 포함. 공식 carrier 목록은 Verizon/AT&T/T-Mobile/Vodafone뿐이며 한국 3사는 없음. 2026-06-30 이후 duplex filter 변경 PCN 대상 | 공식 Linux 2.6~6.7, USB serial/ECM/RNDIS. Linux guide에 VID `2c7c`, PID `6007`과 usbnet mode 명시. Pi 5 실기 자체는 미확인 | **강한 조건부 후보** |
| SIMCom `SIM7600E` | `C2995536` | SMD-87P, Extended, Standard only, difficulty High, MSL 3, EasyEDA symbol/footprint 있음 | stock 39, 주문가능 32, min 1, US$40.2113 | B1/3/5/7/8/20. 공식 download 목록에 exact KC 파일명이 있으나 제품 인증표에는 KC가 없고 원문은 로그인 필요. 한국 통신사 공식 승인은 미확인 | 공식 Linux·NDIS/RNDIS/ECM. exact SIM7600E Waveshare HAT가 한국 적용지역과 RPi Raspbian driver-free를 표기하지만 raw PCBA 및 Pi 5의 직접 증명은 아님 | **증거 균형 후보·미확정** |
| Quectel `EC21KLFA-512-SKT` | `C6029645` | JLC 표기는 package `-`, Wave Soldering, Economic/Standard, MSL 3 | stock 0, pre-order, 추정 US$45.9810 | EC21-KL은 제조사·국내 공급사 자료에 한국형/KC/국내 통신사 인증이 명시되어 망 성공 근거가 가장 강함 | 공식 EC21 series Linux USB 지원. Pi 5 exact 실기는 미확인 | **한국 기준품이나 현재 JLC one-stop 탈락** |
| SIMCom `A7670E-LASC` | `C46467016` | SMD 24 × 24 mm, Extended, Economic/Standard, EasyEDA symbol/footprint 있음 | stock 56, 주문가능 56, min 1, US$7.2512 | B1/3/5/7/8/20이나 exact KC·국내 3사 승인은 미확인 | 공식 Linux, USB 2.0, RNDIS/ECM. A7670E 상용 Pi HAT 자료는 있으나 exact LASC raw PCBA 증명은 아님 | **도박 후보** |

근거:

- [Quectel EG916Q-GL 공식 제품 사양](https://www.quectel.com/blog/document/lte-cat-1-bis-eg916q-gl/), [공식 제품·자료 목록](https://www.quectel.com/product/lte-cat-1-bis-eg916q-gl/), [공식 Linux USB driver guide](https://www.quectel.com/content/uploads/2024/04/Quectel_UMTS_LTE_5G_Linux_USB_Driver_User_Guide_V3.2.pdf), [JLC C22461901](https://jlcpcb.com/partdetail/Quectel-EG916QGLLC_N03SNNSA/C22461901), [Quectel 2026-06 key-component change PCN mirror](https://www.mouser.com/PCN/Quectel_Wireless_Solutions_Quectel_PCN202605220001EN01_EG916Q_GL_Key_Component_Change_Notification.pdf)
- [SIMCom SIM7600X 공식 제품](https://en.simcom.com/product/SIM7600X.html), [SIM7600E KC 파일명이 있는 공식 목록](https://www.simcom.com/technical_files-p7.html?filetype=0&pro_cat=0&pro_li=15&time=0), [JLC C2995536](https://jlcpcb.com/partdetail/SIMCom_WirelessSolutions-SIM7600E/C2995536), [Waveshare SIM7600X HAT 자료](https://www.waveshare.com/wiki/SIM7600G-H_4G_HAT)
- [Quectel EC21 series 공식 제품](https://www.quectel.com/product/lte-ec21-series/), [M2MNet EC21-KL brochure](https://www.m2mnet.net/include/download.jsp?af=1637556903385_527.pdf&path=%2Fupload%2Fproduct%2F&vf=Brochure_EC21-KL_Ver10.pdf), [JLC C6029645](https://jlcpcb.com/partdetail/Quectel-EC21KLFA_512SKT/C6029645)
- [SIMCom A7670X 공식 제품](https://cn.simcom.com/product/A7670X.html), [JLC C46467016](https://jlcpcb.com/partdetail/48581775-A7670ELASC/C46467016), [Waveshare A7670E HAT 자료](https://www.waveshare.com/wiki/A7670E_Cat-1_HAT)

## 5. 첫 PCB 성공 가능성을 가르는 항목

### 5.1 전원

SIM7600E 공식 hardware design V1.09는 VBAT 3.4~4.2 V, typ. 3.8 V, 송신 peak 2 A와 VBAT 3.4 V 미만 강하 금지를 요구한다. 2 A 공급이 가능하면 총 bulk 300 µF 초과, 그렇지 않으면 통상 1000 µF를 제시하고, module 근처 0.1 µF와 1 µF MLCC 및 2 mm 초과 VBAT trace를 권장한다. 이 값은 **SIM7600E에만** 적용한다. EG916Q나 A7670에 복사하지 않는다.

EG916Q-GL은 공개 spec에서 3.3~4.3 V, typ. 3.8 V까지 확인됐지만 peak와 exact bulk/reference 값은 로그인된 hardware design/reference design을 얻기 전 BOM에 넣지 않는다. 이 공백 때문에 EG916Q를 회로도 부품으로 바로 확정할 수 없다.

### 5.2 USB와 Pi 5

- 데이터 경로는 GPIO UART보다 Pi 5 USB 2.0을 우선한다. LTE data와 양방향 relay가 목적이므로 USB의 재연결·network interface 자동 복구가 유리하다.
- `Linux 지원`은 `Raspberry Pi OS 현재 kernel에서 무수정 동작`과 같은 말이 아니다.
- EG916Q-GL은 공식 Linux guide의 exact VID/PID와 ECM/RNDIS 설정이 있어 software 증거는 강하다. 다만 Pi 5에서 전원 재인가·모뎀 reset·USB 재열거까지 검증한 exact carrier 자료는 찾지 못했다.
- SIM7600E는 상용 Pi HAT와 Raspbian 자료가 있어 보조근거가 더 많다. 그러나 HAT의 regulator·power sequence·USB 배선을 raw SMT 설계가 자동으로 상속하지 않는다.

### 5.3 USIM·통신사

한국용 밴드 중첩만으로 개통을 보장할 수 없다. SKT 안내는 비휴대전화 LTE 단말에서 지점·대리점의 기기변경과 APN 설정이 필요할 수 있음을 명시한다. 그러므로 임의의 휴대전화 USIM을 꽂아 보는 것을 발주 근거로 사용하지 않는다.

부품 확정 전에 사용할 통신사나 IoT/M2M 회선 공급자에게 다음을 **exact 주문코드 기준으로 서면 확인**해야 한다.

- `EG916QGLLC-N03-SNNSA` 또는 `SIM7600E` IMEI/TAC 등록 가능 여부
- 시제품 2회선 또는 5회선 data USIM 개통 방식
- APN, IPv4/CGNAT, 월 데이터와 휴면·세션 제한
- 기기변경/OMD 등록 필요 여부와 학교 시연 전 처리 기간
- 동일 회선 두 개에서 중앙 서버로 동시 outbound TCP/UDP/WebSocket이 가능한지

공식 참고: [SKT 타기기 유심기변·APN 안내](https://m.tworld.co.kr/customer/svc-info/service/detail?code=C00023), [SKT 유심 문제 해결 안내](https://shop.tworld.co.kr/magazine/sim/sim-troubleshooting.html)

### 5.4 안테나

- LTE main 50 Ω 경로와 U.FL 계열 board connector, pigtail, 외부 panel SMA antenna를 한 RF chain으로 검증한다.
- 사용자 요구대로 외부 안테나는 LTE 1개와 로컬 무선 1개를 유지한다.
- EG916Q-GL Cat 1 bis는 공식 spec상 main LTE 안테나 하나다. 이 조건에는 가장 자연스럽다.
- EG916Q-GL의 exact 주문코드는 2026-06-30 이후 duplex filter 변경 출하 대상이다. 변경 자체를 결함으로 해석하지 않지만, JLC lot가 변경 전/후 어느 쪽인지와 동일 KC·RF tuning 조건이 적용되는지는 Quectel/JLC에 확인한다.
- SIM7600E hardware guide에는 MAIN/AUX/GNSS RF가 있고 diversity 권고가 있다. MAIN 한 개만 사용했을 때 한국 학교 환경의 margin 감소가 허용되는지는 SIMCom 서면 답변 또는 exact carrier 설계 근거가 필요하다.
- 안테나의 `LTE 지원` 표기만으로 통과시키지 않고 B1/3/5/7/8의 efficiency/VSWR, cable loss, ground-plane 조건과 connector 정격을 확인한다.

## 6. 양방향 음성 적합성

LTE 후보 네 종류의 Cat 1/Cat 1 bis 최대 속도는 SAFIRA의 메시지량보다 훨씬 크다. 따라서 LTE 칩셋의 nominal throughput은 후보를 가르는 기준이 아니다.

실제 차이는 다음에서 생긴다.

- 두 Pi가 각각 중앙 서버에 **outbound 연결**을 유지한다. 이는 한국 이동통신망의 CGNAT 환경에서도 서버에서 단말로 새 inbound 연결을 여는 구조보다 안전하다.
- 한 단말이 10초 이하 Opus chunk를 올리는 중에도 반대편 chunk를 내려받고 재생할 수 있도록 upload/download queue를 분리한다.
- 모뎀 USB reset, 망 재attach와 server reconnect가 자동으로 되어야 한다.
- `10 Mbps/5 Mbps`는 PHY·서비스 상한이며 학교에서의 실제 지연·jitter·packet loss·재접속 시간을 별도로 기록한다.

즉, **후보 모듈들은 대역폭 면에서는 모두 전이중 음성에 충분하다. 시흥 성공 여부는 처리량보다 국내망 등록, 전원, 안테나와 Linux 복구성에 달려 있다.**

## 7. 현재 순위와 다음 조사 게이트

현 시점의 권고 순위는 하나의 숫자로 합치지 않는다.

1. `EG916Q-GL/C22461901`: JLC 일괄실장·크기·Linux·단일 LTE 안테나 관점 1순위. 국내 3사 attach 서면 근거와 exact hardware design 확보 전 미확정.
2. `SIM7600E/C2995536`: 공개 Pi 자료와 SIMCom 회로근거 관점 1순위. KC 원문·국내 통신사 attach·단일 main antenna 조건과 JLC lot 대조 전 미확정.
3. `EC21-KL`: 한국 통신사 확실성의 기준품. JLC stock 0과 메타데이터 충돌 때문에 현재 direct SMT one-stop에서는 제외.
4. `A7670E-LASC/C46467016`: 가격·면적 대안. 국내망 성공 근거를 못 얻은 채 선택하면 명시적 도박이다.

다음에는 제조사/통신사에 실제 메시지를 보내지는 않고, 아래 답변을 받을 수 있는 공식 문의처와 정확한 문의 문장을 준비한다.

- Quectel: `C22461901` exact ordering code의 한국 SKT/KT/LGU+ attach·firmware profile, 5대 소량 지원, hardware/reference/footprint 제공 여부
- SIMCom: `C2995536` lot의 hardware/firmware revision, `SIM7600E_KC_Certificate_2020` 적용범위, 한국 통신사·단일 main antenna 지원
- JLCPCB: 두 후보의 5대 조립 가능 수량, supplied reel top marking, X-ray/void 기준, footprint origin/rotation 확인 가능 여부
- 국내 회선 공급자: exact module IMEI/TAC의 data USIM 개통·APN·OMD 조건

이 네 묶음 중 하나라도 답을 얻지 못하면 `PCB가 오면 바로 동작`을 보장할 근거는 닫히지 않는다. 그 경우 사용자는 `EG916Q-GL의 국내망 위험`, `SIM7600E의 인증·안테나·고난도 조립 위험`, 또는 `EC21-KL carrier/consign의 조립·공간 위험` 중 어떤 위험을 감수할지 결정해야 한다.

## 8. 정지점

LTE 발주부품, 회로값, footprint와 antenna chain을 아직 확정하지 않는다. 이 조사에서는 KiCad, 회로도, PCB layout, Gerber와 주문을 만들거나 변경하지 않았다.
