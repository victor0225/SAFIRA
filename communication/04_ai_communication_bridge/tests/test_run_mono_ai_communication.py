import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "run_mono_ai_communication.py"


def load_module():
    if not MODULE_PATH.exists():
        raise AssertionError("run_mono_ai_communication.py is missing")
    spec = importlib.util.spec_from_file_location(
        "run_mono_ai_communication",
        MODULE_PATH,
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def profile_data():
    return {
        "python_executable": "/venv/bin/python",
        "ai_script": "/ai/live_communication_candidate.py",
        "duplex_script": "/bridge/audio_full_duplex.py",
        "network_config": "/bridge/network_config.json",
        "socket_path": "/run/user/1000/safira-mono-audio.sock",
        "input_target": None,
        "output_target": None,
        "uplink_source": "speech_background",
        "bridge_port": 6100,
        "downlink_port": 6200,
        "rx_gain": 0.2,
        "ai_args": ["--model", "/ai/separator.pt", "--seconds", "120"],
    }


class ProfileAndCommandTests(unittest.TestCase):
    def test_builds_three_independent_process_commands(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as directory:
            profile = Path(directory) / "testRPI_mono.json"
            profile.write_text(json.dumps(profile_data()), encoding="utf-8")
            settings = module.load_profile(profile)

        commands = module.build_commands(settings, Path("/bridge"))

        self.assertEqual(set(commands), {"device", "communication", "ai"})
        self.assertEqual(commands["device"][1], str(Path("/bridge/mono_audio_device.py")))
        self.assertIn("--socket", commands["device"])
        self.assertEqual(
            commands["communication"][1],
            str(Path("/bridge/duplex_input_esp32_runner.py")),
        )
        self.assertIn("--config", commands["communication"])
        self.assertEqual(commands["ai"][1], str(Path("/bridge/ai_tap_mono_runner.py")))
        self.assertIn("--uplink-source", commands["ai"])
        self.assertIn("--model", commands["ai"])
        self.assertNotIn("/dev/ttyUSB0", commands["ai"])

    def test_rejects_same_bridge_and_downlink_port(self):
        module = load_module()
        data = profile_data()
        data["downlink_port"] = data["bridge_port"]
        with tempfile.TemporaryDirectory() as directory:
            profile = Path(directory) / "bad.json"
            profile.write_text(json.dumps(data), encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "differ"):
                module.load_profile(profile)

    def test_short_role_selects_testrpi_mono_profile(self):
        module = load_module()
        args = module.parse_args(["--role", "testRPI"])

        self.assertEqual(args.role, "testRPI")
        self.assertIsNone(args.profile)


class SupervisionTests(unittest.TestCase):
    def test_wait_for_socket_stops_when_device_exits(self):
        module = load_module()

        class Exited:
            def poll(self):
                return 1

        self.assertFalse(
            module.wait_for_socket(
                Path("/missing/socket"),
                Exited(),
                timeout=1,
                sleep=lambda _seconds: None,
            )
        )

    def test_cleanup_stops_ai_communication_then_device(self):
        module = load_module()
        calls = []
        processes = {
            "device": object(),
            "communication": object(),
            "ai": object(),
        }

        module.stop_processes(
            processes,
            stop=lambda process, interrupt=False: calls.append((process, interrupt)),
        )

        self.assertEqual(
            calls,
            [
                (processes["ai"], True),
                (processes["communication"], False),
                (processes["device"], False),
            ],
        )

    def test_supervision_continues_only_while_all_children_run(self):
        module = load_module()

        class Process:
            def __init__(self, code):
                self.code = code

            def poll(self):
                return self.code

        self.assertTrue(
            module.all_children_running(
                {"device": Process(None), "communication": Process(None), "ai": Process(None)}
            )
        )
        self.assertFalse(
            module.all_children_running(
                {"device": Process(None), "communication": Process(1), "ai": Process(None)}
            )
        )


if __name__ == "__main__":
    unittest.main()
