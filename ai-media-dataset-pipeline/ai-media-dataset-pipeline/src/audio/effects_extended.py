"""Extended audio effects: distortion, chorus, delay, tremolo, bitcrusher.

These supplement the core effects in effects.py with more creative
processing options for greater dataset diversity.
"""

import numpy as np
from scipy import signal as sig


def apply_distortion(
    audio: np.ndarray,
    gain_db: float = 20.0,
    mix: float = 0.5,
    **kwargs,
) -> np.ndarray:
    """Apply soft-clipping distortion.

    Args:
        audio: Input audio signal.
        gain_db: Pre-distortion gain in dB.
        mix: Wet/dry mix (0.0 = clean, 1.0 = fully distorted).

    Returns:
        Distorted audio.
    """
    gain = 10 ** (gain_db / 20)
    driven = np.tanh(audio * gain)
    return (1 - mix) * audio + mix * driven


def apply_chorus(
    audio: np.ndarray,
    sample_rate: int = 44100,
    rate_hz: float = 1.5,
    depth: float = 0.3,
    mix: float = 0.4,
    **kwargs,
) -> np.ndarray:
    """Apply a chorus effect using modulated delay.

    Args:
        audio: Input audio signal.
        sample_rate: Sample rate in Hz.
        rate_hz: LFO modulation rate in Hz.
        depth: Modulation depth (0.0 to 1.0).
        mix: Wet/dry mix.

    Returns:
        Audio with chorus applied.
    """
    n_samples = len(audio)
    base_delay_samples = int(sample_rate * 0.020)  # 20ms base delay
    max_mod_samples = int(sample_rate * 0.005 * depth)  # Up to 5ms modulation

    # LFO
    t = np.arange(n_samples) / sample_rate
    lfo = np.sin(2 * np.pi * rate_hz * t)
    delay_samples = base_delay_samples + (lfo * max_mod_samples).astype(int)

    # Apply modulated delay
    wet = np.zeros_like(audio)
    for i in range(n_samples):
        d = delay_samples[i]
        src_idx = i - d
        if 0 <= src_idx < n_samples:
            wet[i] = audio[src_idx]

    return (1 - mix) * audio + mix * wet


def apply_delay(
    audio: np.ndarray,
    sample_rate: int = 44100,
    delay_ms: float = 250.0,
    feedback: float = 0.4,
    mix: float = 0.3,
    **kwargs,
) -> np.ndarray:
    """Apply a feedback delay effect.

    Args:
        audio: Input audio signal.
        sample_rate: Sample rate in Hz.
        delay_ms: Delay time in milliseconds.
        feedback: Feedback amount (0.0 to <1.0).
        mix: Wet/dry mix.

    Returns:
        Audio with delay applied.
    """
    delay_samples = int(sample_rate * delay_ms / 1000)
    if delay_samples < 1 or delay_samples >= len(audio):
        return audio

    feedback = min(feedback, 0.95)  # Prevent runaway feedback
    output = audio.copy()

    for i in range(delay_samples, len(audio)):
        output[i] += feedback * output[i - delay_samples]

    # Normalize to prevent clipping
    peak = np.max(np.abs(output))
    if peak > 1.0:
        output = output / peak

    return (1 - mix) * audio + mix * output


def apply_tremolo(
    audio: np.ndarray,
    sample_rate: int = 44100,
    rate_hz: float = 4.0,
    depth: float = 0.6,
    **kwargs,
) -> np.ndarray:
    """Apply a tremolo (amplitude modulation) effect.

    Args:
        audio: Input audio signal.
        sample_rate: Sample rate in Hz.
        rate_hz: Modulation rate in Hz.
        depth: Modulation depth (0.0 to 1.0).

    Returns:
        Audio with tremolo applied.
    """
    t = np.arange(len(audio)) / sample_rate
    modulator = 1.0 - depth * 0.5 * (1 + np.sin(2 * np.pi * rate_hz * t))
    return audio * modulator


def apply_bitcrusher(
    audio: np.ndarray,
    bit_depth: int = 8,
    sample_rate_reduction: int = 1,
    **kwargs,
) -> np.ndarray:
    """Apply bitcrushing (bit depth and sample rate reduction).

    Args:
        audio: Input audio signal.
        bit_depth: Target bit depth (1-16).
        sample_rate_reduction: Sample rate division factor.

    Returns:
        Bitcrushed audio.
    """
    # Quantize
    levels = 2 ** bit_depth
    quantized = np.round(audio * levels) / levels

    # Sample rate reduction (sample & hold)
    if sample_rate_reduction > 1:
        for i in range(len(quantized)):
            if i % sample_rate_reduction != 0:
                quantized[i] = quantized[i - (i % sample_rate_reduction)]

    return quantized


# Extended effects registry
EXTENDED_EFFECTS = {
    "distortion": apply_distortion,
    "chorus": apply_chorus,
    "delay": apply_delay,
    "tremolo": apply_tremolo,
    "bitcrusher": apply_bitcrusher,
}
