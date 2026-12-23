"""WAV/idle/mic adapter; speaker receives AI's SPK0 packets only."""
import argparse
import os
from pathlib import Path
import socket
import subprocess
import threading
import time

from bootstrap import mono_directory
mono_directory()
from mono_audio_device import (FrameParser, pack_m3c0, read_exact,
                               build_record_command as buffered_record_command,
                               build_play_command, stop_process)
from sources import WavSource, PreparedSource
from telemetry import Emitter


def build_record_command(target=None):
    # Popen(bufsize=0) affects Python's pipe, not pw-record's C stdout buffer.
    # Flush each captured block instead of releasing ~256 ms in one burst.
    return ['stdbuf', '-o0'] + buffered_record_command(target)


def serve(connection, mode, source, recorder, player, emitter):
    parser = FrameParser()
    started, stopped = threading.Event(), threading.Event()
    errors = []

    def capture():
        started.wait()
        sequence, deadline, notified = 0, time.monotonic(), False
        try:
            while not stopped.is_set():
                if mode == 'live':
                    pcm = read_exact(recorder.stdout, 640)
                    if len(pcm) != 640:
                        raise RuntimeError('마이크 입력이 종료되었습니다.')
                else:
                    if stopped.wait(max(0, deadline-time.monotonic())):
                        break
                    deadline = max(deadline+.02, time.monotonic()+.001)
                    pcm = source.read_frame() if source else bytes(640)
                    if source and source.eof and not notified:
                        emitter.offer('eof', message='WAV 종료 · 상대 수신 유지 · 1번으로 다시 시연')
                        notified = True
                connection.sendall(pack_m3c0(sequence, pcm))
                sequence = (sequence+1) & 65535
        except Exception as exc:
            errors.append(exc)
            stopped.set()

    thread = threading.Thread(target=capture, daemon=True)
    thread.start()
    try:
        while not stopped.is_set():
            if player.poll() is not None:
                raise RuntimeError('스피커 재생 프로세스가 종료되었습니다.')
            try:
                data = connection.recv(8192)
            except socket.timeout:
                continue
            if not data:
                break
            for pcm in parser.feed(data):
                player.stdin.write(pcm)
                player.stdin.flush()
            if parser.start_requests and not started.is_set():
                connection.sendall(b'STARTED\n')
                started.set()
        if errors:
            raise errors[0]
    finally:
        stopped.set()
        started.set()
        stop_process(recorder)
        thread.join(timeout=.5)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--socket', type=Path, required=True)
    p.add_argument('--mode', choices=('idle', 'wav', 'live'), required=True)
    p.add_argument('--wav', type=Path)
    p.add_argument('--input-target')
    p.add_argument('--output-target')
    args = p.parse_args()
    emitter = Emitter(os.environ['SAFIRA_MONITOR_PORT'], os.environ['SAFIRA_MONITOR_SESSION'])
    source = WavSource(args.wav) if args.mode == 'wav' else None
    if source is not None:
        ready_path = Path(os.environ['SAFIRA_MONITOR_READY'])
        source = PreparedSource(source, ready_path.exists)
    recorder = player = None
    bound = False
    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        # Unique per-session path: never unlink somebody else's active socket.
        server.bind(str(args.socket))
        bound = True
        os.chmod(args.socket, 0o600)
        server.listen(1)
        connection, _ = server.accept()
        with connection:
            connection.settimeout(.2)
            if args.mode == 'live':
                recorder = subprocess.Popen(build_record_command(args.input_target), stdout=subprocess.PIPE, bufsize=0)
            player = subprocess.Popen(build_play_command(args.output_target), stdin=subprocess.PIPE, bufsize=0)
            emitter.offer('input', mode=args.mode, message='초기 AI 보정/워밍업 후 표시됩니다.')
            serve(connection, args.mode, source, recorder, player, emitter)
    finally:
        stop_process(recorder)
        stop_process(player)
        if source:
            source.close()
        emitter.close()
        server.close()
        if bound:
            args.socket.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
