import importlib.util
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
AI_PATH = Path(os.environ.get('SAFIRA_TEST_AI_SCRIPT', '/opt/safira-ai/final_runtime_20261006/live_final.py'))
AVAILABLE = importlib.util.find_spec('numpy') and importlib.util.find_spec('torch') and AI_PATH.is_file()


@unittest.skipUnless(AVAILABLE, '실제 Pi AI 환경에서 실행하는 검사')
class ObserverTests(unittest.TestCase):
    def test_real_ai_mix_observation_preserves_audio_and_alignment(self):
        import numpy as np
        import torch
        from bootstrap import mono_directory
        mono_directory()
        from ai_tap_runner import load_ai_module
        from ai_observer import install_observers
        path = AI_PATH
        ai = load_ai_module(path)
        captured = []
        class Emitter:
            def offer(self, kind, streams=None, **meta):
                captured.append((kind, streams, meta))
        source = torch.full((2, 16000), .2)
        stems = torch.zeros((2, 4, 16000))
        stems[:, 0] = .1
        stems[:, 1] = .2
        stems[:, 2] = .3
        class Separator:
            def forward(self, value):
                return stems, None
        install_observers(ai, Separator, Emitter())
        self.assertIs(Separator().forward(source)[0], stems)
        ai.on_audio_block((14400, 15680))
        frame = stems[0, :, 14400:14720].numpy()
        gains = np.array([0., 1.5, .15, 1.])
        ramp = np.full(320, .5)
        mixed = ai.mix_frame(frame, gains, ramp)
        np.testing.assert_allclose(mixed, np.full(320, .1725), rtol=1e-6)
        kind, streams, meta = captured[-1]
        self.assertEqual(kind, 'unaligned')  # Identical stems at four different positions are ambiguous.
        # Distinct frames allow exact matching, never a guessed first duplicate.
        stems[0, 2, 14400:14720] = .4
        Separator().forward(source)
        ai.on_audio_block((14400, 15680))
        ai.mix_frame(stems[0, :, 14400:14720].numpy(), gains, ramp)
        kind, streams, meta = captured[-1]
        self.assertEqual(kind, 'aligned')
        np.testing.assert_allclose(streams['raw'], .2)
        np.testing.assert_allclose(streams['gun_after'], .03)
        np.testing.assert_array_equal(streams['speech_after'], np.zeros(320))
        self.assertEqual(meta['sample_id'], '2:0')
        ai.mix_frame(np.full((4, 320), .9), gains, ramp)
        self.assertEqual(captured[-1][0], 'unaligned')
        self.assertNotIn('raw', captured[-1][1] or {})

    def test_display_exception_does_not_change_mix_result(self):
        import numpy as np
        from types import SimpleNamespace
        from ai_observer import install_observers
        class Emitter:
            def offer(self, *args, **kwargs):
                raise OSError('display unavailable')
        class Separator:
            def forward(self, value):
                return value
        expected = np.ones(320)
        ai = SimpleNamespace(on_audio_block=lambda region: None,
                             mix_frame=lambda *args: expected)
        install_observers(ai, Separator, Emitter())
        self.assertIs(ai.mix_frame(None, None, None), expected)


if __name__ == '__main__':
    unittest.main()
