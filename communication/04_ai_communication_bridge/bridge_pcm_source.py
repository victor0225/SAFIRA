#!/usr/bin/env python3
"""Expose AI wearer-voice frames as paced raw PCM on stdout."""

import argparse
from collections import deque
import socket
import sys
import threading
import time


LOOPBACK_HOST = "127.0.0.1"
FRAME_BYTES = 640
FRAME_SECONDS = 0.020
SILENCE_FRAME = b"\x00" * FRAME_BYTES


class PcmFrameQueue:
    """Small latency-bounded queue shared by receiver and stdout pacing."""

    def __init__(self, capacity=8):
        if capacity < 1:
            raise ValueError("capacity must be at least one frame")
        self._frames = deque(maxlen=capacity)
        self._lock = threading.Lock()
        self.dropped = 0
        self.rejected = 0

    def put(self, frame):
        if len(frame) != FRAME_BYTES:
            self.rejected += 1
            return False
        with self._lock:
            if len(self._frames) == self._frames.maxlen:
                self._frames.popleft()
                self.dropped += 1
            self._frames.append(bytes(frame))
        return True

    def next_frame(self):
        with self._lock:
            if self._frames:
                return self._frames.popleft()
        return SILENCE_FRAME


def receive_loop(sock, frames, stop_event):
    while not stop_event.is_set():
        try:
            data, _address = sock.recvfrom(2048)
        except socket.timeout:
            continue
        except OSError:
            return
        frames.put(data)


def write_paced_pcm(frames, output, stop_event):
    deadline = time.monotonic()
    while not stop_event.is_set():
        try:
            output.write(frames.next_frame())
            output.flush()
        except (BrokenPipeError, OSError, ValueError):
            return

        deadline += FRAME_SECONDS
        delay = deadline - time.monotonic()
        if delay > 0:
            stop_event.wait(delay)
        else:
            deadline = time.monotonic()


def run(port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    stop_event = threading.Event()
    frames = PcmFrameQueue()
    try:
        sock.bind((LOOPBACK_HOST, port))
        sock.settimeout(0.2)
        receiver = threading.Thread(
            target=receive_loop,
            args=(sock, frames, stop_event),
            name="ai-pcm-loopback-receiver",
            daemon=True,
        )
        receiver.start()
        write_paced_pcm(frames, sys.stdout.buffer, stop_event)
    except KeyboardInterrupt:
        pass
    finally:
        stop_event.set()
        sock.close()
    return 0


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bridge-port", type=int, default=6100)
    args = parser.parse_args(argv)
    if not 1 <= args.bridge_port <= 65_535:
        parser.error("--bridge-port must be in 1..65535")
    return args


def main(argv=None):
    args = parse_args(argv)
    return run(args.bridge_port)


if __name__ == "__main__":
    raise SystemExit(main())
