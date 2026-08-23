"""Dataset import and synthetic 3-channel scene generation for SAFIRA."""

from __future__ import annotations

import json
import random
import wave
from dataclasses import dataclass
from pathlib import Path

import torch
from torch.utils.data import Dataset

from .model import STEM_NAMES


SOURCE_CLASS_ALIASES = {"speech": "external_speech", "unknown": "residual"}


@dataclass(frozen=True)
class SourceSpec:
    path: Path
    stem: str
    source_id: str
    split_group: str


def load_source_manifest(path: str | Path) -> list[SourceSpec]:
    """Load a JSON source manifest containing isolated 16 kHz PCM16 mono WAV files."""
    manifest_path = Path(path)
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    sources = []
    for item in payload["sources"]:
        stem = SOURCE_CLASS_ALIASES.get(item["class"], item["class"])
        if stem not in STEM_NAMES:
            raise ValueError(f"unsupported source class: {item['class']}")
        source_path = Path(item["path"])
        if not source_path.is_absolute():
            source_path = manifest_path.parent / source_path
        sources.append(SourceSpec(source_path, stem, item.get("source_id", source_path.stem), item.get("split_group", source_path.stem)))
    return sources


def read_pcm16_mono(path: Path, sample_rate: int) -> torch.Tensor:
    with wave.open(str(path), "rb") as reader:
        if reader.getnchannels() != 1 or reader.getsampwidth() != 2:
            raise ValueError(f"{path} must be mono PCM16 WAV")
        if reader.getframerate() != sample_rate:
            raise ValueError(f"{path} must be {sample_rate} Hz; convert source audio before building")
        raw = reader.readframes(reader.getnframes())
    return torch.frombuffer(bytearray(raw), dtype=torch.int16).to(torch.float32) / 32768.0


def write_pcm16_mono(path: Path, waveform: torch.Tensor, sample_rate: int) -> None:
    values = torch.clamp(torch.round(waveform * 32768.0), -32768, 32767).to(torch.int16).cpu().numpy().astype("<i2", copy=False)
    with wave.open(str(path), "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(sample_rate)
        writer.writeframes(values.tobytes())


class SyntheticSceneBuilder:
    """Builds labelled scenes from isolated sources; real 3-channel scenes can be added later."""

    def __init__(self, sources: list[SourceSpec], sample_rate: int = 16000, duration_seconds: float = 1.0, seed: int = 7):
        self.sources = sources
        self.sample_rate = sample_rate
        self.samples = int(sample_rate * duration_seconds)
        self.random = random.Random(seed)
        self.by_stem = {stem: [source for source in sources if source.stem == stem] for stem in STEM_NAMES}

    def build(self, output_root: str | Path, split_counts: dict[str, int]) -> None:
        output_root = Path(output_root)
        for split, count in split_counts.items():
            for index in range(count):
                self._write_example(output_root, split, index)

    def _write_example(self, root: Path, split: str, index: int) -> None:
        sample_id = f"{split}_{index:06d}"
        mixture = torch.zeros(3, self.samples)
        stems = torch.zeros(len(STEM_NAMES), self.samples)
        selected = self._selected_stems()
        metadata = []
        for stem in selected:
            source = self.random.choice(self.by_stem[stem])
            signal = self._random_crop(read_pcm16_mono(source.path, self.sample_rate))
            offset = self.random.randrange(max(1, self.samples // 4))
            length = min(self.samples - offset, signal.numel())
            signal = signal[:length]
            gain = 10 ** (self.random.uniform(-15.0, -3.0) / 20.0)
            signal = signal * gain
            if stem == "self_voice":
                mouth_gain = self.random.uniform(0.8, 1.0)
                leakage_left = self.random.uniform(0.05, 0.35)
                leakage_right = self.random.uniform(0.05, 0.35)
                mixture[2, offset : offset + length] += signal * mouth_gain
                mixture[0, offset : offset + length] += signal * leakage_left
                mixture[1, offset : offset + length] += signal * leakage_right
                stems[STEM_NAMES.index(stem), offset : offset + length] += signal * mouth_gain
            else:
                left_gain = self.random.uniform(0.55, 1.0)
                right_gain = self.random.uniform(0.55, 1.0)
                mixture[0, offset : offset + length] += signal * left_gain
                mixture[1, offset : offset + length] += signal * right_gain
                stems[STEM_NAMES.index(stem), offset : offset + length] += signal * ((left_gain + right_gain) / 2.0)
            metadata.append({"class": stem, "source_id": source.source_id, "offset_samples": offset, "gain": gain})

        sample_dir = root / split
        sample_dir.mkdir(parents=True, exist_ok=True)
        for channel, name in enumerate(("ambient_left", "ambient_right", "mouth_reference")):
            write_pcm16_mono(sample_dir / f"{sample_id}_{name}.wav", mixture[channel], self.sample_rate)
        for stem_index, stem in enumerate(STEM_NAMES):
            write_pcm16_mono(sample_dir / f"{sample_id}_{stem}.wav", stems[stem_index], self.sample_rate)
        (sample_dir / f"{sample_id}.json").write_text(json.dumps({"sample_id": sample_id, "sources": metadata}, indent=2), encoding="utf-8")

    def _selected_stems(self) -> list[str]:
        available = [stem for stem, values in self.by_stem.items() if values]
        if not available:
            raise ValueError("source manifest contains no usable sources")
        selected = [stem for stem in available if self.random.random() < 0.55]
        return selected or [self.random.choice(available)]

    def _random_crop(self, waveform: torch.Tensor) -> torch.Tensor:
        if waveform.numel() >= self.samples:
            start = self.random.randrange(waveform.numel() - self.samples + 1)
            return waveform[start : start + self.samples]
        repeats = (self.samples + waveform.numel() - 1) // waveform.numel()
        return waveform.repeat(repeats)[: self.samples]


class StemDataset(Dataset):
    def __init__(self, root: str | Path, split: str, sample_rate: int = 16000):
        self.root = Path(root) / split
        self.sample_rate = sample_rate
        self.ids = sorted(path.stem for path in self.root.glob("*.json"))
        if not self.ids:
            raise ValueError(f"no generated samples found in {self.root}")

    def __len__(self) -> int:
        return len(self.ids)

    def __getitem__(self, index: int) -> dict[str, torch.Tensor]:
        sample_id = self.ids[index]
        channels = torch.stack([read_pcm16_mono(self.root / f"{sample_id}_{name}.wav", self.sample_rate) for name in ("ambient_left", "ambient_right", "mouth_reference")])
        stems = torch.stack([read_pcm16_mono(self.root / f"{sample_id}_{stem}.wav", self.sample_rate) for stem in STEM_NAMES])
        activity = (stems.abs().amax(dim=1) > 1e-3).to(torch.float32)
        return {"mixture": channels, "stems": stems, "activity": activity}
