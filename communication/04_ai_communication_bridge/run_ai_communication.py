#!/usr/bin/env python3
"""Launch the original AI and existing full-duplex communication together."""

import argparse
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from typing import NamedTuple


ROLE_NAMES = ("pi", "ondeviceA", "testRPI")


class RuntimeSettings(NamedTuple):
    python_executable: Path
    ai_script: Path
    duplex_script: Path
    config_path: Path | None
    communication_role: str | None
    uplink_source: str | None
    downlink_port: int | None
    rx_gain: float | None
    ai_args: list[str]


def load_runtime_profile(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    ai_args = data["ai_args"]
    if not isinstance(ai_args, list) or not all(
        isinstance(value, str) for value in ai_args
    ):
        raise ValueError("ai_args must be a list of strings")
    uplink_source = data.get("uplink_source")
    if uplink_source not in (None, "speech", "speech_background"):
        raise ValueError(
            "uplink_source must be 'speech' or 'speech_background'"
        )
    downlink_port = data.get("downlink_port")
    if downlink_port is not None and (
        not isinstance(downlink_port, int)
        or isinstance(downlink_port, bool)
        or not 1 <= downlink_port <= 65_535
    ):
        raise ValueError("downlink_port must be an integer in 1..65535")
    rx_gain = data.get("rx_gain")
    if rx_gain is not None and (
        isinstance(rx_gain, bool)
        or not isinstance(rx_gain, (int, float))
        or not math.isfinite(rx_gain)
        or not 0 <= rx_gain <= 1
    ):
        raise ValueError("rx_gain must be a finite number in 0..1")
    return RuntimeSettings(
        python_executable=Path(data["python_executable"]),
        ai_script=Path(data["ai_script"]),
        duplex_script=Path(data["duplex_script"]),
        config_path=Path(data["network_config"]),
        communication_role=None,
        uplink_source=uplink_source,
        downlink_port=downlink_port,
        rx_gain=float(rx_gain) if rx_gain is not None else None,
        ai_args=ai_args,
    )


def resolve_runtime_settings(args, profile_dir=None):
    if args.role == "pi":
        if profile_dir is None:
            profile_dir = Path(__file__).resolve().parent / "profiles"
        settings = load_runtime_profile(Path(profile_dir) / "pi.json")
        return settings._replace(
            ai_script=args.ai_script or settings.ai_script,
            duplex_script=args.duplex_script or settings.duplex_script,
            config_path=args.config or settings.config_path,
            ai_args=args.ai_args or settings.ai_args,
        )

    if args.ai_script is None or args.duplex_script is None:
        raise ValueError(
            "--ai-script and --duplex-script are required unless --role pi is used"
        )
    return RuntimeSettings(
        python_executable=Path(sys.executable),
        ai_script=args.ai_script,
        duplex_script=args.duplex_script,
        config_path=args.config,
        communication_role=args.role,
        uplink_source=None,
        downlink_port=None,
        rx_gain=None,
        ai_args=args.ai_args,
    )


def build_commands(
    python_executable,
    bridge_dir,
    role,
    ai_script,
    duplex_script,
    bridge_port,
    ai_args,
    config_path=None,
    uplink_source=None,
    downlink_port=None,
    rx_gain=None,
):
    bridge_dir = Path(bridge_dir)
    python_executable = str(python_executable)
    communication_runner = (
        "duplex_input_esp32_runner.py"
        if downlink_port is not None
        else "duplex_input_runner.py"
    )
    communication = [
        python_executable,
        str(bridge_dir / communication_runner),
        "--duplex-script",
        str(duplex_script),
    ]
    if config_path is not None:
        communication.extend(["--config", str(config_path)])
    elif role is not None:
        communication.extend(["--role", role])
    communication.extend(["--bridge-port", str(bridge_port)])
    if downlink_port is not None:
        if downlink_port == bridge_port:
            raise ValueError("downlink_port must differ from bridge_port")
        if config_path is None:
            raise ValueError("ESP32 downlink requires network_config")
        communication.extend(["--downlink-port", str(downlink_port)])
    ai_runner = (
        "ai_tap_esp32_runner.py"
        if downlink_port is not None
        else "ai_tap_runner.py"
    )
    ai = [
        python_executable,
        str(bridge_dir / ai_runner),
        "--ai-script",
        str(ai_script),
        "--bridge-port",
        str(bridge_port),
    ]
    if downlink_port is not None:
        ai.extend(["--downlink-port", str(downlink_port)])
        ai.extend(["--rx-gain", str(rx_gain if rx_gain is not None else 0.01)])
    if uplink_source is not None:
        ai.extend(["--uplink-source", uplink_source])
    ai.extend(["--", *ai_args])
    return communication, ai


def commands_for_args(args, bridge_dir=None, profile_dir=None):
    if bridge_dir is None:
        bridge_dir = Path(__file__).resolve().parent
    settings = resolve_runtime_settings(args, profile_dir=profile_dir)
    communication, ai = build_commands(
        settings.python_executable,
        bridge_dir,
        settings.communication_role,
        settings.ai_script,
        settings.duplex_script,
        args.bridge_port,
        settings.ai_args,
        settings.config_path,
        settings.uplink_source,
        settings.downlink_port,
        settings.rx_gain,
    )
    return communication, ai, settings


def any_child_running(processes):
    return any(process.poll() is None for process in processes.values())


def start_process(command, cwd):
    kwargs = {"cwd": str(cwd)}
    if os.name == "posix":
        kwargs["start_new_session"] = True
    return subprocess.Popen(command, **kwargs)


def stop_process(process, timeout=2.0, interrupt=False):
    if process is None or process.poll() is not None:
        return

    try:
        if os.name == "posix":
            os.killpg(
                process.pid,
                signal.SIGINT if interrupt else signal.SIGTERM,
            )
        else:
            process.terminate()
        process.wait(timeout=timeout)
        return
    except (ProcessLookupError, ChildProcessError):
        return
    except subprocess.TimeoutExpired:
        pass

    try:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGKILL)
        else:
            process.kill()
        process.wait(timeout=timeout)
    except (ProcessLookupError, ChildProcessError, subprocess.TimeoutExpired):
        pass


def stop_processes(processes, stop=stop_process):
    ai = processes.get("ai")
    communication = processes.get("communication")
    if ai is not None:
        stop(ai, interrupt=True)
    if communication is not None:
        stop(communication, interrupt=False)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    network = parser.add_mutually_exclusive_group()
    network.add_argument("--role", choices=ROLE_NAMES)
    network.add_argument("--config", type=Path)
    parser.add_argument("--ai-script", type=Path)
    parser.add_argument("--duplex-script", type=Path)
    parser.add_argument("--bridge-port", type=int, default=6100)
    parser.add_argument("ai_args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if not 1 <= args.bridge_port <= 65_535:
        parser.error("--bridge-port must be in 1..65535")
    if args.ai_args[:1] == ["--"]:
        args.ai_args = args.ai_args[1:]
    return args


def main(argv=None):
    args = parse_args(argv)
    try:
        communication_command, ai_command, settings = commands_for_args(args)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        print(f"ERROR: invalid runtime profile: {exc}", file=sys.stderr)
        return 2

    python_executable = settings.python_executable.resolve()
    ai_script = settings.ai_script.resolve()
    duplex_script = settings.duplex_script.resolve()
    config_path = (
        settings.config_path.resolve() if settings.config_path is not None else None
    )
    if not python_executable.is_file():
        print(
            f"ERROR: profile Python executable not found: {python_executable}",
            file=sys.stderr,
        )
        return 2
    if not ai_script.is_file():
        print(f"ERROR: AI script not found: {ai_script}", file=sys.stderr)
        return 2
    if not duplex_script.is_file():
        print(
            f"ERROR: existing duplex script not found: {duplex_script}",
            file=sys.stderr,
        )
        return 2
    if config_path is not None and not config_path.is_file():
        print(
            f"ERROR: network config not found: {config_path}",
            file=sys.stderr,
        )
        return 2

    processes = {}
    reported = set()
    try:
        processes["communication"] = start_process(
            communication_command,
            duplex_script.parent,
        )
        processes["ai"] = start_process(ai_command, ai_script.parent)

        while any_child_running(processes):
            for name, process in processes.items():
                returncode = process.poll()
                if returncode is not None and name not in reported:
                    print(f"{name} process exited (code={returncode})")
                    reported.add(name)
            time.sleep(0.2)
    except KeyboardInterrupt:
        print("\nStopping AI and existing communication processes...")
    except OSError as exc:
        print(f"ERROR: could not start child process: {exc}", file=sys.stderr)
        return 1
    finally:
        stop_processes(processes)

    returncodes = [process.poll() for process in processes.values()]
    return next((code for code in returncodes if code not in (None, 0)), 0)


if __name__ == "__main__":
    raise SystemExit(main())
