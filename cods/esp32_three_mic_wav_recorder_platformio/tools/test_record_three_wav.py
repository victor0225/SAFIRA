import io
import struct
import tempfile
import unittest
import wave
from contextlib import redirect_stdout
from pathlib import Path

from record_three_wav import (
    PACKET_HEADER,
    parse_header_line,
    print_recording_done,
    print_recording_start,
    read_recording,
    split_interleaved_3ch,
    write_wavs,
)


class FakeSerial:
    def __init__(self):
        self.writes = []
        self.lines = [
            b"SAFIRA ESP32 three mic WAV recorder ready.\n",
            b"",
            b"SAFIRA_PCM3_V1 sample_rate=8000 channels=3 bits=16 frames=2 frame_samples=2\n",
        ]
        packet = PACKET_HEADER.pack(b"S3P1", 2, 0) + struct.pack("<hhhhhh", 1, 2, 3, 4, 5, 6)
        self.read_buffer = bytearray(packet)

    def reset_input_buffer(self):
        pass

    def write(self, payload):
        self.writes.append(payload)

    def readline(self):
        return self.lines.pop(0)

    def read(self, size):
        payload = self.read_buffer[:size]
        del self.read_buffer[:size]
        return bytes(payload)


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

    def test_read_recording_resends_rec_until_header_arrives(self):
        fake = FakeSerial()
        header, channels = read_recording(
            fake,
            header_timeout_seconds=3,
            command_interval_seconds=1,
            monotonic=lambda: len(fake.writes),
        )

        self.assertEqual(header["frames"], 2)
        self.assertGreaterEqual(fake.writes.count(b"REC\n"), 2)
        self.assertEqual(channels[0], struct.pack("<hh", 1, 4))

    def test_start_and_done_messages_are_printed(self):
        output = io.StringIO()

        with redirect_stdout(output):
            print_recording_start()
            print_recording_done()

        self.assertEqual(output.getvalue().splitlines(), ["START", "DONE"])


if __name__ == "__main__":
    unittest.main()
