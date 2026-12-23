from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_device import build_record_command


class CaptureCommandTests(unittest.TestCase):
    def test_recorder_disables_child_stdout_buffering(self):
        self.assertEqual(build_record_command(), [
            'stdbuf', '-o0', 'pw-record', '--raw', '--rate', '16000',
            '--channels', '1', '--format', 's16', '-'])

    def test_selected_microphone_is_preserved(self):
        command = build_record_command('usb-mic')
        self.assertEqual(command[:3], ['stdbuf', '-o0', 'pw-record'])
        self.assertEqual(command[-3:], ['--target', 'usb-mic', '-'])
