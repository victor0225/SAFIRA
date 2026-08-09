# Carrier PCB 블록 다이어그램

작성일: 2026-08-09

## MVP carrier board 구조

```mermaid
flowchart LR
    subgraph H["Headset inside"]
        AL["INMP441 ambient L"]
        AR["INMP441 ambient R"]
        V["INMP441 voice"]
        S["Speaker 1ea"]
    end

    subgraph C["Carrier PCB"]
        JAL["5P connector\nAMB L"]
        JAR["5P connector\nAMB R"]
        JV["5P connector\nVOICE"]
        JS["2P connector\nSPK+ / SPK-"]
        HDR["Female headers\nESP32-WROOM-32D dev board socket"]
        DAC["PCM5102A DAC"]
        AMP["PAM8403 amp"]
        PWR["5V input\n3V3 source jumper\ntest pads"]
    end

    subgraph E["ESP32-WROOM-32D Dev Board"]
        ESP["ESP32\nexisting GPIO mapping"]
        USB["Micro USB"]
    end

    subgraph R["PC / Raspberry Pi 5"]
        HOST["USB serial audio bridge\nAI processing later"]
    end

    AL --- JAL
    AR --- JAR
    V --- JV
    JS --- S

    JAL --> HDR
    JAR --> HDR
    JV --> HDR
    HDR --> DAC
    DAC --> AMP
    AMP --> JS
    PWR --> DAC
    PWR --> AMP
    PWR --> JAL
    PWR --> JAR
    PWR --> JV

    HDR --- ESP
    ESP --- USB
    USB --- HOST
```

## 텍스트 배선 개요

```text
[INMP441 ambient L] --5P cable--+
                                +--> [Carrier J_AMB_L/J_AMB_R]
[INMP441 ambient R] --5P cable--+       |
                                        | MIC_BCLK = GPIO26
                                        | MIC_WS   = GPIO25
                                        | AMB_SD   = GPIO34
                                        v
                              [ESP32-WROOM-32D dev board]
                                        ^
                                        | AUD_BCLK = GPIO27
                                        | AUD_WS   = GPIO14
                                        | VOICE_SD = GPIO35
[INMP441 voice] ------5P cable----------+

[PC/Raspberry Pi] <--Micro USB serial--> [ESP32 dev board]

[ESP32 GPIO27/14/22]
      |
      v
[PCM5102A DAC] -> [PAM8403 amp] -> [SPK+ / SPK-] -> [Speaker]
```

## 지연 시간 관점

현재 테스트 기준에서는 PC를 중간에 둔 USB serial loopback이 거의 실시간으로 동작했다. 실제 MVP에서는 다음 요소가 지연 시간을 만든다.

| 구간 | 예상 영향 |
|---|---|
| ESP32 frame buffering | 현재 20 ms frame 기준 |
| USB serial 왕복 | PC/Raspberry Pi 부하에 따라 변동 |
| AI 모델 처리 | 최종 지연 시간의 핵심 변수 |
| DAC/amp 출력 | 상대적으로 작음 |

목표는 먼저 오디오 경로 성립이며, AI 모델이 들어간 뒤에는 end-to-end latency를 별도로 측정한다.
