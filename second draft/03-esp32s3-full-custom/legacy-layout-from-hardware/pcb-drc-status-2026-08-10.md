# 2번 full custom PCB DRC 상태

## 상태 요약

현재 2번 full custom board의 PCB layout은 제작용 완료본이 아니라 비교용 초안이다. KiCad DRC 결과가 남아 있으므로 Gerber zip은 주문용으로 사용하면 안 된다.

## 마지막 확인 결과

- KiCad ERC: 오류 0개, warning 존재
- KiCad DRC: violation 존재
- 산출된 Gerber zip: `DRAFT_DO_NOT_ORDER`로 취급

## 주요 리스크

- ESP32-S3-MINI antenna keepout을 보드 외곽과 정확히 맞춰야 한다.
- TLV62569 전원부는 layout 품질에 따라 노이즈와 전압 안정성이 크게 달라질 수 있다.
- USB-C, USBLC6, native USB routing은 단순 점퍼 배선보다 검토 항목이 많다.
- PCM5102A와 PAM8403을 raw IC로 실장하면 analog output, class-D 출력, decoupling, mute/shutdown 처리가 모두 layout 품질에 영향을 받는다.

## 결정

2번은 보류한다. MVP 제작 우선순위는 1번 WROOM-32D 개발보드 carrier board다.
