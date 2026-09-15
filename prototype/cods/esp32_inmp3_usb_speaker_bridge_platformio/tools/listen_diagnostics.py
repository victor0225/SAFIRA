"""Run local loopback with aggregate counters; no voice recordings are saved."""
import argparse
import time
from pathlib import Path
import serial

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["LEFT", "RIGHT", "VOICE", "LOOPBACK", "SILENCE", "TONE", "CONTINUOUS", "TONE_ALIVE", "LEFT_ALIVE"], default="LEFT")
    parser.add_argument("--seconds", type=float, default=25)
    args = parser.parse_args()
    lines = []
    with serial.Serial("COM3", 1000000, timeout=0.2, write_timeout=1) as port:
        port.dtr = False
        port.rts = True
        time.sleep(0.15)
        port.reset_input_buffer()
        port.rts = False
        deadline = time.monotonic() + 8
        last_send = 0
        while time.monotonic() < deadline:
            if time.monotonic() - last_send >= 1:
                port.write((args.mode + "\n").encode())
                last_send = time.monotonic()
            line = port.readline().decode("ascii", errors="replace").strip()
            if line == "MODE " + args.mode:
                print(line, flush=True)
                break
        else:
            raise TimeoutError("No mode acknowledgment")
        port.write(b"STATS\n")
        deadline = time.monotonic() + args.seconds
        while time.monotonic() < deadline:
            line = port.readline().decode("ascii", errors="replace").strip()
            if line.startswith(("STAT ", "LAT ")):
                print(line, flush=True)
                lines.append(line)
        if not lines:
            raise TimeoutError("No diagnostic counters received")
    directory = Path(__file__).resolve().parents[1] / "diagnostics"
    directory.mkdir(exist_ok=True)
    path = directory / (time.strftime("%Y%m%d-%H%M%S-") + args.mode.lower() + ".txt")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(path, flush=True)

if __name__ == "__main__":
    main()
