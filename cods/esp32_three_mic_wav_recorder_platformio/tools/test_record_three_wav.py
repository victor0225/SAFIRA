import struct
import tempfile
import unittest
import wave
from pathlib import Path

from record_three_wav import parse_header_line, split_interleaved_3ch, write_wavs


class RecordThreeWavTest(unittest.TestCase):
    def test_parse_header_line(self):
        header = parse_header_line(
            "SAFIRA_PCM3_V1 sample_rate=8000 channels=3 bits=16 frames=240000 frame_samples=128"
        )

        self.assertEqual(header["sample_rate"], 8000)
        self.assertEqual(header["channels"], 3)
        self.assertEqual(header["bits"], 16)
        self.assertEqual(header["frames"], 240000)
        self.assertEqual(header["frame_samples"], 128)

    def test_split_interleaved_3ch(self):
        payload = struct.pack("<hhhhhh", 1, 2, 3, -4, -5, -6)

        left, right, voice = split_interleaved_3ch(payload)

        self.assertEqual(left, struct.pack("<hh", 1, -4))
        self.assertEqual(right, struct.pack("<hh", 2, -5))
        self.assertEqual(voice, struct.pack("<hh", 3, -6))

    def test_write_wavs_creates_three_mono_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = {
                "ambient_left": Path(tmp) / "ambient_left.wav",
                "ambient_right": Path(tmp) / "ambient_right.wav",
                "voice": Path(tmp) / "voice.wav",
            }

            write_wavs(paths, 8000, b"\x01\x00\x02\x00", b"\x03\x00\x04\x00", b"\x05\x00\x06\x00")

            for path in paths.values():
                with wave.open(str(path), "rb") as wav:
                    self.assertEqual(wav.getnchannels(), 1)
                    self.assertEqual(wav.getsampwidth(), 2)
                    self.assertEqual(wav.getframerate(), 8000)
                    self.assertEqual(wav.getnframes(), 2)


if __name__ == "__main__":
    unittest.main()
