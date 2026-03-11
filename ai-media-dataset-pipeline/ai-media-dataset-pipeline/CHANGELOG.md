# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-03-11

### Added
- Core audio generation engine with waveform synthesis (sine, square, sawtooth, triangle)
- DSP effects chain: reverb, noise injection, 3-band EQ, dynamic compression
- Extended effects: distortion, chorus, delay, tremolo, bitcrusher
- MIDI generation for LMMS compatibility (configurable key, tempo, scale, instrument)
- MLT XML video composition engine with multi-scene support
- Parametric video transitions: cut, fade, dissolve, wipe
- Text overlay generation (text cards, lower thirds, watermarks)
- Color grading presets: neutral, warm, cool, high contrast
- Audacity integration: macro scripts, mod-script-pipe commands, batch processing
- Ardour session XML generation with track routing and gain staging
- Per-sample JSON metadata with complete generation provenance
- Dataset manifest with global statistics
- Config hashing for reproducibility verification
- Multi-axis diversity analysis: spectral coverage, temporal diversity, effects coverage
- Parameter space gap detection
- HTML diversity report generator with inline SVG charts
- 6 preset configuration profiles (sample, production audio/video, Audacity batch, music theory, speech augmentation)
- Docker support with multi-stage build
- docker-compose for easy deployment
- GitHub Actions CI pipeline (Python 3.11 + 3.12)
- Comprehensive test suite (audio, video, diversity, config, Audacity, integration)
- Full documentation: architecture, configuration reference, tools guide, extending guide
- Makefile for common development tasks
- pyproject.toml for modern Python packaging

## [0.1.0] - 2026-03-01

### Added
- Initial prototype with basic audio generation
- Simple WAV output with metadata
- Proof of concept diversity scoring
