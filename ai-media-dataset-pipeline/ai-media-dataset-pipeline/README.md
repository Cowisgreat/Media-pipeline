# 🎬 AI Media Dataset Pipeline

[![CI](https://github.com/YOUR_USERNAME/ai-media-dataset-pipeline/actions/workflows/ci.yaml/badge.svg)](https://github.com/YOUR_USERNAME/ai-media-dataset-pipeline/actions/workflows/ci.yaml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**A production-grade synthetic multimodal dataset generation pipeline** that programmatically creates diverse, labeled audio and video content specifically designed for AI/ML training workflows.

Built on open-source creative tools: **Audacity** · **LMMS** · **Ardour** · **Shotcut/OpenShot (MLT)** · **FFmpeg**

---

## Why This Exists

Training modern audio/video AI models (speech recognition, music generation, video understanding, multimodal transformers) requires datasets that are:

- **Diverse** — covering broad parameter spaces (tempos, keys, timbres, visual compositions)
- **Well-labeled** — every sample paired with structured metadata describing exactly how it was generated
- **Reproducible** — deterministic generation from config files with fixed random seeds
- **Scalable** — capable of producing thousands of samples via automation, not manual editing

This pipeline solves all four problems by wrapping open-source audio/video tools in a Python orchestration layer that generates samples programmatically with full provenance tracking.

---

## Architecture

```
                          ┌─────────────────────┐
                          │   YAML Config File   │
                          │  (dataset profile)   │
                          └──────────┬──────────┘
                                     │
                          ┌──────────▼──────────┐
                          │   Orchestrator CLI   │
                          │   src/generate.py    │
                          └──┬───────┬───────┬──┘
                             │       │       │
              ┌──────────────▼┐  ┌───▼────┐  ┌▼──────────────┐
              │  Audio Engine │  │ Video  │  │   Audacity     │
              │               │  │ Engine │  │   Macro Engine │
              │ • Waveform    │  │        │  │                │
              │   synthesis   │  │ • MLT  │  │ • .txt macro   │
              │ • DSP effects │  │   XML  │  │   generation   │
              │   chain       │  │ • Scene│  │ • mod-script-  │
              │ • MIDI gen    │  │   comp │  │   pipe cmds    │
              │   (LMMS)      │  │ • Over-│  │ • Batch        │
              │ • Ardour      │  │   lays │  │   processing   │
              │   sessions    │  │ • Color│  │                │
              │               │  │   grade│  │                │
              └──────┬────────┘  └───┬────┘  └───────┬────────┘
                     │               │               │
                     ▼               ▼               ▼
              ┌──────────────────────────────────────────────┐
              │              Metadata Layer                   │
              │  • Per-sample JSON with full generation params│
              │  • Dataset manifest with global statistics    │
              │  • ML-ready label format                      │
              └──────────────────────┬───────────────────────┘
                                     │
                          ┌──────────▼──────────┐
                          │  Diversity Analyzer  │
                          │                      │
                          │  • Spectral coverage │
                          │  • Temporal diversity│
                          │  • Effects coverage  │
                          │  • Visual entropy    │
                          │  • Gap detection     │
                          │  • HTML report gen   │
                          └──────────────────────┘
```

### Data Flow

1. **Configure** → Define dataset parameters in YAML (sample counts, parameter ranges, effect chains)
2. **Generate** → Pipeline creates audio WAVs + video MLT compositions + Audacity macros
3. **Label** → Every output gets a paired `.json` metadata file with full provenance
4. **Analyze** → Diversity scorer evaluates coverage and flags under-represented regions
5. **Iterate** → Use gap reports to refine configs and regenerate targeted samples

---

## Quick Start

### Prerequisites

- Python 3.11+
- System packages: `libsndfile1`, `ffmpeg` (optional, for video rendering)
- Optional: Audacity, LMMS, Ardour, Shotcut (for rendering generated project files)

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/ai-media-dataset-pipeline.git
cd ai-media-dataset-pipeline

# Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Install dev dependencies (for testing/linting)
pip install -r requirements-dev.txt
```

### Generate Your First Dataset

```bash
# Generate a small demo dataset (20 audio + 10 video samples)
python -m src.generate --config configs/sample_config.yaml --output output/

# Generate only audio samples
python -m src.generate --config configs/sample_config.yaml --output output/ --audio-only

# Generate a larger production dataset
python -m src.generate --config configs/production_audio.yaml --output datasets/prod_v1/

# Generate Audacity macro scripts for batch processing
python -m src.generate --config configs/audacity_batch.yaml --output output/ --audio-only
```

### Analyze Dataset Diversity

```bash
# Run diversity analysis
python -m src.analyze \
  --input output/ \
  --report output/reports/diversity.json \
  --config configs/sample_config.yaml

# Generate HTML visual report
python -m src.analyze \
  --input output/ \
  --report output/reports/diversity.json \
  --html output/reports/diversity.html
```

### Docker

```bash
# Build the image
docker build -t ai-media-pipeline .

# Generate a dataset
docker run -v $(pwd)/output:/app/output ai-media-pipeline

# Custom config
docker run -v $(pwd)/output:/app/output \
  -v $(pwd)/configs:/app/configs \
  ai-media-pipeline --config configs/production_audio.yaml --output output/
```

---

## Configuration Reference

Dataset profiles are YAML files that define every aspect of generation. The pipeline ships with several presets:

| Config | Purpose | Audio | Video |
|--------|---------|-------|-------|
| `sample_config.yaml` | Quick demo, CI testing | 20 samples | 10 clips |
| `production_audio.yaml` | Large-scale audio dataset | 500 samples | — |
| `production_video.yaml` | Large-scale video dataset | — | 200 clips |
| `audacity_batch.yaml` | Audacity macro generation | 50 + macros | — |
| `music_theory.yaml` | Music-focused (scales, chords) | 100 samples | — |
| `speech_augmentation.yaml` | Speech/noise augmentation | 200 samples | — |

See [docs/CONFIGURATION.md](docs/CONFIGURATION.md) for the full schema reference.

---

## Output Format

### Directory Structure

```
output/
├── audio/
│   ├── audio_0000.wav            # Generated audio sample
│   ├── audio_0000.json           # Paired metadata
│   ├── audio_0000.mid            # Source MIDI file
│   └── ...
├── video/
│   ├── video_0000.mlt            # MLT XML composition
│   ├── video_0000.json           # Paired metadata
│   └── ...
├── audacity/
│   ├── macros/                   # Audacity macro scripts
│   ├── pipe_commands/            # mod-script-pipe command files
│   └── batch_process.sh          # Batch processing shell script
├── ardour/
│   └── session_001/              # Ardour session directories
├── lmms/
│   └── project_001.mmp           # LMMS project files
├── reports/
│   ├── diversity.json            # Diversity analysis report
│   └── diversity.html            # Visual HTML report
└── manifest.json                 # Full dataset manifest
```

### Sample Metadata Schema

Every generated sample includes a paired JSON metadata file with complete provenance:

```json
{
  "id": "audio_0042",
  "type": "audio",
  "filename": "audio_0042.wav",
  "duration_sec": 5.217,
  "sample_rate": 44100,
  "bit_depth": 16,
  "generation_params": {
    "tempo_bpm": 120,
    "key": "G",
    "scale": "minor",
    "waveform": "sawtooth",
    "frequency_hz": 392.0,
    "effects_chain": [
      { "name": "reverb", "room_size": 0.45, "damping": 0.52 },
      { "name": "noise", "snr_db": 18.3, "noise_type": "pink" },
      { "name": "compression", "threshold_db": -18.0, "ratio": 4.2 }
    ]
  },
  "source_files": {
    "midi": "audio_0042.mid",
    "audacity_macro": "audacity/macros/effect_chain_042.txt"
  },
  "created_at": "2026-03-11T14:30:00.000Z",
  "pipeline_version": "1.0.0",
  "config_hash": "sha256:a1b2c3d4..."
}
```

---

## Tool Integration Details

### Audacity

The pipeline generates ready-to-use Audacity assets:

**Macro Scripts** (`.txt`) — Drop into Audacity's `Macros/` directory for batch effect processing.

**mod-script-pipe Commands** — For programmatic control of a running Audacity instance via named pipes.

**Batch Processing Script** — A shell script that drives Audacity headlessly across all generated samples.

See [docs/TOOLS_GUIDE.md](docs/TOOLS_GUIDE.md) for detailed integration instructions.

### LMMS

Generates `.mmp` project files with preconfigured instruments, note sequences, effect chains, and export settings.

### Ardour

Creates Ardour session directories with track routing, plugin assignments, gain staging, and export profiles.

### Shotcut / OpenShot (MLT)

Video compositions as MLT XML with multi-track layouts, parametric transitions, text overlays, and color grading filters.

---

## Diversity Analysis

The analyzer evaluates your dataset across multiple orthogonal axes:

| Dimension | What It Measures | Method |
|-----------|-----------------|--------|
| **Spectral Coverage** | Distribution across frequency/timbral space | Shannon entropy of parameter distributions |
| **Temporal Diversity** | Variation in duration and rhythm | Coefficient of variation |
| **Effects Coverage** | Diversity of processing chains | Unique combination ratio |
| **Visual Entropy** | Color/brightness variation in video | Pixel-level entropy |
| **Parameter Coverage** | Config space actually sampled | Observed vs. expected bins |
| **Gap Detection** | Under-represented regions | Missing bins analysis |

### Score Thresholds

| Range | Rating | Recommendation |
|-------|--------|---------------|
| 0.90–1.00 | Excellent | Dataset ready for training |
| 0.75–0.89 | Good | Minor gaps, suitable for most tasks |
| 0.50–0.74 | Fair | Notable gaps, increase sample count |
| 0.00–0.49 | Poor | Significant coverage issues |

---

## Project Structure

```
ai-media-dataset-pipeline/
├── .github/workflows/ci.yaml
├── configs/                      # 6 preset configurations
├── docs/                         # Architecture, config, tools, extending docs
├── examples/                     # Example outputs and templates
├── src/
│   ├── generate.py               # Main generation CLI
│   ├── analyze.py                # Diversity analysis CLI
│   ├── audio/                    # Audio engine (generator, effects, MIDI, Audacity, Ardour)
│   ├── video/                    # Video engine (compositor, MLT builder, overlays)
│   └── utils/                    # Config, metadata, diversity, HTML reports, hashing
├── tests/                        # Comprehensive test suite
├── Dockerfile
├── docker-compose.yaml
├── Makefile
├── pyproject.toml
├── CONTRIBUTING.md
├── CHANGELOG.md
└── README.md
```

---

## Performance

| Dataset Size | Audio | Video | Generation Time | Disk Usage |
|-------------|-------|-------|----------------|------------|
| Demo | 20 | 10 | ~3s | ~15 MB |
| Medium | 200 | 50 | ~25s | ~150 MB |
| Production | 1,000 | 200 | ~2min | ~800 MB |
| Large-scale | 5,000 | 500 | ~12min | ~4 GB |

---

## Roadmap

- [x] Core audio generation with DSP effects
- [x] MIDI generation for LMMS
- [x] MLT XML video composition
- [x] Diversity analysis with gap detection
- [x] Audacity macro generation
- [x] Ardour session templates
- [x] Docker support & GitHub Actions CI
- [ ] Parallel generation (multiprocessing)
- [ ] HuggingFace dataset export format
- [ ] Spectrogram visualization in reports
- [ ] Automated Shotcut rendering via `melt` CLI
- [ ] Plugin system for custom generators

---

## Citation

```bibtex
@software{ai_media_dataset_pipeline,
  title  = {AI Media Dataset Pipeline},
  year   = {2026},
  url    = {https://github.com/YOUR_USERNAME/ai-media-dataset-pipeline}
}
```

## License

MIT — see [LICENSE](LICENSE).

## Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.
