"""Shared pytest fixtures for the test suite."""

import tempfile
from pathlib import Path

import numpy as np
import pytest

from src.utils.config import AudioConfig, VideoConfig


@pytest.fixture
def tmp_output_dir():
    """Provide a temporary output directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_audio_1s():
    """Generate a 1-second sine wave at 440 Hz, 44100 Hz sample rate."""
    sr = 44100
    t = np.linspace(0, 1.0, sr, endpoint=False)
    return np.sin(2 * np.pi * 440 * t), sr


@pytest.fixture
def sample_audio_short():
    """Generate a 0.5-second sine wave at 220 Hz, 22050 Hz sample rate."""
    sr = 22050
    t = np.linspace(0, 0.5, sr // 2, endpoint=False)
    return np.sin(2 * np.pi * 220 * t), sr


@pytest.fixture
def basic_audio_config():
    """Basic audio config for testing."""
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


@pytest.fixture
def basic_video_config():
    """Basic video config for testing."""
    return VideoConfig(
        count=2,
        resolution=(1280, 720),
        fps=30,
        duration_range=(2.0, 5.0),
        variations={
            "transitions": ["fade", "cut"],
            "color_grades": ["neutral", "warm"],
            "text_overlays": True,
        },
    )


@pytest.fixture
def sample_audio_metadata():
    """Generate sample audio metadata for diversity testing."""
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
