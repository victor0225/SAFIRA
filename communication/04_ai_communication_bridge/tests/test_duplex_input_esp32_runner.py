import importlib.util
import sys
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "duplex_input_esp32_runner.py"


def load_module():
    if not MODULE_PATH.exists():
        raise AssertionError("duplex_input_esp32_runner.py is missing")
    spec = importlib.util.spec_from_file_location(
        "duplex_input_esp32_runner",
        MODULE_PATH,
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ExistingDuplexReuseTests(unittest.TestCase):
    def test_replaces_only_record_and_play_commands(self):
        runner = load_module()

        class ExistingDuplex:
            untouched = "kept"

        existing = ExistingDuplex()
        runner.install_esp32_io(
            existing,
            sys.executable,
            Path("/bridge"),
            6100,
            6200,
        )

        self.assertEqual(
            existing.build_record_command(),
            [
                sys.executable,
                str(Path("/bridge/bridge_pcm_source.py")),
                "--bridge-port",
                "6100",
            ],
        )
        self.assertEqual(
            existing.build_play_command(),
            [
                sys.executable,
                str(Path("/bridge/downlink_pcm_sink.py")),
                "--port",
                "6200",
            ],
        )
        self.assertEqual(existing.untouched, "kept")


if __name__ == "__main__":
    unittest.main()
