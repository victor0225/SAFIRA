#!/usr/bin/env python3

import argparse
import ipaddress
import json
import os
import queue
import select
import socket
import struct
import subprocess
import sys
import threading
import time
from collections import deque
from pathlib import Path
from typing import NamedTuple


ROLE_NAMES = ("ondeviceA", "testRPI")
SAMPLE_RATE = 16_000
FRAME_DURATION_MS = 20
SAMPLES_PER_FRAME = 320
FRAME_BYTES = 640
AUDIO_MAGIC = b"SPK0"
AUDIO_HEADER = struct.Struct("<4sHH")
PACKET_BYTES = AUDIO_HEADER.size + FRAME_BYTES
RECENT_SEQUENCE_WINDOW = 256
LATE_INTERVAL_MS = FRAME_DURATION_MS * 2


class RoleConfig(NamedTuple):
    local_ip: str
    listen_port: int
    peer_ip: str
    peer_port: int


ROLE_CONFIGS = {
    "ondeviceA": RoleConfig(
        local_ip="10.77.0.1",
        listen_port=6001,
        peer_ip="10.77.0.2",
        peer_port=6000,
    ),
    "testRPI": RoleConfig(
        local_ip="10.77.0.2",
        listen_port=6000,
        peer_ip="10.77.0.1",
        peer_port=6001,
    ),
}


def get_role_config(role):
    return ROLE_CONFIGS[role]


def load_network_config(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    local_ip = str(ipaddress.IPv4Address(data["local_ip"]))
    peer_ip = str(ipaddress.IPv4Address(data["peer_ip"]))
    listen_port = data["listen_port"]
    peer_port = data["peer_port"]
    for name, port in (("listen_port", listen_port), ("peer_port", peer_port)):
        if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65_535:
            raise ValueError(f"{name} must be an integer in 1..65535")
    return RoleConfig(
        local_ip=local_ip,
        listen_port=listen_port,
        peer_ip=peer_ip,
        peer_port=peer_port,
    )


def resolve_network_config(role=None, config_path=None, default_path=None):
    if config_path is not None:
        return load_network_config(config_path)
    if role is not None:
        return get_role_config(role)
    if default_path is None:
        default_path = Path(__file__).resolve().with_name("network_config.json")
    return load_network_config(default_path)


def build_record_command():
    return [
        "pw-record",
        "--raw",
        "--rate",
        str(SAMPLE_RATE),
        "--channels",
        "1",
        "--channel-map",
        "mono",
        "--format",
        "s16",
        "--latency",
        f"{FRAME_DURATION_MS}ms",
        "-",
    ]


def build_play_command():
    return [
        "pw-play",
        "--raw",
        "--rate",
        str(SAMPLE_RATE),
        "--channels",
        "1",
        "--format",
        "s16",
        "-",
    ]


def split_frames(buffer):
    frames = []

    while len(buffer) >= FRAME_BYTES:
        frames.append(bytes(buffer[:FRAME_BYTES]))
        del buffer[:FRAME_BYTES]

    return frames, buffer


def pack_audio_packet(pcm, sequence):
    if len(pcm) != FRAME_BYTES:
        raise ValueError("processed PCM frame must be exactly 640 bytes")
    if not 0 <= sequence <= 0xFFFF:
        raise ValueError("sequence must fit uint16")

    return AUDIO_HEADER.pack(AUDIO_MAGIC, sequence, SAMPLES_PER_FRAME) + pcm


def unpack_audio_packet(data, address, config):
    if address != (config.peer_ip, config.peer_port):
        return None
    if len(data) != PACKET_BYTES:
        return None

    magic, sequence, sample_count = AUDIO_HEADER.unpack_from(data)
    if magic != AUDIO_MAGIC or sample_count != SAMPLES_PER_FRAME:
        return None

    return sequence, data[AUDIO_HEADER.size :]


def next_sequence(sequence):
    return (sequence + 1) & 0xFFFF


class PacketStats:
    def __init__(self, late_interval_ms=LATE_INTERVAL_MS):
        self.late_interval_ms = late_interval_ms
        self.received = 0
        self.missing_detected = 0
        self.duplicates = 0
        self.out_of_order = 0
        self.late_intervals = 0
        self.last_sequence = None
        self.last_arrival_time = None
        self.interval_count = 0
        self.interval_total_ms = 0.0
        self.max_interval_ms = 0.0
        self._recent_sequences = deque()
        self._recent_sequence_set = set()

    @property
    def average_interval_ms(self):
        if self.interval_count == 0:
            return 0.0
        return self.interval_total_ms / self.interval_count

    def observe(self, sequence, arrival_time=None):
        if arrival_time is None:
            arrival_time = time.monotonic()

        self.received += 1
        self._observe_interval(arrival_time)

        if sequence in self._recent_sequence_set:
            self.duplicates += 1
            return

        self._remember_sequence(sequence)

        if self.last_sequence is None:
            self.last_sequence = sequence
            return

        expected = next_sequence(self.last_sequence)
        if sequence == expected:
            self.last_sequence = sequence
            return

        forward_gap = (sequence - expected) & 0xFFFF
        if 0 < forward_gap < 0x8000:
            self.missing_detected += forward_gap
            self.last_sequence = sequence
        else:
            self.out_of_order += 1

    def _observe_interval(self, arrival_time):
        if self.last_arrival_time is not None:
            interval_ms = (arrival_time - self.last_arrival_time) * 1000.0
            self.interval_count += 1
            self.interval_total_ms += interval_ms
            self.max_interval_ms = max(self.max_interval_ms, interval_ms)
            if interval_ms > self.late_interval_ms:
                self.late_intervals += 1
        self.last_arrival_time = arrival_time

    def _remember_sequence(self, sequence):
        if len(self._recent_sequences) >= RECENT_SEQUENCE_WINDOW:
            expired = self._recent_sequences.popleft()
            self._recent_sequence_set.remove(expired)
        self._recent_sequences.append(sequence)
        self._recent_sequence_set.add(sequence)

    def format_summary(self):
        return (
            f"RX={self.received} | gaps={self.missing_detected} | "
            f"duplicates={self.duplicates} | "
            f"out_of_order={self.out_of_order} | "
            f"interval_avg={self.average_interval_ms:.1f}ms | "
            f"interval_max={self.max_interval_ms:.1f}ms | "
            f"late_intervals={self.late_intervals}"
        )


def raise_pending_receiver_error(error_queue):
    try:
        error = error_queue.get_nowait()
    except queue.Empty:
        return

    raise error


def receive_audio(sock, player, config, stop_event, error_queue, stats):
    try:
        while not stop_event.is_set():
            try:
                data, address = sock.recvfrom(2048)
            except socket.timeout:
                if player.poll() is not None:
                    raise RuntimeError(
                        f"pw-play exited (code={player.returncode})"
                    )
                continue
            except OSError:
                if stop_event.is_set():
                    return
                raise

            parsed = unpack_audio_packet(data, address, config)
            if parsed is None:
                continue

            sequence, pcm = parsed
            stats.observe(sequence)

            try:
                player.stdin.write(pcm)
            except BrokenPipeError as exc:
                raise RuntimeError("pw-play input pipe closed") from exc

            if stats.received % 100 == 0:
                print(stats.format_summary())

    except Exception as exc:
        if not stop_event.is_set():
            error_queue.put(exc)
        stop_event.set()


def run_full_duplex(config):
    sock = None
    recorder = None
    player = None
    receiver_thread = None
    stop_event = threading.Event()
    error_queue = queue.Queue()
    counters = {"sent": 0}
    stats = PacketStats()

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((config.local_ip, config.listen_port))
        sock.settimeout(0.5)

        recorder = subprocess.Popen(
            build_record_command(),
            stdout=subprocess.PIPE,
            bufsize=0,
        )
        player = subprocess.Popen(
            build_play_command(),
            stdin=subprocess.PIPE,
            bufsize=0,
        )

        receiver_thread = threading.Thread(
            target=receive_audio,
            args=(
                sock,
                player,
                config,
                stop_event,
                error_queue,
                stats,
            ),
            name="audio-receiver",
            daemon=True,
        )
        receiver_thread.start()

        print(
            f"Audio full-duplex ready: "
            f"RX {config.local_ip}:{config.listen_port} | "
            f"TX {config.peer_ip}:{config.peer_port}"
        )

        pending = bytearray()
        sequence = 0

        while True:
            raise_pending_receiver_error(error_queue)

            if stop_event.is_set():
                break

            if recorder.poll() is not None:
                raise RuntimeError(
                    f"pw-record exited (code={recorder.returncode})"
                )

            ready, _, _ = select.select([recorder.stdout], [], [], 0.5)

            if not ready:
                continue

            chunk = os.read(recorder.stdout.fileno(), 4096)

            if not chunk:
                raise RuntimeError("pw-record returned EOF")

            pending.extend(chunk)
            frames, pending = split_frames(pending)

            for frame in frames:
                packet = pack_audio_packet(frame, sequence)
                sock.sendto(packet, (config.peer_ip, config.peer_port))
                sequence = next_sequence(sequence)
                counters["sent"] += 1

                if counters["sent"] % 100 == 0:
                    print(f"UDP packets sent: {counters['sent']}")

        raise_pending_receiver_error(error_queue)

    except KeyboardInterrupt:
        print("\nAudio full-duplex stopped")

    finally:
        stop_event.set()

        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass

        # Stop PipeWire first so a blocked pipe read/write can return.
        if recorder is not None:
            try:
                recorder.terminate()
            except ProcessLookupError:
                pass

        if player is not None:
            try:
                player.terminate()
            except ProcessLookupError:
                pass

        if recorder is not None:
            try:
                recorder.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                recorder.kill()
                recorder.wait()
            if recorder.stdout is not None:
                try:
                    recorder.stdout.close()
                except (OSError, ValueError):
                    pass

        if player is not None:
            try:
                player.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                player.kill()
                player.wait()
            if player.stdin is not None:
                try:
                    player.stdin.close()
                except (OSError, ValueError):
                    pass

        # A stopped pw-play releases a receiver blocked in stdin.write().
        if receiver_thread is not None:
            receiver_thread.join(timeout=1.0)
            if receiver_thread.is_alive():
                print(
                    "WARNING: audio receiver did not stop cleanly",
                    file=sys.stderr,
                )

        print(
            f"TX={counters['sent']} | {stats.format_summary()}"
        )


def parse_args(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", choices=ROLE_NAMES)
    parser.add_argument("--config", type=Path)
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    try:
        config = resolve_network_config(args.role, args.config)
        run_full_duplex(config)
    except (KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
