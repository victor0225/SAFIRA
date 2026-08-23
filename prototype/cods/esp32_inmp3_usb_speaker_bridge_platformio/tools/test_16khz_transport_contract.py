import importlib.util
import pathlib
import struct
import unittest


TOOLS_DIR = pathlib.Path(__file__).resolve().parent
MODULE_PATH = TOOLS_DIR / "raspi_pcm16_stream.py"
SPEC = importlib.util.spec_from_file_location("raspi_pcm16_stream", MODULE_PATH)
stream = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(stream)


class TransportContractTests(unittest.TestCase):
    def test_uses_16khz_20ms_three_channel_frames(self):
        self.assertEqual(stream.SAMPLE_RATE, 16000)
        self.assertEqual(stream.FRAME_SAMPLES, 320)
        self.assertEqual(stream.INPUT_CHANNELS, 3)
        self.assertEqual(stream.MIC_PAYLOAD_BYTES, 1920)

    def test_speaker_payload_keeps_all_320_samples(self):
        channels = [list(range(320)), list(range(320)), list(range(320))]

        payload = stream.make_speaker_payload(channels, "voice", 1.0)

        self.assertEqual(len(payload), 640)
        self.assertEqual(struct.unpack_from("<h", payload, 638)[0], 319)


if __name__ == "__main__":
    unittest.main()
