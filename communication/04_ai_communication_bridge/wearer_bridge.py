"""Read-only bridge from an AI wearer-speech result to local PCM datagrams."""

import socket

import numpy as np


SAMPLES_PER_FRAME = 320
FRAME_BYTES = 640
EMIT_SAMPLES = 1_280
LOOPBACK_HOST = "127.0.0.1"
UPLINK_SOURCES = ("speech", "speech_background")


def pcm_frames_from_region(wearer_speech, output_region):
    """Copy one stable 80 ms region and return four S16LE 20 ms frames."""
    wearer_speech = np.asarray(wearer_speech)
    if wearer_speech.ndim != 1:
        raise ValueError("wearer speech must be a one-dimensional array")
    start, end = output_region
    if end - start != EMIT_SAMPLES:
        raise ValueError("output region must contain exactly 1280 samples")
    block = wearer_speech[start:end].copy()
    if block.shape != (EMIT_SAMPLES,):
        raise ValueError("output region is outside the wearer speech array")
    if not np.isfinite(block).all():
        raise ValueError("wearer speech region must contain finite samples")
    pcm = (
        np.rint(np.clip(block, -1.0, 1.0) * 32_767)
        .astype("<i2")
        .tobytes()
    )
    return tuple(
        pcm[offset : offset + FRAME_BYTES]
        for offset in range(0, len(pcm), FRAME_BYTES)
    )


def pcm_frames_from_separator_result(
    separator_result,
    output_region,
    source="speech_background",
    uplink_builder=None,
):
    """Copy the AI's mouth-side uplink path into four PCM frames."""
    result = np.asarray(separator_result)
    if result.ndim != 3 or result.shape[0] < 2 or result.shape[1] < 4:
        raise ValueError("separator result must have shape [2, 4, samples]")
    if source not in UPLINK_SOURCES:
        raise ValueError(f"unsupported uplink source: {source}")

    start, end = output_region
    speech = result[1, 0]
    if source == "speech_background" and uplink_builder is not None:
        uplink = np.asarray(
            uplink_builder(result, start, end),
            dtype=np.float32,
        )
        return pcm_frames_from_region(uplink, (0, EMIT_SAMPLES))
    if source == "speech_background":
        uplink = speech + result[1, 3]
    else:
        uplink = speech
    return pcm_frames_from_region(uplink, output_region)


class LoopbackFramePublisher:
    """Best-effort publisher that never propagates transport failures to AI."""

    def __init__(self, port, sock=None):
        if not 1 <= port <= 65_535:
            raise ValueError("port must be in 1..65535")
        self._destination = (LOOPBACK_HOST, port)
        self._socket = sock or socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        if sock is None:
            self._socket.setblocking(False)

    def publish(self, frames):
        sent = 0
        for frame in frames:
            if len(frame) != FRAME_BYTES:
                return sent
            try:
                self._socket.sendto(frame, self._destination)
            except OSError:
                return sent
            sent += 1
        return sent

    def close(self):
        self._socket.close()
