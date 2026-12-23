import pathlib
import sys
import unittest

import torch


AI_STEM_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_STEM_ROOT))

from safira_audio_ai.mixer import StemGainMixer
from safira_audio_ai.model import STEM_NAMES


class StemGainMixerTests(unittest.TestCase):
    def test_limiter_bounds_the_mixed_waveform(self):
        mixer = StemGainMixer(sample_rate=16000, limiter_ceiling=0.95)
        stems = torch.zeros(5, 320)
        stems[STEM_NAMES.index("gun")] = 2.0

        result = mixer.process(stems, {"gun": 1.0})

        self.assertLessEqual(float(result.headset_waveform.abs().max()), 0.95)

    def test_attack_smooths_a_gain_reduction_across_frames(self):
        mixer = StemGainMixer(sample_rate=16000, attack_ms=20.0, release_ms=100.0)
        stems = torch.zeros(5, 320)
        gun_index = STEM_NAMES.index("gun")
        stems[gun_index] = 0.25

        mixer.process(stems, {"gun": 1.0})
        reduced = mixer.process(stems, {"gun": 0.0})

        self.assertGreater(float(reduced.applied_gains[gun_index, 0]), 0.0)
        self.assertLess(float(reduced.applied_gains[gun_index, -1]), 1.0)


if __name__ == "__main__":
    unittest.main()
