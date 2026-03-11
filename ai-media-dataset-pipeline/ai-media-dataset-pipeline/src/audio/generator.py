"""Audio sample generation engine.

Generates synthetic audio samples with controlled parameters and full
metadata labeling for AI training datasets.
"""

from pathlib import Path
from typing import Any

import numpy as np

from ..utils.config import AudioConfig
from ..utils.metadata import create_metadata, save_metadata
from .effects import apply_effect_chain


# Waveform generators
def _sine(t: np.ndarray, freq: float) -> np.ndarray:
    return np.sin(2 * np.pi * freq * t)


def _square(t: np.ndarray, freq: float) -> np.ndarray:
    return np.sign(np.sin(2 * np.pi * freq * t))


def _sawtooth(t: np.ndarray, freq: float) -> np.ndarray:
    return 2 * (freq * t - np.floor(0.5 + freq * t))


def _triangle(t: np.ndarray, freq: float) -> np.ndarray:
    return 2 * np.abs(_sawtooth(t, freq)) - 1


WAVEFORMS = {
    "sine": _sine,
    "square": _square,
    "sawtooth": _sawtooth,
    "triangle": _triangle,
}

# Base frequencies for musical keys (octave 4)
KEY_FREQS = {
    "C": 261.63, "D": 293.66, "E": 329.63, "F": 349.23,
    "G": 392.00, "A": 440.00, "B": 493.88,
}


def _sample_param(values: list | tuple, rng: np.random.Generator) -> Any:
    """Sample a parameter value: pick from list, or uniform in [lo, hi]."""
    if isinstance(values, (list, tuple)) and len(values) == 2 and all(isinstance(v, (int, float)) for v in values):
        # Could be a range or a 2-element list — check if it looks like a range
        if values[0] < values[1]:
            return float(rng.uniform(values[0], values[1]))
    if isinstance(values, (list, tuple)):
        idx = rng.integers(0, len(values))
        return values[idx]
    return values


def _sample_effects_chain(
    effect_configs: list[dict],
    rng: np.random.Generator,
    max_effects: int = 3,
) -> list[dict]:
    """Sample a random effects chain from configured effects."""
    num_effects = rng.integers(0, min(len(effect_configs), max_effects) + 1)
    chosen_indices = rng.choice(len(effect_configs), size=num_effects, replace=False)

    chain = []
    for idx in chosen_indices:
        effect = effect_configs[idx]
        params = {}
        for param_name, param_range in effect.get("params", {}).items():
            params[param_name] = _sample_param(param_range, rng)
        chain.append({"name": effect["name"], "params": params})

    return chain


def generate_tone(
    duration_sec: float,
    sample_rate: int,
    frequency: float,
    waveform: str = "sine",
    amplitude: float = 0.8,
) -> np.ndarray:
    """Generate a single tone waveform."""
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    gen = WAVEFORMS.get(waveform, _sine)
    return amplitude * gen(t, frequency)


def generate_audio_sample(
    sample_id: str,
    config: AudioConfig,
    rng: np.random.Generator,
    output_dir: Path,
    pipeline_version: str = "0.1.0",
) -> dict[str, Any]:
    """Generate a single audio sample with random parameters and metadata.

    Args:
        sample_id: Unique identifier for this sample.
        config: Audio generation configuration.
        rng: Numpy random generator for reproducibility.
        output_dir: Directory to write audio and metadata files.
        pipeline_version: Version string for metadata.

    Returns:
        Metadata dict for the generated sample.
    """
    variations = config.variations

    # Sample generation parameters
    duration = float(rng.uniform(*config.duration_range))
    tempo = _sample_param(variations.get("tempos", [120]), rng)
    key = _sample_param(variations.get("keys", ["C"]), rng)
    waveform = _sample_param(variations.get("waveforms", ["sine"]), rng)

    # Generate base tone
    frequency = KEY_FREQS.get(key, 440.0)
    audio = generate_tone(duration, config.sample_rate, frequency, waveform)

    # Apply random effects chain
    effect_configs = variations.get("effects", [])
    effects_chain = _sample_effects_chain(effect_configs, rng)
    audio, applied_effects = apply_effect_chain(audio, config.sample_rate, effects_chain)

    # Normalize to prevent clipping
    peak = np.max(np.abs(audio))
    if peak > 0:
        audio = audio / peak * 0.95

    # Save audio as WAV
    audio_filename = f"{sample_id}.wav"
    audio_path = output_dir / audio_filename
    output_dir.mkdir(parents=True, exist_ok=True)

    import soundfile as sf
    sf.write(str(audio_path), audio, config.sample_rate, subtype="PCM_16")

    # Create and save metadata
    gen_params = {
        "tempo_bpm": int(tempo) if isinstance(tempo, (int, float, np.integer)) else tempo,
        "key": str(key),
        "waveform": str(waveform),
        "frequency_hz": round(frequency, 2),
        "amplitude": 0.8,
        "effects_chain": applied_effects,
    }

    meta = create_metadata(
        sample_id=sample_id,
        sample_type="audio",
        filename=audio_filename,
        duration_sec=duration,
        generation_params=gen_params,
        pipeline_version=pipeline_version,
        extra={"sample_rate": config.sample_rate, "bit_depth": config.bit_depth},
    )

    save_metadata(meta, output_dir / f"{sample_id}.json")
    return meta


def generate_audio_batch(
    config: AudioConfig,
    output_dir: str | Path,
    seed: int = 42,
    pipeline_version: str = "0.1.0",
) -> list[dict[str, Any]]:
    """Generate a full batch of audio samples.

    Args:
        config: Audio generation configuration.
        output_dir: Output directory for audio files and metadata.
        seed: Random seed for reproducibility.
        pipeline_version: Version string.

    Returns:
        List of metadata dicts for all generated samples.
    """
    from tqdm import tqdm

    rng = np.random.default_rng(seed)
    output_dir = Path(output_dir)
    results = []

    for i in tqdm(range(config.count), desc="Generating audio"):
        sample_id = f"audio_{i:04d}"
        meta = generate_audio_sample(
            sample_id=sample_id,
            config=config,
            rng=rng,
            output_dir=output_dir,
            pipeline_version=pipeline_version,
        )
        results.append(meta)

    return results
