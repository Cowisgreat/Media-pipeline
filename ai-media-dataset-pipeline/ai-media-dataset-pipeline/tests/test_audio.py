"""Tests for audio generation pipeline."""

import json
import tempfile
from pathlib import Path

import numpy as np
import pytest

from src.audio.effects import (
    apply_compression,
    apply_effect_chain,
    apply_eq,
    apply_noise,
    apply_reverb,
)
from src.audio.generator import generate_audio_sample, generate_tone
from src.audio.midi_builder import build_scale, create_midi
from src.utils.config import AudioConfig


@pytest.fixture
def sample_audio():
    """Generate a 1-second sine wave at 440 Hz."""
    sr = 44100
    t = np.linspace(0, 1.0, sr, endpoint=False)
    return np.sin(2 * np.pi * 440 * t), sr


@pytest.fixture
def audio_config():
    return AudioConfig(
        count=3,
        duration_range=(1.0, 3.0),
        sample_rate=22050,
        variations={
            "tempos": [100, 120, 140],
            "keys": ["C", "D", "G"],
            "waveforms": ["sine", "square"],
            "effects": [
                {"name": "noise", "params": {"snr_db": [10, 25]}},
                {"name": "reverb", "params": {"room_size": [0.2, 0.6]}},
            ],
        },
    )


class TestWaveformGeneration:
    def test_generate_tone_sine(self):
        audio = generate_tone(1.0, 44100, 440.0, "sine")
        assert len(audio) == 44100
        assert np.max(np.abs(audio)) <= 1.0

    def test_generate_tone_square(self):
        audio = generate_tone(0.5, 22050, 440.0, "square")
        assert len(audio) == 11025

    def test_generate_tone_sawtooth(self):
        audio = generate_tone(1.0, 44100, 440.0, "sawtooth")
        assert audio is not None and len(audio) > 0

    def test_generate_tone_triangle(self):
        audio = generate_tone(1.0, 44100, 440.0, "triangle")
        assert np.max(np.abs(audio)) <= 1.0


class TestEffects:
    def test_reverb(self, sample_audio):
        audio, sr = sample_audio
        result = apply_reverb(audio, sr, room_size=0.5)
        assert len(result) == len(audio)

    def test_noise_white(self, sample_audio):
        audio, _ = sample_audio
        result = apply_noise(audio, snr_db=20.0, noise_type="white")
        assert len(result) == len(audio)
        # Should be different from original
        assert not np.allclose(audio, result)

    def test_noise_pink(self, sample_audio):
        audio, _ = sample_audio
        result = apply_noise(audio, snr_db=15.0, noise_type="pink")
        assert len(result) == len(audio)

    def test_eq(self, sample_audio):
        audio, sr = sample_audio
        result = apply_eq(audio, sr, low_gain_db=3.0, high_gain_db=-3.0)
        assert len(result) == len(audio)

    def test_compression(self, sample_audio):
        audio, sr = sample_audio
        result = apply_compression(audio, threshold_db=-20, ratio=4.0, sample_rate=sr)
        assert len(result) == len(audio)

    def test_effect_chain(self, sample_audio):
        audio, sr = sample_audio
        chain = [
            {"name": "noise", "params": {"snr_db": 20.0}},
            {"name": "reverb", "params": {"room_size": 0.3}},
        ]
        result, applied = apply_effect_chain(audio, sr, chain)
        assert len(result) == len(audio)
        assert len(applied) == 2


class TestMidiBuilder:
    def test_build_scale_c_major(self):
        notes = build_scale("C", "major")
        assert 60 in notes  # Middle C

    def test_build_scale_a_minor(self):
        notes = build_scale("A", "minor")
        assert 69 in notes  # A4

    def test_create_midi(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "test.mid"
            mid = create_midi(key="C", tempo_bpm=120, output_path=path)
            assert path.exists()
            assert mid.length > 0


class TestAudioGenerator:
    def test_generate_sample(self, audio_config):
        with tempfile.TemporaryDirectory() as tmpdir:
            rng = np.random.default_rng(42)
            meta = generate_audio_sample(
                sample_id="test_001",
                config=audio_config,
                rng=rng,
                output_dir=Path(tmpdir),
            )
            assert meta["id"] == "test_001"
            assert meta["type"] == "audio"
            assert Path(tmpdir, meta["filename"]).exists()
            assert Path(tmpdir, "test_001.json").exists()

            # Verify metadata JSON
            with open(Path(tmpdir, "test_001.json")) as f:
                saved_meta = json.load(f)
            assert saved_meta["generation_params"]["key"] in ["C", "D", "G"]
