"""Tests for video composition pipeline."""

import tempfile
from pathlib import Path

import numpy as np
import pytest

from src.video.compositor import generate_video_sample
from src.video.mlt_builder import (
    build_composition,
    create_color_producer,
    create_mlt_profile,
    save_mlt,
)


class TestMLTBuilder:
    def test_create_profile(self):
        profile = create_mlt_profile(1920, 1080, 30)
        assert profile.get("width") == "1920"
        assert profile.get("height") == "1080"
        assert profile.get("frame_rate_num") == "30"

    def test_build_composition(self):
        scenes = [
            {"color": "#FF0000", "duration_frames": 90, "transition_to_next": "fade"},
            {"color": "#00FF00", "duration_frames": 60, "text": "Hello"},
            {"color": "#0000FF", "duration_frames": 90},
        ]
        mlt = build_composition(scenes, (1920, 1080), 30)
        assert mlt.tag == "mlt"

        # Should have producers for each scene
        producers = mlt.findall("producer")
        assert len(producers) >= 3

        # Should have a playlist
        playlist = mlt.find("playlist")
        assert playlist is not None

    def test_save_mlt(self):
        scenes = [
            {"color": "#FFFFFF", "duration_frames": 60},
        ]
        mlt = build_composition(scenes)

        with tempfile.TemporaryDirectory() as tmpdir:
            path = save_mlt(mlt, Path(tmpdir) / "test.mlt")
            assert path.exists()
            content = path.read_text()
            assert "<mlt>" in content or "<?xml" in content


class TestVideoCompositor:
    def test_generate_sample(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            rng = np.random.default_rng(42)
            meta = generate_video_sample(
                sample_id="video_test_001",
                resolution=(1280, 720),
                fps=30,
                duration_range=(2.0, 5.0),
                variations={
                    "transitions": ["fade", "cut"],
                    "color_grades": ["neutral", "warm"],
                    "text_overlays": True,
                },
                rng=rng,
                output_dir=Path(tmpdir),
            )

            assert meta["id"] == "video_test_001"
            assert meta["type"] == "video"
            assert Path(tmpdir, meta["filename"]).exists()
            assert Path(tmpdir, "video_test_001.json").exists()
            assert meta["duration_sec"] > 0
            assert len(meta["generation_params"]["scenes"]) >= 3
