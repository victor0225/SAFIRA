import json
import pathlib
import sys
import tempfile
import unittest

import torch
from torch.utils.data import DataLoader


AI_STEM_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_STEM_ROOT))

from safira_audio_ai.checkpoint import load_checkpoint, save_checkpoint
from safira_audio_ai.data import StemDataset, SyntheticSceneBuilder, load_source_manifest, write_pcm16_mono
from safira_audio_ai.model import MultiTaskSTFTModel
from safira_audio_ai.pipeline import StreamAudioPipeline
from safira_audio_ai.train import loss_for_batch


class DataTrainingPipelineTests(unittest.TestCase):
    def test_source_manifest_builds_dataset_and_checkpoint_reloads_for_streaming(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = pathlib.Path(temporary_directory)
            source_specs = []
            for class_name in ("gun", "drone", "speech"):
                source_path = root / f"{class_name}.wav"
                write_pcm16_mono(source_path, torch.full((1600,), 0.05), 16000)
                source_specs.append({"path": source_path.name, "class": class_name, "source_id": class_name})
            manifest_path = root / "sources.json"
            manifest_path.write_text(json.dumps({"sources": source_specs}), encoding="utf-8")

            builder = SyntheticSceneBuilder(load_source_manifest(manifest_path), duration_seconds=0.1, seed=1)
            builder.build(root / "generated", {"train": 2, "validation": 1, "test": 1})
            batch = next(iter(DataLoader(StemDataset(root / "generated", "train"), batch_size=1)))
            model = MultiTaskSTFTModel(base_channels=4)
            loss, metrics = loss_for_batch(model, batch, torch.device("cpu"))

            self.assertTrue(torch.isfinite(loss))
            self.assertIn("activity_bce", metrics)
            checkpoint_path = root / "model.pt"
            save_checkpoint(checkpoint_path, model, epoch=1, metrics=metrics)
            loaded_model = load_checkpoint(checkpoint_path)
            pipeline = StreamAudioPipeline.from_checkpoint(str(checkpoint_path), 16000, 320)

            self.assertEqual(loaded_model.n_fft, 512)
            self.assertIsNotNone(pipeline.model)


if __name__ == "__main__":
    unittest.main()
