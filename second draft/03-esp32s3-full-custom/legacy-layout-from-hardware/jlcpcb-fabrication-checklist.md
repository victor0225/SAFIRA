# 2번 full custom JLCPCB 제작 전 체크리스트

## 현재 상태

2번 full custom board는 비교안이다. ESP32-S3-MINI 직접 실장, USB-C, 3.3V buck regulator, PCM5102A, PAM8403을 모두 한 보드에 넣는 구조라서 1번 carrier board보다 제작 리스크가 높다.

## 주문 전 필수 확인

- [ ] ESP32-S3-MINI-1-N8 footprint와 land pattern을 Espressif 공식 자료와 대조한다.
- [ ] ESP32-S3 antenna keepout 영역에 copper, 부품, 실크가 들어가지 않는지 확인한다.
- [ ] TLV62569 inductor, input capacitor, output capacitor, feedback resistor 값을 데이터시트 기준으로 확정한다.
- [ ] TLV62569 SW node가 짧고 작게 배치되었는지 확인한다.
- [ ] USB-C CC resistor 5.1k 2개가 GND로 연결되었는지 확인한다.
- [ ] USB D+/D-가 짧고 나란히 라우팅되었는지 확인한다.
- [ ] USBLC6 방향과 pinout을 LCSC/JLC footprint와 대조한다.
- [ ] PCM5102A `SCK`, `FMT`, `FLT`, `DEMP`, `XSMT` 처리 기준을 데이터시트와 대조한다.
- [ ] PAM8403 `MUTE`, `SHDN`, `VREF`, unused R channel 처리를 데이터시트와 대조한다.
- [ ] `SPK_MINUS_NOT_GND`가 GND plane에 연결되지 않았는지 DRC와 시각 검토로 확인한다.
- [ ] INMP441 5P 커넥터 3개의 pin 1 방향과 실크를 실제 하네스 방향과 맞춘다.
- [ ] BOM 업로드 화면에서 LCSC 재고와 JLC assembly 가능 여부를 주문 직전에 다시 확인한다.

## 제작 판단

2번은 부품 수와 layout 민감도가 높으므로 첫 주문으로 바로 가기보다는 1번 carrier board가 안정적으로 동작한 뒤 진행한다.
