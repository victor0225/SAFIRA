import os
from pathlib import Path
import sys


def mono_directory():
    root = Path(__file__).resolve().parent.parent
    path = Path(os.environ.get('SAFIRA_MONO_DIR', root/'04_ai_communication_bridge'))
    if not path.is_dir():
        path = root/'safira_1006_mono'
    if not (path/'ai_tap_mono_runner.py').is_file():
        raise FileNotFoundError('기존 safira_1006/mono 연결부가 없습니다.')
    sys.path.insert(0, str(path))
    return path
