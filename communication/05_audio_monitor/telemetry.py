"""Bounded, localhost-only display data. Audio never waits for the GUI."""
from collections import defaultdict, deque
import json
import math
import queue
import socket
import threading
import time


def summarize(samples, points=4):
    values = [float(x) for x in samples]
    if not values or not all(math.isfinite(x) for x in values):
        return {'rms': None, 'peak': None, 'lo': [], 'hi': []}
    rms = math.sqrt(sum(x*x for x in values)/len(values))
    peak = max(abs(x) for x in values)
    count = min(max(1, points), len(values))
    buckets = [values[i*len(values)//count:(i+1)*len(values)//count] for i in range(count)]
    return {'rms': 20*math.log10(rms) if rms else None,
            'peak': 20*math.log10(peak) if peak else None,
            'lo': [min(b) for b in buckets], 'hi': [max(b) for b in buckets]}


class Emitter:
    def __init__(self, port, session, capacity=16):
        self.port, self.session = int(port), session
        self.queue = queue.Queue(capacity)
        self.dropped = 0
        self.stop = threading.Event()
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.setblocking(False)
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def offer(self, kind, streams=None, **meta):
        # Caller owns copied, bounded arrays. Never retain a model tensor/graph.
        item = (kind, streams or {}, meta, time.monotonic())
        try:
            self.queue.put_nowait(item)
        except queue.Full:
            self.dropped += 1

    def pending(self):
        return self.queue.qsize()

    def _run(self):
        while not self.stop.is_set():
            try:
                kind, streams, meta, stamp = self.queue.get(timeout=.1)
            except queue.Empty:
                continue
            try:
                data = dict(session=self.session, kind=kind, time=stamp,
                            streams={k: summarize(v) for k, v in streams.items()},
                            display_drops=self.dropped, **meta)
                payload = json.dumps(data, allow_nan=False, separators=(',', ':')).encode()
                if len(payload) <= 60000:
                    self.socket.sendto(payload, ('127.0.0.1', self.port))
            except (OSError, ValueError, TypeError):
                self.dropped += 1

    def close(self):
        self.stop.set()
        self.thread.join(timeout=.5)
        self.socket.close()


class History:
    def __init__(self, capacity=300):
        self.capacity = capacity
        self.reset('')

    def reset(self, session):
        self.session = session
        self.streams = defaultdict(lambda: deque(maxlen=self.capacity))
        self.latest = {}

    def accept(self, event):
        if event.get('session') != self.session:
            return False
        kind = event.get('kind')
        if not isinstance(kind, str) or not isinstance(event.get('time'), (float, int)):
            return False
        self.streams[kind].append(event)
        self.latest[kind] = event
        return True
