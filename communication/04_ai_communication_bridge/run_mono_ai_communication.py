#!/usr/bin/env python3
"""Run mono PipeWire device, unchanged communication, and unchanged AI."""

import argparse
import json
import math
from pathlib import Path
import sys
import time
from typing import NamedTuple


BRIDGE_DIR = Path(__file__).resolve().parent
if str(BRIDGE_DIR) not in sys.path:
    sys.path.insert(0, str(BRIDGE_DIR))

from run_ai_communication import start_process, stop_process


class MonoSettings(NamedTuple):
    python_executable: Path
    ai_script: Path
    duplex_script: Path
    network_config: Path
    socket_path: Path
    input_target: str | None
    output_target: str | None
    uplink_source: str
    bridge_port: int
    downlink_port: int
    rx_gain: float
    ai_args: list[str]


def _valid_port(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 65_535:
        raise ValueError(f"{name} must be an integer in 1..65535")
    return value


def load_profile(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    ai_args = data["ai_args"]
    if not isinstance(ai_args, list) or not all(isinstance(v, str) for v in ai_args):
        raise ValueError("ai_args must be a list of strings")
    uplink_source = data.get("uplink_source", "speech_background")
    if uplink_source not in ("speech", "speech_background"):
        raise ValueError("uplink_source must be speech or speech_background")
    bridge_port = _valid_port(data.get("bridge_port", 6100), "bridge_port")
    downlink_port = _valid_port(data.get("downlink_port", 6200), "downlink_port")
    if bridge_port == downlink_port:
        raise ValueError("bridge_port and downlink_port must differ")
    rx_gain = data.get("rx_gain", 0.01)
    if (
        isinstance(rx_gain, bool)
        or not isinstance(rx_gain, (int, float))
        or not math.isfinite(rx_gain)
        or not 0 <= rx_gain <= 1
    ):
        raise ValueError("rx_gain must be a finite number in 0..1")
    for name in ("input_target", "output_target"):
        if data.get(name) is not None and not isinstance(data[name], str):
            raise ValueError(f"{name} must be a string or null")
    return MonoSettings(
        python_executable=Path(data["python_executable"]),
        ai_script=Path(data["ai_script"]),
        duplex_script=Path(data["duplex_script"]),
        network_config=Path(data["network_config"]),
        socket_path=Path(data["socket_path"]),
        input_target=data.get("input_target"),
        output_target=data.get("output_target"),
        uplink_source=uplink_source,
        bridge_port=bridge_port,
        downlink_port=downlink_port,
        rx_gain=float(rx_gain),
        ai_args=ai_args,
    )


def build_commands(settings, bridge_dir=BRIDGE_DIR):
    bridge_dir = Path(bridge_dir)
    python = str(settings.python_executable)
    device = [
        python,
        str(bridge_dir / "mono_audio_device.py"),
        "--socket",
        str(settings.socket_path),
    ]
    if settings.input_target:
        device.extend(["--input-target", settings.input_target])
    if settings.output_target:
        device.extend(["--output-target", settings.output_target])
    communication = [
        python,
        str(bridge_dir / "duplex_input_esp32_runner.py"),
        "--duplex-script",
        str(settings.duplex_script),
        "--config",
        str(settings.network_config),
        "--bridge-port",
        str(settings.bridge_port),
        "--downlink-port",
        str(settings.downlink_port),
    ]
    ai = [
        python,
        str(bridge_dir / "ai_tap_mono_runner.py"),
        "--ai-script",
        str(settings.ai_script),
        "--socket",
        str(settings.socket_path),
        "--bridge-port",
        str(settings.bridge_port),
        "--downlink-port",
        str(settings.downlink_port),
        "--rx-gain",
        str(settings.rx_gain),
        "--uplink-source",
        settings.uplink_source,
        "--",
        *settings.ai_args,
    ]
    return {"device": device, "communication": communication, "ai": ai}


def wait_for_socket(path, process, timeout=5.0, sleep=time.sleep):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            return False
        if Path(path).exists():
            return True
        sleep(0.05)
    return False


def all_children_running(processes):
    return bool(processes) and all(process.poll() is None for process in processes.values())


def stop_processes(processes, stop=stop_process):
    for name, interrupt in (("ai", True), ("communication", False), ("device", False)):
        process = processes.get(name)
        if process is not None:
            stop(process, interrupt=interrupt)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", choices=("ondeviceA", "testRPI"), default="testRPI")
    parser.add_argument("--profile", type=Path)
    return parser.parse_args(argv)


def profile_for_args(args):
    if args.profile is not None:
        return args.profile
    return BRIDGE_DIR / "profiles" / f"{args.role}_mono.json"


def validate_paths(settings):
    required = {
        "python executable": settings.python_executable,
        "AI script": settings.ai_script,
        "duplex script": settings.duplex_script,
        "network config": settings.network_config,
    }
    missing = [f"{name}: {path}" for name, path in required.items() if not path.is_file()]
    if missing:
        raise FileNotFoundError("; ".join(missing))


def main(argv=None):
    args = parse_args(argv)
    try:
        settings = load_profile(profile_for_args(args))
        validate_paths(settings)
        commands = build_commands(settings)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print(f"ERROR: invalid mono profile: {exc}", file=sys.stderr)
        return 2

    processes = {}
    try:
        processes["device"] = start_process(commands["device"], BRIDGE_DIR)
        if not wait_for_socket(settings.socket_path, processes["device"]):
            print("ERROR: mono audio device did not become ready", file=sys.stderr)
            return 1
        processes["communication"] = start_process(
            commands["communication"],
            settings.duplex_script.parent,
        )
        processes["ai"] = start_process(commands["ai"], settings.ai_script.parent)
        while all_children_running(processes):
            time.sleep(0.2)
    except KeyboardInterrupt:
        print("\nStopping mono device, AI, and communication processes...")
    except OSError as exc:
        print(f"ERROR: could not start child process: {exc}", file=sys.stderr)
        return 1
    finally:
        stop_processes(processes)

    returncodes = [process.poll() for process in processes.values()]
    return next((code for code in returncodes if code not in (None, 0)), 0)


if __name__ == "__main__":
    raise SystemExit(main())
