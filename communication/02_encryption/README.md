# WireGuard / AWS 중계

최종 연결은 장치 A → WireGuard → AWS EC2의 IP forwarding/iptables → WireGuard → 장치 B입니다. UDP 통신 프로그램은 터널 내부 주소를 사용하고, 암호화는 WireGuard가 담당합니다. EC2는 AI 추론이나 음성 가공을 하지 않습니다.

장치의 서버 Endpoint 도메인은 DDNS로 관리하고 PersistentKeepalive로 NAT 매핑을 유지했습니다. Wi-Fi 변경 후 서버 도달과 핸드셰이크를 확인했습니다. 서버 IP 변경에 따른 DNS 재해석·재연결까지 항상 보장하는 것은 아닙니다.

실제 키·서버 도메인·WireGuard 설정·AWS 인증정보는 공개하지 않습니다. 각 환경에서 기존 터널을 구성한 뒤, 통신 JSON의 예시 주소를 할당받은 터널 주소로 바꾸십시오. iperf3와 tcpdump는 성능·경로 검증에 사용한 도구입니다.
