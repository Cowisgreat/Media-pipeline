"""YAML configuration parsing and validation."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class AudioConfig:
    count: int = 20
    duration_range: tuple[float, float] = (2.0, 10.0)
    sample_rate: int = 44100
    bit_depth: int = 16
    variations: dict[str, Any] = field(default_factory=dict)


@dataclass
class VideoConfig:
    count: int = 10
    resolution: tuple[int, int] = (1920, 1080)
    fps: int = 30
    duration_range: tuple[float, float] = (3.0, 15.0)
    variations: dict[str, Any] = field(default_factory=dict)


@dataclass
class DatasetConfig:
    name: str = "unnamed_dataset"
    seed: int = 42
    version: str = "0.1.0"
    audio: AudioConfig = field(default_factory=AudioConfig)
    video: VideoConfig = field(default_factory=VideoConfig)
    raw: dict[str, Any] = field(default_factory=dict)


def load_config(path: str | Path) -> DatasetConfig:
    """Load and parse a YAML configuration file."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    with open(path) as f:
        raw = yaml.safe_load(f)

    ds = raw.get("dataset", {})
    audio_raw = raw.get("audio", {})
    video_raw = raw.get("video", {})

    audio = AudioConfig(
        count=audio_raw.get("count", 20),
        duration_range=tuple(audio_raw.get("duration_range", [2.0, 10.0])),
        sample_rate=audio_raw.get("sample_rate", 44100),
        bit_depth=audio_raw.get("bit_depth", 16),
        variations=audio_raw.get("variations", {}),
    )

    video = VideoConfig(
        count=video_raw.get("count", 10),
        resolution=tuple(video_raw.get("resolution", [1920, 1080])),
        fps=video_raw.get("fps", 30),
        duration_range=tuple(video_raw.get("duration_range", [3.0, 15.0])),
        variations=video_raw.get("variations", {}),
    )

    return DatasetConfig(
        name=ds.get("name", "unnamed_dataset"),
        seed=ds.get("seed", 42),
        version=ds.get("version", "0.1.0"),
        audio=audio,
        video=video,
        raw=raw,
    )
