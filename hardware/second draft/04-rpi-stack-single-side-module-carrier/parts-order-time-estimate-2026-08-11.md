# 04 필요 물품, 예상 가격, 도착 기간

작성 기준일: 2026-08-11

## 주문 방식 추천

현재는 JLCPCB fabrication only를 추천한다. ESP32, PCM5102A, PAM8403은 JLC가 실장할 부품이 아니라 네가 가진 module을 socket에 꽂는 구조다. 따라서 bare PCB만 받고, socket/header, XH connector, 저항, 커패시터는 직접 납땜하는 방식이 가장 현실적이다.

## 새로 준비할 물품

| 구분 | 품목 | 수량 | 예상가 | 비고 |
|---|---|---:|---:|---|
| PCB | 04번 Gerber/Drill fabrication | JLC 최소 5장 가능성 높음 | 제조 $2~$10대 + 배송 | JLC 견적 화면에서 최종 확인 |
| 마이크 | INMP441 I2S MEMS module | 3개 | 약 42,000원 | Coupang 후보 1개 약 14,000원 기준 |
| module socket | 2.54mm female socket header strip | 2~3줄 | 약 880~1,320원 | ESP32, PCM, PAM socket용 |
| module pin | 2.54mm male pin header strip | 1~2줄 | 약 100~200원 | module에 pin이 없으면 필요 |
| INMP 커넥터 | XH 2.50mm 5P wafer | 3~4개 | 약 165~220원 이상 | 실제 MOQ와 배송기간 확인 |
| speaker/5V 커넥터 | XH 2.50mm 2P wafer | 3개 이상 | 약 1,650원 이상 | 후보 MOQ 50개 가능성 있음 |
| harness | XH 5P cable | 3~4개 | 약 2,400~3,200원 | 한쪽은 INMP에 납땜 가능 |
| harness | XH 2P cable | 3~4개 | 약 1,200~1,600원 | speaker L/R, 5V input용 |
| capacitor | 0.1uF 0805 MLCC | 10개 | 약 220원 | INMP local decoupling |
| capacitor | 1uF 0805 MLCC | 10개 | 약 220원 | mic rail, amp rail 보조 |
| capacitor | 100uF 16V radial, 5mm pitch | 1~3개 | 약 616~1,848원 | PAM8403 5V bulk |
| resistor | 100k 0805 | 10개 | 약 550원 | SD/input pull-down |
| jumper | 2.54mm jumper shunt | 5개 | 약 200원 | 3V3 source, DAC VIN 선택 |
| 기구 | Raspberry Pi standoff set | 1세트 | 보유 여부 확인 | UPS, Pi, cooler, carrier 적층 |

## 보유 또는 지정품

- ESP32-WROOM-32D DevKitC: 보유
- PCM5102A DAC module: 보유 또는 지정 구매품
- PAM8403 amplifier module: 보유
- 8 ohm speaker 2개: 보유
- Raspberry Pi UPS 5V output harness: 구매 예정 또는 지정품

## 예상 총액

| 범위 | 예상 |
|---|---:|
| 주변부품만, INMP 제외 | 약 17,000~25,000원 |
| INMP441 3개 포함 | 약 59,000~70,000원 |
| JLC fabrication과 express 배송 포함 | 약 80,000~120,000원 범위 예상 |

정확한 금액은 JLC 업로드 화면, 배송 방법, 쿠폰, DeviceMart/Coupang 배송비, 해외 준비상품 분할 출고 여부에 따라 달라진다.

## 도착 기간 예상

2026-08-12에 주문한다고 가정한다.

| 항목 | 예상 기간 | 서울 도착 예상 |
|---|---|---|
| JLC fabrication only, express 배송 | 제작 1~2일 + 배송/통관 3~6일 | 2026-08-18~21 전후 |
| JLC 저가 배송 | 제작 1~2일 + 배송/통관 2~4주 이상 | 2026-08-27 이후 가능 |
| DeviceMart 국내 재고품 | 준비 후 1~3영업일 | 2026-08-14~19 전후 |
| DeviceMart 해외 준비상품 | 1~2주 표기 가능 | 2026-08-21~28 전후 |
| Coupang 소형 부품 | 판매자별 1~3일 가능 | 주문 화면 확인 |

JLCPCB는 배송 시간은 통계 기반 추정이며, 국제 배송의 세금/관세는 별도라고 안내한다. Air Mail은 현지 통관에서 5~7영업일 동안 추적 업데이트가 없을 수 있다고 안내한다.

## 근거 링크

- JLCPCB shipping: https://jlcpcb.com/help/article/shipping-methods-and-delivery-time
- JLCPCB PCB assembly overview: https://jlcpcb.com/pcb-assembly
- JLCPCB assembly price: https://jlcpcb.com/help/article/pcb-assembly-price
- JLCPCB prototype price promo: https://jlcpcb.com/ads/pcb-manufacturer-comparison?style=v2
- ESP32 DevKitC WROOM-32D: https://www.devicemart.co.kr/goods/view?no=15313999
- PAM8403 module: https://www.devicemart.co.kr/goods/view?no=1326893
- PCM5102A module: https://www.coupang.com/vp/products/7206616240?vendorItemId=85374301215
- Speaker: https://www.devicemart.co.kr/goods/view?no=12732264
- Raspberry Pi UPS 후보: https://m.devicemart.co.kr/goods/view/15379132
