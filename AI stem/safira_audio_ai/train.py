"""Minimal reproducible training entry point for generated SAFIRA scenes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
from torch import nn
from torch.utils.data import DataLoader

from .checkpoint import save_checkpoint
from .data import StemDataset
from .model import MultiTaskSTFTModel


def loss_for_batch(model: MultiTaskSTFTModel, batch: dict[str, torch.Tensor], device: torch.device) -> tuple[torch.Tensor, dict[str, float]]:
    mixture = batch["mixture"].to(device)
    targets = batch["stems"].to(device)
    activity = batch["activity"].to(device)
    result = model(mixture)
    stem_loss = nn.functional.l1_loss(result.stems, targets)
    activity_loss = nn.functional.binary_cross_entropy(result.activity_scores, activity)
    loss = stem_loss + 0.25 * activity_loss
    return loss, {"loss": float(loss.detach()), "stem_l1": float(stem_loss.detach()), "activity_bce": float(activity_loss.detach())}


def evaluate(model: MultiTaskSTFTModel, loader: DataLoader, device: torch.device) -> dict[str, float]:
    model.eval()
    totals = {"loss": 0.0, "stem_l1": 0.0, "activity_bce": 0.0}
    with torch.no_grad():
        for batch in loader:
            _, metrics = loss_for_batch(model, batch, device)
            for name, value in metrics.items():
                totals[name] += value
    return {name: value / len(loader) for name, value in totals.items()}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--base-channels", type=int, default=16)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    device = torch.device(args.device)
    train_loader = DataLoader(StemDataset(args.dataset, "train"), batch_size=args.batch_size, shuffle=True)
    validation_loader = DataLoader(StemDataset(args.dataset, "validation"), batch_size=args.batch_size)
    model = MultiTaskSTFTModel(base_channels=args.base_channels).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    for epoch in range(1, args.epochs + 1):
        model.train()
        for batch in train_loader:
            optimizer.zero_grad()
            loss, _ = loss_for_batch(model, batch, device)
            loss.backward()
            optimizer.step()
        metrics = evaluate(model, validation_loader, device)
        print(json.dumps({"epoch": epoch, **metrics}))
        save_checkpoint(output, model, epoch, metrics)


if __name__ == "__main__":
    main()
