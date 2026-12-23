"""Short-lived PCM queue for peer audio destined for the ESP32 headset."""

from collections import deque
import socket
import threading
import time

import numpy as np


FRAME_BYTES = 640
SAMPLES = 320
SILENCE = np.zeros(SAMPLES, dtype=np.float32)


class DownlinkFrames:
    def __init__(self, port=6200, capacity=5, max_age_s=0.12, clock=None):
        if not 0 <= port <= 65_535 or capacity < 1 or max_age_s <= 0:
            raise ValueError("invalid downlink port, capacity, or maximum age")
        self.port = port
        self.capacity = capacity
        self.max_age_s = max_age_s
        self.clock = clock or time.monotonic
        self._frames = deque()
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._socket = None
        self._thread = None
        self.bound_port = None
        self.received = 0
        self.invalid = 0
        self.overflow = 0
        self.stale = 0

    def put(self, frame):
        if len(frame) != FRAME_BYTES:
            with self._lock:
                self.invalid += 1
            return False
        with self._lock:
            if len(self._frames) >= self.capacity:
                self._frames.popleft()
                self.overflow += 1
            self._frames.append((self.clock(), bytes(frame)))
            self.received += 1
        return True

    def next_samples(self, rx_gain):
        if not np.isfinite(rx_gain) or not 0 <= rx_gain <= 1:
            raise ValueError("rx_gain must be finite and within 0..1")
        with self._lock:
            now = self.clock()
            while self._frames and now - self._frames[0][0] > self.max_age_s:
                self._frames.popleft()
                self.stale += 1
            frame = self._frames.popleft()[1] if self._frames else None
        if frame is None:
            return SILENCE.copy()
        samples = np.frombuffer(frame, dtype="<i2").astype(np.float32)
        return np.clip(samples * (rx_gain / 32_768.0), -1.0, 1.0)

    def start(self):
        if self._socket is not None:
            raise RuntimeError("downlink receiver is already started")
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.bind(("127.0.0.1", self.port))
            sock.settimeout(0.1)
        except BaseException:
            sock.close()
            raise
        self._socket = sock
        self.bound_port = sock.getsockname()[1]
        self._stop.clear()
        self._thread = threading.Thread(
            target=self._receive,
            args=(sock,),
            name="esp32-downlink",
            daemon=True,
        )
        self._thread.start()

    def _receive(self, sock):
        while not self._stop.is_set():
            try:
                frame, _ = sock.recvfrom(2048)
            except socket.timeout:
                continue
            except OSError:
                break
            self.put(frame)

    def close(self):
        self._stop.set()
        if self._socket is not None:
            self._socket.close()
            self._socket = None
        if self._thread is not None:
            self._thread.join(timeout=1)
            self._thread = None
        with self._lock:
            self._frames.clear()
