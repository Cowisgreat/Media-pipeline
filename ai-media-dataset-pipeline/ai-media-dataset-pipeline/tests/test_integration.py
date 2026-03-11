"""End-to-end integration tests for the full pipeline."""

import json
import tempfile
from pathlib import Path

import pytest

from src.utils.config import load_config
from src.audio.generator import generate_audio_batch
from src.video.compositor import generate_video_batch
from src.utils.diversity import generate_diversity_report
from src.utils.metadata import collect_dataset_manifest


class TestEndToEndAudioPipeline:
    """Test the full audio generation → analysis pipeline."""

    def test_generate_and_analyze(self):
        cfg = load_config("configs/sample_config.yaml")

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir)

            # Generate audio samples
            audio_meta = generate_audio_batch(
                config=cfg.audio,
                output_dir=output_dir / "audio",
                seed=cfg.seed,
            )

            # Verify samples were created
            assert len(audio_meta) == cfg.audio.count
            for meta in audio_meta:
                wav_path = output_dir / "audio" / meta["filename"]
                json_path = output_dir / "audio" / f"{meta['id']}.json"
                assert wav_path.exists(), f"Missing WAV: {wav_path}"
                assert json_path.exists(), f"Missing metadata: {json_path}"

            # Verify metadata is valid JSON
            for meta in audio_meta:
                json_path = output_dir / "audio" / f"{meta['id']}.json"
                with open(json_path) as f:
                    loaded = json.load(f)
                assert loaded["type"] == "audio"
                assert "generation_params" in loaded
                assert "effects_chain" in loaded["generation_params"]

            # Run diversity analysis
            all_meta = collect_dataset_manifest(output_dir)
            assert len(all_meta) == cfg.audio.count

            report = generate_diversity_report(
                all_meta,
                config_variations=cfg.audio.variations,
            )
            assert 0.0 <= report["overall_diversity_score"] <= 1.0
            assert report["total_samples"] == cfg.audio.count


class TestEndToEndVideoPipeline:
    """Test the full video generation pipeline."""

    def test_generate_video(self):
        cfg = load_config("configs/sample_config.yaml")

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir)

            video_meta = generate_video_batch(
                config=cfg.video,
                output_dir=output_dir / "video",
                seed=cfg.seed,
            )

            assert len(video_meta) == cfg.video.count
            for meta in video_meta:
                mlt_path = output_dir / "video" / meta["filename"]
                assert mlt_path.exists(), f"Missing MLT: {mlt_path}"
                assert meta["duration_sec"] > 0
                assert len(meta["generation_params"]["scenes"]) >= 2


class TestReproducibility:
    """Test that the same config + seed produces identical output."""

    def test_deterministic_audio(self):
        cfg = load_config("configs/sample_config.yaml")
        # Override to small count for speed
        cfg.audio.count = 5

        results = []
        for _ in range(2):
            with tempfile.TemporaryDirectory() as tmpdir:
                meta = generate_audio_batch(
                    config=cfg.audio,
                    output_dir=Path(tmpdir) / "audio",
                    seed=cfg.seed,
                )
                # Compare generation params (not timestamps)
                params = [m["generation_params"] for m in meta]
                results.append(params)

        # Same seed should produce same params
        assert results[0] == results[1]
