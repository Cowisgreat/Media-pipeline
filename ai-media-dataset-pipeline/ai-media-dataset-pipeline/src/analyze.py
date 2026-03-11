"""CLI entrypoint for dataset diversity analysis."""

import json
from pathlib import Path

import click

from .utils.config import load_config
from .utils.diversity import generate_diversity_report, save_report
from .utils.metadata import collect_dataset_manifest


@click.command()
@click.option(
    "--input", "-i", "input_dir",
    required=True,
    type=click.Path(exists=True),
    help="Input directory containing generated dataset.",
)
@click.option(
    "--report", "-r",
    required=True,
    type=click.Path(),
    help="Output path for the diversity report JSON.",
)
@click.option(
    "--config", "-c",
    type=click.Path(exists=True),
    help="Optional config file to check parameter coverage against.",
)
def analyze(input_dir: str, report: str, config: str | None):
    """Analyze dataset diversity and identify coverage gaps."""
    input_path = Path(input_dir)
    click.echo(f"Analyzing dataset in: {input_path}")

    # Collect all metadata
    metadata = collect_dataset_manifest(input_path)
    click.echo(f"  Found {len(metadata)} sample metadata files")

    if not metadata:
        click.echo("  No metadata found — nothing to analyze.")
        return

    # Load config for gap analysis if provided
    config_variations = None
    if config:
        cfg = load_config(config)
        config_variations = cfg.audio.variations

    # Generate report
    diversity = generate_diversity_report(metadata, config_variations)

    # Save report
    report_path = save_report(diversity, report)

    # Print summary
    click.echo()
    click.echo("=== Diversity Report ===")
    click.echo(f"  Overall score: {diversity['overall_diversity_score']:.2%}")
    click.echo(f"  Spectral coverage: {diversity['spectral_coverage']['score']:.2%}")
    click.echo(f"  Temporal diversity: {diversity['temporal_diversity']['score']:.2%}")
    click.echo(f"  Effects coverage: {diversity['effects_coverage']['score']:.2%}")

    if "gaps" in diversity:
        click.echo()
        click.echo("  Gaps identified:")
        for gap in diversity["gaps"]:
            click.echo(f"    - {gap}")

    click.echo()
    click.echo(f"Full report saved to: {report_path}")


if __name__ == "__main__":
    analyze()
