#!/usr/bin/env python3
"""Run unchanged AI with socket audio, uplink tap, and mixed peer downlink."""

import argparse
import functools
from pathlib import Path
import sys
import types

import numpy as np


BRIDGE_DIR = Path(__file__).resolve().parent
if str(BRIDGE_DIR) not in sys.path:
    sys.path.insert(0, str(BRIDGE_DIR))

from ai_tap_runner import (
    LoopbackFramePublisher,
    SeparatorResultBuffer,
    install_separator_result_tap,
    install_uplink_tap,
    load_ai_module,
    load_separator_class,
    load_uplink_builder,
)
from esp32_downlink import DownlinkFrames
from socket_serial import SocketSerial


_MISSING = object()


def install_packet_mixer(ai_module, downlink, rx_gain):
    original = ai_module.packet

    @functools.wraps(original)
    def mixed(sequence, samples):
        local = np.asarray(samples, dtype=np.float32)
        if sequence == 0 and local.shape == (320,) and not np.any(local):
            return original(sequence, np.zeros(320, dtype=np.float32))
        peer = downlink.next_samples(rx_gain)
        return original(sequence, np.clip(local + peer, -1.0, 1.0))

    ai_module.packet = mixed
    return original


def install_ai_bridges(
    ai_module,
    publisher,
    downlink,
    rx_gain,
    uplink_source,
    separator_class,
    uplink_builder=None,
):
    result_buffer = SeparatorResultBuffer(uplink_builder=uplink_builder)
    install_separator_result_tap(separator_class, result_buffer)
    install_uplink_tap(
        ai_module,
        publisher,
        result_buffer=result_buffer,
        uplink_source=uplink_source,
    )
    install_packet_mixer(ai_module, downlink, rx_gain)
    return result_buffer


def install_serial_module(serial_class=SocketSerial):
    previous = sys.modules.get("serial", _MISSING)
    serial_module = types.ModuleType("serial")
    serial_module.Serial = serial_class
    serial_module.SerialException = OSError
    sys.modules["serial"] = serial_module
    return previous


def restore_serial_module(previous):
    if previous is _MISSING:
        sys.modules.pop("serial", None)
    else:
        sys.modules["serial"] = previous


def with_socket_port(ai_args, socket_path):
    result = list(ai_args)
    if "--port" in result:
        index = result.index("--port")
        if index + 1 >= len(result):
            raise ValueError("--port requires a value")
        result[index + 1] = str(socket_path)
    else:
        result.extend(["--port", str(socket_path)])
    return result


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ai-script", type=Path, required=True)
    parser.add_argument("--socket", type=Path, required=True)
    parser.add_argument("--bridge-port", type=int, default=6100)
    parser.add_argument("--downlink-port", type=int, default=6200)
    parser.add_argument("--rx-gain", type=float, default=0.01)
    parser.add_argument(
        "--uplink-source",
        choices=("speech", "speech_background"),
        default="speech_background",
    )
    parser.add_argument("ai_args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if not np.isfinite(args.rx_gain) or not 0 <= args.rx_gain <= 1:
        parser.error("rx-gain must be within 0..1")
    for name in ("bridge_port", "downlink_port"):
        if not 1 <= getattr(args, name) <= 65_535:
            parser.error(f"{name.replace('_', '-')} must be in 1..65535")
    if args.bridge_port == args.downlink_port:
        parser.error("bridge-port and downlink-port must differ")
    if args.ai_args[:1] == ["--"]:
        args.ai_args = args.ai_args[1:]
    return args


def main(argv=None):
    args = parse_args(argv)
    downlink = DownlinkFrames(port=args.downlink_port)
    publisher = LoopbackFramePublisher(args.bridge_port)
    previous_argv = sys.argv
    previous_serial = install_serial_module()
    try:
        downlink.start()
        ai_module = load_ai_module(args.ai_script)
        uplink_builder = (
            load_uplink_builder()
            if args.uplink_source == "speech_background"
            else None
        )
        install_ai_bridges(
            ai_module,
            publisher,
            downlink,
            args.rx_gain,
            args.uplink_source,
            load_separator_class(),
            uplink_builder,
        )
        sys.argv = [
            str(args.ai_script),
            *with_socket_port(args.ai_args, args.socket),
        ]
        return ai_module.main()
    finally:
        sys.argv = previous_argv
        restore_serial_module(previous_serial)
        downlink.close()
        publisher.close()
        print(
            f"Mono downlink: received={downlink.received} "
            f"invalid={downlink.invalid} overflow={downlink.overflow} "
            f"stale={downlink.stale}",
            flush=True,
        )


if __name__ == "__main__":
    raise SystemExit(main())
