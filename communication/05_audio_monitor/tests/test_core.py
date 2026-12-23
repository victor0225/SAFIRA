import importlib
import math
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class CoreTests(unittest.TestCase):
    def module(self, name):
        try:
            return importlib.import_module(name)
        except ImportError as exc:
            self.fail(f'Missing implementation: {exc}')

    def test_levels_and_transient_envelope(self):
        t = self.module('telemetry')
        s = t.summarize([.5, -.5], 2)
        self.assertAlmostEqual(s['rms'], -6.020599913, places=6)
        self.assertAlmostEqual(s['peak'], -6.020599913, places=6)
        self.assertIsNone(t.summarize([0] * 320)['rms'])
        s = t.summarize([0] * 159 + [1] + [0] * 160, 4)
        self.assertEqual(max(s['hi']), 1)
        self.assertEqual(min(s['lo']), 0)

    def test_bounded_history_and_stale_sessions(self):
        t = self.module('telemetry')
        history = t.History(capacity=3)
        history.reset('current')
        self.assertFalse(history.accept({'session': 'old', 'kind': 'tx', 'time': 1}))
        for i in range(10):
            history.accept({'session': 'current', 'kind': 'tx', 'time': i})
        self.assertEqual(len(history.streams['tx']), 3)

    def test_emitter_does_not_require_listener(self):
        t = self.module('telemetry')
        e = t.Emitter(9, 'test', capacity=2)
        try:
            for _ in range(200):
                e.offer('tx', {'tx': [.1] * 320})
            self.assertLessEqual(e.pending(), 2)
        finally:
            e.close()

    def test_wav_padding_eof_and_restart(self):
        src = self.module('sources')
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'input.wav'
            with wave.open(str(path), 'wb') as w:
                w.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
                w.writeframes(struct.pack('<321h', *([1234] * 321)))
            with src.WavSource(path) as r:
                self.assertEqual(r.read_frame(), struct.pack('<320h', *([1234] * 320)))
                self.assertEqual(r.read_frame(), struct.pack('<h', 1234) + bytes(638))
                self.assertEqual(r.read_frame(), bytes(640))
                self.assertTrue(r.eof)
            with src.WavSource(path) as r:
                self.assertEqual(r.read_frame()[:2], struct.pack('<h', 1234))

    def test_invalid_wav_rate_rejected_before_start(self):
        src = self.module('sources')
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'wrong.wav'
            with wave.open(str(path), 'wb') as w:
                w.setparams((1, 2, 48000, 0, 'NONE', 'not compressed'))
                w.writeframes(bytes(640))
            with self.assertRaisesRegex(ValueError, '16000'):
                src.WavSource(path)

    def test_wav_waits_for_ai_ready_without_consuming_input(self):
        src = self.module('sources')
        self.assertTrue(hasattr(src, 'PreparedSource'), 'Missing prepared WAV gate')
        class Reader:
            eof = False
            reads = 0
            def read_frame(self):
                self.reads += 1
                return b'X' * 640
        reader = Reader()
        now, ready = [0.], [False]
        gate = src.PreparedSource(reader, lambda: ready[0], lambda: now[0])
        self.assertEqual(gate.read_frame(), bytes(640))
        ready[0] = True
        self.assertEqual(gate.read_frame(), bytes(640))
        now[0] = .9
        self.assertEqual(gate.read_frame(), bytes(640))
        self.assertEqual(reader.reads, 0)
        now[0] = 1.1
        self.assertEqual(gate.read_frame(), b'X' * 640)

    def test_mode_repeats_and_transition_guard(self):
        s = self.module('session')
        state = s.ModeState()
        self.assertTrue(state.request('idle'))
        self.assertFalse(state.request('wav'))
        state.finish('idle')
        self.assertFalse(state.request('idle'))
        self.assertTrue(state.request('wav'))
        state.finish('wav')
        self.assertFalse(state.request('wav'))
        state.eof = True
        self.assertTrue(state.request('wav'))


if __name__ == '__main__':
    unittest.main()
