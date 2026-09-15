"""Measure live three-channel reception while returning mono audio; no WAV saved."""
import contextlib
import io
import json
import time
import argparse
import queue
import threading
from pathlib import Path
import serial
import voice_loopback as v


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threaded", action="store_true")
    args = parser.parse_args()
    reader = v.MicPacketReader()
    lowpass = v.LowPassFilter(2400)
    missing = 0
    last = None
    write_seconds = 0.0
    with serial.Serial("COM3", 1000000, timeout=1, write_timeout=1) as port:
        port.dtr = False
        port.rts = True
        time.sleep(.15)
        port.reset_input_buffer()
        port.rts = False
        with contextlib.redirect_stdout(io.StringIO()):
            v.start_bridge(port, "START_INMP_SPEAKER")
        pending = queue.Queue(maxsize=8)
        errors = []
        def send_frames():
            nonlocal write_seconds
            try:
                while True:
                    frame = pending.get()
                    if frame is None:
                        return
                    before = time.monotonic()
                    v.write_speaker_packet(port, *frame)
                    write_seconds += time.monotonic() - before
            except Exception as error:
                errors.append(error)
        worker = threading.Thread(target=send_frames, daemon=True)
        if args.threaded:
            worker.start()
        started = time.monotonic()
        for i in range(1500):
            sequence, payload = reader.read_packet(port)
            if last is not None:
                missing += (sequence - last - 1) & 65535
            last = sequence
            audio = lowpass.apply(v.scale_pcm16(v.mix_input_channels(payload, "mix"), .01))
            if args.threaded:
                if errors:
                    raise errors[0]
                pending.put((sequence, audio), timeout=1)
            else:
                before_write = time.monotonic()
                v.write_speaker_packet(port, sequence, audio)
                write_seconds += time.monotonic() - before_write
            if (i + 1) % 500 == 0:
                print(f"frames={i+1} elapsed={time.monotonic()-started:.3f} missing={missing} resync={reader.resync_bytes}", flush=True)
        elapsed = time.monotonic() - started
        if args.threaded:
            pending.put(None, timeout=1)
            worker.join(timeout=2)
            if worker.is_alive():
                raise TimeoutError("Speaker sender did not finish")
            if errors:
                raise errors[0]
    result = dict(audio_seconds=30, wall_seconds=elapsed, missing=missing,
                  resync_bytes=reader.resync_bytes, serial_write_seconds=write_seconds, threaded=args.threaded)
    directory = Path(__file__).resolve().parents[1] / "diagnostics"
    directory.mkdir(exist_ok=True)
    path = directory / (time.strftime("%Y%m%d-%H%M%S-") + "duplex.json")
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result), flush=True)
    print(path, flush=True)

if __name__ == "__main__":
    main()
