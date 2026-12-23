"""Reset the board, then select a persistent local diagnostic mode."""
import argparse
import time
import serial


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["silence", "loopback", "left", "right", "voice", "tone"])
    parser.add_argument("--port", default="COM3")
    args = parser.parse_args()
    command = args.mode.upper()
    with serial.Serial(args.port, 1000000, timeout=0.2, write_timeout=1) as port:
        port.dtr = False
        port.rts = True
        time.sleep(0.15)
        port.reset_input_buffer()
        port.rts = False
        deadline = time.monotonic() + 8
        last_send = 0
        while time.monotonic() < deadline:
            if time.monotonic() - last_send > 1:
                port.write((command + "\n").encode("ascii"))
                last_send = time.monotonic()
            line = port.readline().decode("ascii", errors="replace").strip()
            if line and all(c.isprintable() for c in line):
                print(line)
            if line == "MODE " + command:
                time.sleep(0.3)
                return
        raise TimeoutError("Diagnostic mode was not acknowledged")


if __name__ == "__main__":
    main()
