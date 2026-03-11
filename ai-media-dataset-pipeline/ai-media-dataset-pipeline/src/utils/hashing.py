"""Configuration hashing for dataset reproducibility.

Provides deterministic hashing of configuration files so that
generated datasets can be traced back to their exact config.
The hash is stored in the dataset manifest for provenance tracking.
"""

import hashlib
import json
from pathlib import Path
from typing import Any

import yaml


def hash_config(config_path: str | Path) -> str:
    """Compute a deterministic SHA-256 hash of a config file.

    The hash is computed over the normalized YAML content (parsed and
    re-serialized as sorted JSON) to ensure that semantically identical
    configs produce the same hash regardless of formatting or key order.

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        SHA-256 hex digest prefixed with 'sha256:'.
    """
    config_path = Path(config_path)
    with open(config_path) as f:
        data = yaml.safe_load(f)

    # Normalize: sort keys, serialize as compact JSON
    normalized = json.dumps(data, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def hash_dict(data: dict[str, Any]) -> str:
    """Compute a deterministic hash of a dictionary.

    Args:
        data: Dictionary to hash.

    Returns:
        SHA-256 hex digest prefixed with 'sha256:'.
    """
    normalized = json.dumps(data, sort_keys=True, separators=(",", ":"), default=str)
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def verify_config(config_path: str | Path, expected_hash: str) -> bool:
    """Verify that a config file matches an expected hash.

    Args:
        config_path: Path to the config file.
        expected_hash: Expected hash string (with 'sha256:' prefix).

    Returns:
        True if the hashes match.
    """
    actual = hash_config(config_path)
    return actual == expected_hash
