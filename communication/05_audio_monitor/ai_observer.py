"""Read-only hooks around the shipped AI and mono bridge, never its source."""
from collections import deque
import hashlib
import os
from pathlib import Path
import threading
import time
import numpy as np

from bootstrap import mono_directory
mono_directory()
import ai_tap_mono_runner as bridge
from telemetry import Emitter


def fingerprint(x):
    return hashlib.blake2s(np.asarray(x, dtype=np.float32).tobytes(), digest_size=16).digest()


def install_observers(ai, separator_class, emitter):
    pending = deque(maxlen=256)
    lock = threading.Lock()
    local = threading.local()
    block = 0
    forward, audio_block, mix = separator_class.forward, ai.on_audio_block, ai.mix_frame

    def observed_forward(instance, value, *args, **kwargs):
        began = time.monotonic()
        output = forward(instance, value, *args, **kwargs)
        try:
            local.raw = value[0].detach().cpu().numpy().copy()
            result = output[0] if isinstance(output, tuple) else output
            local.stems = result[0].detach().cpu().numpy().copy()
            local.ms = (time.monotonic()-began)*1000
        except Exception:
            local.raw = None
        return output

    def observed_block(region):
        nonlocal block
        output = audio_block(region)
        try:
            if local.raw is not None:
                begin, end = region
                with lock:
                    block += 1
                    for offset in range(begin, end, 320):
                        stem = local.stems[:, offset:offset+320]
                        pending.append((fingerprint(stem), local.raw[offset:offset+320].copy(),
                                        f'{block}:{offset-begin}', local.ms))
        except Exception:
            pass  # Display failure cannot disable audio.
        return output

    def observed_mix(stem, gains, ramp):
        result = mix(stem, gains, ramp)
        try:
            if stem is None:
                emitter.offer('underrun', message='AI 출력 대기/재생 큐 비어 있음')
                return result
            key, matched = fingerprint(stem), None
            with lock:
                matches = [(i, entry) for i, entry in enumerate(pending) if entry[0] == key]
                if len(matches) == 1:
                    i, matched = matches[0]
                    for _ in range(i+1):
                        pending.popleft()
            if matched is not None:
                streams = {'raw': matched[1]}
                for index, name in ((2, 'gun'), (1, 'drone'), (0, 'speech')):
                    streams[name] = stem[index].copy()
                    streams[name+'_after'] = (stem[index]*gains[index]*ramp).copy()
                emitter.offer('aligned', streams, sample_id=matched[2], inference_ms=matched[3],
                              gains=[float(v) for v in gains], duck=float(np.mean(ramp)))
            else:
                emitter.offer('unaligned', message='입력 구간 정렬 미확인 · 비교 파형 제외')
        except Exception:
            pass
        return result

    separator_class.forward, ai.on_audio_block, ai.mix_frame = observed_forward, observed_block, observed_mix
    classifier = getattr(ai, 'EventOnlyClassifier', None)
    if classifier is not None:
        infer = classifier.infer
        def observed_infer(instance, *args, **kwargs):
            result = infer(instance, *args, **kwargs)
            try:
                emitter.offer('classification', classification=result[1])
            except Exception:
                pass
            return result
        classifier.infer = observed_infer


def main():
    emitter = Emitter(os.environ['SAFIRA_MONITOR_PORT'], os.environ['SAFIRA_MONITOR_SESSION'])
    install = bridge.install_ai_bridges
    def observed_install(ai, publisher, downlink, rx_gain, uplink_source, separator_class, uplink_builder=None):
        result = install(ai, publisher, downlink, rx_gain, uplink_source, separator_class, uplink_builder)
        install_observers(ai, separator_class, emitter)
        ready_path = os.environ.get('SAFIRA_MONITOR_READY')
        if ready_path:
            finish = ai.NoiseFloor.finish
            def observed_finish(instance, *args, **kwargs):
                report = finish(instance, *args, **kwargs)
                try:
                    Path(ready_path).touch(mode=0o600)
                except OSError:
                    pass
                return report
            ai.NoiseFloor.finish = observed_finish
        publish, put, packet = publisher.publish, downlink.put, ai.packet
        def observed_publish(frames):
            result = publish(frames)
            try:
                for frame in frames[:result]:
                    emitter.offer('tx', {'tx': np.frombuffer(frame, dtype='<i2').astype(np.float32)/32768})
            except Exception:
                pass
            return result
        def observed_put(frame):
            result = put(frame)
            try:
                if result:
                    emitter.offer('rx', {'rx': np.frombuffer(frame, dtype='<i2').astype(np.float32)/32768})
            except Exception:
                pass
            return result
        def observed_packet(sequence, samples):
            result = packet(sequence, samples)
            try:
                emitter.offer('output', {'output': np.frombuffer(result[8:], dtype='<i2').astype(np.float32)/32768})
            except Exception:
                pass
            return result
        publisher.publish, downlink.put, ai.packet = observed_publish, observed_put, observed_packet
        return result
    bridge.install_ai_bridges = observed_install
    try:
        return bridge.main()
    finally:
        emitter.close()


if __name__ == '__main__':
    raise SystemExit(main())
