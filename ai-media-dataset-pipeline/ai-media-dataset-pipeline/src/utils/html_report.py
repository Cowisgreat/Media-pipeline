"""HTML diversity report generator.

Produces a standalone HTML file with visual charts and tables
summarizing dataset diversity metrics. Uses inline CSS and SVG
for zero-dependency viewing in any browser.
"""

from pathlib import Path
from typing import Any


def _score_color(score: float) -> str:
    """Map a 0-1 score to a color (red → yellow → green)."""
    if score >= 0.9:
        return "#22c55e"
    elif score >= 0.75:
        return "#84cc16"
    elif score >= 0.5:
        return "#eab308"
    else:
        return "#ef4444"


def _score_label(score: float) -> str:
    if score >= 0.9:
        return "Excellent"
    elif score >= 0.75:
        return "Good"
    elif score >= 0.5:
        return "Fair"
    else:
        return "Poor"


def _bar_svg(score: float, width: int = 300, height: int = 24) -> str:
    """Generate an inline SVG progress bar."""
    fill_width = int(score * width)
    color = _score_color(score)
    return f"""<svg width="{width}" height="{height}" style="vertical-align:middle">
  <rect x="0" y="0" width="{width}" height="{height}" rx="4" fill="#e5e7eb"/>
  <rect x="0" y="0" width="{fill_width}" height="{height}" rx="4" fill="{color}"/>
  <text x="{width // 2}" y="{height // 2 + 1}" text-anchor="middle" dominant-baseline="middle"
        font-size="12" font-family="monospace" fill="#1f2937" font-weight="bold">{score:.1%}</text>
</svg>"""


def _distribution_chart(data: dict, title: str, width: int = 400, height: int = 200) -> str:
    """Generate an SVG bar chart for a distribution."""
    if not data:
        return f"<p><em>No data for {title}</em></p>"

    items = sorted(data.items(), key=lambda x: str(x[0]))
    max_val = max(data.values()) if data.values() else 1
    bar_width = max(width // (len(items) + 1), 20)
    chart_height = height - 40

    bars = []
    for i, (label, count) in enumerate(items):
        bar_h = int((count / max_val) * chart_height) if max_val > 0 else 0
        x = 10 + i * (bar_width + 4)
        y = chart_height - bar_h + 10

        bars.append(f"""
    <rect x="{x}" y="{y}" width="{bar_width}" height="{bar_h}" rx="2" fill="#6366f1" opacity="0.85"/>
    <text x="{x + bar_width // 2}" y="{y - 4}" text-anchor="middle" font-size="10" fill="#4b5563">{count}</text>
    <text x="{x + bar_width // 2}" y="{height - 5}" text-anchor="middle" font-size="9" fill="#6b7280">{label}</text>""")

    total_width = 10 + len(items) * (bar_width + 4) + 10
    return f"""<div>
  <h4 style="margin:8px 0 4px 0;color:#374151">{title}</h4>
  <svg width="{total_width}" height="{height}">
    <line x1="10" y1="{chart_height + 10}" x2="{total_width - 10}" y2="{chart_height + 10}" stroke="#d1d5db" stroke-width="1"/>
    {"".join(bars)}
  </svg>
</div>"""


def generate_html_report(report: dict[str, Any], dataset_name: str = "Dataset") -> str:
    """Generate a standalone HTML diversity report.

    Args:
        report: Diversity report dict from generate_diversity_report().
        dataset_name: Name to display in the report header.

    Returns:
        Complete HTML document as a string.
    """
    overall = report.get("overall_diversity_score", 0)
    spectral = report.get("spectral_coverage", {})
    temporal = report.get("temporal_diversity", {})
    effects = report.get("effects_coverage", {})
    gaps = report.get("gaps", [])

    # Build score rows
    scores = [
        ("Overall Diversity", overall),
        ("Spectral Coverage", spectral.get("score", 0)),
        ("Temporal Diversity", temporal.get("score", 0)),
        ("Effects Coverage", effects.get("score", 0)),
    ]

    score_rows = ""
    for name, score in scores:
        color = _score_color(score)
        label = _score_label(score)
        score_rows += f"""
      <tr>
        <td style="padding:12px 16px;font-weight:500">{name}</td>
        <td style="padding:12px 16px">{_bar_svg(score)}</td>
        <td style="padding:12px 16px;text-align:center">
          <span style="background:{color};color:white;padding:2px 10px;border-radius:12px;font-size:12px;font-weight:600">{label}</span>
        </td>
      </tr>"""

    # Distribution charts
    dist_charts = ""
    if spectral.get("tempo_distribution"):
        dist_charts += _distribution_chart(spectral["tempo_distribution"], "Tempo Distribution (BPM)")
    if spectral.get("key_distribution"):
        dist_charts += _distribution_chart(spectral["key_distribution"], "Key Distribution")
    if spectral.get("waveform_distribution"):
        dist_charts += _distribution_chart(spectral["waveform_distribution"], "Waveform Distribution")

    # Gaps section
    gap_items = ""
    for gap in gaps:
        icon = "✓" if "Full" in gap or "coverage achieved" in gap else "⚠"
        color = "#22c55e" if icon == "✓" else "#f59e0b"
        gap_items += f'<li style="padding:6px 0;color:#374151"><span style="color:{color};font-weight:bold;margin-right:8px">{icon}</span>{gap}</li>'

    # Temporal stats
    temporal_stats = ""
    if temporal.get("mean_duration"):
        temporal_stats = f"""
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:12px">
      <div style="background:#f9fafb;padding:12px;border-radius:8px;text-align:center">
        <div style="font-size:11px;color:#6b7280;text-transform:uppercase">Mean Duration</div>
        <div style="font-size:20px;font-weight:700;color:#111827">{temporal['mean_duration']:.1f}s</div>
      </div>
      <div style="background:#f9fafb;padding:12px;border-radius:8px;text-align:center">
        <div style="font-size:11px;color:#6b7280;text-transform:uppercase">Std Dev</div>
        <div style="font-size:20px;font-weight:700;color:#111827">{temporal.get('std_duration', 0):.1f}s</div>
      </div>
      <div style="background:#f9fafb;padding:12px;border-radius:8px;text-align:center">
        <div style="font-size:11px;color:#6b7280;text-transform:uppercase">Min</div>
        <div style="font-size:20px;font-weight:700;color:#111827">{temporal.get('min_duration', 0):.1f}s</div>
      </div>
      <div style="background:#f9fafb;padding:12px;border-radius:8px;text-align:center">
        <div style="font-size:11px;color:#6b7280;text-transform:uppercase">Max</div>
        <div style="font-size:20px;font-weight:700;color:#111827">{temporal.get('max_duration', 0):.1f}s</div>
      </div>
    </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Diversity Report — {dataset_name}</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f3f4f6; color: #111827; line-height: 1.6; padding: 24px; }}
    .container {{ max-width: 960px; margin: 0 auto; }}
    .card {{ background: white; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); padding: 24px; margin-bottom: 20px; }}
    .card h2 {{ font-size: 18px; margin-bottom: 16px; color: #1f2937; border-bottom: 2px solid #e5e7eb; padding-bottom: 8px; }}
    .card h3 {{ font-size: 15px; margin: 16px 0 8px 0; color: #374151; }}
    table {{ width: 100%; border-collapse: collapse; }}
    tr:not(:last-child) {{ border-bottom: 1px solid #f3f4f6; }}
    .header {{ text-align: center; margin-bottom: 32px; }}
    .header h1 {{ font-size: 28px; color: #111827; margin-bottom: 4px; }}
    .header p {{ color: #6b7280; font-size: 14px; }}
    .big-score {{ font-size: 64px; font-weight: 800; text-align: center; margin: 16px 0; color: {_score_color(overall)}; }}
    .big-label {{ text-align: center; font-size: 16px; font-weight: 600; color: {_score_color(overall)}; margin-bottom: 8px; }}
    .stats-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 16px; }}
    .stat-box {{ background: #f9fafb; padding: 16px; border-radius: 8px; text-align: center; }}
    .stat-box .label {{ font-size: 11px; color: #6b7280; text-transform: uppercase; letter-spacing: 0.5px; }}
    .stat-box .value {{ font-size: 24px; font-weight: 700; color: #111827; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>🎬 Dataset Diversity Report</h1>
      <p>{dataset_name} — AI Media Dataset Pipeline</p>
    </div>

    <!-- Overview Card -->
    <div class="card">
      <div class="big-score">{overall:.0%}</div>
      <div class="big-label">{_score_label(overall)}</div>
      <div class="stats-grid">
        <div class="stat-box">
          <div class="label">Total Samples</div>
          <div class="value">{report.get('total_samples', 0)}</div>
        </div>
        <div class="stat-box">
          <div class="label">Audio Samples</div>
          <div class="value">{report.get('audio_samples', 0)}</div>
        </div>
        <div class="stat-box">
          <div class="label">Video Samples</div>
          <div class="value">{report.get('video_samples', 0)}</div>
        </div>
      </div>
    </div>

    <!-- Scores Card -->
    <div class="card">
      <h2>Diversity Scores</h2>
      <table>{score_rows}
      </table>
    </div>

    <!-- Distributions Card -->
    <div class="card">
      <h2>Parameter Distributions</h2>
      {dist_charts}
      {temporal_stats}
    </div>

    <!-- Gaps Card -->
    <div class="card">
      <h2>Coverage Gaps</h2>
      <ul style="list-style:none;padding:0">{gap_items}</ul>
    </div>

    <div style="text-align:center;color:#9ca3af;font-size:12px;margin-top:24px">
      Generated by AI Media Dataset Pipeline
    </div>
  </div>
</body>
</html>"""


def save_html_report(report: dict[str, Any], output_path: str | Path, dataset_name: str = "Dataset") -> Path:
    """Generate and save an HTML diversity report."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    html = generate_html_report(report, dataset_name)
    output_path.write_text(html)
    return output_path
