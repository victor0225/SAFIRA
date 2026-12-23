import importlib
from pathlib import Path
import socket
import struct
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class UpdatedConnectionTests(unittest.TestCase):
    def test_new_audio_block_hook_publishes_four_pcm_frames(self):
        try:
            bridge = importlib.import_module('ai_tap_mono_runner')
        except ImportError as exc:
            self.fail(f'New AI hook is not supported: {exc}')
        from esp32_downlink import DownlinkFrames
        from ai_tap_runner import LoopbackFramePublisher
        from types import SimpleNamespace

        result = np.zeros((2, 4, 1280), dtype=np.float32)
        result[1, 0] = 0.25
        class Separator:
            def forward(self):
                return result, None
        ai = SimpleNamespace(on_audio_block=lambda region: 'unchanged',
                             packet=lambda seq, samples: samples)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
            receiver.bind(('127.0.0.1', 0))
            receiver.settimeout(1)
            publisher = LoopbackFramePublisher(receiver.getsockname()[1])
            try:
                bridge.install_ai_bridges(ai, publisher, DownlinkFrames(), 0.01,
                                          'speech', Separator)
                self.assertIs(Separator().forward()[0], result)
                self.assertEqual(ai.on_audio_block((0, 1280)), 'unchanged')
                frames = [receiver.recv(2048) for _ in range(4)]
                self.assertEqual([len(f) for f in frames], [640] * 4)
                np.testing.assert_array_equal(np.frombuffer(b''.join(frames), dtype='<i2'),
                                              np.full(1280, 8192, dtype=np.int16))
            finally:
                publisher.close()

    def test_role_selects_its_own_profile(self):
        import run_mono_ai_communication as runner
        for role in ('ondeviceA', 'testRPI'):
            try:
                args = runner.parse_args(['--role', role])
            except SystemExit:
                self.fail(f'Role not supported: {role}')
            self.assertEqual(runner.profile_for_args(args).name, role + '_mono.json')

    def test_mono_samples_reach_all_three_ai_channels(self):
        from mono_audio_device import pack_m3c0
        samples = np.arange(-160, 160, dtype='<i2')
        packet = pack_m3c0(17, samples.tobytes())
        self.assertEqual(struct.unpack('<4sHH', packet[:8]), (b'M3C0', 17, 320))
        channels = np.frombuffer(packet[8:], dtype='<i2').reshape(320, 3)
        for channel in range(3):
            np.testing.assert_array_equal(channels[:, channel], samples)


if __name__ == '__main__':
    unittest.main()
