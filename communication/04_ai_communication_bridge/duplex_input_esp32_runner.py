#!/usr/bin/env python3
"""Run existing SPK0 communication with AI uplink and ESP32 downlink."""

import argparse
import importlib.util
from pathlib import Path
import sys


def load_existing_duplex(script_path):
    script_path = Path(script_path).resolve()
    if not script_path.is_file():
        raise FileNotFoundError(f"duplex script not found: {script_path}")
    spec = importlib.util.spec_from_file_location(
        "safira_existing_duplex_esp32",
        script_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"could not import duplex script: {script_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for name in ("build_record_command", "build_play_command", "main"):
        if not hasattr(module, name):
            raise AttributeError(f"duplex script lacks {name}")
    return module


def install_esp32_io(
    audio_module,
    python_executable,
    bridge_dir,
    bridge_port,
    downlink_port,
):
    bridge_dir = Path(bridge_dir)
    record_command = [
        str(python_executable),
        str(bridge_dir / "bridge_pcm_source.py"),
        "--bridge-port",
        str(bridge_port),
    ]
    play_command = [
        str(python_executable),
        str(bridge_dir / "downlink_pcm_sink.py"),
        "--port",
        str(downlink_port),
    ]
    audio_module.build_record_command = lambda: list(record_command)
    audio_module.build_play_command = lambda: list(play_command)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duplex-script", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--bridge-port", type=int, default=6100)
    parser.add_argument("--downlink-port", type=int, default=6200)
    args = parser.parse_args(argv)
    for name in ("bridge_port", "downlink_port"):
        if not 1 <= getattr(args, name) <= 65_535:
            parser.error(f"{name.replace('_', '-')} must be in 1..65535")
    if args.bridge_port == args.downlink_port:
        parser.error("bridge-port and downlink-port must differ")
    module = load_existing_duplex(args.duplex_script)
    install_esp32_io(
        module,
        sys.executable,
        Path(__file__).resolve().parent,
        args.bridge_port,
        args.downlink_port,
    )
    return module.main(["--config", str(args.config)])


if __name__ == "__main__":
    raise SystemExit(main())
