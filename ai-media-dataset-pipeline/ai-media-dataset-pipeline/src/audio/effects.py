"""Audio effect chain processing using numpy/scipy.

These are pure-Python implementations for dataset generation.
For production use with Audacity/Ardour, see the macro/session exporters.
"""

import numpy as np
from scipy import signal as sig


def apply_reverb(
    audio: np.ndarray,
    sample_rate: int,
    room_size: float = 0.5,
    damping: float = 0.5,
) -> np.ndarray:
    """Apply a simple convolution reverb approximation.

    Args:
        audio: Input audio signal (mono, float64).
        sample_rate: Sample rate in Hz.
        room_size: Room size factor (0.0 to 1.0).
        damping: High-frequency damping (0.0 to 1.0).

    Returns:
        Audio with reverb applied.
    """
    ir_length = int(sample_rate * room_size * 0.5)
    if ir_length < 2:
        return audio

    # Exponentially decaying impulse response
    t = np.linspace(0, 1, ir_length)
    ir = np.random.randn(ir_length) * np.exp(-t * (3 + damping * 5))

    # Low-pass to simulate damping
    if damping > 0.1:
        cutoff = 0.8 - damping * 0.6
        b, a = sig.butter(2, max(cutoff, 0.05))
        ir = sig.lfilter(b, a, ir)

    ir = ir / (np.max(np.abs(ir)) + 1e-10)

    wet = np.convolve(audio, ir, mode="full")[: len(audio)]
    mix = 0.3 * room_size
    return (1 - mix) * audio + mix * wet


def apply_noise(
    audio: np.ndarray,
    snr_db: float = 20.0,
    noise_type: str = "white",
) -> np.ndarray:
    """Add noise at a specified signal-to-noise ratio.

    Args:
        audio: Input audio signal.
        snr_db: Target SNR in decibels.
        noise_type: 'white' or 'pink'.

    Returns:
        Audio with noise added.
    """
    sig_power = np.mean(audio**2) + 1e-10
    noise_power = sig_power / (10 ** (snr_db / 10))

    if noise_type == "pink":
        # Approximate pink noise via filtering white noise
        white = np.random.randn(len(audio))
        b = np.array([0.049922035, -0.095993537, 0.050612699, -0.004709510])
        a = np.array([1.0, -2.494956002, 2.017265875, -0.522189400])
        noise = sig.lfilter(b, a, white)
    else:
        noise = np.random.randn(len(audio))

    noise = noise * np.sqrt(noise_power) / (np.std(noise) + 1e-10)
    return audio + noise


def apply_eq(
    audio: np.ndarray,
    sample_rate: int,
    low_gain_db: float = 0.0,
    mid_gain_db: float = 0.0,
    high_gain_db: float = 0.0,
) -> np.ndarray:
    """Apply a 3-band parametric EQ.

    Args:
        audio: Input audio signal.
        sample_rate: Sample rate in Hz.
        low_gain_db: Low band gain (<300 Hz).
        mid_gain_db: Mid band gain (300-3000 Hz).
        high_gain_db: High band gain (>3000 Hz).

    Returns:
        EQ'd audio signal.
    """
    nyquist = sample_rate / 2.0

    # Split into bands
    low_cutoff = min(300 / nyquist, 0.99)
    high_cutoff = min(3000 / nyquist, 0.99)

    b_low, a_low = sig.butter(2, low_cutoff, btype="low")
    b_high, a_high = sig.butter(2, high_cutoff, btype="high")

    if low_cutoff < high_cutoff:
        b_mid, a_mid = sig.butter(2, [low_cutoff, high_cutoff], btype="band")
    else:
        b_mid, a_mid = np.array([1.0]), np.array([1.0])

    low_band = sig.lfilter(b_low, a_low, audio) * (10 ** (low_gain_db / 20))
    mid_band = sig.lfilter(b_mid, a_mid, audio) * (10 ** (mid_gain_db / 20))
    high_band = sig.lfilter(b_high, a_high, audio) * (10 ** (high_gain_db / 20))

    return low_band + mid_band + high_band


def apply_compression(
    audio: np.ndarray,
    threshold_db: float = -20.0,
    ratio: float = 4.0,
    attack_ms: float = 5.0,
    release_ms: float = 50.0,
    sample_rate: int = 44100,
) -> np.ndarray:
    """Apply dynamic range compression.

    Args:
        audio: Input audio signal.
        threshold_db: Compression threshold in dB.
        ratio: Compression ratio (e.g., 4.0 = 4:1).
        attack_ms: Attack time in milliseconds.
        release_ms: Release time in milliseconds.
        sample_rate: Sample rate in Hz.

    Returns:
        Compressed audio signal.
    """
    threshold = 10 ** (threshold_db / 20)
    attack_coeff = np.exp(-1.0 / (sample_rate * attack_ms / 1000))
    release_coeff = np.exp(-1.0 / (sample_rate * release_ms / 1000))

    envelope = np.zeros_like(audio)
    env = 0.0
    for i in range(len(audio)):
        level = abs(audio[i])
        if level > env:
            env = attack_coeff * env + (1 - attack_coeff) * level
        else:
            env = release_coeff * env + (1 - release_coeff) * level
        envelope[i] = env

    gain = np.ones_like(audio)
    above = envelope > threshold
    gain[above] = (threshold / (envelope[above] + 1e-10)) ** (1 - 1 / ratio)

    return audio * gain


# Registry for dynamic effect chain application
EFFECTS = {
    "reverb": apply_reverb,
    "noise": apply_noise,
    "eq": apply_eq,
    "compression": apply_compression,
}

# Import and register extended effects if available
try:
    from .effects_extended import EXTENDED_EFFECTS
    EFFECTS.update(EXTENDED_EFFECTS)
except ImportError:
    pass  # Extended effects are optional


def apply_effect_chain(
    audio: np.ndarray,
    sample_rate: int,
    chain: list[dict],
) -> tuple[np.ndarray, list[dict]]:
    """Apply a sequence of effects and return the result with logged params.

    Args:
        audio: Input audio signal.
        sample_rate: Sample rate in Hz.
        chain: List of effect dicts with 'name' and 'params' keys.

    Returns:
        Tuple of (processed audio, list of applied effect records).
    """
    applied = []
    result = audio.copy()

    for effect in chain:
        name = effect.get("name", "")
        params = effect.get("params", {})

        if name not in EFFECTS:
            continue

        fn = EFFECTS[name]
        # Inject sample_rate if the function needs it
        if name in ("reverb", "eq", "compression"):
            params = {**params, "sample_rate": sample_rate}

        result = fn(result, **params)
        applied.append({"name": name, **{k: v for k, v in params.items() if k != "sample_rate"}})

    return result, applied
