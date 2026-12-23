#!/usr/bin/env python3
"""Forward peer PCM from the existing duplex player pipe to the ESP32 bridge."""

import argparse
import socket
import sys


FRAME_BYTES = 640
LOCAL_HOST = "127.0.0.1"


def forward_pcm(source, sock, destination):
    sent = 0
    while True:
        frame = bytearray()
        while len(frame) < FRAME_BYTES:
            chunk = source.read(FRAME_BYTES - len(frame))
            if not chunk:
                return sent
            frame.extend(chunk)
        try:
            sock.sendto(frame, destination)
            sent += 1
        except (BlockingIOError, OSError):
            continue


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=6200)
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65_535:
        parser.error("port must be in 1..65535")
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setblocking(False)
        forward_pcm(sys.stdin.buffer, sock, (LOCAL_HOST, args.port))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
