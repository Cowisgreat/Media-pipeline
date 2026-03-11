# Extending the Pipeline

This guide explains how to add new generators, effects, tool integrations, and analysis dimensions.

## Adding a New Audio Effect

### Step 1: Implement the Effect

Add your effect function to `src/audio/effects_extended.py`:

```python
def apply_flanger(
    audio: np.ndarray,
    sample_rate: int = 44100,
    rate_hz: float = 0.5,
    depth: float = 0.7,
    mix: float = 0.5,
    **kwargs,
) -> np.ndarray:
    """Apply a flanger effect using short modulated delay."""
    n_samples = len(audio)
    max_delay = int(sample_rate * 0.007)  # 7ms max

    t = np.arange(n_samples) / sample_rate
    lfo = (1 + np.sin(2 * np.pi * rate_hz * t)) / 2
    delay = (lfo * depth * max_delay).astype(int)

    wet = np.zeros_like(audio)
    for i in range(n_samples):
        d = delay[i]
        if i - d >= 0:
            wet[i] = audio[i - d]

    return (1 - mix) * audio + mix * wet
```

### Step 2: Register in the Registry

```python
EXTENDED_EFFECTS = {
    # ... existing effects ...
    "flanger": apply_flanger,
}
```

### Step 3: Add Config Parameters

In your YAML config:

```yaml
effects:
  - name: "flanger"
    params:
      rate_hz: [0.1, 2.0]
      depth: [0.3, 0.9]
      mix: [0.2, 0.7]
```

### Step 4: Write Tests

```python
def test_flanger(self, sample_audio):
    audio, sr = sample_audio
    result = apply_flanger(audio, sr, rate_hz=1.0, depth=0.5)
    assert len(result) == len(audio)
    assert not np.allclose(audio, result)
```

## Adding a New Video Transition

### Step 1: Add Transition in MLT Builder

In `src/video/mlt_builder.py`:

```python
def create_transition(...):
    # ... existing code ...
    elif transition_type == "slide":
        ET.SubElement(transition, "property", name="mlt_service").text = "affine"
        ET.SubElement(transition, "property", name="geometry").text = (
            f"0={out_frame - in_frame}%/0%:100%x100%:100; "
            f"{out_frame - in_frame}=0%/0%:100%x100%:100"
        )
```

### Step 2: Add to Config

```yaml
transitions: ["cut", "fade", "dissolve", "wipe", "slide"]
```

## Adding a New Tool Integration

### Step 1: Create Module

Create `src/audio/my_tool.py` or `src/video/my_tool.py`:

```python
def generate_my_tool_assets(config, output_dir, samples):
    """Generate assets for MyTool."""
    # ... implementation ...
    return generated_files
```

### Step 2: Hook into Orchestrator

In `src/generate.py`, add a call after generation:

```python
if cfg.raw.get("my_tool", {}).get("enabled"):
    from .audio.my_tool import generate_my_tool_assets
    generate_my_tool_assets(cfg.raw["my_tool"], output_dir, audio_meta)
```

### Step 3: Add Config Section

```yaml
my_tool:
  enabled: true
  param1: "value1"
```

## Adding a New Diversity Dimension

In `src/utils/diversity.py`:

```python
def my_new_score(metadata: list[dict]) -> dict[str, Any]:
    """Score my new diversity dimension."""
    # ... implementation ...
    return {
        "score": calculated_score,
        "details": {...},
    }
```

Then add it to `generate_diversity_report()`:

```python
report["my_new_dimension"] = my_new_score(metadata)
scores.append(report["my_new_dimension"]["score"])
```
