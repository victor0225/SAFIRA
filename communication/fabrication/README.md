# 통신 보드 제작 산출물

분기 결정 전 공통 제작 산출물 규칙을 설명하는 폴더다. 실제 release 파일은 구조에 따라 `../carrier/fabrication/` 또는 `../surface-mount/fabrication/`에 둔다.

release가 생기면 날짜와 revision별 하위 폴더에 다음 파일을 함께 보관한다.

- Gerber와 drill
- JLCPCB BOM과 CPL
- fabrication note와 stack-up
- DRC/ERC 결과
- 주문 시점 LCSC/JLCPCB 재고·가격 snapshot
- 조립 제외 부품과 수동 조립 목록

현재는 발주 승인 전이므로 제작 파일을 생성하지 않는다.
