# 85 × 56 mm 적층 통신 보드용 로컬 무선 후보 정정 — 2026-09-07

> 상태: 사용자 기구 조건을 반영한 후보 재분류. 회로도, PCB, Gerber, 발주 BOM과 부품 주문은 아직 확정하지 않는다.
>
> **우선순위:** P0는 시흥 학교 실제 시연 성공이고, 1~5 km는 제품화 잠재력을 설명하는 P1 조사 목표다.

## 1. 정정된 목표

장거리 로컬 무선은 별도 공유기나 실외 CPE가 아니라 SAFIRA 본체 안에 들어가야 한다.

- 새 통신 PCB 외곽은 Raspberry Pi 수준인 약 85 × 56 mm를 넘기지 않는다.
- SAFIRA 기존 보드 위에 스탠드오프로 통신 PCB 한 층을 추가하는 구조를 우선한다.
- Raspberry Pi 5에는 active cooler가 있으므로 통신 PCB를 GPIO HAT처럼 Pi 위에 직접 꽂지 않는다. Pi의 2 × 20 GPIO/SPI 또는 USB는 별도 harness로 연결한다.
- LTE 안테나와 로컬 안테나는 독립된 두 개이며, U.FL 계열 pigtail을 통해 케이스 양옆의 panel SMA로 빼는 구성을 우선 검토한다.
- PCB 밖에 공유기급 장비를 추가하는 방식과 보드 외곽을 크게 넘기는 dongle은 실제 후보에서 제외한다.

이에 따라 `EAP215-Bridge KIT`는 최대 5 km가 가능한 비교 기준으로만 남기고 탈락시킨다. `uHaLow`도 25.1 × 89 × 11.5 mm라 85 mm 외곽을 넘으므로 현재 적층 구조에는 맞지 않는다.

## 2. 소형 후보 재분류

| 후보 | 크기·구조 | 한국 사용 근거 | Pi 5·전이중 경로 | JLC/조달 | 거리 근거 | 현재 판정 |
|---|---|---|---|---|---|---|
| SJIT `WHM110A` | SMD PAD, 14 × 17.5 × 2.5 mm | KOR USN1, module KC `R-R-sJh-WHM110A`, 921.5/922.5 MHz 자료 | SPI/UART, Newracom host driver 계열. Pi 4 중심 공개자료는 있으나 Pi 5 exact 조합은 공급사 확인 필요 | LCSC/JLC exact 검색 0건. SJIT 직접 공급 후 JLC consign 또는 별도 SMT 필요 | 공개 제품은 km급 보장 수치를 제시하지 않음 | **85 × 56 mm 한국형 1순위 조사 후보** |
| Quectel `FGH100MABMD` | LGA, 13 × 13 × 2.2 mm | 850~950 MHz hardware이나 ABMD 기본 BCF와 인증이 한국용으로 닫히지 않음 | SPI/SDIO. Pi 5 exact 성공 근거 없음 | LCSC/JLC 공개 부품 `C23509203` | 제품의 최대 PHY는 거리별 goodput 근거가 아님 | **기구·JLC는 통과, 한국·software 탈락** |
| SJIT `WHM300A` | 제조사 저장소가 `KR Low Power M.2 Module`로 명명 | 한국형이라고 명명됐지만 exact KC·datasheet 공개 파일을 찾지 못함 | interface와 Pi 5 지원 미확정 | 공개 판매처·재고·납기 미확정 | 미확정 | **소형 carrier 문의 1순위** |
| Seeed `Wio-WM6108` | full-size mini-PCIe급으로 약 30 × 51 mm, 별도 socket 필요 | 공식 판매 옵션이 US915/EU868이고 한국 옵션 없음 | SPI/USB variant. 공개 Pi 4 SPI 오류 이력과 Pi 5 공백 | Seeed에서 즉시 구매 가능 | 공식 XIAO 자료는 최대 1 km LOS | **크기는 가능하지만 한국용 탈락** |
| SystemBase `uHaLow` | USB COM 완성품, 25.1 × 89 × 11.5 mm | 국내 KC·동봉 안테나·1.5 km LOS | transparent serial/TCP/UDP 가능성. Pi 5 exact 확인 필요 | 국내 구매 가능 | 최대 1.5 km LOS | **외곽 89 mm로 기구 탈락** |
| TP-Link `EAP215-Bridge KIT` | 한 유닛 약 79 × 60 × 224 mm | KC·국내 구매 | Ethernet/IP | 완제품 구매 | 최대 5 km 표기 | **공유기급 크기로 탈락** |

`WHM110A`가 1순위라는 뜻은 부품을 확정했다는 뜻이 아니다. 지금 확인된 후보 중 `작은 크기`와 `한국형 RF 자료`를 동시에 만족하는 정도가 가장 높다는 뜻이다.

`WHM110A`의 모듈 KC도 SAFIRA 완제품이 자동으로 합법이라는 뜻은 아니다. 인증에 포함된 firmware·출력·안테나와 동일하게 통합할 수 있는지, 완제품에 별도 적합성평가가 필요한지는 시험기관 또는 공급사 서면 확인 대상으로 남긴다.

근거: [SJIT WHM110A 공식 제품 정보](https://sjit.company/engproducts/en-smart_iot/), [SJIT WHM110A 자료·KC 저장소](https://github.com/Support-SJI/WiFi_Halow/tree/main/WHM110A), [JLCPCB WHM110A 검색](https://jlcpcb.com/parts/componentSearch?searchTxt=WHM110A), [Quectel FGH100M](https://www.quectel.com/product/wi-fi-halow-fgh100m/), [Seeed Wio-WM6108](https://www.seeedstudio.com/Wio-WM6108-Wi-Fi-HaLow-mini-PCIe-Module-p-6394.html), [SystemBase uHaLow](https://sysbas.com/usb-to-halow/?idx=12)

## 3. 85 × 56 mm 안에 넣는 구조 초안

현재 가장 공간 효율이 높은 연구 조합은 carrier 두 개를 나란히 꽂는 방식이 아니라, LTE 모듈과 `WHM110A`를 통신 PCB에 직접 실장하는 hybrid SMT다.

```text
SAFIRA 기존 보드
└─ standoff
   └─ 85 × 56 mm 통신 PCB 한 장
      ├─ LTE module + Nano-SIM + LTE power
      ├─ WHM110A + 전용 3.3 V + SPI/reset/interrupt
      ├─ Pi 2 × 20 GPIO harness 또는 USB 연결부
      ├─ LTE U.FL ─ pigtail ─ 측면 SMA
      └─ Local U.FL ─ pigtail ─ 반대쪽 측면 SMA
```

면적만 보면 `SIM7600E` 약 30 × 30 mm와 `WHM110A` 14 × 17.5 mm는 85 × 56 mm 안에 배치할 수 있다. 다만 Nano-SIM 접근부, LTE 순간전류용 전원·벌크 캐패시터, HaLow 전원, 두 RF keepout과 pigtail 굽힘 반경이 필요하므로 아직 `배치 가능 확정`은 아니다. 회로도를 만들기 전에 블록 크기만 사용하는 placement feasibility 검토가 필요하다.

carrier 방식을 택하면 LTE carrier와 full-size mini-PCIe HaLow carrier를 같은 평면에 두기는 어렵다. 한 개를 추가 mezzanine으로 더 올리거나 board edge 밖으로 돌출시켜야 하므로 사용자가 말한 `한 층 추가` 조건에서는 direct SMT 또는 작은 M.2 carrier가 더 적합하다.

## 4. WHM110A의 5 km 가능성을 현재 확정할 수 없는 이유

`WHM110A`의 한국 자료는 최대 송신출력과 수신감도 근거는 주지만 5 km 제품 보증을 주지 않는다. 922.5 MHz, 송신 14 dBm, 수신감도 -105 dBm을 사용한 단순 자유공간 계산에서 5 km 손실은 약 105.7 dB이고 안테나 이득·케이블 손실을 모두 0으로 놓은 이상적 link margin은 약 13 dB다.

이 계산은 `5 km LOS가 물리적으로 완전히 불가능하지는 않다`는 screening일 뿐 합격 근거가 아니다. 사람 몸 높이에서 Fresnel zone이 막히거나 사용자가 몸을 돌리고, 케이스·pigtail·안테나 손실과 다중경로가 겹치면 이 여유는 사라진다. 또한 -105 dBm은 가장 견고한 저속 MCS 조건이므로 그 지점에서 양방향 Opus에 필요한 실제 goodput이 남는지도 별도 문제다.

따라서 다음 두 자료 없이는 1 km 또는 5 km 부품으로 확정하지 않는다.

1. `WHM110A` 한국 설정과 KC 허용 안테나로 측정한 거리별 UDP goodput·packet loss·latency 자료
2. 두 방향 합계 100 kbit/s 이상을 30분 유지한 AP/STA 동시 traffic 자료 또는 제조사 서면 보증

## 5. 조달 방식별 현실적인 경로

### A. WHM110A consign hybrid

SJIT에서 `WHM110A`와 spare를 구매해 JLCPCB customer-supplied parts로 보내고 나머지 부품과 함께 실장하는 방식이다. 가장 작고 한국 RF 근거가 강하지만, JLC 공개재고 one-stop은 아니며 SJIT 포장단위·MSL·JLC 수령·bake·X-ray 조건을 닫아야 한다.

### B. 한국형 소형 carrier

SJIT 저장소가 이름만 공개한 `WHM300A KR Low Power M.2 Module`의 실제 판매 여부를 확인하고, 85 × 56 mm 통신 PCB에 socket으로 장착하는 방식이다. 교체 가능성이 장점이지만 exact 크기, key, interface, KC, antenna와 Pi driver가 모두 미확정이다.

### C. FGH100MABMD JLC direct SMT

기구와 JLC 조립은 가장 쉽지만 한국용 BCF·인증과 Pi 5 driver가 해결되지 않았다. 이 두 문제가 서면으로 해결되지 않으면 작은 크기만 보고 선택하지 않는다.

## 6. 공급사에 확인할 항목

### SJIT/Newracom

- `WHM110A`, 제조사 P/N `WSWHM110A00`을 시제품 5대와 실장 손실 여유분까지 공급할 수 있는지, MOQ·단가·납기·reel 포장
- JLCPCB consign 전달 허용 여부와 MSL, bake, reflow, AOI/X-ray 요구조건
- 최신 reference schematic, land pattern, power/reset/boot strap, antenna reference와 허용 안테나 P/N·gain
- Raspberry Pi 5, Raspberry Pi OS 64-bit의 exact kernel, driver commit, firmware, board data와 SPI 성공 이력
- 한국 설정에서 AP/STA 양방향 UDP 100 kbit/s 이상 연속 운용 가능 여부
- 1 km와 5 km LOS 거리 시험의 antenna, 설치 높이, MCS, channel, output, goodput, loss와 latency
- `WHM300A`의 exact P/N, 크기, connector key, host interface, KC, 구매수량과 납기

### JLCPCB

- `WHM110A` customer-supplied parts의 최소 수량, spare 요구량과 5대 PCBA 접수 가능 여부
- 14 × 17.5 mm SMD module의 placement, reflow, MSL 처리와 inspection 가능 여부
- exact SJIT 포장상태로 접수 가능한지와 남은 부품 반환 방식

## 7. 현재 정지점

기구 방향은 `85 × 56 mm 적층 통신 PCB + 외부 안테나 2개`로 고정한다. 로컬 RF 부품은 다음 증거가 확보될 때까지 확정하지 않는다.

- `WHM110A`: Pi 5와 거리별 양방향 goodput + 소량 조달/JLC consign
- `WHM300A`: 실제 제품 자료·KC·구매 가능성
- `FGH100MABMD`: 한국 BCF/인증 + Pi 5 공개 성공 근거

현재 우선 조사 순서는 `WHM110A → WHM300A → FGH100MABMD`다. EAP215, uHaLow 완제품과 Wio-WM6108은 현재 기구·한국 조건에서 제외한다.
