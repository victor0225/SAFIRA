import importlib.util
import struct
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "mono_audio_device.py"


def load_module():
    if not MODULE_PATH.exists():
        raise AssertionError("mono_audio_device.py is missing")
    spec = importlib.util.spec_from_file_location("mono_audio_device", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MonoFrameTests(unittest.TestCase):
    def test_packs_one_mono_frame_as_mirrored_three_channel_m3c0(self):
        module = load_module()
        mono_samples = tuple(range(-160, 160))
        mono_pcm = struct.pack("<320h", *mono_samples)

        frame = module.pack_m3c0(65_537, mono_pcm)

        self.assertEqual(len(frame), 1_928)
        self.assertEqual(struct.unpack("<4sHH", frame[:8]), (b"M3C0", 1, 320))
        interleaved = struct.unpack("<960h", frame[8:])
        for index, sample in enumerate(mono_samples):
            self.assertEqual(interleaved[index * 3 : index * 3 + 3], (sample,) * 3)

    def test_rejects_mono_data_that_is_not_exactly_twenty_milliseconds(self):
        module = load_module()

        with self.assertRaisesRegex(ValueError, "640"):
            module.pack_m3c0(0, bytes(638))


class AiOutputParserTests(unittest.TestCase):
    def test_accepts_fragmented_start_command_and_fragmented_spk0(self):
        module = load_module()
        parser = module.FrameParser()
        pcm = struct.pack("<320h", *([123] * 320))
        packet = struct.pack("<4sHH", b"SPK0", 7, 320) + pcm

        self.assertEqual(parser.feed(b"START_INMP_"), [])
        self.assertEqual(parser.feed(b"SPEAKER\n"), [])
        self.assertEqual(parser.start_requests, 1)
        self.assertEqual(parser.feed(packet[:100]), [])
        self.assertEqual(parser.feed(packet[100:]), [pcm])

    def test_discards_bad_count_and_resynchronizes_to_next_spk0(self):
        module = load_module()
        parser = module.FrameParser()
        parser.feed(b"START_INMP_SPEAKER\n")
        invalid = struct.pack("<4sHH", b"SPK0", 1, 319) + bytes(640)
        expected = bytes([0x5A]) * 640
        valid = struct.pack("<4sHH", b"SPK0", 2, 320) + expected

        self.assertEqual(parser.feed(b"noise" + invalid + valid), [expected])
        self.assertEqual(parser.invalid_frames, 1)


class PipeWireCommandTests(unittest.TestCase):
    def test_builds_explicit_16khz_mono_record_and_play_commands(self):
        module = load_module()

        self.assertEqual(
            module.build_record_command("mic-node"),
            [
                "pw-record",
                "--raw",
                "--rate",
                "16000",
                "--channels",
                "1",
                "--format",
                "s16",
                "--target",
                "mic-node",
                "-",
            ],
        )
        self.assertEqual(
            module.build_play_command(None),
            [
                "pw-play",
                "--raw",
                "--rate",
                "16000",
                "--channels",
                "1",
                "--format",
                "s16",
                "-",
            ],
        )


class DeviceFailureTests(unittest.TestCase):
    def test_player_write_failure_is_not_hidden(self):
        module = load_module()
        pcm = bytes(640)
        incoming = [
            b"START_INMP_SPEAKER\n"
            + struct.pack("<4sHH", b"SPK0", 1, 320)
            + pcm
        ]

        class Connection:
            def recv(self, _size):
                return incoming.pop(0) if incoming else b""

            def sendall(self, _data):
                pass

        class Recorder:
            class Output:
                def read(self, _size):
                    return b""

            stdout = Output()

            def poll(self):
                return None

        class Player:
            class Input:
                def write(self, _data):
                    raise RuntimeError("speaker failed")

                def flush(self):
                    pass

            stdin = Input()

            def poll(self):
                return None

        with self.assertRaisesRegex(RuntimeError, "speaker failed"):
            module.serve_connection(Connection(), Recorder(), Player())

    def test_pipewire_child_failure_stops_socket_wait(self):
        module = load_module()

        class Connection:
            def recv(self, _size):
                raise TimeoutError()

            def sendall(self, _data):
                pass

        class Recorder:
            class Output:
                def read(self, _size):
                    return b""

            stdout = Output()

            def poll(self):
                return 1

        class Player:
            class Input:
                def write(self, _data):
                    pass

                def flush(self):
                    pass

            stdin = Input()

            def poll(self):
                return None

        with self.assertRaisesRegex(RuntimeError, "pw-record exited"):
            module.serve_connection(Connection(), Recorder(), Player())


if __name__ == "__main__":
    unittest.main()
