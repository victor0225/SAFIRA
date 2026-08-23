import importlib.util
import pathlib
import struct
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
BRIDGE_MODULE = REPO_ROOT / "prototype" / "cods" / "esp32_inmp3_usb_speaker_bridge_platformio" / "tools" / "raspi_pcm16_stream.py"
SPEC = importlib.util.spec_from_file_location("raspi_pcm16_stream", BRIDGE_MODULE)
stream = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(stream)


class BridgeAdapterTests(unittest.TestCase):
    def test_ai_fallback_adapter_returns_a_16khz_speaker_frame(self):
        pipeline = stream.create_ai_fallback_pipeline()
        channels = [[1000] * 320, [3000] * 320, [12000] * 320]

        result = pipeline.process_pcm16(channels)

        self.assertTrue(result.used_fallback)
        self.assertEqual(len(result.headset_pcm16), 640)
        self.assertEqual(struct.unpack_from("<h", result.headset_pcm16)[0], 2000)


if __name__ == "__main__":
    unittest.main()
