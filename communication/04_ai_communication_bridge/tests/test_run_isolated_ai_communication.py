import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = (
    Path(__file__).resolve().parents[1] / "run_isolated_ai_communication.py"
)


def load_module():
    if not MODULE_PATH.exists():
        raise AssertionError("run_isolated_ai_communication.py is missing")
    spec = importlib.util.spec_from_file_location(
        "run_isolated_ai_communication", MODULE_PATH
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CommandConstructionTests(unittest.TestCase):
    def test_final_runtime_override_preserves_network_and_updates_only_ai(self):
        runner = load_module()
        profile = {
            "python_executable": "/venv/bin/python",
            "ai_script": "/ai/original.py",
            "duplex_script": "/bridge/audio_full_duplex.py",
            "network_config": "/bridge/network_config.json",
            "uplink_source": "speech_background",
            "downlink_port": 6200,
            "rx_gain": 0.01,
            "ai_args": [
                "--model", "/models/original.pt",
                "--event-model", "/models/event-old.pt",
                "--unknown-gain", "1.5",
                "--port", "/dev/ttyUSB0",
            ],
        }
        candidate_args = [
            "--model", "/models/reviewed.pt",
            "--event-model", "/models/event-candidate.pt",
            "--unknown-gain", "1.5",
            "--port", "/dev/ttyUSB0",
        ]

        updated = runner.apply_final_overrides(
            profile,
            candidate_args,
            final_ai_script=Path("/ai/final_runtime_20261006/live_final.py"),
            selected_event=Path("/models/selected-event.pt"),
        )

        self.assertEqual(profile["ai_script"], "/ai/original.py")
        self.assertEqual(updated["duplex_script"], profile["duplex_script"])
        self.assertEqual(updated["network_config"], profile["network_config"])
        self.assertEqual(
            updated["ai_script"],
            str(Path("/ai/final_runtime_20261006/live_final.py")),
        )
        self.assertEqual(
            runner.option_value(updated["ai_args"], "--model"),
            "/models/reviewed.pt",
        )
        self.assertEqual(
            runner.option_value(updated["ai_args"], "--event-model"),
            str(Path("/models/selected-event.pt")),
        )
        self.assertEqual(
            runner.option_value(updated["ai_args"], "--unknown-gain"), "1.0"
        )

    def test_builds_gateway_original_ai_tap_and_existing_duplex(self):
        runner = load_module()
        profile = {
            "python_executable": "/venv/bin/python",
            "ai_script": "/ai/live.py",
            "duplex_script": "/bridge/audio_full_duplex.py",
            "network_config": "/bridge/network_config.json",
            "uplink_source": "speech_background",
            "downlink_port": 6200,
            "rx_gain": 0.01,
            "ai_args": [
                "--port", "/dev/ttyUSB0",
                "--baud", "1000000",
                "--seconds", "120",
            ],
        }

        commands = runner.build_commands(
            profile,
            bridge_dir=Path("/bridge"),
            ready_file=Path("/tmp/gateway.ready"),
            virtual_port="/dev/pts/7",
        )

        self.assertIn(
            str(Path("/bridge") / "esp32_serial_gateway.py"),
            commands["gateway"],
        )
        self.assertIn("/dev/ttyUSB0", commands["gateway"])
        self.assertIn(
            str(Path("/bridge") / "ai_tap_runner.py"), commands["ai"]
        )
        self.assertNotIn("ai_tap_esp32_runner.py", " ".join(commands["ai"]))
        port_index = commands["ai"].index("--port")
        self.assertEqual(commands["ai"][port_index + 1], "/dev/pts/7")
        self.assertIn(
            str(Path("/bridge") / "duplex_input_esp32_runner.py"),
            commands["communication"],
        )
        self.assertIn("/bridge/audio_full_duplex.py", commands["communication"])

    def test_profile_loader_does_not_modify_profile_file(self):
        runner = load_module()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pi.json"
            data = {
                "python_executable": "/venv/bin/python",
                "ai_script": "/ai/live.py",
                "duplex_script": "/bridge/audio_full_duplex.py",
                "network_config": "/bridge/network_config.json",
                "uplink_source": "speech_background",
                "downlink_port": 6200,
                "rx_gain": 0.01,
                "ai_args": ["--port", "/dev/ttyUSB0", "--baud", "1000000"],
            }
            original = json.dumps(data, indent=2)
            path.write_text(original, encoding="utf-8")

            loaded = runner.load_profile(path)

            self.assertEqual(loaded, data)
            self.assertEqual(path.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
