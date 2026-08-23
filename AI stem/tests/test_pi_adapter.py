import pathlib
import struct
import sys
import unittest


AI_STEM_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_STEM_ROOT))

import torch

from safira_audio_ai.model import MultiTaskSTFTResult, STEM_NAMES
from safira_audio_ai.pipeline import StreamAudioPipeline


class FixedStemModel:
    n_fft = 512

    def __call__(self, waveform):
        batch_size, _, sample_count = waveform.shape
        stems = torch.zeros(batch_size, len(STEM_NAMES), sample_count)
        stems[:, STEM_NAMES.index("gun")] = 0.5
        scores = torch.zeros(batch_size, len(STEM_NAMES))
        scores[:, STEM_NAMES.index("gun")] = 1.0
        return MultiTaskSTFTResult(activity_scores=scores, masks=torch.empty(0), stems=stems)


class StreamAudioPipelineTests(unittest.TestCase):
    def test_untrained_pipeline_uses_ambient_passthrough_not_mouth_voice(self):
        pipeline = StreamAudioPipeline(sample_rate=16000, frame_samples=320)
        channels = [[1000] * 320, [3000] * 320, [12000] * 320]

        result = pipeline.process_pcm16(channels)

        self.assertTrue(result.used_fallback)
        self.assertEqual(len(result.headset_pcm16), 640)
        self.assertEqual(len(result.communication_waveform), 320)
        self.assertEqual(struct.unpack_from("<h", result.headset_pcm16)[0], 2000)
        self.assertEqual(result.communication_waveform, [0.0] * 320)

    def test_trained_model_path_applies_class_gain_policy_after_activity_detection(self):
        pipeline = StreamAudioPipeline(
            sample_rate=16000,
            frame_samples=320,
            model=FixedStemModel(),
            stem_gain_policy={"gun": 0.2},
        )
        channels = [[0] * 320, [0] * 320, [0] * 320]

        pipeline.process_pcm16(channels)
        result = pipeline.process_pcm16(channels)

        self.assertFalse(result.used_fallback)
        self.assertEqual(len(result.headset_pcm16), 640)
        first_sample = struct.unpack_from("<h", result.headset_pcm16)[0]
        last_sample = struct.unpack_from("<h", result.headset_pcm16, 638)[0]
        self.assertLess(first_sample, 10)
        self.assertGreater(last_sample, 0)
        self.assertLess(last_sample, 3277)


if __name__ == "__main__":
    unittest.main()
