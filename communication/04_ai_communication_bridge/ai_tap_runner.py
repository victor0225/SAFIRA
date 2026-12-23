#!/usr/bin/env python3
"""Run SAFIRA AI with a read-only separator-result uplink tap."""

import argparse
import functools
import importlib
import importlib.util
from pathlib import Path
import sys
import threading


BRIDGE_DIR = Path(__file__).resolve().parent
if str(BRIDGE_DIR) not in sys.path:
    sys.path.insert(0, str(BRIDGE_DIR))

from wearer_bridge import (
    LoopbackFramePublisher,
    pcm_frames_from_separator_result,
)


class SeparatorResultBuffer:
    """Hold the most recent separator result without changing the AI output."""

    def __init__(self, uplink_builder=None):
        self._lock = threading.Lock()
        self._latest = None
        self._uplink_builder = uplink_builder

    def capture(self, separator_result):
        value = separator_result
        if hasattr(value, "detach"):
            value = value.detach()
        if hasattr(value, "cpu"):
            value = value.cpu()
        if hasattr(value, "numpy"):
            value = value.numpy()
        with self._lock:
            self._latest = value

    def pcm_frames(self, output_region, source):
        with self._lock:
            result = self._latest
        if result is None:
            raise RuntimeError("separator result is not available")
        return pcm_frames_from_separator_result(
            result,
            output_region,
            source,
            uplink_builder=self._uplink_builder,
        )


def install_separator_result_tap(separator_class, result_buffer):
    """Wrap Separator.forward and preserve its exact return value."""
    original = separator_class.forward

    @functools.wraps(original)
    def tapped(instance, *args, **kwargs):
        output = original(instance, *args, **kwargs)
        separator_result = output[0] if isinstance(output, tuple) else output
        try:
            result_buffer.capture(separator_result)
        except Exception:
            pass
        return output

    separator_class.forward = tapped
    return original


def install_uplink_tap(
    ai_module,
    publisher,
    result_buffer,
    uplink_source="speech_background",
):
    """Publish the separator's stable output region without altering AI audio."""
    original = ai_module.on_audio_block
    warned = False

    @functools.wraps(original)
    def tapped(output_region):
        nonlocal warned
        result = original(output_region)
        try:
            frames = result_buffer.pcm_frames(output_region, uplink_source)
            publisher.publish(frames)
        except Exception as exc:
            if not warned:
                print(f"WARNING: uplink bridge disabled for this frame: {exc}", file=sys.stderr)
                warned = True
        return result

    ai_module.on_audio_block = tapped
    return original


def load_ai_module(script_path):
    script_path = Path(script_path).resolve()
    if not script_path.is_file():
        raise FileNotFoundError(f"AI script not found: {script_path}")
    ai_directory = str(script_path.parent)
    if ai_directory not in sys.path:
        sys.path.insert(0, ai_directory)
    spec = importlib.util.spec_from_file_location("safira_original_ai_demo", script_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load AI script: {script_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "on_audio_block") or not hasattr(module, "main"):
        raise AttributeError("AI script must define on_audio_block() and main()")
    return module


def load_separator_class():
    module = importlib.import_module("source_separation")
    if not hasattr(module, "Separator"):
        raise AttributeError("source_separation must define Separator")
    return module.Separator


def load_uplink_builder():
    module = importlib.import_module("uplink_format_v1")
    if not hasattr(module, "make_uplink80"):
        raise AttributeError("uplink_format_v1 must define make_uplink80")
    return module.make_uplink80


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ai-script", type=Path, required=True)
    parser.add_argument("--bridge-port", type=int, default=6100)
    parser.add_argument(
        "--uplink-source",
        choices=("speech", "speech_background"),
        default="speech_background",
    )
    parser.add_argument("ai_args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if not 1 <= args.bridge_port <= 65_535:
        parser.error("--bridge-port must be in 1..65535")
    if args.ai_args[:1] == ["--"]:
        args.ai_args = args.ai_args[1:]
    return args


def main(argv=None):
    args = parse_args(argv)
    publisher = LoopbackFramePublisher(args.bridge_port)
    previous_argv = sys.argv
    try:
        ai_module = load_ai_module(args.ai_script)
        uplink_builder = (
            load_uplink_builder()
            if args.uplink_source == "speech_background"
            else None
        )
        result_buffer = SeparatorResultBuffer(uplink_builder=uplink_builder)
        install_separator_result_tap(load_separator_class(), result_buffer)
        install_uplink_tap(
            ai_module,
            publisher,
            result_buffer=result_buffer,
            uplink_source=args.uplink_source,
        )
        sys.argv = [str(args.ai_script), *args.ai_args]
        return ai_module.main()
    finally:
        sys.argv = previous_argv
        publisher.close()


if __name__ == "__main__":
    raise SystemExit(main())
