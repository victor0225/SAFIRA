import pathlib
import sys
import unittest

import torch


AI_STEM_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_STEM_ROOT))

from safira_audio_ai.model import STEM_NAMES, MultiTaskSTFTModel


class MultiTaskSTFTModelTests(unittest.TestCase):
    def test_returns_five_activity_scores_and_time_aligned_stems(self):
        model = MultiTaskSTFTModel(base_channels=8, n_fft=512, hop_length=160)
        waveform = torch.randn(2, 3, 1600)

        result = model(waveform)

        self.assertEqual(STEM_NAMES, ("self_voice", "external_speech", "gun", "drone", "residual"))
        self.assertEqual(result.activity_scores.shape, (2, 5))
        self.assertEqual(result.stems.shape, (2, 5, 1600))
        self.assertEqual(result.masks.shape[:2], (2, 5))
        self.assertTrue(torch.all((result.activity_scores >= 0) & (result.activity_scores <= 1)))

    def test_environment_stems_keep_ambient_mixture_consistent(self):
        model = MultiTaskSTFTModel(base_channels=8, n_fft=512, hop_length=160)
        waveform = torch.randn(1, 3, 1600)

        result = model(waveform)

        expected_ambient = waveform[:, :2, :].mean(dim=1)
        torch.testing.assert_close(result.stems[:, 1:].sum(dim=1), expected_ambient, rtol=1e-4, atol=1e-4)

    def test_self_voice_stem_comes_from_the_mouth_reference(self):
        model = MultiTaskSTFTModel(base_channels=8, n_fft=512, hop_length=160)
        waveform = torch.zeros(1, 3, 1600)
        waveform[:, 2] = 0.25

        result = model(waveform)

        self.assertGreater(float(result.stems[:, STEM_NAMES.index("self_voice")].abs().max().detach()), 0.0)
        self.assertEqual(float(result.stems[:, 1:].abs().max().detach()), 0.0)


if __name__ == "__main__":
    unittest.main()
