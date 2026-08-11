# V10 주변 부품 및 구매 링크

링크와 재고는 2026-08-11 참고값이다. 주문 화면에서 재고, 최소 주문 수량, lead time을 다시 확인한다. 가격은 VAT 포함 참고값이며, 배송비와 PCB 제작비는 아래 총액에서 별도로 계산한다.

## 이미 보유 또는 지정한 module

| 품목 | 수량 | 용도 | 링크 |
|---|---:|---|---|
| ESP32 DevKitC WROOM-32D V4 | 1 | USB serial audio bridge | [DeviceMart](https://www.devicemart.co.kr/goods/view?no=15313999) |
| PCM5102A DAC module | 1 | I2S stereo DAC | [Coupang](https://www.coupang.com/vp/products/7206616240?vendorItemId=85374301215) |
| PAM8403 module | 1 | stereo class-D amplifier | [DeviceMart](https://www.devicemart.co.kr/goods/view?no=1326893) |
| 8 ohm 3 W speaker | 2 | headset L/R speaker | [DeviceMart](https://www.devicemart.co.kr/goods/view?no=12732264) |
| X1200 v1.2 UPS | 1 | Raspberry Pi power, carrier 5V output source | [DeviceMart](https://m.devicemart.co.kr/goods/view/15379132) |

## V10 carrier에 실장할 주변 부품

| ref | 사양 | 수량 | 선택 이유 | 구매 후보 |
|---|---|---:|---|---|
| `C_AMB_L_0U1`, `C_AMB_R_0U1`, `C_VOICE_0U1` | 0.1uF, 50V, X7R, 0805 | 3 | 각 INMP441 VDD-GND local decoupling | [Samsung CL21B104KBCNNNC](https://www.devicemart.co.kr/goods/view?no=7227680), 10개 구매 시 약 220원 |
| `C_MIC_BULK_1U`, `C_AMP_5V_1U` | 1uF, 25V, X7R, 0805 | 2 | microphone rail bulk, PAM high-frequency supply decoupling | [Samsung CL21B105KAFNNNE](https://www.devicemart.co.kr/goods/view?no=7227864), 10개 구매 시 약 220원 |
| `C_AMP_5V_100U` | 100uF, 16V, radial, 5mm lead pitch | 1 | PAM low-frequency load transient buffer | [Panasonic EEU-FR1C101B](https://www.devicemart.co.kr/goods/view?no=15948310), 1개 약 616원 |
| `R_AMB_SD_PD`, `R_VOICE_SD_PD`, `R_AMP_INL_PD`, `R_AMP_INR_PD` | 100k, 1%, 0805 | 4 | shared INMP SD idle level과 amp input startup state | [TE CRG0805F100K](https://www.devicemart.co.kr/goods/view?no=8189071) |
| mic connector | XH 2.50mm, vertical 5P wafer | 3 | ambient L/R, voice harness | [XH 5P wafer](https://www.devicemart.co.kr/goods/view?no=15940178) |
| speaker and 5V connector | XH 2.50mm, vertical 2P wafer, 3A or higher | 3 | speaker L, speaker R, UPS 5V input | [XH 2P wafer, 3A](https://www.devicemart.co.kr/goods/view?no=15945554) |

## 구매 수량과 예상 상품가

아래 금액은 이미 보유한 ESP32, PCM5102A, PAM8403, 스피커 2개, UPS와 PCB fabrication 비용을 제외한 값이다. `최소`은 보드를 완성하는 데 필요한 수량이고, `권장`은 납땜 실수와 초기 bring-up 교체를 위한 예비품을 포함한다.

| 품목 | PCB 실장 최소 | 구매 최소 | 권장 구매 | 최소 상품가 | 권장 상품가 | 비고 |
|---|---:|---:|---:|---:|---:|---|
| 0.1uF 0805 MLCC | 3 | 10 | 10 | 220원 | 220원 | 10개 단가 기준 |
| 1uF 0805 MLCC | 2 | 10 | 10 | 220원 | 220원 | 10개 단가 기준 |
| 100uF 16V radial capacitor | 1 | 1 | 3 | 616원 | 1,848원 | 5mm lead pitch 확인 |
| 100k 1% 0805 SMD resistor | 4 | 10 | 10 | 550원 | 550원 | 보유한 THT 100k와 footprint가 다름 |
| XH 2.50mm 5P THT wafer | 3 | 3 | 4 | 165원 | 220원 | 현재 후보는 해외 1주일 표기 |
| XH 2.50mm 2P 3A THT wafer | 3 | 50 | 50 | 1,650원 | 1,650원 | 현재 후보의 실제 MOQ가 50개이며 해외 2주일 표기 |
| XH 5P female-to-female 20cm harness | 3 | 3 | 4 | 2,400원 | 3,200원 | [국내 약 3일 후보](https://www.devicemart.co.kr/goods/catalog?code=00110013&display_style=newlattice_b&iframe=&old_search_text=&page=2&popup=&sort=newly), 한쪽은 잘라 INMP에 납땜 가능 |
| XH 2P female-to-female 20cm harness | 3 | 3 | 4 | 1,200원 | 1,600원 | 같은 후보, speaker L/R 및 UPS 5V용 |
| 2.54mm 1x40 male pin header | 1 | 1 | 2 | 100원 | 200원 | [Coupang](https://www.coupang.com/vp/products/6594958201), PCM/PAM 및 jumper용으로 절단 |
| 2.54mm 1x40 female socket header | 2 | 2 | 3 | 880원 | 1,320원 | [Coupang](https://www.coupang.com/vp/products/7503333742), ESP32/PCM/PAM socket용으로 절단 |
| 2.54mm jumper shunt | 2 | 5 | 5 | 200원 | 200원 | 판매 최소 수량 5개 기준, `JP_3V3_SRC`와 `JP_DAC_VIN`용 |
| **합계, 배송비와 PCB 제외** |  |  |  | **약 8,201원** | **약 11,228원** | 가격 변동 가능 |

### 배송비를 포함한 예상

- DeviceMart 주문이 한 번에 묶인다고 가정하면 기본 배송비는 약 2,700원이다. 단, 해외 준비상품은 서로 다른 준비기간으로 분할 출고될 수 있으므로 주문 화면을 확인한다.
- 위 Coupang male header와 female socket은 서로 다른 판매자 후보라 각각 배송비가 붙으면 약 6,000원이 추가될 수 있다.
- 따라서 현재 후보를 그대로 나눠 주문할 때의 예상 결제 총액은 최소 약 16,901원, 권장 약 19,928원이다. 배송비를 합배송 가능한 판매자로 정리하면 이보다 내려간다.
- XH wafer 2종과 MLCC 2종은 현재 후보가 해외 준비상품이다. 특히 2P wafer 후보는 MOQ 50개라 `10개 이하, 3,000원 이하` 기준을 충족하지 못한다. `국내 빠른 배송`을 최우선으로 하면 wafer는 대체 후보를 찾거나 footprint를 바꾸는 별도 결정을 해야 한다.

## 반드시 같이 준비할 것

| 항목 | 수량 | 주의 |
|---|---:|---|
| 5P female housing + crimp wire | 최소 3 set, 권장 4 set | PCB wafer와 같은 2.50mm XH family/gender로 맞춘다. INMP441 쪽 SEL은 harness 밖에서 고정한다. |
| 2P female housing + crimp wire | 최소 3 set, 권장 4 set | speaker L/R, UPS 5V용. speaker cable의 `-`는 GND가 아니다. |
| 2.54mm female socket headers | 최소 1x40 strip 2개, 권장 3개 | ESP32 2열, PCM 2열, PAM 2열 분량으로 절단한다. 외부 XH connector와 다른 규격이다. |
| 2.54mm male pin headers | 최소 1x40 strip 1개, 권장 2개 | module에 납땜되어 있지 않다면 필요한 분량이다. 1x3 두 조각은 jumper base로 쓴다. |
| 2.54mm jumper shunt | 최소 2개, 구매 5개 | `JP_3V3_SRC`, `JP_DAC_VIN` 기본 설정용. PCB의 jumper pitch는 2.54mm다. |

## 전원 검토

- X1200 product 설명은 별도 XH 2P 5V output 2개와 최대 5.1V 5A 출력을 명시한다. carrier에는 이 별도 output만 쓴다.
- ESP32 DevKitC는 carrier 5V가 아니라 라즈베리파이와 연결한 Micro USB에서 전원을 받는다. 두 5V source를 병렬로 묶지 않는다.
- INMP441 3개는 3V3에서 약 수 mA 수준이므로 DevKitC 3V3 rail 부담은 작다. 반면 PAM8403 peak current는 speaker volume과 load에 따라 커지므로, AI inference를 동시에 실행할 때 UPS 5V가 흔들리지 않는지 실측한다.

## 구매 전 체크

- `EEU-FR1C101B`은 Panasonic 기준 5mm lead pitch라 V10 PTH footprint와 맞는다.
- XH series는 판매 페이지에서 2.50mm pitch로 표기된다. 2.54mm Dupont cable이나 2.00mm PH cable은 호환되지 않는다.
- board에는 XH locking body courtyard가 아직 완전한 제조사 라이브러리 footprint로 표현되지 않았다. pin pitch와 electrical pad는 맞췄지만, 주문 전 선택한 wafer의 body width와 latch 방향을 printout 위에서 마지막 확인한다.
- 현재 `XH2.54`라는 판매명과 실제 2.50mm XH pitch 표기가 혼용된다. wafer와 harness를 주문하기 전 1:1 출력 PCB 위에 실제 부품을 올려 pin pitch, body width, latch 방향을 확인한다.
