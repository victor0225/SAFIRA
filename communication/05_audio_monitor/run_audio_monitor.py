#!/usr/bin/env python3
"""One command for testRPI GUI + original AI + original full duplex."""
import argparse
import os
from pathlib import Path
import signal
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--role', choices=['testRPI'], default='testRPI')
    parser.add_argument('--profile', type=Path)
    parser.add_argument('--preview', action='store_true', help='화면만 확인하며 AI/통신은 시작하지 않습니다')
    args = parser.parse_args()
    import fcntl
    import tkinter as tk
    from view import Monitor
    root_path = Path(__file__).resolve().parent
    profile = args.profile or root_path.parent/'04_ai_communication_bridge/profiles/testRPI_mono.json'
    if not profile.is_file():
        parser.error(f'프로필 없음: {profile}')
    runtime = Path(os.environ.get('XDG_RUNTIME_DIR', f'/run/user/{os.getuid()}'))
    lock = open(runtime/'safira-audio-monitor.lock', 'a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        parser.error('SAFIRA GUI가 이미 실행 중입니다.')
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        print(f'Pi 데스크톱 터미널에서 실행하세요. 화면 연결 오류: {exc}', file=sys.stderr)
        return 2
    app = Monitor(root, profile, root_path/'04_gun_drone_voice_20s.wav', args.preview)
    signal.signal(signal.SIGINT, lambda *_: app.close())
    signal.signal(signal.SIGTERM, lambda *_: app.close())
    root.mainloop()
    lock.close()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
