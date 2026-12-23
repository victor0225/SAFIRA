from dataclasses import dataclass
from typing import Mapping, Optional

import torch

from .mixer import StemGainMixer
from .model import STEM_NAMES, MultiTaskSTFTModel


@dataclass
class StreamFrameResult:
    headset_pcm16: bytes
    communication_waveform: list[float]
    activity_scores: list[float]
    used_fallback: bool


class StreamAudioPipeline:
    """Frame adapter between interleaved M3C0 channels and future trained models."""

    def __init__(
        self,
        sample_rate: int,
        frame_samples: int,
        model: Optional[MultiTaskSTFTModel] = None,
        context_samples: int = 16000,
        stem_gain_policy: Optional[Mapping[str, float]] = None,
    ):
        self.sample_rate = sample_rate
        self.frame_samples = frame_samples
        self.model = model
        self.context_samples = max(context_samples, frame_samples)
        self.stem_gain_policy = {
            "self_voice": 0.0,
            "external_speech": 1.0,
            "gun": 1.0,
            "drone": 1.0,
            "residual": 1.0,
        }
        if stem_gain_policy is not None:
            for name, gain in stem_gain_policy.items():
                if name not in STEM_NAMES:
                    raise ValueError(f"unknown stem gain policy name: {name}")
                self.stem_gain_policy[name] = max(0.0, float(gain))
        self.mixer = StemGainMixer(sample_rate=sample_rate)
        self._history = torch.empty(3, 0)

    @classmethod
    def from_checkpoint(
        cls,
        checkpoint_path: str,
        sample_rate: int,
        frame_samples: int,
        stem_gain_policy: Optional[Mapping[str, float]] = None,
    ) -> "StreamAudioPipeline":
        from .checkpoint import load_checkpoint

        return cls(
            sample_rate=sample_rate,
            frame_samples=frame_samples,
            model=load_checkpoint(checkpoint_path),
            stem_gain_policy=stem_gain_policy,
        )

    def process_pcm16(self, channels: list[list[int]]) -> StreamFrameResult:
        if len(channels) != 3 or any(len(channel) != self.frame_samples for channel in channels):
            raise ValueError("channels must contain three PCM16 frames with frame_samples values")

        frame = torch.tensor(channels, dtype=torch.float32) / 32768.0
        if self.model is None:
            ambient = frame[:2].mean(dim=0)
            return self._fallback_result(ambient)

        self._history = torch.cat((self._history, frame), dim=1)[:, -self.context_samples :]
        if self._history.shape[1] < self.model.n_fft:
            ambient = frame[:2].mean(dim=0)
            return self._fallback_result(ambient)

        with torch.no_grad():
            result = self.model(self._history.unsqueeze(0))
        stems = result.stems[0, :, -self.frame_samples :]
        scores = result.activity_scores[0]
        target_gains = {
            name: float(scores[index]) * self.stem_gain_policy[name]
            for index, name in enumerate(STEM_NAMES)
        }
        mixed = self.mixer.process(stems, target_gains)
        return StreamFrameResult(
            headset_pcm16=self._to_pcm16(mixed.headset_waveform),
            communication_waveform=stems[STEM_NAMES.index("self_voice")].tolist(),
            activity_scores=scores.tolist(),
            used_fallback=False,
        )

    def _fallback_result(self, ambient: torch.Tensor) -> StreamFrameResult:
        stems = torch.zeros(len(STEM_NAMES), self.frame_samples, dtype=ambient.dtype)
        stems[STEM_NAMES.index("residual")] = ambient
        mixed = self.mixer.process(stems, {"residual": 1.0})
        return StreamFrameResult(
            headset_pcm16=self._to_pcm16(mixed.headset_waveform),
            communication_waveform=[0.0] * self.frame_samples,
            activity_scores=[0.0] * len(STEM_NAMES),
            used_fallback=True,
        )

    @staticmethod
    def _to_pcm16(waveform: torch.Tensor) -> bytes:
        values = torch.clamp(torch.round(waveform * 32768.0), -32768, 32767).to(torch.int16)
        return values.cpu().numpy().astype("<i2", copy=False).tobytes()
