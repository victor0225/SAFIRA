# V7 주변 부품 및 구매 링크

링크와 재고는 2026-08-11 참고값이다. 주문 화면에서 재고, 최소 주문 수량, lead time을 다시 확인한다.

## 이미 보유 또는 지정한 module

| 품목 | 수량 | 용도 | 링크 |
|---|---:|---|---|
| ESP32 DevKitC WROOM-32D V4 | 1 | USB serial audio bridge | [DeviceMart](https://www.devicemart.co.kr/goods/view?no=15313999) |
| PCM5102A DAC module | 1 | I2S stereo DAC | [Coupang](https://www.coupang.com/vp/products/7206616240?vendorItemId=85374301215) |
| PAM8403 module | 1 | stereo class-D amplifier | [DeviceMart](https://www.devicemart.co.kr/goods/view?no=1326893) |
| 8 ohm 3 W speaker | 2 | headset L/R speaker | [DeviceMart](https://www.devicemart.co.kr/goods/view?no=12732264) |
| X1200 v1.2 UPS | 1 | Raspberry Pi power, carrier 5V output source | [DeviceMart](https://m.devicemart.co.kr/goods/view/15379132) |

## V7 carrier에 실장할 주변 부품

| ref | 사양 | 수량 | 선택 이유 | 구매 후보 |
|---|---|---:|---|---|
| `C_AMB_L_0U1`, `C_AMB_R_0U1`, `C_VOICE_0U1` | 0.1uF, 50V, X7R, 0805 | 3 | 각 INMP441 VDD-GND local decoupling | [Samsung CL21B104KBCNNNC](https://www.devicemart.co.kr/goods/view?no=7230426) |
| `C_MIC_BULK_1U`, `C_AMP_5V_1U` | 1uF, 25V, X7R, 0805 | 2 | microphone rail bulk, PAM high-frequency supply decoupling | [Samsung CL21B105KAFNNNG](https://www.devicemart.co.kr/goods/view?no=7231428) |
| `C_AMP_5V_100U` | 100uF, 16V, radial, 5mm lead pitch | 1 | PAM low-frequency load transient buffer | [Panasonic EEU-FR1C101B](https://www.devicemart.co.kr/goods/view?no=12954483) |
| `R_AMB_SD_PD`, `R_VOICE_SD_PD`, `R_AMP_INL_PD`, `R_AMP_INR_PD` | 100k, 1%, 0805 | 4 | shared INMP SD idle level과 amp input startup state | [TE CRG0805F100K](https://www.devicemart.co.kr/goods/view?no=8189071) |
| mic connector | XH 2.50mm, vertical 5P wafer | 3 | ambient L/R, voice harness | [XH 5P wafer](https://www.devicemart.co.kr/goods/view?no=15940178) |
| speaker and 5V connector | XH 2.50mm, vertical 2P wafer, 3A or higher | 3 | speaker L, speaker R, UPS 5V input | [XH 2P wafer, 3A](https://www.devicemart.co.kr/goods/view?no=15945554) |

## 반드시 같이 준비할 것

| 항목 | 수량 | 주의 |
|---|---:|---|
| 5P female housing + crimp wire | 3 set | PCB wafer와 같은 2.50mm XH family/gender로 맞춘다. INMP441 쪽 SEL은 harness 밖에서 고정한다. |
| 2P female housing + crimp wire | 3 set | speaker L/R, UPS 5V용. speaker cable의 `-`는 GND가 아니다. |
| 2.54mm female socket headers | ESP32 2열, PCM 2열, PAM 2열 분량 | 보유 module의 pin row와 실제 길이를 맞춰 절단한다. 외부 XH connector와 다른 규격이다. |
| 2.54mm male pin headers | module에 납땜되어 있지 않다면 필요한 분량 | socket에 꽂을 module 쪽에 사용한다. |
| 2.50mm jumper shunt 2개 | 2 | `JP_3V3_SRC`, `JP_DAC_VIN` 기본 설정용. PCB의 jumper pitch는 2.54mm이므로 이 두 jumper는 2.54mm shunt를 사용한다. |

## 전원 검토

- X1200 product 설명은 별도 XH 2P 5V output 2개와 최대 5.1V 5A 출력을 명시한다. carrier에는 이 별도 output만 쓴다.
- ESP32 DevKitC는 carrier 5V가 아니라 라즈베리파이와 연결한 Micro USB에서 전원을 받는다. 두 5V source를 병렬로 묶지 않는다.
- INMP441 3개는 3V3에서 약 수 mA 수준이므로 DevKitC 3V3 rail 부담은 작다. 반면 PAM8403 peak current는 speaker volume과 load에 따라 커지므로, AI inference를 동시에 실행할 때 UPS 5V가 흔들리지 않는지 실측한다.

## 구매 전 체크

- `EEU-FR1C101B`은 Panasonic 기준 5mm lead pitch라 V7 PTH footprint와 맞는다.
- XH series는 판매 페이지에서 2.50mm pitch로 표기된다. 2.54mm Dupont cable이나 2.00mm PH cable은 호환되지 않는다.
- board에는 XH locking body courtyard가 아직 완전한 제조사 라이브러리 footprint로 표현되지 않았다. pin pitch와 electrical pad는 맞췄지만, 주문 전 선택한 wafer의 body width와 latch 방향을 printout 위에서 마지막 확인한다.
