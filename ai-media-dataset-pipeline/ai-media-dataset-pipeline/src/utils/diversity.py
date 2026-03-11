"""Dataset diversity scoring and gap analysis."""

import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np


def spectral_coverage_score(audio_metadata: list[dict]) -> dict[str, Any]:
    """Score how well audio samples cover the frequency/parameter space.

    Measures distribution across tempos, keys, waveforms, and effect parameters.
    Returns a score from 0.0 (no diversity) to 1.0 (full coverage).
    """
    if not audio_metadata:
        return {"score": 0.0, "details": "No audio samples found"}

    params = [m.get("generation_params", {}) for m in audio_metadata]

    # Count distribution across discrete params
    tempo_dist = Counter(p.get("tempo_bpm") for p in params if p.get("tempo_bpm"))
    key_dist = Counter(p.get("key") for p in params if p.get("key"))
    waveform_dist = Counter(p.get("waveform") for p in params if p.get("waveform"))

    def uniformity(counter: Counter, expected_bins: int) -> float:
        """How uniform is the distribution? 1.0 = perfectly uniform."""
        if not counter or expected_bins == 0:
            return 0.0
        counts = np.array(list(counter.values()), dtype=float)
        if counts.sum() == 0:
            return 0.0
        probs = counts / counts.sum()
        max_entropy = np.log(expected_bins) if expected_bins > 1 else 1.0
        entropy = -np.sum(probs * np.log(probs + 1e-10))
        return float(min(entropy / max_entropy, 1.0)) if max_entropy > 0 else 0.0

    tempo_score = uniformity(tempo_dist, 5)
    key_score = uniformity(key_dist, 7)
    waveform_score = uniformity(waveform_dist, 4)

    coverage_bins = len(tempo_dist) + len(key_dist) + len(waveform_dist)
    max_bins = 5 + 7 + 4
    bin_coverage = coverage_bins / max_bins if max_bins > 0 else 0.0

    overall = np.mean([tempo_score, key_score, waveform_score, bin_coverage])

    return {
        "score": round(float(overall), 4),
        "tempo_uniformity": round(tempo_score, 4),
        "key_uniformity": round(key_score, 4),
        "waveform_uniformity": round(waveform_score, 4),
        "bin_coverage": round(bin_coverage, 4),
        "tempo_distribution": dict(tempo_dist),
        "key_distribution": dict(key_dist),
        "waveform_distribution": dict(waveform_dist),
    }


def temporal_diversity_score(metadata: list[dict]) -> dict[str, Any]:
    """Score variation in durations across all samples."""
    durations = [m.get("duration_sec", 0) for m in metadata if m.get("duration_sec")]
    if not durations:
        return {"score": 0.0, "details": "No duration data"}

    arr = np.array(durations)
    cv = float(arr.std() / arr.mean()) if arr.mean() > 0 else 0.0
    # Normalize: CV of ~0.5 is considered good diversity
    score = min(cv / 0.5, 1.0)

    return {
        "score": round(score, 4),
        "mean_duration": round(float(arr.mean()), 3),
        "std_duration": round(float(arr.std()), 3),
        "min_duration": round(float(arr.min()), 3),
        "max_duration": round(float(arr.max()), 3),
        "coefficient_of_variation": round(cv, 4),
    }


def effects_coverage_score(audio_metadata: list[dict]) -> dict[str, Any]:
    """Score how many different effects combinations are represented."""
    if not audio_metadata:
        return {"score": 0.0, "details": "No audio samples"}

    effect_combos = []
    for m in audio_metadata:
        chain = m.get("generation_params", {}).get("effects_chain", [])
        combo = tuple(sorted(e.get("name", "") for e in chain))
        effect_combos.append(combo)

    unique_combos = len(set(effect_combos))
    total = len(effect_combos)
    # More unique combos relative to total = more diverse
    score = min(unique_combos / max(total * 0.5, 1), 1.0)

    return {
        "score": round(float(score), 4),
        "unique_combinations": unique_combos,
        "total_samples": total,
        "combinations": dict(Counter(str(c) for c in effect_combos)),
    }


def identify_gaps(audio_metadata: list[dict], config_variations: dict) -> list[str]:
    """Identify under-represented parameter regions."""
    gaps = []
    params = [m.get("generation_params", {}) for m in audio_metadata]

    # Check tempo coverage
    expected_tempos = set(config_variations.get("tempos", []))
    observed_tempos = {p.get("tempo_bpm") for p in params}
    missing_tempos = expected_tempos - observed_tempos
    if missing_tempos:
        gaps.append(f"Missing tempos: {sorted(missing_tempos)}")

    # Check key coverage
    expected_keys = set(config_variations.get("keys", []))
    observed_keys = {p.get("key") for p in params}
    missing_keys = expected_keys - observed_keys
    if missing_keys:
        gaps.append(f"Missing keys: {sorted(missing_keys)}")

    # Check waveform coverage
    expected_waveforms = set(config_variations.get("waveforms", []))
    observed_waveforms = {p.get("waveform") for p in params}
    missing_waveforms = expected_waveforms - observed_waveforms
    if missing_waveforms:
        gaps.append(f"Missing waveforms: {sorted(missing_waveforms)}")

    if not gaps:
        gaps.append("Full parameter coverage achieved")

    return gaps


def generate_diversity_report(
    metadata: list[dict],
    config_variations: dict | None = None,
) -> dict[str, Any]:
    """Generate a comprehensive diversity report for the dataset."""
    audio_meta = [m for m in metadata if m.get("type") == "audio"]
    video_meta = [m for m in metadata if m.get("type") == "video"]

    report = {
        "total_samples": len(metadata),
        "audio_samples": len(audio_meta),
        "video_samples": len(video_meta),
        "spectral_coverage": spectral_coverage_score(audio_meta),
        "temporal_diversity": temporal_diversity_score(metadata),
        "effects_coverage": effects_coverage_score(audio_meta),
    }

    if config_variations:
        report["gaps"] = identify_gaps(audio_meta, config_variations)

    # Overall score: weighted average
    scores = [
        report["spectral_coverage"]["score"],
        report["temporal_diversity"]["score"],
        report["effects_coverage"]["score"],
    ]
    report["overall_diversity_score"] = round(float(np.mean(scores)), 4)

    return report


def save_report(report: dict[str, Any], path: str | Path) -> Path:
    """Save diversity report to JSON."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(report, f, indent=2)
    return path
