from dataclasses import dataclass
from typing import Mapping

import torch

from .model import STEM_NAMES


@dataclass
class StemGainResult:
    headset_waveform: torch.Tensor
    applied_gains: torch.Tensor


class StemGainMixer:
    """Applies per-stem gain envelopes and a final hard safety limiter."""

    def __init__(self, sample_rate: int, attack_ms: float = 10.0, release_ms: float = 150.0, limiter_ceiling: float = 0.95):
        if sample_rate <= 0:
            raise ValueError("sample_rate must be positive")
        if attack_ms < 0 or release_ms < 0:
            raise ValueError("attack_ms and release_ms must be non-negative")
        if not 0 < limiter_ceiling <= 1:
            raise ValueError("limiter_ceiling must be in (0, 1]")

        self.sample_rate = sample_rate
        self.attack_ms = attack_ms
        self.release_ms = release_ms
        self.limiter_ceiling = limiter_ceiling
        self._current_gains: torch.Tensor | None = None

    def reset(self) -> None:
        self._current_gains = None

    def process(self, stems: torch.Tensor, target_gains: Mapping[str, float]) -> StemGainResult:
        if stems.ndim != 2 or stems.shape[0] != len(STEM_NAMES):
            raise ValueError(f"stems must have shape [{len(STEM_NAMES)}, samples]")

        targets = torch.tensor(
            [max(0.0, float(target_gains.get(name, 0.0))) for name in STEM_NAMES],
            device=stems.device,
            dtype=stems.dtype,
        )
        if self._current_gains is None or self._current_gains.device != stems.device:
            self._current_gains = targets.clone()

        applied = torch.empty_like(stems)
        for sample_index in range(stems.shape[1]):
            reducing = targets < self._current_gains
            attack = self._coefficient(self.attack_ms)
            release = self._coefficient(self.release_ms)
            coefficient = torch.where(reducing, attack, release)
            self._current_gains = self._current_gains + (targets - self._current_gains) * (1.0 - coefficient)
            applied[:, sample_index] = self._current_gains

        headset_indices = [index for index, name in enumerate(STEM_NAMES) if name != "self_voice"]
        mixed = (stems[headset_indices] * applied[headset_indices]).sum(dim=0)
        return StemGainResult(headset_waveform=torch.clamp(mixed, -self.limiter_ceiling, self.limiter_ceiling), applied_gains=applied)

    def _coefficient(self, time_ms: float) -> float:
        if time_ms == 0:
            return 0.0
        return float(torch.exp(torch.tensor(-1.0 / (self.sample_rate * time_ms / 1000.0))))
