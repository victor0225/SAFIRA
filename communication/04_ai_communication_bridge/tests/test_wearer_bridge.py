import importlib.util
import socket
import unittest
from pathlib import Path

import numpy as np


MODULE_PATH = Path(__file__).resolve().parents[1] / "wearer_bridge.py"


def load_module():
    if not MODULE_PATH.exists():
        raise AssertionError("wearer_bridge.py is missing")
    spec = importlib.util.spec_from_file_location("wearer_bridge", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class WearerPcmTests(unittest.TestCase):
    def test_converts_actual_separator_uplink_path_to_four_pcm_frames(self):
        bridge = load_module()
        result = np.zeros((2, 4, 16_000), dtype=np.float32)
        result[1, 0] = 0.10
        result[1, 3] = 0.20

        frames = bridge.pcm_frames_from_separator_result(
            result,
            (13_440, 14_720),
            source="speech_background",
        )

        self.assertEqual(len(frames), 4)
        self.assertTrue(all(len(frame) == 640 for frame in frames))
        actual = np.frombuffer(b"".join(frames), dtype="<i2")
        expected = np.full(1_280, round(0.30 * 32_767), dtype="<i2")
        np.testing.assert_array_equal(actual, expected)

    def test_can_select_speech_only_without_changing_separator_result(self):
        bridge = load_module()
        result = np.zeros((2, 4, 16_000), dtype=np.float32)
        result[1, 0] = 0.10
        result[1, 3] = 0.20
        before = result.copy()

        frames = bridge.pcm_frames_from_separator_result(
            result,
            (13_440, 14_720),
            source="speech",
        )

        actual = np.frombuffer(b"".join(frames), dtype="<i2")
        expected = np.full(1_280, round(0.10 * 32_767), dtype="<i2")
        np.testing.assert_array_equal(actual, expected)
        np.testing.assert_array_equal(result, before)

    def test_uses_ai_uplink_builder_for_actual_speech_background_path(self):
        bridge = load_module()
        result = np.zeros((2, 4, 16_000), dtype=np.float32)
        calls = []

        def ai_uplink_builder(value, start, end):
            calls.append((value, start, end))
            return np.full(1_280, 0.40, dtype=np.float32)

        frames = bridge.pcm_frames_from_separator_result(
            result,
            (13_440, 14_720),
            source="speech_background",
            uplink_builder=ai_uplink_builder,
        )

        self.assertEqual(calls, [(result, 13_440, 14_720)])
        actual = np.frombuffer(b"".join(frames), dtype="<i2")
        expected = np.full(1_280, round(0.40 * 32_767), dtype="<i2")
        np.testing.assert_array_equal(actual, expected)

    def test_converts_selected_80ms_wearer_region_to_four_20ms_frames(self):
        bridge = load_module()
        wearer = np.linspace(-0.5, 0.5, 16_000, dtype=np.float32)

        frames = bridge.pcm_frames_from_region(wearer, (13_440, 14_720))

        self.assertEqual(len(frames), 4)
        self.assertTrue(all(len(frame) == 640 for frame in frames))
        actual = np.frombuffer(b"".join(frames), dtype="<i2")
        expected = np.rint(wearer[13_440:14_720] * 32_767).astype("<i2")
        np.testing.assert_array_equal(actual, expected)

    def test_rejects_invalid_or_nonfinite_region(self):
        bridge = load_module()
        wearer = np.zeros(16_000, dtype=np.float32)

        with self.assertRaisesRegex(ValueError, "1280"):
            bridge.pcm_frames_from_region(wearer, (13_440, 14_400))
        wearer[14_000] = np.nan
        with self.assertRaisesRegex(ValueError, "finite"):
            bridge.pcm_frames_from_region(wearer, (13_440, 14_720))



class LoopbackPublisherTests(unittest.TestCase):
    def test_publishes_pcm_frames_only_to_loopback(self):
        bridge = load_module()
        receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(1.0)
        publisher = bridge.LoopbackFramePublisher(receiver.getsockname()[1])
        frames = tuple(bytes([index]) * 640 for index in range(4))

        try:
            sent = publisher.publish(frames)
            received = [receiver.recvfrom(1024)[0] for _ in range(4)]
        finally:
            publisher.close()
            receiver.close()

        self.assertEqual(sent, 4)
        self.assertEqual(received, list(frames))

    def test_drops_transport_error_without_raising_into_ai(self):
        bridge = load_module()

        class FailingSocket:
            def sendto(self, _frame, _address):
                raise OSError("local receiver unavailable")

            def close(self):
                pass

        publisher = bridge.LoopbackFramePublisher(61_000, sock=FailingSocket())

        self.assertEqual(publisher.publish((b"a" * 640,)), 0)


if __name__ == "__main__":
    unittest.main()
