import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from session import audio_available, SessionController


class SessionTests(unittest.TestCase):
    def audio(self, classes):
        return json.dumps([{'info': {'props': {'media.class': kind, 'node.name': name}}}
                           for kind, name in classes])

    def test_dummy_output_rejected(self):
        with patch('session.subprocess.run') as run:
            run.return_value.stdout = self.audio([('Audio/Sink', 'auto_null')])
            with self.assertRaisesRegex(RuntimeError, '스피커'):
                audio_available('wav')

    def test_wav_needs_no_microphone_but_live_does(self):
        with patch('session.subprocess.run') as run:
            run.return_value.stdout = self.audio([('Audio/Sink', 'usb')])
            audio_available('wav')
            with self.assertRaisesRegex(RuntimeError, '마이크'):
                audio_available('live')
            run.return_value.stdout = self.audio([('Audio/Sink', 'usb'), ('Audio/Source', 'usb-mic')])
            audio_available('live')

    def test_preflight_error_launches_no_process(self):
        controller = SessionController('unused', 12345)
        with patch.object(controller, '_stop'), patch('session.audio_available', side_effect=RuntimeError('no speaker')), patch('session.subprocess.Popen') as launch:
            controller._change('wav', 'unused', 'session')
            launch.assert_not_called()
        self.assertEqual(controller.state.mode, 'stop')
        self.assertEqual(controller.events.get_nowait(), ('error', 'no speaker'))


if __name__ == '__main__':
    unittest.main()
