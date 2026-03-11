# Architecture

This document describes the internal architecture of the AI Media Dataset Pipeline.

## Design Principles

1. **Config-driven generation** — All generation parameters are defined in YAML configuration files. No generation parameters are hardcoded. This enables reproducible, shareable dataset definitions.

2. **Deterministic output** — Given a config file and random seed, the pipeline produces identical output. This is critical for ML experiment reproducibility.

3. **Paired metadata** — Every generated sample is paired with a JSON metadata file containing complete provenance. This enables direct use as labeled training data.

4. **Tool-agnostic core** — The core generation engine uses pure Python (numpy/scipy) for audio DSP and XML generation for video. Tool-specific outputs (Audacity macros, Ardour sessions, LMMS projects) are optional, generated in parallel.

5. **Modular effects system** — Effects are registered in a dictionary and applied via a chain pattern. Adding new effects requires only implementing the function and registering it.

## Module Responsibilities

### `src/generate.py` — Orchestrator

The main CLI entrypoint. Loads config, creates output directories, delegates to audio/video engines, generates tool-specific assets, writes the manifest, and optionally runs diversity analysis.

### `src/analyze.py` — Analysis CLI

Loads generated metadata, runs diversity scoring, and produces JSON and HTML reports.

### `src/audio/generator.py` — Audio Engine

Responsible for generating individual audio samples. For each sample:
1. Samples random parameters from configured ranges (tempo, key, waveform)
2. Generates a base tone or MIDI-derived audio
3. Applies a random effects chain
4. Normalizes output
5. Writes WAV file and paired metadata JSON

### `src/audio/effects.py` — DSP Effects

Pure-Python DSP implementations for reverb, noise injection, EQ, and compression. Each effect function takes an audio array and parameters, returns the processed audio.

The `EFFECTS` registry enables dynamic chain construction from config files.

### `src/audio/effects_extended.py` — Extended Effects

Additional creative effects: distortion, chorus, delay, tremolo, bitcrusher. These are automatically merged into the main registry.

### `src/audio/midi_builder.py` — MIDI Generation

Generates MIDI files using the `mido` library. Supports configurable key, tempo, scale type, and instrument. MIDI files are compatible with LMMS for rendering.

### `src/audio/audacity_macros.py` — Audacity Integration

Generates three types of Audacity automation assets:
- **Macro scripts** (`.txt`) — for the Audacity Macro system
- **mod-script-pipe commands** — for named pipe scripting interface
- **Batch processing scripts** — shell scripts for headless processing

### `src/audio/ardour_sessions.py` — Ardour Integration

Creates Ardour session directories with valid session XML, including track routing, gain staging, and audio pool references.

### `src/video/compositor.py` — Video Engine

Generates video composition metadata and delegates to the MLT builder for XML output. Handles scene generation, color grading selection, and overlay placement.

### `src/video/mlt_builder.py` — MLT XML Builder

Constructs MLT framework XML documents that can be opened in Shotcut or processed by the `melt` CLI. Supports producers, playlists, transitions, and filters.

### `src/video/overlays.py` — Overlay Generator

Creates image assets (text cards, lower thirds, watermarks) using Pillow that can be composited into video.

### `src/utils/config.py` — Configuration Parser

Parses YAML configuration files into typed dataclass objects. Handles defaults and validation.

### `src/utils/metadata.py` — Metadata Manager

Creates, saves, loads, and collects structured JSON metadata files. Provides the standardized schema for all sample metadata.

### `src/utils/diversity.py` — Diversity Scorer

Implements the multi-axis diversity scoring system. Computes spectral coverage, temporal diversity, effects coverage, and identifies parameter space gaps.

### `src/utils/html_report.py` — Report Generator

Produces standalone HTML diversity reports with inline SVG charts for zero-dependency viewing.

### `src/utils/hashing.py` — Config Hashing

Provides deterministic config hashing for reproducibility verification.

## Data Flow Diagram

```
Config YAML
    │
    ├──▶ AudioConfig ──▶ generator.py ──▶ WAV files + metadata JSONs
    │                        │
    │                        ├──▶ midi_builder.py ──▶ MIDI files
    │                        ├──▶ audacity_macros.py ──▶ macro scripts
    │                        └──▶ ardour_sessions.py ──▶ session dirs
    │
    ├──▶ VideoConfig ──▶ compositor.py ──▶ MLT XML + metadata JSONs
    │                        │
    │                        ├──▶ mlt_builder.py ──▶ MLT XML
    │                        └──▶ overlays.py ──▶ PNG overlay images
    │
    └──▶ Manifest JSON ──▶ analyze.py ──▶ diversity report
```

## Adding New Components

### New Effect

1. Implement function in `effects_extended.py` with signature:
   ```python
   def apply_myeffect(audio: np.ndarray, sample_rate: int = 44100, **params) -> np.ndarray:
   ```
2. Add to `EXTENDED_EFFECTS` registry
3. Add parameter ranges to config YAML
4. Write tests

### New Video Transition

1. Add transition case in `mlt_builder.py:create_transition()`
2. Add transition name to config variations
3. Write tests

### New Tool Integration

1. Create new module in `src/audio/` or `src/video/`
2. Add generation call in `src/generate.py`
3. Add config section in YAML schema
4. Document in `docs/TOOLS_GUIDE.md`
