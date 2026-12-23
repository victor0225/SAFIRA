import importlib.util
import unittest
from pathlib import Path

import numpy as np


MODULE_PATH = Path(__file__).resolve().parents[1] / "esp32_downlink.py"


def load_module():
    if not MODULE_PATH.exists():
        raise AssertionError("esp32_downlink.py is missing")
    spec = importlib.util.spec_from_file_location("esp32_downlink", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DownlinkFramesTests(unittest.TestCase):
    def test_returns_peer_pcm_scaled_for_ai_packet(self):
        downlink = load_module().DownlinkFrames(clock=lambda: 10.0)
        pcm = np.full(320, 16_384, dtype="<i2").tobytes()

        self.assertTrue(downlink.put(pcm))
        actual = downlink.next_samples(0.5)

        np.testing.assert_allclose(actual, np.full(320, 0.25), atol=1e-6)

    def test_drops_stale_frames_and_returns_silence(self):
        now = [10.0]
        downlink = load_module().DownlinkFrames(
            max_age_s=0.12,
            clock=lambda: now[0],
        )
        downlink.put(bytes(640))
        now[0] = 10.2

        actual = downlink.next_samples(1.0)

        np.testing.assert_array_equal(actual, np.zeros(320, dtype=np.float32))
        self.assertEqual(downlink.stale, 1)

    def test_rejects_non_frame_payload(self):
        downlink = load_module().DownlinkFrames()

        self.assertFalse(downlink.put(bytes(639)))
        self.assertEqual(downlink.invalid, 1)


if __name__ == "__main__":
    unittest.main()
