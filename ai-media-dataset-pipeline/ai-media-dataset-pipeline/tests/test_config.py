"""Tests for configuration parsing and validation."""

import tempfile
from pathlib import Path

import pytest
import yaml

from src.utils.config import AudioConfig, DatasetConfig, VideoConfig, load_config
from src.utils.hashing import hash_config, hash_dict, verify_config


class TestConfigParsing:
    def test_load_sample_config(self):
        cfg = load_config("configs/sample_config.yaml")
        assert cfg.name == "demo_audio_video_set"
        assert cfg.seed == 42
        assert cfg.audio.count == 20
        assert cfg.audio.sample_rate == 44100
        assert cfg.video.count == 10
        assert cfg.video.resolution == (1920, 1080)

    def test_load_all_configs(self):
        """Verify all shipped configs parse without error."""
        config_dir = Path("configs")
        for config_file in config_dir.glob("*.yaml"):
            cfg = load_config(config_file)
            assert cfg.name is not None
            assert cfg.seed is not None

    def test_missing_config(self):
        with pytest.raises(FileNotFoundError):
            load_config("nonexistent.yaml")

    def test_default_values(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            yaml.dump({"dataset": {"name": "minimal"}}, f)
            f.flush()
            cfg = load_config(f.name)
            assert cfg.audio.count == 20
            assert cfg.audio.sample_rate == 44100
            assert cfg.video.count == 10


class TestAudioConfig:
    def test_defaults(self):
        cfg = AudioConfig()
        assert cfg.count == 20
        assert cfg.duration_range == (2.0, 10.0)
        assert cfg.sample_rate == 44100

    def test_custom_values(self):
        cfg = AudioConfig(count=100, sample_rate=48000)
        assert cfg.count == 100
        assert cfg.sample_rate == 48000


class TestVideoConfig:
    def test_defaults(self):
        cfg = VideoConfig()
        assert cfg.count == 10
        assert cfg.resolution == (1920, 1080)
        assert cfg.fps == 30


class TestConfigHashing:
    def test_deterministic_hash(self):
        h1 = hash_config("configs/sample_config.yaml")
        h2 = hash_config("configs/sample_config.yaml")
        assert h1 == h2
        assert h1.startswith("sha256:")

    def test_different_configs_different_hash(self):
        h1 = hash_config("configs/sample_config.yaml")
        h2 = hash_config("configs/production_audio.yaml")
        assert h1 != h2

    def test_verify_config(self):
        h = hash_config("configs/sample_config.yaml")
        assert verify_config("configs/sample_config.yaml", h) is True
        assert verify_config("configs/sample_config.yaml", "sha256:wrong") is False

    def test_hash_dict(self):
        d = {"key": "value", "nested": {"a": 1}}
        h1 = hash_dict(d)
        h2 = hash_dict(d)
        assert h1 == h2
        assert h1.startswith("sha256:")
