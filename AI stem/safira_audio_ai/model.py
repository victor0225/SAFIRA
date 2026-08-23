from dataclasses import dataclass

import torch
from torch import nn


STEM_NAMES = ("self_voice", "external_speech", "gun", "drone", "residual")


@dataclass
class MultiTaskSTFTResult:
    activity_scores: torch.Tensor
    masks: torch.Tensor
    stems: torch.Tensor


class MultiTaskSTFTModel(nn.Module):
    """Untrained 3-input STFT model skeleton for SAFIRA's five stems."""

    def __init__(self, base_channels: int = 32, n_fft: int = 512, hop_length: int = 160):
        super().__init__()
        if n_fft <= 0 or hop_length <= 0:
            raise ValueError("n_fft and hop_length must be positive")

        self.n_fft = n_fft
        self.hop_length = hop_length
        self.register_buffer("stft_window", torch.ones(n_fft), persistent=False)

        self.ambient_encoder = nn.Sequential(
            nn.Conv2d(2, base_channels, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.Conv2d(base_channels, base_channels, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
        )
        self.mouth_encoder = nn.Sequential(
            nn.Conv2d(1, base_channels, kernel_size=3, padding=1),
            nn.Sigmoid(),
        )
        self.self_mask_head = nn.Conv2d(base_channels, 1, kernel_size=1)
        # The first environmental mask is the portion explained by self-voice
        # leakage in L/R. It is discarded from the headset stems.
        self.environment_mask_head = nn.Conv2d(base_channels, len(STEM_NAMES), kernel_size=1)
        self.activity_head = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Linear(base_channels, len(STEM_NAMES)),
        )

    def forward(self, waveform: torch.Tensor) -> MultiTaskSTFTResult:
        if waveform.ndim != 3 or waveform.shape[1] != 3:
            raise ValueError("waveform must have shape [batch, 3, samples]")
        if waveform.shape[-1] < self.n_fft:
            raise ValueError("waveform must be at least n_fft samples long")

        original_samples = waveform.shape[-1]
        padded_waveform = self._pad_to_hop_boundary(waveform)
        left_right = padded_waveform[:, :2, :]
        mouth = padded_waveform[:, 2:3, :]
        ambient = left_right.mean(dim=1)

        ambient_spectra = self._stft(left_right.flatten(0, 1)).abs().reshape(
            waveform.shape[0], 2, self.n_fft // 2 + 1, -1
        )
        mouth_spectrum = self._stft(mouth[:, 0, :]).abs().unsqueeze(1)
        ambient_features = self.ambient_encoder(torch.log1p(ambient_spectra))
        mouth_condition = self.mouth_encoder(torch.log1p(mouth_spectrum))
        features = ambient_features * (1.0 + mouth_condition)

        activity_scores = torch.sigmoid(self.activity_head(features))
        self_mask = torch.sigmoid(self.self_mask_head(features))
        environment_masks = torch.softmax(self.environment_mask_head(features), dim=1)
        output_environment_masks = environment_masks[:, 1:]
        masks = torch.cat((self_mask, output_environment_masks), dim=1)
        ambient_spectrum = self._stft(ambient)
        mouth_reference_spectrum = self._stft(mouth[:, 0, :])
        self_stem = self._istft(
            (mouth_reference_spectrum.unsqueeze(1) * self_mask), padded_waveform.shape[-1]
        )
        environment_stems = self._istft(
            ambient_spectrum.unsqueeze(1) * output_environment_masks, padded_waveform.shape[-1]
        )
        stems = torch.cat((self_stem, environment_stems), dim=1)[..., :original_samples]

        return MultiTaskSTFTResult(activity_scores=activity_scores, masks=masks, stems=stems)

    def _stft(self, waveform: torch.Tensor) -> torch.Tensor:
        return torch.stft(
            waveform,
            n_fft=self.n_fft,
            hop_length=self.hop_length,
            window=self.stft_window,
            center=False,
            return_complex=True,
        )

    def _pad_to_hop_boundary(self, waveform: torch.Tensor) -> torch.Tensor:
        remainder = (waveform.shape[-1] - self.n_fft) % self.hop_length
        padding = (self.hop_length - remainder) % self.hop_length
        if padding == 0:
            return waveform
        return torch.nn.functional.pad(waveform, (0, padding))

    def _istft(self, spectrum: torch.Tensor, length: int) -> torch.Tensor:
        batch, stems, frequencies, frames = spectrum.shape
        waveform = torch.istft(
            spectrum.reshape(batch * stems, frequencies, frames),
            n_fft=self.n_fft,
            hop_length=self.hop_length,
            window=self.stft_window,
            center=False,
            length=length,
        )
        return waveform.reshape(batch, stems, length)
