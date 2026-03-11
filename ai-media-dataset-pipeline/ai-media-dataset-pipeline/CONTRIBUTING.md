# Contributing to AI Media Dataset Pipeline

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/ai-media-dataset-pipeline.git`
3. Create a virtual environment: `python -m venv .venv && source .venv/bin/activate`
4. Install dev dependencies: `pip install -r requirements-dev.txt`
5. Create a branch: `git checkout -b feature/my-feature`

## Development Workflow

### Running Tests

```bash
# Full test suite
pytest tests/ -v

# Specific test file
pytest tests/test_audio.py -v

# With coverage
pytest tests/ --cov=src --cov-report=html
```

### Code Formatting

This project uses Black for formatting and Ruff for linting:

```bash
# Format
black src/ tests/

# Lint
ruff check src/ tests/

# Type checking
mypy src/
```

### Pre-commit Checks

Before committing, ensure:
1. All tests pass: `pytest tests/ -v`
2. Code is formatted: `black --check src/ tests/`
3. Linting passes: `ruff check src/ tests/`
4. Types check: `mypy src/`

## Contribution Guidelines

### Code Style

- Follow PEP 8 (enforced by Black and Ruff)
- Use type hints for all function signatures
- Write docstrings for all public functions (Google style)
- Keep functions focused and under 50 lines where possible

### Documentation

- Update relevant docs in `docs/` for new features
- Add docstrings with Args, Returns, and example usage
- Update README.md if adding user-facing features
- Update CHANGELOG.md for all notable changes

### Testing

- Write tests for all new functionality
- Maintain existing test coverage
- Use descriptive test names that explain the behavior being tested
- Use pytest fixtures for shared test data

### Commit Messages

Use conventional commits:
```
feat: add flanger effect to audio engine
fix: correct reverb tail clipping at short durations
docs: add Ardour session setup guide
test: add integration tests for batch generation
refactor: extract effect chain sampling into utility
```

### Pull Request Process

1. Update documentation for any new or changed functionality
2. Add tests for new code paths
3. Ensure all CI checks pass
4. Write a clear PR description explaining what and why
5. Reference any related issues

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed architecture documentation before making structural changes.

## Adding New Components

See [docs/EXTENDING.md](docs/EXTENDING.md) for step-by-step guides on:
- Adding new audio effects
- Adding new video transitions
- Adding new tool integrations
- Adding new diversity dimensions

## Reporting Issues

When reporting bugs, please include:
- Python version and OS
- Config file used (or a minimal reproduction config)
- Complete error traceback
- Expected vs actual behavior

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
