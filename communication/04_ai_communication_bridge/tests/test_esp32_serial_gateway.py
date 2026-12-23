import importlib.util
import struct
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "esp32_serial_gateway.py"
FRAME_BYTES = 640


def load_module():
    if not MODULE_PATH.exists():
        raise AssertionError("esp32_serial_gateway.py is missing")
    spec = importlib.util.spec_from_file_location("esp32_serial_gateway", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pcm(value):
    return struct.pack("<320h", *([value] * 320))


class AiOutputParserTests(unittest.TestCase):
    def test_forwards_control_text_and_extracts_split_spk0(self):
        gateway = load_module()
        parser = gateway.AiOutputParser()
        packet = gateway.pack_spk0(7, pcm(1000))

        passthrough_a, frames_a = parser.feed(
            b"START_INMP_SPEAKER\n" + packet[:21]
        )
        passthrough_b, frames_b = parser.feed(packet[21:])

        self.assertEqual(passthrough_a + passthrough_b, b"START_INMP_SPEAKER\n")
        self.assertEqual(frames_a, [])
        self.assertEqual(frames_b, [(7, pcm(1000))])


class StartupCoordinatorTests(unittest.TestCase):
    def test_already_streaming_esp32_gets_one_virtual_start_reply(self):
        gateway = load_module()
        coordinator = gateway.StartupCoordinator()
        frame = struct.pack("<4sHH", b"M3C0", 7, 320) + bytes(1920)

        self.assertEqual(coordinator.feed_physical(frame), b"")

        to_physical, to_ai = coordinator.feed_ai_control(
            b"START_INMP_SPEAKER\n"
        )

        self.assertEqual(to_physical, b"")
        self.assertEqual(to_ai, b"STARTED\n")
        self.assertEqual(coordinator.feed_physical(frame), frame)

    def test_fresh_esp32_receives_start_and_returns_real_reply(self):
        gateway = load_module()
        coordinator = gateway.StartupCoordinator()

        self.assertEqual(coordinator.feed_physical(b"READY\n"), b"")

        to_physical, to_ai = coordinator.feed_ai_control(
            b"START_INMP_SPEAKER\n"
        )

        self.assertEqual(to_physical, b"START_INMP_SPEAKER\n")
        self.assertEqual(to_ai, b"")
        self.assertEqual(
            coordinator.feed_physical(b"STARTED\nM3C0"),
            b"STARTED\nM3C0",
        )


class VirtualInputBufferTests(unittest.TestCase):
    def test_banner_is_not_audio_and_split_start_is_forwarded(self):
        coordinator = load_module().StartupCoordinator()
        coordinator.feed_physical(b"M3C0 packets: ESP32 -> PC\nREADY\n")
        self.assertFalse(coordinator.physical_streaming)
        self.assertEqual(coordinator.feed_ai_control(b"START_INMP_"), (b"", b""))
        self.assertEqual(coordinator.feed_ai_control(b"SPEAKER\n"),
                         (b"START_INMP_SPEAKER\n", b""))

    def test_overflow_keeps_latest_complete_m3c0_boundary(self):
        gateway = load_module()
        buffer = gateway.BoundedSerialBuffer(max_bytes=24)

        buffer.append(b"old-data-M3C0-aaaaaaaa")
        buffer.append(b"M3C0-bbbbbbbbbbbbbbbb")

        self.assertLessEqual(len(buffer), 24)
        self.assertTrue(buffer.peek().startswith(b"M3C0"))
        self.assertGreater(buffer.dropped, 0)


class IndependentOutputTests(unittest.TestCase):
    def test_peer_audio_continues_when_ai_has_no_frame(self):
        gateway = load_module()
        mixer = gateway.AudioMixer(peer_gain=1.0, ai_duck=0.5)
        mixer.put_peer(pcm(1200), now=1.000)
        mixer.put_peer(pcm(1300), now=1.020)

        first = mixer.next_packet(now=1.001)
        second = mixer.next_packet(now=1.021)

        self.assertEqual(first[:4], b"SPK0")
        self.assertEqual(second[:4], b"SPK0")
        self.assertEqual(struct.unpack_from("<h", first, 8)[0], 1200)
        self.assertEqual(struct.unpack_from("<h", second, 8)[0], 1300)
        self.assertEqual(mixer.peer_only_frames, 2)

    def test_stale_ai_fades_without_blocking_peer(self):
        gateway = load_module()
        mixer = gateway.AudioMixer(
            peer_gain=1.0,
            ai_duck=0.5,
            ai_max_age_s=0.040,
            fade_frames=2,
        )
        mixer.put_ai(pcm(2000), now=2.000)
        mixer.next_packet(now=2.001)
        mixer.put_peer(pcm(1000), now=2.060)

        packet = mixer.next_packet(now=2.061)

        self.assertEqual(struct.unpack_from("<h", packet, 8)[0], 1500)
        self.assertEqual(mixer.ai_stale_frames, 1)

    def test_missing_ai_frame_fades_immediately_instead_of_returning_later(self):
        gateway = load_module()
        mixer = gateway.AudioMixer(
            peer_gain=1.0,
            ai_max_age_s=0.060,
            fade_frames=3,
        )
        mixer.put_ai(pcm(3000), now=2.000)
        mixer.next_packet(now=2.001)

        first_missing = mixer.next_packet(now=2.021)
        second_missing = mixer.next_packet(now=2.041)
        third_missing = mixer.next_packet(now=2.061)

        self.assertEqual(struct.unpack_from("<h", first_missing, 8)[0], 2000)
        self.assertEqual(struct.unpack_from("<h", second_missing, 8)[0], 1000)
        self.assertEqual(struct.unpack_from("<h", third_missing, 8)[0], 0)

    def test_stale_peer_frames_are_discarded(self):
        gateway = load_module()
        mixer = gateway.AudioMixer(peer_gain=1.0, peer_max_age_s=0.050)
        mixer.put_peer(pcm(3000), now=3.000)

        packet = mixer.next_packet(now=3.100)

        self.assertEqual(struct.unpack_from("<h", packet, 8)[0], 0)
        self.assertEqual(mixer.peer_stale, 1)


if __name__ == "__main__":
    unittest.main()
