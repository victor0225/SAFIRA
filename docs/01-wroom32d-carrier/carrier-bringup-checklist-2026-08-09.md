# Carrier PCB 제작 전 / 수령 후 Bring-up Checklist

작성일: 2026-08-09

## 제작 전 회로도 체크

- [ ] 1번 carrier board와 2번 full custom board 문서가 섞이지 않았는가?
- [ ] ESP32-S3-MINI, USB-C, USBLC6, BOOT/RESET, TLV62569 full custom 전원부가 carrier 필수 회로에 들어가지 않았는가?
- [ ] ESP32-WROOM-32D 개발보드 header pin 순서가 실물과 맞는가?
- [ ] `GPIO26 -> MIC_BCLK`가 맞는가?
- [ ] `GPIO25 -> MIC_WS`가 맞는가?
- [ ] `GPIO34 -> AMB_SD`가 맞는가?
- [ ] `GPIO35 -> VOICE_SD`가 맞는가?
- [ ] `GPIO27 -> AUD_BCLK`가 맞는가?
- [ ] `GPIO14 -> AUD_WS`가 맞는가?
- [ ] `GPIO22 -> DAC_DIN`이 맞는가?
- [ ] `J_VOICE pin3`이 `MIC_BCLK`가 아니라 `AUD_BCLK`에 연결되어 있는가?
- [ ] `J_VOICE pin4`가 `MIC_WS`가 아니라 `AUD_WS`에 연결되어 있는가?
- [ ] PCM5102A `BCK/LRCK`도 `AUD_BCLK/AUD_WS`에 연결되어 있는가?
- [ ] `SPK-`가 어떤 곳에서도 `GND` net에 연결되지 않았는가?
- [ ] 스피커 커넥터 silk가 `SPK+ / SPK- NOT GND`로 되어 있는가?
- [ ] 3V3 source jumper가 `DEV_3V3`와 `CARRIER_3V3` 중 하나만 선택하게 되어 있는가?
- [ ] PAM8403 전원은 `5V_IN`이며 개발보드 3V3에서 오지 않는가?
- [ ] INMP441과 PCM5102A 전원은 `3V3_AUDIO`로 통일되어 있는가?
- [ ] 모든 외부 커넥터에 방향 표시, pin 1 표시가 있는가?
- [ ] 5V, 3V3, GND, I2S, amp 입력/출력 test pad가 있는가?

## 수령 후 전원 인가 전

- [ ] ESP32 개발보드를 꽂지 않은 상태에서 `5V_IN`과 `GND` short가 없는가?
- [ ] `3V3_AUDIO`와 `GND` short가 없는가?
- [ ] `SPK+`와 `GND` short가 없는가?
- [ ] `SPK-`와 `GND` short가 없는가?
- [ ] `SPK+`와 `SPK-` 사이 저항이 비정상적으로 0옴에 가깝지 않은가?
- [ ] `JP_DEV_3V3`와 `JP_CAR_3V3`가 동시에 닫혀 있지 않은가?

## 1차 전원 테스트

- [ ] ESP32 개발보드 미장착 상태에서 5V 입력을 넣고 `TP_5V_IN`이 5V인지 확인한다.
- [ ] carrier regulator를 populate했다면 `TP_CARRIER_3V3`가 3.3V인지 확인한다.
- [ ] PAM8403 전원 핀에 5V가 들어가는지 확인한다.
- [ ] 과열 부품이 없는지 확인한다.

## ESP32 장착 후 테스트

- [ ] ESP32 개발보드를 socket에 꽂는다.
- [ ] 개발보드 Micro USB를 PC 또는 Raspberry Pi에 연결한다.
- [ ] carrier 5V 입력과 개발보드 GND가 공통인지 확인한다.
- [ ] `DEV_3V3` 선택 상태라면 `TP_3V3_AUDIO`가 3.3V인지 확인한다.
- [ ] 기존 PlatformIO firmware를 업로드한다.
- [ ] serial monitor에서 boot log가 정상인지 확인한다.

## 입력 테스트

- [ ] 주변음 L/R INMP441만 연결하고 기존 mic capture가 정상인지 확인한다.
- [ ] `AMB_SD`에서 좌우 RMS 변화가 분리되는지 확인한다.
- [ ] 사용자 INMP441 connector는 `AUD_BCLK/AUD_WS/VOICE_SD` 배선 continuity만 먼저 확인한다.
- [ ] I2S1 full-duplex firmware를 올리기 전에는 `VOICE_SD` 음성 수신이 검증되지 않은 상태로 취급한다.

## 출력 테스트

- [ ] 스피커 연결 전 `AUD_BCLK`, `AUD_WS`, `DAC_DIN` 신호가 나오는지 확인한다.
- [ ] 스피커를 연결한다.
- [ ] `volume 0.01` 수준부터 tone 출력 테스트를 진행한다.
- [ ] `SPK-`를 oscilloscope나 multimeter 측정 시 GND처럼 사용하지 않는다.
- [ ] PAM8403 발열과 출력 잡음을 확인한다.

## loopback 테스트

- [ ] `--output ambient --esp-inmp-speaker` 경로가 20초 이상 중단 없이 동작하는지 확인한다.
- [ ] 저장된 `ambient_left.wav`, `ambient_right.wav`가 정상인지 확인한다.
- [ ] 스피커 출력에서 툭툭 끊김이 없는지 확인한다.
- [ ] 지연 시간이 MVP 시연에 허용 가능한지 메모한다.

## 판정

carrier v1 합격 기준:

- [ ] ESP32 개발보드가 carrier socket에서 정상 boot된다.
- [ ] INMP441 주변음 L/R 입력이 정상 수집된다.
- [ ] PCM5102A/PAM8403을 통해 스피커 출력이 난다.
- [ ] USB serial loopback이 20초 이상 realtime에 가깝게 유지된다.
- [ ] `SPK-` 오배선 위험이 문서/실크/회로에서 제거되어 있다.
- [ ] 사용자용 3번째 INMP441은 `AUD_BCLK/AUD_WS/VOICE_SD` connector/net/test pad까지 준비되어 있고, I2S1 full-duplex 펌웨어 검증 필요 항목으로 남아 있다.
