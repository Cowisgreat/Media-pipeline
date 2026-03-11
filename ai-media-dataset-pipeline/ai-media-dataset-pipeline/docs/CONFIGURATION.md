# Configuration Reference

Complete reference for YAML configuration files.

## Schema Overview

Configuration files contain five top-level sections:

| Section | Required | Description |
|---------|----------|-------------|
| `dataset` | Yes | Dataset metadata (name, seed, version) |
| `audio` | No* | Audio generation parameters |
| `video` | No* | Video generation parameters |
| `audacity` | No | Audacity macro generation settings |
| `lmms` | No | LMMS project generation settings |
| `ardour` | No | Ardour session generation settings |
| `mlt` | No | MLT/Shotcut rendering settings |

*At least one of `audio` or `video` must be present.

## `dataset` Section

```yaml
dataset:
  name: "my_dataset"    # Identifier for the dataset
  seed: 42              # Random seed for deterministic generation
  version: "1.0.0"      # Semantic version for tracking changes
```

The `seed` value ensures that identical configs produce identical outputs. Change the seed to generate a different set of samples with the same parameter distributions.

## `audio` Section

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `count` | int | 20 | Number of audio samples to generate |
| `duration_range` | [float, float] | [2.0, 10.0] | Min/max duration in seconds |
| `sample_rate` | int | 44100 | Sample rate in Hz (22050, 44100, 48000) |
| `bit_depth` | int | 16 | Bit depth (16, 24, 32) |

### `variations` Sub-section

| Parameter | Type | Description |
|-----------|------|-------------|
| `tempos` | list[int] | BPM values to sample from |
| `keys` | list[str] | Musical keys (C, C#, D, Eb, etc.) |
| `waveforms` | list[str] | Waveform types: sine, square, sawtooth, triangle |
| `scales` | list[str] | Scale types: major, minor, pentatonic, blues, dorian, mixolydian, phrygian, lydian |
| `instruments` | list[str] | MIDI instruments: piano, guitar, bass, strings, synth_lead, synth_pad |
| `effects` | list[EffectConfig] | Effects with parameter ranges |
| `max_effects_per_sample` | int | Maximum effects per sample (default: 3) |

### Effect Configuration

Each effect in the `effects` list has a `name` and `params`:

```yaml
effects:
  - name: "reverb"
    params:
      room_size: [0.1, 0.9]    # Range: sampled uniformly
      damping: [0.2, 0.8]
```

**Available effects:**

| Effect | Parameters | Description |
|--------|-----------|-------------|
| `reverb` | `room_size`, `damping` | Convolution reverb approximation |
| `noise` | `snr_db`, `noise_type` | Background noise injection |
| `eq` | `low_gain_db`, `mid_gain_db`, `high_gain_db` | 3-band parametric EQ |
| `compression` | `threshold_db`, `ratio` | Dynamic range compression |
| `distortion` | `gain_db`, `mix` | Soft-clipping distortion |
| `chorus` | `rate_hz`, `depth`, `mix` | Modulated delay chorus |
| `delay` | `delay_ms`, `feedback`, `mix` | Feedback delay |
| `tremolo` | `rate_hz`, `depth` | Amplitude modulation |
| `bitcrusher` | `bit_depth`, `sample_rate_reduction` | Lo-fi bit reduction |

### Parameter Sampling

When a parameter range is specified as `[lo, hi]`, the pipeline samples uniformly from that range. When a list of discrete values is given, one is chosen randomly with equal probability.

## `video` Section

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `count` | int | 10 | Number of video compositions |
| `resolution` | [int, int] | [1920, 1080] | Width x height in pixels |
| `fps` | int | 30 | Frames per second |
| `duration_range` | [float, float] | [3.0, 15.0] | Per-scene duration range |
| `scenes_range` | [int, int] | [3, 8] | Min/max scenes per clip |

### `variations` Sub-section

| Parameter | Type | Description |
|-----------|------|-------------|
| `transitions` | list[str] | Transition types: cut, fade, dissolve, wipe, slide, iris |
| `text_overlays` | bool | Whether to include text overlays |
| `color_grades` | list[str] | Color grade presets: neutral, warm, cool, high_contrast, desaturated, neon |
| `backgrounds` | list[str] | Background types: solid, gradient, noise_pattern, checkerboard |
| `overlay_styles` | list[str] | Overlay styles: lower_third, centered, watermark, corner_bug |

## `audacity` Section

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `generate_macros` | bool | false | Generate Audacity macro files |
| `macro_export_format` | str | "WAV" | Export format: WAV, MP3, FLAC, OGG |
| `macro_effects_chain` | list[str] | [] | Default macro effect chain |
| `macro_variations` | list[dict] | [] | Named macro variations |
| `pipe_commands` | bool | false | Generate mod-script-pipe command files |
| `batch_script` | bool | false | Generate batch processing shell script |

## `lmms` Section

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `generate_projects` | bool | false | Generate .mmp project files |
| `default_soundfont` | str | "GeneralUser_GS.sf2" | SoundFont for instrument rendering |
| `export_format` | str | "wav" | Default export format |
| `export_quality` | int | 192 | Export bitrate/quality |

## `ardour` Section

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `generate_sessions` | bool | false | Generate Ardour session directories |
| `session_template` | str | "default" | Session template name |
| `sample_rate` | int | 48000 | Session sample rate |
| `bit_depth` | int | 24 | Session bit depth |

## `mlt` Section

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `profile` | str | "atsc_1080p_30" | MLT video profile |
| `consumer` | str | "avformat" | Output consumer |
| `output_codec` | str | "libx264" | Video codec |
| `audio_codec` | str | "aac" | Audio codec |
| `crf` | int | 18 | Constant Rate Factor (quality) |
