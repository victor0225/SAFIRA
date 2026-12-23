import importlib.util
import io
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "downlink_pcm_sink.py"


def load_module():
    if not MODULE_PATH.exists():
        raise AssertionError("downlink_pcm_sink.py is missing")
    spec = importlib.util.spec_from_file_location("downlink_pcm_sink", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RecordingSocket:
    def __init__(self):
        self.sent = []

    def sendto(self, payload, destination):
        self.sent.append((bytes(payload), destination))


class DownlinkPcmSinkTests(unittest.TestCase):
    def test_forwards_only_complete_pcm_frames_to_loopback(self):
        sink = load_module()
        sock = RecordingSocket()
        source = io.BytesIO((b"a" * 640) + (b"b" * 640) + b"partial")

        sent = sink.forward_pcm(source, sock, ("127.0.0.1", 6200))

        self.assertEqual(sent, 2)
        self.assertEqual(
            sock.sent,
            [
                (b"a" * 640, ("127.0.0.1", 6200)),
                (b"b" * 640, ("127.0.0.1", 6200)),
            ],
        )


if __name__ == "__main__":
    unittest.main()
