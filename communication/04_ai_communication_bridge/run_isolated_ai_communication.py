#!/usr/bin/env python3
"""Run the existing AI and duplex code through an isolated ESP32 gateway."""

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time


def load_profile(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    required = (
        "python_executable",
        "ai_script",
        "duplex_script",
        "network_config",
        "ai_args",
    )
    missing = [name for name in required if name not in data]
    if missing:
        raise ValueError(f"profile is missing: {', '.join(missing)}")
    if not isinstance(data["ai_args"], list) or not all(
        isinstance(value, str) for value in data["ai_args"]
    ):
        raise ValueError("ai_args must be a list of strings")
    return data


def option_value(arguments, name, default=None):
    try:
        index = arguments.index(name)
    except ValueError:
        return default
    if index + 1 >= len(arguments):
        raise ValueError(f"{name} requires a value")
    return arguments[index + 1]


def replace_option(arguments, name, value):
    result = list(arguments)
    try:
        index = result.index(name)
    except ValueError:
        result.extend([name, value])
    else:
        if index + 1 >= len(result):
            raise ValueError(f"{name} requires a value")
        result[index + 1] = value
    return result


def remove_option(arguments, name):
    result = list(arguments)
    while name in result:
        index = result.index(name)
        if index + 1 >= len(result):
            raise ValueError(f"{name} requires a value")
        del result[index : index + 2]
    return result


def apply_serial_override(profile, serial_port):
    if serial_port is None:
        return profile
    updated = dict(profile)
    updated["ai_args"] = replace_option(profile["ai_args"], "--port", str(serial_port))
    return updated


def wait_for_serial_device(serial_port, poll_seconds=2.0):
    serial_port = Path(serial_port)
    if not serial_port.exists():
        print(f"Waiting for ESP32 serial device: {serial_port}", flush=True)
    while not serial_port.exists():
        time.sleep(poll_seconds)
    print(f"ESP32 serial device available: {serial_port}", flush=True)


def apply_final_overrides(
    profile,
    candidate_ai_args,
    final_ai_script,
    selected_event,
    continuous=False,
):
    """Return a new profile with current final-AI choices and unchanged network."""
    updated = dict(profile)
    ai_args = list(candidate_ai_args)
    ai_args = replace_option(ai_args, "--event-model", str(selected_event))
    ai_args = replace_option(ai_args, "--unknown-gain", "1.0")
    ai_args = replace_option(ai_args, "--speech-gain", "0")
    for old_option in ("--classifier-model", "--wearer-profile", "--self-strength"):
        ai_args = remove_option(ai_args, old_option)
    if continuous:
        ai_args = replace_option(ai_args, "--seconds", "0")
    updated["ai_script"] = str(final_ai_script)
    updated["ai_args"] = ai_args
    return updated


def load_module_from_path(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"could not load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_final_profile(profile, final_runtime, continuous=False):
    final_runtime = Path(final_runtime).resolve()
    root = final_runtime.parent
    previous = root / "final_runtime_20261005"
    final_ai_script = final_runtime / "live_final.py"
    candidate_path = root / "run_candidate_communication.py"
    selected_path = previous / "selected_model.json"
    for path in (final_ai_script, candidate_path, selected_path):
        if not path.is_file():
            raise FileNotFoundError(f"current AI runtime file not found: {path}")
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    candidate = load_module_from_path(
        "safira_current_candidate_communication", candidate_path
    )
    candidate.prepare()
    selected = json.loads(selected_path.read_text(encoding="utf-8"))
    selected_event = Path(selected["event_model"])
    actual_hash = hashlib.sha256(selected_event.read_bytes()).hexdigest()
    if actual_hash != selected["sha256"]:
        raise ValueError("selected event model hash mismatch")
    launch = candidate.launch_args()
    try:
        separator = launch.index("--")
    except ValueError as exc:
        raise ValueError("candidate launch arguments lack -- separator") from exc
    return apply_final_overrides(
        profile,
        launch[separator + 1 :],
        final_ai_script,
        selected_event,
        continuous=continuous,
    )


def build_commands(profile, bridge_dir, ready_file, virtual_port):
    bridge_dir = Path(bridge_dir)
    python = str(profile["python_executable"])
    ai_args = list(profile["ai_args"])
    physical_port = option_value(ai_args, "--port", "/dev/ttyUSB0")
    baud = option_value(ai_args, "--baud", "1000000")
    downlink_port = int(profile.get("downlink_port", 6200))
    peer_gain = float(profile.get("rx_gain", 0.01))
    routed_ai_args = replace_option(ai_args, "--port", virtual_port)
    gateway = [
        python,
        str(bridge_dir / "esp32_serial_gateway.py"),
        "--serial-port",
        physical_port,
        "--baud",
        str(baud),
        "--downlink-port",
        str(downlink_port),
        "--peer-gain",
        str(peer_gain),
        "--ready-file",
        str(ready_file),
    ]
    ai = [
        python,
        str(bridge_dir / "ai_tap_runner.py"),
        "--ai-script",
        str(profile["ai_script"]),
        "--bridge-port",
        "6100",
        "--uplink-source",
        str(profile.get("uplink_source", "speech_background")),
        "--",
        *routed_ai_args,
    ]
    communication = [
        python,
        str(bridge_dir / "duplex_input_esp32_runner.py"),
        "--duplex-script",
        str(profile["duplex_script"]),
        "--config",
        str(profile["network_config"]),
        "--bridge-port",
        "6100",
        "--downlink-port",
        str(downlink_port),
    ]
    return {
        "gateway": gateway,
        "ai": ai,
        "communication": communication,
    }


def start_process(command, cwd, env=None):
    kwargs = {"cwd": str(cwd)}
    if env is not None:
        kwargs["env"] = env
    if os.name == "posix":
        kwargs["start_new_session"] = True
    return subprocess.Popen(command, **kwargs)


def stop_process(process, interrupt=False, timeout=3.0):
    if process is None or process.poll() is not None:
        return
    try:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGINT if interrupt else signal.SIGTERM)
        else:
            process.terminate()
        process.wait(timeout=timeout)
        return
    except (ProcessLookupError, ChildProcessError):
        return
    except subprocess.TimeoutExpired:
        pass
    if os.name == "posix":
        os.killpg(process.pid, signal.SIGKILL)
    else:
        process.kill()
    process.wait(timeout=timeout)


def wait_for_virtual_port(ready_file, gateway, timeout=5.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if gateway.poll() is not None:
            raise RuntimeError(
                f"ESP32 gateway exited before ready (code={gateway.returncode})"
            )
        try:
            value = ready_file.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            value = ""
        if value:
            return value
        time.sleep(0.05)
    raise TimeoutError("ESP32 gateway did not provide a virtual serial port")


def validate_paths(profile, bridge_dir):
    paths = [
        Path(profile["python_executable"]),
        Path(profile["ai_script"]),
        Path(profile["duplex_script"]),
        Path(profile["network_config"]),
        bridge_dir / "esp32_serial_gateway.py",
        bridge_dir / "ai_tap_runner.py",
        bridge_dir / "duplex_input_esp32_runner.py",
    ]
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        raise FileNotFoundError("required file not found: " + ", ".join(missing))


def build_ai_environment(
    base_environment,
    refined_separation,
    ambient_channel,
):
    environment = base_environment.copy()
    environment.update(
        {
            "SAFIRA_REFINED_SEPARATION": "1" if refined_separation else "0",
            "SAFIRA_AMBIENT_CHANNEL": ambient_channel,
        }
    )
    return environment


def run(
    profile_path,
    final_runtime,
    refined_separation=False,
    ambient_channel="R",
    continuous=False,
    serial_port=None,
    wait_for_serial=False,
):
    bridge_dir = Path(__file__).resolve().parent
    profile = load_profile(profile_path)
    physical_port = serial_port or option_value(profile["ai_args"], "--port", "/dev/ttyUSB0")
    if wait_for_serial:
        try:
            wait_for_serial_device(physical_port)
        except KeyboardInterrupt:
            print("\nStopped while waiting for ESP32.", flush=True)
            return 0
    profile = load_final_profile(profile, final_runtime, continuous=continuous)
    profile = apply_serial_override(profile, serial_port)
    validate_paths(profile, bridge_dir)
    processes = {}
    with tempfile.TemporaryDirectory(prefix="safira-gateway-") as directory:
        ready_file = Path(directory) / "virtual-port"
        placeholder = "/dev/pts/pending"
        commands = build_commands(profile, bridge_dir, ready_file, placeholder)
        try:
            processes["gateway"] = start_process(
                commands["gateway"], bridge_dir
            )
            virtual_port = wait_for_virtual_port(
                ready_file, processes["gateway"]
            )
            commands = build_commands(
                profile, bridge_dir, ready_file, virtual_port
            )
            print(f"AI virtual serial port: {virtual_port}", flush=True)
            print(f"Current AI runtime: {profile['ai_script']}", flush=True)
            processes["communication"] = start_process(
                commands["communication"],
                Path(profile["duplex_script"]).parent,
            )
            ai_env = build_ai_environment(
                os.environ,
                refined_separation,
                ambient_channel,
            )
            print("AI mode: event-only; no wearer preprocessor; local speech output off", flush=True)
            processes["ai"] = start_process(
                commands["ai"],
                Path(profile["ai_script"]).parent,
                env=ai_env,
            )
            while True:
                stopped = [
                    (name, process.returncode)
                    for name, process in processes.items()
                    if process.poll() is not None
                ]
                if stopped:
                    name, code = stopped[0]
                    print(f"{name} process exited (code={code})", flush=True)
                    return code or 0
                time.sleep(0.2)
        except KeyboardInterrupt:
            print("\nStopping isolated AI communication...", flush=True)
            return 0
        finally:
            stop_process(processes.get("communication"))
            stop_process(processes.get("ai"), interrupt=True)
            stop_process(processes.get("gateway"), interrupt=True)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", choices=("pi",), default="pi")
    parser.add_argument("--profile", type=Path)
    parser.add_argument(
        "--final-runtime",
        type=Path,
        default=Path(
            "/opt/safira-ai/final_runtime_20261006"
        ),
    )
    parser.add_argument("--refined-separation", action="store_true")
    parser.add_argument("--ambient-channel", choices=("R", "L"), default="R")
    parser.add_argument("--serial-port")
    parser.add_argument(
        "--wait-for-serial", action="store_true", help="Wait for ESP32 before starting child processes"
    )
    parser.add_argument(
        "--continuous", action="store_true", help="Run the AI until stopped"
    )
    args = parser.parse_args(argv)
    if args.profile is None:
        args.profile = Path(__file__).resolve().parent / "profiles" / "pi.json"
    return args


def main(argv=None):
    args = parse_args(argv)
    try:
        return run(
            args.profile,
            args.final_runtime,
            refined_separation=args.refined_separation,
            ambient_channel=args.ambient_channel,
            continuous=args.continuous,
            serial_port=args.serial_port,
            wait_for_serial=args.wait_for_serial,
        )
    except (KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
