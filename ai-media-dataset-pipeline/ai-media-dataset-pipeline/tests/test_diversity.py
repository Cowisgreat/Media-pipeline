"""Tests for diversity analysis module."""

import tempfile
from pathlib import Path

import pytest

from src.utils.diversity import (
    effects_coverage_score,
    generate_diversity_report,
    identify_gaps,
    save_report,
    spectral_coverage_score,
    temporal_diversity_score,
)


@pytest.fixture
def audio_metadata():
    """Sample audio metadata for testing."""
    return [
        {
            "id": f"audio_{i:04d}",
            "type": "audio",
            "duration_sec": 2.0 + i * 0.5,
            "generation_params": {
                "tempo_bpm": [80, 100, 120, 140, 160][i % 5],
                "key": ["C", "D", "E", "F", "G"][i % 5],
                "waveform": ["sine", "square", "sawtooth", "triangle"][i % 4],
                "effects_chain": [
                    {"name": "reverb", "room_size": 0.3 + i * 0.05},
                    {"name": "noise", "snr_db": 10 + i * 2},
                ],
            },
        }
        for i in range(10)
    ]


@pytest.fixture
def video_metadata():
    return [
        {
            "id": f"video_{i:04d}",
            "type": "video",
            "duration_sec": 5.0 + i,
        }
        for i in range(5)
    ]


class TestSpectralCoverage:
    def test_with_diverse_data(self, audio_metadata):
        result = spectral_coverage_score(audio_metadata)
        assert 0.0 <= result["score"] <= 1.0
        assert result["score"] > 0.5  # Should be reasonably diverse

    def test_with_empty_data(self):
        result = spectral_coverage_score([])
        assert result["score"] == 0.0

    def test_with_uniform_data(self):
        uniform = [
            {
                "generation_params": {
                    "tempo_bpm": 120,
                    "key": "C",
                    "waveform": "sine",
                }
            }
        ] * 10
        result = spectral_coverage_score(uniform)
        assert result["score"] < 0.3  # Low diversity


class TestTemporalDiversity:
    def test_with_varied_durations(self, audio_metadata):
        result = temporal_diversity_score(audio_metadata)
        assert result["score"] > 0.0
        assert result["mean_duration"] > 0

    def test_with_identical_durations(self):
        uniform = [{"duration_sec": 5.0}] * 10
        result = temporal_diversity_score(uniform)
        assert result["score"] == 0.0

    def test_empty(self):
        result = temporal_diversity_score([])
        assert result["score"] == 0.0


class TestEffectsCoverage:
    def test_diverse_effects(self, audio_metadata):
        result = effects_coverage_score(audio_metadata)
        assert result["score"] > 0.0
        assert result["total_samples"] == 10

    def test_empty(self):
        result = effects_coverage_score([])
        assert result["score"] == 0.0


class TestGapIdentification:
    def test_full_coverage(self, audio_metadata):
        config_vars = {
            "tempos": [80, 100, 120, 140, 160],
            "keys": ["C", "D", "E", "F", "G"],
            "waveforms": ["sine", "square", "sawtooth", "triangle"],
        }
        gaps = identify_gaps(audio_metadata, config_vars)
        assert "Full parameter coverage achieved" in gaps

    def test_missing_params(self, audio_metadata):
        config_vars = {
            "tempos": [80, 100, 120, 140, 160, 200],
            "keys": ["C", "D", "E", "F", "G", "A", "B"],
        }
        gaps = identify_gaps(audio_metadata, config_vars)
        assert any("Missing" in g for g in gaps)


class TestDiversityReport:
    def test_full_report(self, audio_metadata, video_metadata):
        all_meta = audio_metadata + video_metadata
        report = generate_diversity_report(all_meta)
        assert report["total_samples"] == 15
        assert report["audio_samples"] == 10
        assert report["video_samples"] == 5
        assert 0.0 <= report["overall_diversity_score"] <= 1.0

    def test_save_report(self, audio_metadata):
        report = generate_diversity_report(audio_metadata)
        with tempfile.TemporaryDirectory() as tmpdir:
            path = save_report(report, Path(tmpdir) / "test_report.json")
            assert path.exists()
