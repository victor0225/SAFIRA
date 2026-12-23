#!/usr/bin/env python3
"""Expose one PipeWire microphone/speaker as the existing M3C0/SPK0 stream."""

import argparse
import os
from pathlib import Path
import socket
import stat
import struct
import subprocess
import sys
import threading


MONO_BYTES = 640
M3C0_BYTES = 1_928
SPK0_BYTES = 648
START_COMMAND = b"START_INMP_SPEAKER"


def pack_m3c0(sequence, mono_pcm):
    if len(mono_pcm) != MONO_BYTES:
        raise ValueError("mono PCM frame must be exactly 640 bytes")
    mono = struct.unpack("<320h", mono_pcm)
    channels = [sample for sample in mono for _channel in range(3)]
    return (
        struct.pack("<4sHH", b"M3C0", sequence & 0xFFFF, 320)
        + struct.pack("<960h", *channels)
    )


class FrameParser:
    def __init__(self):
        self.buffer = bytearray()
        self.start_requests = 0
        self.invalid_frames = 0

    def feed(self, data):
        self.buffer.extend(data)
        frames = []
        while self.buffer:
            marker = self.buffer.find(b"SPK0")
            newline = self.buffer.find(b"\n")
            if newline >= 0 and (marker < 0 or newline < marker):
                line = bytes(self.buffer[:newline]).strip(b"\x00\r ")
                del self.buffer[: newline + 1]
                if line.startswith(START_COMMAND):
                    self.start_requests += 1
                continue
            if marker < 0:
                if len(self.buffer) > 4_096:
                    del self.buffer[:-3]
                break
            if marker:
                del self.buffer[:marker]
            if len(self.buffer) < 8:
                break
            magic, _sequence, count = struct.unpack_from("<4sHH", self.buffer)
            if magic != b"SPK0" or count != 320:
                self.invalid_frames += 1
                del self.buffer[:4]
                continue
            if len(self.buffer) < SPK0_BYTES:
                break
            frames.append(bytes(self.buffer[8:SPK0_BYTES]))
            del self.buffer[:SPK0_BYTES]
        return frames


def _pipewire_command(program, target):
    command = [
        program,
        "--raw",
        "--rate",
        "16000",
        "--channels",
        "1",
        "--format",
        "s16",
    ]
    if target:
        command.extend(["--target", str(target)])
    command.append("-")
    return command


def build_record_command(target=None):
    return _pipewire_command("pw-record", target)


def build_play_command(target=None):
    return _pipewire_command("pw-play", target)


def read_exact(stream, size):
    result = bytearray()
    while len(result) < size:
        chunk = stream.read(size - len(result))
        if not chunk:
            return bytes(result)
        result.extend(chunk)
    return bytes(result)


def stop_process(process):
    if process is None or process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=2)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=2)


def capture_frames(connection, recorder, started, stopped):
    sequence = 0
    started.wait()
    while not stopped.is_set():
        pcm = read_exact(recorder.stdout, MONO_BYTES)
        if len(pcm) != MONO_BYTES:
            stopped.set()
            return
        try:
            connection.sendall(pack_m3c0(sequence, pcm))
        except (BrokenPipeError, ConnectionError, OSError):
            stopped.set()
            return
        sequence = (sequence + 1) & 0xFFFF


def serve_connection(connection, recorder, player):
    parser = FrameParser()
    started = threading.Event()
    stopped = threading.Event()
    capture = threading.Thread(
        target=capture_frames,
        args=(connection, recorder, started, stopped),
        name="mono-microphone-capture",
        daemon=True,
    )
    capture.start()
    acknowledged = 0
    try:
        while not stopped.is_set():
            recorder_code = recorder.poll()
            if recorder_code is not None:
                raise RuntimeError(f"pw-record exited (code={recorder_code})")
            player_code = player.poll()
            if player_code is not None:
                raise RuntimeError(f"pw-play exited (code={player_code})")
            try:
                data = connection.recv(8_192)
            except (socket.timeout, TimeoutError):
                continue
            if not data:
                break
            frames = parser.feed(data)
            if parser.start_requests > acknowledged:
                connection.sendall(b"STARTED\n")
                acknowledged = parser.start_requests
                started.set()
            for pcm in frames:
                player.stdin.write(pcm)
                player.stdin.flush()
    finally:
        stopped.set()
        started.set()
    return parser


def prepare_socket_path(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() or path.is_symlink():
        mode = path.lstat().st_mode
        if not stat.S_ISSOCK(mode):
            raise RuntimeError(f"refusing to replace non-socket path: {path}")
        path.unlink()
    return path


def run(socket_path, input_target=None, output_target=None):
    if not hasattr(socket, "AF_UNIX"):
        raise RuntimeError("Unix domain sockets are required")
    socket_path = prepare_socket_path(socket_path)
    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    recorder = player = None
    try:
        server.bind(str(socket_path))
        os.chmod(socket_path, 0o600)
        server.listen(1)
        print(f"Mono audio device ready: {socket_path}", flush=True)
        connection, _address = server.accept()
        with connection:
            connection.settimeout(0.2)
            recorder = subprocess.Popen(
                build_record_command(input_target),
                stdout=subprocess.PIPE,
                bufsize=0,
            )
            player = subprocess.Popen(
                build_play_command(output_target),
                stdin=subprocess.PIPE,
                bufsize=0,
            )
            serve_connection(connection, recorder, player)
    finally:
        stop_process(recorder)
        stop_process(player)
        server.close()
        if socket_path.exists() and stat.S_ISSOCK(socket_path.lstat().st_mode):
            socket_path.unlink()


def default_socket_path():
    runtime = os.environ.get("XDG_RUNTIME_DIR")
    if runtime:
        return Path(runtime) / "safira-mono-audio.sock"
    return Path("/run/user") / str(os.getuid()) / "safira-mono-audio.sock"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", type=Path, default=default_socket_path())
    parser.add_argument("--input-target")
    parser.add_argument("--output-target")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        run(args.socket, args.input_target, args.output_target)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"ERROR: mono audio device failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
