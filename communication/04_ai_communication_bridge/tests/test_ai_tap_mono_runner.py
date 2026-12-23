import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np


MODULE_PATH = Path(__file__).resolve().parents[1] / "ai_tap_mono_runner.py"


def load_module():
    if not MODULE_PATH.exists():
        raise AssertionError("ai_tap_mono_runner.py is missing")
    spec = importlib.util.spec_from_file_location("ai_tap_mono_runner", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeDownlink:
    def __init__(self, samples):
        self.samples = np.asarray(samples, dtype=np.float32)
        self.gains = []

    def next_samples(self, gain):
        self.gains.append(gain)
        return self.samples.copy()


class FakeAi:
    def packet(self, sequence, samples):
        return sequence, np.asarray(samples, dtype=np.float32)


class PacketMixingTests(unittest.TestCase):
    def test_mixes_local_ai_and_peer_audio_with_clipping(self):
        module = load_module()
        ai = FakeAi()
        downlink = FakeDownlink(np.full(320, 0.6))
        module.install_packet_mixer(ai, downlink, rx_gain=0.5)

        sequence, mixed = ai.packet(7, np.full(320, 0.8, dtype=np.float32))

        self.assertEqual(sequence, 7)
        np.testing.assert_array_equal(mixed, np.ones(320, dtype=np.float32))
        self.assertEqual(downlink.gains, [0.5])

    def test_preserves_shutdown_silence_without_consuming_peer_audio(self):
        module = load_module()
        ai = FakeAi()
        downlink = FakeDownlink(np.full(320, 0.7))
        module.install_packet_mixer(ai, downlink, rx_gain=0.5)

        sequence, samples = ai.packet(0, np.zeros(320, dtype=np.float32))

        self.assertEqual(sequence, 0)
        np.testing.assert_array_equal(samples, np.zeros(320, dtype=np.float32))
        self.assertEqual(downlink.gains, [])


class SerialInjectionTests(unittest.TestCase):
    def test_installs_and_restores_socket_serial_module(self):
        module = load_module()

        class FakeSocketSerial:
            pass

        sentinel = object()
        previous = sys.modules.get("serial", sentinel)
        try:
            original = module.install_serial_module(FakeSocketSerial)
            self.assertIs(sys.modules["serial"].Serial, FakeSocketSerial)
            module.restore_serial_module(original)
            if previous is sentinel:
                self.assertNotIn("serial", sys.modules)
            else:
                self.assertIs(sys.modules["serial"], previous)
        finally:
            if previous is sentinel:
                sys.modules.pop("serial", None)
            else:
                sys.modules["serial"] = previous

    def test_replaces_existing_ai_port_without_changing_other_arguments(self):
        module = load_module()

        actual = module.with_socket_port(
            ["--model", "best.pt", "--port", "/dev/ttyUSB0", "--seconds", "120"],
            "/run/user/1000/safira.sock",
        )

        self.assertEqual(
            actual,
            [
                "--model",
                "best.pt",
                "--port",
                "/run/user/1000/safira.sock",
                "--seconds",
                "120",
            ],
        )


if __name__ == "__main__":
    unittest.main()
