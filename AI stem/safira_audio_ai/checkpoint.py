from __future__ import annotations

from pathlib import Path

import torch

from .model import MultiTaskSTFTModel


def save_checkpoint(path: str | Path, model: MultiTaskSTFTModel, epoch: int, metrics: dict[str, float]) -> None:
    torch.save({"model": model.state_dict(), "model_config": {"base_channels": model.ambient_encoder[0].out_channels, "n_fft": model.n_fft, "hop_length": model.hop_length}, "epoch": epoch, "metrics": metrics}, path)


def load_checkpoint(path: str | Path, device: str | torch.device = "cpu") -> MultiTaskSTFTModel:
    payload = torch.load(path, map_location=device, weights_only=False)
    model = MultiTaskSTFTModel(**payload["model_config"])
    model.load_state_dict(payload["model"])
    return model.to(device).eval()
