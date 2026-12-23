#!/usr/bin/env python3
"""Own the physical ESP32 serial port and pace final SPK0 output."""

import argparse
from collections import deque
import math
import os
from pathlib import Path
import select
import socket
import struct
import sys
import time


FRAME_SAMPLES = 320
FRAME_BYTES = 640
PACKET_BYTES = 648
FRAME_SECONDS = 0.020
SPK0_HEADER = struct.Struct("<4sHH")
PCM_STRUCT = struct.Struct("<320h")
SILENCE_PCM = b"\x00" * FRAME_BYTES
FULL_START_COMMANDS = {b"START", b"START_INMP_SPEAKER"}


def pack_spk0(sequence, pcm):
    if len(pcm) != FRAME_BYTES:
        raise ValueError("SPK0 PCM must be exactly 640 bytes")
    return SPK0_HEADER.pack(b"SPK0", sequence & 0xFFFF, FRAME_SAMPLES) + pcm


class AiOutputParser:
    """Separate AI SPK0 packets from serial control text."""

    def __init__(self):
        self.buffer = bytearray()
        self.invalid = 0

    def feed(self, data):
        self.buffer.extend(data)
        passthrough = bytearray()
        frames = []
        while self.buffer:
            position = self.buffer.find(b"SPK0")
            if position < 0:
                newline = self.buffer.rfind(b"\n")
                if newline >= 0:
                    passthrough.extend(self.buffer[: newline + 1])
                    del self.buffer[: newline + 1]
                    continue
                if len(self.buffer) > 3:
                    passthrough.extend(self.buffer[:-3])
                    del self.buffer[:-3]
                break
            if position:
                passthrough.extend(self.buffer[:position])
                del self.buffer[:position]
            if len(self.buffer) < SPK0_HEADER.size:
                break
            _magic, sequence, count = SPK0_HEADER.unpack_from(self.buffer)
            if count != FRAME_SAMPLES:
                passthrough.append(self.buffer[0])
                del self.buffer[0]
                self.invalid += 1
                continue
            if len(self.buffer) < PACKET_BYTES:
                break
            pcm = bytes(self.buffer[SPK0_HEADER.size:PACKET_BYTES])
            del self.buffer[:PACKET_BYTES]
            frames.append((sequence, pcm))
        return bytes(passthrough), frames


class StartupCoordinator:
    """Present one stable startup handshake across fresh and running ESP32s."""

    def __init__(self):
        self.physical_streaming = False
        self.ai_started = False
        self.start_forwarded = False
        self._physical_tail = bytearray()
        self._control = bytearray()
        self._ack_tail = b""

    def feed_physical(self, data):
        if not self.physical_streaming:
            self._physical_tail.extend(data)
            while True:
                pos = self._physical_tail.find(b"M3C0")
                if pos < 0:
                    del self._physical_tail[:-3]
                    break
                del self._physical_tail[:pos]
                if len(self._physical_tail) < 8:
                    break
                if struct.unpack_from("<H", self._physical_tail, 6)[0] != 320:
                    del self._physical_tail[:4]
                    continue
                if len(self._physical_tail) < 1928:
                    break
                self.physical_streaming = True
                self._physical_tail.clear()
                break

        if not (self.ai_started or self.start_forwarded):
            return b""
        if self.start_forwarded and not self.ai_started:
            ack_data = self._ack_tail + data
            if b"STARTED\n" in ack_data:
                self.ai_started = True
            self._ack_tail = ack_data[-7:]
        return data

    def feed_ai_control(self, data):
        to_physical = bytearray()
        to_ai = bytearray()
        self._control.extend(data)
        while b"\n" in self._control:
            end = self._control.index(b"\n") + 1
            line = bytes(self._control[:end])
            del self._control[:end]
            if line.strip() not in FULL_START_COMMANDS:
                to_physical.extend(line)
                continue
            if self.physical_streaming:
                to_ai.extend(b"STARTED\n")
                self.ai_started = True
            else:
                to_physical.extend(line)
                self.start_forwarded = True
        return bytes(to_physical), bytes(to_ai)


class BoundedSerialBuffer:
    """Bound virtual-serial backlog without blocking the output scheduler."""

    def __init__(self, max_bytes):
        if max_bytes < 4:
            raise ValueError("max_bytes must be at least four")
        self.max_bytes = max_bytes
        self.data = bytearray()
        self.dropped = 0

    def __len__(self):
        return len(self.data)

    def append(self, value):
        self.data.extend(value)
        if len(self.data) <= self.max_bytes:
            return
        minimum = len(self.data) - self.max_bytes
        boundary = self.data.find(b"M3C0", minimum)
        remove = boundary if boundary >= 0 else minimum
        del self.data[:remove]
        self.dropped += remove

    def peek(self):
        return bytes(self.data)

    def consume(self, count):
        del self.data[:count]


class TimedPcmQueue:
    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.frames = deque()
        self.capacity = capacity
        self.overflow = 0
        self.stale = 0

    def put(self, pcm, now):
        if len(pcm) != FRAME_BYTES:
            return False
        if len(self.frames) >= self.capacity:
            self.frames.popleft()
            self.overflow += 1
        self.frames.append((now, bytes(pcm)))
        return True

    def pop_fresh(self, now, max_age_s):
        while self.frames and now - self.frames[0][0] > max_age_s:
            self.frames.popleft()
            self.stale += 1
        return self.frames.popleft() if self.frames else None


def pcm_is_active(pcm, threshold_dbfs):
    samples = PCM_STRUCT.unpack(pcm)
    mean_square = sum(sample * sample for sample in samples) / FRAME_SAMPLES
    if mean_square <= 0:
        return False
    dbfs = 20.0 * math.log10(math.sqrt(mean_square) / 32768.0)
    return dbfs >= threshold_dbfs


class AudioMixer:
    """Mix AI output and peer PCM without waiting for AI completion."""

    def __init__(
        self,
        peer_gain=0.01,
        ai_duck=0.5,
        peer_max_age_s=0.12,
        ai_max_age_s=0.06,
        fade_frames=3,
        peer_active_dbfs=-55.0,
    ):
        if not 0 <= peer_gain <= 1 or not 0 <= ai_duck <= 1:
            raise ValueError("gains must be within 0..1")
        if peer_max_age_s <= 0 or ai_max_age_s <= 0 or fade_frames < 1:
            raise ValueError("invalid age or fade setting")
        self.peer_gain = peer_gain
        self.ai_duck = ai_duck
        self.peer_max_age_s = peer_max_age_s
        self.ai_max_age_s = ai_max_age_s
        self.fade_frames = fade_frames
        self.peer_active_dbfs = peer_active_dbfs
        self.peer = TimedPcmQueue(capacity=8)
        self.ai = TimedPcmQueue(capacity=4)
        self.sequence = 0
        self.last_ai_pcm = SILENCE_PCM
        self.last_ai_time = None
        self.ai_fade_step = fade_frames
        self.peer_received = 0
        self.ai_received = 0
        self.peer_invalid = 0
        self.ai_invalid = 0
        self.peer_only_frames = 0
        self.ai_only_frames = 0
        self.mixed_frames = 0
        self.silence_frames = 0
        self.ai_stale_frames = 0

    @property
    def peer_overflow(self):
        return self.peer.overflow

    @property
    def peer_stale(self):
        return self.peer.stale

    def put_peer(self, pcm, now=None):
        if now is None:
            now = time.monotonic()
        if not self.peer.put(pcm, now):
            self.peer_invalid += 1
            return False
        self.peer_received += 1
        return True

    def put_ai(self, pcm, now=None):
        if now is None:
            now = time.monotonic()
        if not self.ai.put(pcm, now):
            self.ai_invalid += 1
            return False
        self.ai_received += 1
        return True

    def _next_ai(self, now):
        item = self.ai.pop_fresh(now, self.ai_max_age_s)
        if item is not None:
            timestamp, pcm = item
            self.last_ai_pcm = pcm
            self.last_ai_time = timestamp
            self.ai_fade_step = 0
            return pcm, 1.0
        if self.last_ai_time is None:
            return SILENCE_PCM, 0.0
        if now - self.last_ai_time > self.ai_max_age_s:
            self.ai_stale_frames += 1
        self.ai_fade_step += 1
        remaining = max(0, self.fade_frames - self.ai_fade_step)
        return self.last_ai_pcm, remaining / self.fade_frames

    def next_packet(self, now=None):
        if now is None:
            now = time.monotonic()
        peer_item = self.peer.pop_fresh(now, self.peer_max_age_s)
        peer_pcm = peer_item[1] if peer_item is not None else SILENCE_PCM
        ai_pcm, ai_fade = self._next_ai(now)
        peer_active = peer_item is not None and pcm_is_active(
            peer_pcm, self.peer_active_dbfs
        )
        ai_gain = ai_fade * (self.ai_duck if peer_active else 1.0)
        peer_scale = self.peer_gain
        ai_values = PCM_STRUCT.unpack(ai_pcm)
        peer_values = PCM_STRUCT.unpack(peer_pcm)
        mixed = []
        for ai_sample, peer_sample in zip(ai_values, peer_values):
            value = round(ai_sample * ai_gain + peer_sample * peer_scale)
            mixed.append(max(-32768, min(32767, value)))
        output_pcm = PCM_STRUCT.pack(*mixed)
        has_ai = ai_gain > 0 and any(ai_values)
        has_peer = peer_item is not None and any(peer_values)
        if has_ai and has_peer:
            self.mixed_frames += 1
        elif has_peer:
            self.peer_only_frames += 1
        elif has_ai:
            self.ai_only_frames += 1
        else:
            self.silence_frames += 1
        packet = pack_spk0(self.sequence, output_pcm)
        self.sequence = (self.sequence + 1) & 0xFFFF
        return packet


def create_virtual_serial():
    import pty
    import tty

    master_fd, slave_fd = pty.openpty()
    tty.setraw(master_fd)
    tty.setraw(slave_fd)
    os.set_blocking(master_fd, False)
    return master_fd, slave_fd, os.ttyname(slave_fd)


def print_stats(mixer, output_count, interval_max_ms, late_intervals, parser):
    print(
        "ESP32 gateway: "
        f"out={output_count} peer_rx={mixer.peer_received} "
        f"peer_overflow={mixer.peer_overflow} peer_stale={mixer.peer_stale} "
        f"ai_rx={mixer.ai_received} ai_stale={mixer.ai_stale_frames} "
        f"peer_only={mixer.peer_only_frames} mixed={mixer.mixed_frames} "
        f"ai_only={mixer.ai_only_frames} silence={mixer.silence_frames} "
        f"interval_max={interval_max_ms:.1f}ms late={late_intervals} "
        f"invalid_ai={parser.invalid + mixer.ai_invalid} "
        f"invalid_peer={mixer.peer_invalid}",
        flush=True,
    )


def run_gateway(args):
    import serial

    mixer = AudioMixer(
        peer_gain=args.peer_gain,
        ai_duck=args.ai_duck,
        peer_max_age_s=args.peer_max_age_ms / 1000.0,
        ai_max_age_s=args.ai_max_age_ms / 1000.0,
        fade_frames=args.ai_fade_frames,
        peer_active_dbfs=args.peer_active_dbfs,
    )
    parser = AiOutputParser()
    master_fd = slave_fd = None
    serial_port = None
    downlink = None
    ready_file = Path(args.ready_file)
    to_ai = BoundedSerialBuffer(max_bytes=1928 * 8)
    startup = StartupCoordinator()
    output_count = 0
    late_intervals = 0
    interval_max_ms = 0.0
    last_output = None
    next_output = None
    next_report = time.monotonic() + 5.0
    try:
        master_fd, slave_fd, virtual_path = create_virtual_serial()
        serial_port = serial.Serial(
            port=None,
            baudrate=args.baud,
            timeout=0,
            write_timeout=0.2,
        )
        serial_port.dtr = False
        serial_port.rts = False
        serial_port.port = args.serial_port
        serial_port.open()
        downlink = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        downlink.bind(("127.0.0.1", args.downlink_port))
        downlink.setblocking(False)
        ready_file.write_text(virtual_path, encoding="utf-8")
        print(
            f"ESP32 gateway ready: {args.serial_port} <-> {virtual_path}; "
            f"peer PCM 127.0.0.1:{args.downlink_port}",
            flush=True,
        )
        while True:
            now = time.monotonic()
            timeout = 0.02
            if next_output is not None:
                timeout = max(0.0, min(timeout, next_output - now))
            writable_targets = [master_fd] if len(to_ai) else []
            readable, writable, _ = select.select(
                [master_fd, serial_port.fileno(), downlink],
                writable_targets,
                [],
                timeout,
            )
            now = time.monotonic()
            if serial_port.fileno() in readable:
                incoming = serial_port.read(max(1, min(serial_port.in_waiting, 8192)))
                if incoming:
                    ai_input = startup.feed_physical(incoming)
                    if startup.physical_streaming:
                        if next_output is None:
                            next_output = now
                    if ai_input:
                        to_ai.append(ai_input)
            if master_fd in writable:
                try:
                    written = os.write(master_fd, to_ai.peek())
                except BlockingIOError:
                    written = 0
                to_ai.consume(written)
            if master_fd in readable:
                try:
                    ai_bytes = os.read(master_fd, 8192)
                except BlockingIOError:
                    ai_bytes = b""
                if ai_bytes:
                    passthrough, frames = parser.feed(ai_bytes)
                    if passthrough:
                        physical_output, virtual_reply = startup.feed_ai_control(
                            passthrough
                        )
                        if physical_output:
                            serial_port.write(physical_output)
                        if virtual_reply:
                            to_ai.append(virtual_reply)
                    for _sequence, pcm in frames:
                        mixer.put_ai(pcm, now)
            if downlink in readable:
                try:
                    peer_pcm, _address = downlink.recvfrom(2048)
                except BlockingIOError:
                    peer_pcm = b""
                if peer_pcm:
                    mixer.put_peer(peer_pcm, now)
            if (
                startup.physical_streaming
                and next_output is not None
                and now >= next_output
            ):
                serial_port.write(mixer.next_packet(now))
                output_count += 1
                if last_output is not None:
                    interval_ms = (now - last_output) * 1000.0
                    interval_max_ms = max(interval_max_ms, interval_ms)
                    if interval_ms > 40.0:
                        late_intervals += 1
                last_output = now
                next_output = (
                    next_output + FRAME_SECONDS
                    if now - next_output < FRAME_SECONDS * 2
                    else now + FRAME_SECONDS
                )
            if now >= next_report:
                print_stats(
                    mixer, output_count, interval_max_ms, late_intervals, parser
                )
                next_report = now + 5.0
    except KeyboardInterrupt:
        return 0
    finally:
        print_stats(mixer, output_count, interval_max_ms, late_intervals, parser)
        try:
            ready_file.unlink()
        except FileNotFoundError:
            pass
        if downlink is not None:
            downlink.close()
        if serial_port is not None and serial_port.is_open:
            serial_port.close()
        for fd in (master_fd, slave_fd):
            if fd is not None:
                try:
                    os.close(fd)
                except OSError:
                    pass


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial-port", default="/dev/ttyUSB0")
    parser.add_argument("--baud", type=int, default=1_000_000)
    parser.add_argument("--downlink-port", type=int, default=6200)
    parser.add_argument("--peer-gain", type=float, default=0.01)
    parser.add_argument("--ai-duck", type=float, default=0.5)
    parser.add_argument("--peer-max-age-ms", type=float, default=120.0)
    parser.add_argument("--ai-max-age-ms", type=float, default=60.0)
    parser.add_argument("--ai-fade-frames", type=int, default=3)
    parser.add_argument("--peer-active-dbfs", type=float, default=-55.0)
    parser.add_argument("--ready-file", required=True)
    args = parser.parse_args(argv)
    if not 1 <= args.downlink_port <= 65535:
        parser.error("downlink-port must be in 1..65535")
    if args.baud < 1:
        parser.error("baud must be positive")
    if not 0 <= args.peer_gain <= 1 or not 0 <= args.ai_duck <= 1:
        parser.error("gains must be within 0..1")
    return args


def main(argv=None):
    return run_gateway(parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
