"""Structured metadata generation for dataset samples."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def create_metadata(
    sample_id: str,
    sample_type: str,
    filename: str,
    duration_sec: float,
    generation_params: dict[str, Any],
    pipeline_version: str = "0.1.0",
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a standardized metadata dict for a generated sample."""
    meta = {
        "id": sample_id,
        "type": sample_type,
        "filename": filename,
        "duration_sec": round(duration_sec, 3),
        "generation_params": generation_params,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "pipeline_version": pipeline_version,
    }
    if extra:
        meta.update(extra)
    return meta


def save_metadata(metadata: dict[str, Any], output_path: str | Path) -> Path:
    """Write metadata dict to a JSON file."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(metadata, f, indent=2)
    return output_path


def load_metadata(path: str | Path) -> dict[str, Any]:
    """Load metadata from a JSON file."""
    with open(path) as f:
        return json.load(f)


def collect_dataset_manifest(output_dir: str | Path) -> list[dict[str, Any]]:
    """Collect all metadata files in an output directory into a manifest."""
    output_dir = Path(output_dir)
    manifests = []
    for json_file in sorted(output_dir.rglob("*.json")):
        if json_file.name == "manifest.json" or json_file.name == "diversity.json":
            continue
        try:
            manifests.append(load_metadata(json_file))
        except (json.JSONDecodeError, OSError):
            continue
    return manifests
