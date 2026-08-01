import argparse
import math
import wave
from pathlib import Path

import numpy as np


def read_mono_wav(path: Path):
    with wave.open(str(path), "rb") as wav:
        if wav.getnchannels() != 1 or wav.getsampwidth() != 2:
            raise ValueError("expected 16-bit mono WAV")
        sample_rate = wav.getframerate()
        pcm = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2")
    return sample_rate, pcm.astype(np.float64)


def write_mono_wav(path: Path, sample_rate: int, audio: np.ndarray):
    pcm = np.clip(np.round(audio), -32768, 32767).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(pcm.tobytes())


def high_pass(audio: np.ndarray, sample_rate: int, cutoff_hz: float):
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / sample_rate
    alpha = rc / (rc + dt)
    out = np.zeros_like(audio)
    prev_x = audio[0]
    prev_y = 0.0
    for i, x in enumerate(audio):
        y = alpha * (prev_y + x - prev_x)
        out[i] = y
        prev_x = x
        prev_y = y
    return out


def low_pass(audio: np.ndarray, sample_rate: int, cutoff_hz: float, passes: int):
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / sample_rate
    alpha = dt / (rc + dt)
    out = audio.copy()
    for _ in range(passes):
        y = out[0]
        filtered = np.zeros_like(out)
        for i, x in enumerate(out):
            y += alpha * (x - y)
            filtered[i] = y
        out = filtered
    return out


def soft_gate(audio: np.ndarray, sample_rate: int):
    attack = math.exp(-1.0 / (sample_rate * 0.006))
    release = math.exp(-1.0 / (sample_rate * 0.080))
    envelope = 0.0
    out = np.zeros_like(audio)
    noise_floor = 90.0
    open_level = 360.0
    min_gain = 0.18
    for i, x in enumerate(audio):
        target = abs(x)
        coeff = attack if target > envelope else release
        envelope = (coeff * envelope) + ((1.0 - coeff) * target)
        amount = (envelope - noise_floor) / (open_level - noise_floor)
        amount = max(0.0, min(1.0, amount))
        gain = min_gain + ((1.0 - min_gain) * amount * amount)
        out[i] = x * gain
    return out


def normalize(audio: np.ndarray, peak: float):
    current = float(np.max(np.abs(audio)))
    if current <= 1.0:
        return audio
    return audio * (peak / current)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="recordings/voice.wav")
    parser.add_argument("--output", default="recordings/voice_20_30_cleaned.wav")
    parser.add_argument("--start", type=float, default=20.0)
    parser.add_argument("--end", type=float, default=30.0)
    args = parser.parse_args()

    sample_rate, audio = read_mono_wav(Path(args.input))
    start = int(args.start * sample_rate)
    end = int(args.end * sample_rate)
    clip = audio[start:end]

    cleaned = high_pass(clip, sample_rate, 120.0)
    cleaned = low_pass(cleaned, sample_rate, 2800.0, passes=2)
    cleaned = soft_gate(cleaned, sample_rate)
    cleaned = normalize(cleaned, peak=18000.0)

    write_mono_wav(Path(args.output), sample_rate, cleaned)
    print(args.output)


if __name__ == "__main__":
    main()
