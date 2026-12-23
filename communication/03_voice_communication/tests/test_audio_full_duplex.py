import importlib.util
import io
import json
import queue
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
SCRIPT_PATH = PROJECT_DIR / "code" / "audio_full_duplex.py"


def load_audio_module():
    spec = importlib.util.spec_from_file_location("audio_full_duplex", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RoleConfigurationTests(unittest.TestCase):
    def test_loads_device_network_config_without_a_hard_coded_role(self):
        audio = load_audio_module()
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "network_config.json"
            config_path.write_text(
                json.dumps(
                    {
                        "local_ip": "10.77.0.3",
                        "listen_port": 6001,
                        "peer_ip": "10.77.0.2",
                        "peer_port": 6000,
                    }
                ),
                encoding="utf-8",
            )

            config = audio.resolve_network_config(
                role=None,
                config_path=None,
                default_path=config_path,
            )

        self.assertEqual(
            config,
            audio.RoleConfig("10.77.0.3", 6001, "10.77.0.2", 6000),
        )

    def test_rejects_invalid_device_network_config_before_audio_starts(self):
        audio = load_audio_module()
        invalid_configs = (
            {
                "local_ip": "not-an-ip",
                "listen_port": 6001,
                "peer_ip": "10.77.0.2",
                "peer_port": 6000,
            },
            {
                "local_ip": "10.77.0.3",
                "listen_port": 0,
                "peer_ip": "10.77.0.2",
                "peer_port": 6000,
            },
        )

        for data in invalid_configs:
            with self.subTest(data=data), tempfile.TemporaryDirectory() as directory:
                config_path = Path(directory) / "network_config.json"
                config_path.write_text(json.dumps(data), encoding="utf-8")

                with self.assertRaises(ValueError):
                    audio.load_network_config(config_path)

    def test_ondevice_a_role_uses_existing_ports_in_both_directions(self):
        audio = load_audio_module()

        config = audio.get_role_config("ondeviceA")

        self.assertEqual(config.local_ip, "10.77.0.1")
        self.assertEqual(config.listen_port, 6001)
        self.assertEqual(config.peer_ip, "10.77.0.2")
        self.assertEqual(config.peer_port, 6000)

    def test_test_rpi_role_uses_existing_ports_in_both_directions(self):
        audio = load_audio_module()

        config = audio.get_role_config("testRPI")

        self.assertEqual(config.local_ip, "10.77.0.2")
        self.assertEqual(config.listen_port, 6000)
        self.assertEqual(config.peer_ip, "10.77.0.1")
        self.assertEqual(config.peer_port, 6001)


class AudioPipelineTests(unittest.TestCase):
    def test_pipewire_commands_use_the_processed_audio_format(self):
        audio = load_audio_module()

        self.assertEqual(
            audio.build_record_command(),
            [
                "pw-record",
                "--raw",
                "--rate",
                "16000",
                "--channels",
                "1",
                "--channel-map",
                "mono",
                "--format",
                "s16",
                "--latency",
                "20ms",
                "-",
            ],
        )
        self.assertEqual(
            audio.build_play_command(),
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

    def test_split_frames_preserves_incomplete_pcm_for_the_next_read(self):
        audio = load_audio_module()
        first_frame = b"a" * 640
        second_frame = b"b" * 640
        remainder = b"c" * 137

        frames, pending = audio.split_frames(
            bytearray(first_frame + second_frame + remainder)
        )

        self.assertEqual(frames, [first_frame, second_frame])
        self.assertEqual(pending, bytearray(remainder))

    def test_processed_pcm_is_encoded_as_spk0_packet(self):
        audio = load_audio_module()
        payload = b"a" * 640

        packet = audio.pack_audio_packet(payload, 65535)

        self.assertEqual(packet[:8], b"SPK0\xff\xff@\x01")
        self.assertEqual(packet[8:], payload)
        self.assertEqual(len(packet), 648)

    def test_packet_encoder_rejects_incorrect_pcm_frame_lengths(self):
        audio = load_audio_module()

        for length in (639, 641):
            with self.subTest(length=length):
                with self.assertRaisesRegex(ValueError, "640 bytes"):
                    audio.pack_audio_packet(b"a" * length, 0)

    def test_packet_parser_rejects_bad_peer_magic_count_and_length(self):
        audio = load_audio_module()
        config = audio.get_role_config("testRPI")
        valid = b"SPK0\x07\x00@\x01" + (b"a" * 640)

        self.assertEqual(
            audio.unpack_audio_packet(valid, ("10.77.0.1", 6001), config),
            (7, b"a" * 640),
        )
        self.assertIsNone(
            audio.unpack_audio_packet(valid, ("10.77.0.99", 6001), config)
        )
        self.assertIsNone(
            audio.unpack_audio_packet(
                b"BAD0" + valid[4:], ("10.77.0.1", 6001), config
            )
        )
        self.assertIsNone(
            audio.unpack_audio_packet(
                valid[:6] + b"?\x01" + valid[8:],
                ("10.77.0.1", 6001),
                config,
            )
        )
        self.assertIsNone(
            audio.unpack_audio_packet(valid[:-1], ("10.77.0.1", 6001), config)
        )

    def test_sequence_wraps_after_uint16_max(self):
        audio = load_audio_module()

        self.assertEqual(audio.next_sequence(65535), 0)

    def test_packet_stats_accepts_uint16_sequence_wrap_without_a_gap(self):
        audio = load_audio_module()
        stats = audio.PacketStats()

        stats.observe(65534, arrival_time=1.00)
        stats.observe(65535, arrival_time=1.02)
        stats.observe(0, arrival_time=1.04)

        self.assertEqual(stats.received, 3)
        self.assertEqual(stats.missing_detected, 0)
        self.assertEqual(stats.duplicates, 0)
        self.assertEqual(stats.out_of_order, 0)

    def test_packet_stats_distinguishes_gap_late_packet_and_duplicate(self):
        audio = load_audio_module()
        stats = audio.PacketStats()

        stats.observe(10, arrival_time=1.00)
        stats.observe(12, arrival_time=1.02)
        stats.observe(11, arrival_time=1.04)
        stats.observe(12, arrival_time=1.06)

        self.assertEqual(stats.received, 4)
        self.assertEqual(stats.missing_detected, 1)
        self.assertEqual(stats.out_of_order, 1)
        self.assertEqual(stats.duplicates, 1)

    def test_packet_stats_measures_average_maximum_and_late_arrival_interval(self):
        audio = load_audio_module()
        stats = audio.PacketStats(late_interval_ms=40.0)

        stats.observe(1, arrival_time=1.00)
        stats.observe(2, arrival_time=1.02)
        stats.observe(3, arrival_time=1.07)

        self.assertAlmostEqual(stats.average_interval_ms, 35.0)
        self.assertAlmostEqual(stats.max_interval_ms, 50.0)
        self.assertEqual(stats.late_intervals, 1)

    def test_receiver_records_valid_packet_stats_without_changing_pcm(self):
        audio = load_audio_module()
        config = audio.get_role_config("testRPI")
        payload = b"a" * 640
        packet = audio.pack_audio_packet(payload, 7)
        stop_event = threading.Event()

        class OnePacketSocket:
            def __init__(self):
                self.delivered = False

            def recvfrom(self, _size):
                if not self.delivered:
                    self.delivered = True
                    return packet, ("10.77.0.1", 6001)
                stop_event.set()
                raise OSError("test complete")

        class FakePlayer:
            def __init__(self):
                self.stdin = io.BytesIO()

        stats = audio.PacketStats()
        player = FakePlayer()

        audio.receive_audio(
            OnePacketSocket(),
            player,
            config,
            stop_event,
            queue.Queue(),
            stats,
        )

        self.assertEqual(stats.received, 1)
        self.assertEqual(stats.last_sequence, 7)
        self.assertEqual(player.stdin.getvalue(), payload)

    def test_receiver_error_is_propagated_to_the_main_audio_loop(self):
        audio = load_audio_module()
        errors = queue.Queue()
        errors.put(RuntimeError("pw-play failed"))

        with self.assertRaisesRegex(RuntimeError, "pw-play failed"):
            audio.raise_pending_receiver_error(errors)


class CommandLineTests(unittest.TestCase):
    def test_role_can_be_omitted_for_device_network_config(self):
        audio = load_audio_module()

        args = audio.parse_args([])

        self.assertIsNone(args.role)
        self.assertIsNone(args.config)

    def test_unknown_role_is_rejected_before_audio_starts(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--role", "unknown"],
            capture_output=True,
            text=True,
            check=False,
            timeout=2.0,
        )

        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
