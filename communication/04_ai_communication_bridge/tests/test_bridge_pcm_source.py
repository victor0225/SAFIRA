import importlib.util
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "bridge_pcm_source.py"


def load_module():
    if not MODULE_PATH.exists():
        raise AssertionError("bridge_pcm_source.py is missing")
    spec = importlib.util.spec_from_file_location("bridge_pcm_source", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PcmFrameQueueTests(unittest.TestCase):
    def test_emits_ai_pcm_and_uses_silence_only_when_input_is_empty(self):
        source = load_module()
        frames = source.PcmFrameQueue(capacity=2)
        first = b"a" * 640
        second = b"b" * 640

        self.assertTrue(frames.put(first))
        self.assertTrue(frames.put(second))
        self.assertEqual(frames.next_frame(), first)
        self.assertEqual(frames.next_frame(), second)
        self.assertEqual(frames.next_frame(), b"\x00" * 640)

    def test_overflow_drops_oldest_frame_to_keep_latency_bounded(self):
        source = load_module()
        frames = source.PcmFrameQueue(capacity=2)

        frames.put(b"a" * 640)
        frames.put(b"b" * 640)
        frames.put(b"c" * 640)

        self.assertEqual(frames.next_frame(), b"b" * 640)
        self.assertEqual(frames.next_frame(), b"c" * 640)
        self.assertEqual(frames.dropped, 1)

    def test_rejects_data_that_is_not_one_20ms_pcm_frame(self):
        source = load_module()
        frames = source.PcmFrameQueue(capacity=2)

        self.assertFalse(frames.put(b"a" * 639))
        self.assertFalse(frames.put(b"a" * 641))
        self.assertEqual(frames.rejected, 2)


if __name__ == "__main__":
    unittest.main()
