"""CLI entrypoint for dataset generation."""

import json
import sys
from pathlib import Path

import click

from .audio.generator import generate_audio_batch
from .utils.config import load_config
from .utils.metadata import save_metadata
from .video.compositor import generate_video_batch


@click.command()
@click.option(
    "--config", "-c",
    required=True,
    type=click.Path(exists=True),
    help="Path to YAML configuration file.",
)
@click.option(
    "--output", "-o",
    required=True,
    type=click.Path(),
    help="Output directory for generated dataset.",
)
@click.option(
    "--audio-only",
    is_flag=True,
    help="Generate only audio samples.",
)
@click.option(
    "--video-only",
    is_flag=True,
    help="Generate only video compositions.",
)
def generate(config: str, output: str, audio_only: bool, video_only: bool):
    """Generate a synthetic audio/video dataset for AI training."""
    cfg = load_config(config)
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)

    all_metadata = []

    click.echo(f"Dataset: {cfg.name} (seed={cfg.seed}, v{cfg.version})")
    click.echo(f"Output: {output_dir}")
    click.echo()

    # Generate audio
    if not video_only:
        click.echo(f"Generating {cfg.audio.count} audio samples...")
        audio_dir = output_dir / "audio"
        audio_meta = generate_audio_batch(
            config=cfg.audio,
            output_dir=audio_dir,
            seed=cfg.seed,
            pipeline_version=cfg.version,
        )
        all_metadata.extend(audio_meta)
        click.echo(f"  -> {len(audio_meta)} audio samples written to {audio_dir}")

    # Generate video
    if not audio_only:
        click.echo(f"Generating {cfg.video.count} video compositions...")
        video_dir = output_dir / "video"
        video_meta = generate_video_batch(
            config=cfg.video,
            output_dir=video_dir,
            seed=cfg.seed + 1000,
            pipeline_version=cfg.version,
        )
        all_metadata.extend(video_meta)
        click.echo(f"  -> {len(video_meta)} video compositions written to {video_dir}")

    # Write manifest
    manifest_path = output_dir / "manifest.json"
    manifest = {
        "dataset_name": cfg.name,
        "version": cfg.version,
        "seed": cfg.seed,
        "total_samples": len(all_metadata),
        "audio_samples": sum(1 for m in all_metadata if m["type"] == "audio"),
        "video_samples": sum(1 for m in all_metadata if m["type"] == "video"),
        "samples": all_metadata,
    }
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)

    click.echo()
    click.echo(f"Dataset generation complete!")
    click.echo(f"  Total samples: {len(all_metadata)}")
    click.echo(f"  Manifest: {manifest_path}")


if __name__ == "__main__":
    generate()
