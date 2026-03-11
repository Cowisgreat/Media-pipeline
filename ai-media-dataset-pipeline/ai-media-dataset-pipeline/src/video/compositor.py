"""Video scene composition and generation.

Generates video compositions as MLT XML files with controlled parameters
(transitions, overlays, color grades) and paired metadata for AI training.
"""

from pathlib import Path
from typing import Any

import numpy as np

from ..utils.metadata import create_metadata, save_metadata
from .mlt_builder import build_composition, save_mlt


# Color palette presets for different "grades"
COLOR_GRADES = {
    "neutral": {
        "palette": ["#1a1a2e", "#16213e", "#0f3460", "#533483", "#e94560"],
        "brightness": 1.0,
    },
    "warm": {
        "palette": ["#2d132c", "#801336", "#c72c41", "#ee4540", "#f5a623"],
        "brightness": 1.05,
    },
    "cool": {
        "palette": ["#0d1b2a", "#1b263b", "#415a77", "#778da9", "#e0e1dd"],
        "brightness": 0.95,
    },
    "high_contrast": {
        "palette": ["#000000", "#14213d", "#fca311", "#e5e5e5", "#ffffff"],
        "brightness": 1.1,
    },
}

OVERLAY_TEXTS = [
    "Scene {n}", "Chapter {n}", "Act {n}",
    "Sample Text Overlay", "Training Data Label",
    "Transition Demo", "Visual Test Pattern",
    "AI Dataset Sample", "Generated Content",
]

TRANSITION_TYPES = ["cut", "fade", "dissolve", "wipe"]


def _generate_scenes(
    num_scenes: int,
    fps: int,
    duration_range: tuple[float, float],
    color_grade: str,
    use_text: bool,
    transitions: list[str],
    rng: np.random.Generator,
) -> list[dict]:
    """Generate a list of scene descriptions."""
    grade = COLOR_GRADES.get(color_grade, COLOR_GRADES["neutral"])
    palette = grade["palette"]

    scenes = []
    for i in range(num_scenes):
        duration_sec = float(rng.uniform(*duration_range))
        duration_frames = int(duration_sec * fps)

        scene = {
            "color": palette[i % len(palette)],
            "duration_frames": max(duration_frames, fps),  # at least 1 second
            "transition_to_next": str(rng.choice(transitions)),
        }

        if use_text:
            text_template = OVERLAY_TEXTS[i % len(OVERLAY_TEXTS)]
            scene["text"] = text_template.format(n=i + 1)

        scenes.append(scene)

    return scenes


def generate_video_sample(
    sample_id: str,
    resolution: tuple[int, int],
    fps: int,
    duration_range: tuple[float, float],
    variations: dict,
    rng: np.random.Generator,
    output_dir: Path,
    pipeline_version: str = "0.1.0",
) -> dict[str, Any]:
    """Generate a single video composition sample with metadata.

    Args:
        sample_id: Unique identifier.
        resolution: (width, height).
        fps: Frames per second.
        duration_range: (min_sec, max_sec) per scene.
        variations: Config variations dict.
        rng: Random generator.
        output_dir: Output directory.
        pipeline_version: Version string.

    Returns:
        Metadata dict.
    """
    transitions = variations.get("transitions", TRANSITION_TYPES)
    color_grades = variations.get("color_grades", list(COLOR_GRADES.keys()))
    use_text = variations.get("text_overlays", True)

    color_grade = str(rng.choice(color_grades))
    num_scenes = int(rng.integers(3, 8))

    scenes = _generate_scenes(
        num_scenes=num_scenes,
        fps=fps,
        duration_range=duration_range,
        color_grade=color_grade,
        use_text=use_text,
        transitions=transitions,
        rng=rng,
    )

    # Build MLT XML composition
    mlt = build_composition(scenes, resolution, fps)

    # Save MLT file
    mlt_filename = f"{sample_id}.mlt"
    output_dir.mkdir(parents=True, exist_ok=True)
    save_mlt(mlt, output_dir / mlt_filename)

    # Calculate total duration
    total_frames = sum(s["duration_frames"] for s in scenes)
    total_duration = total_frames / fps

    # Build metadata
    scene_metadata = []
    frame_cursor = 0
    for i, scene in enumerate(scenes):
        scene_metadata.append({
            "scene_index": i,
            "start_frame": frame_cursor,
            "end_frame": frame_cursor + scene["duration_frames"],
            "color": scene["color"],
            "text_overlay": scene.get("text"),
            "transition_to_next": scene.get("transition_to_next", "cut"),
        })
        frame_cursor += scene["duration_frames"]

    gen_params = {
        "color_grade": color_grade,
        "num_scenes": num_scenes,
        "transitions_used": list({s.get("transition_to_next") for s in scenes}),
        "text_overlays_enabled": use_text,
        "scenes": scene_metadata,
    }

    meta = create_metadata(
        sample_id=sample_id,
        sample_type="video",
        filename=mlt_filename,
        duration_sec=total_duration,
        generation_params=gen_params,
        pipeline_version=pipeline_version,
        extra={
            "resolution": list(resolution),
            "fps": fps,
            "total_frames": total_frames,
        },
    )

    save_metadata(meta, output_dir / f"{sample_id}.json")
    return meta


def generate_video_batch(
    config: "VideoConfig",
    output_dir: str | Path,
    seed: int = 42,
    pipeline_version: str = "0.1.0",
) -> list[dict[str, Any]]:
    """Generate a batch of video compositions.

    Args:
        config: Video generation configuration.
        output_dir: Output directory.
        seed: Random seed.
        pipeline_version: Version string.

    Returns:
        List of metadata dicts.
    """
    from tqdm import tqdm

    rng = np.random.default_rng(seed)
    output_dir = Path(output_dir)
    results = []

    for i in tqdm(range(config.count), desc="Generating video"):
        sample_id = f"video_{i:04d}"
        meta = generate_video_sample(
            sample_id=sample_id,
            resolution=config.resolution,
            fps=config.fps,
            duration_range=config.duration_range,
            variations=config.variations,
            rng=rng,
            output_dir=output_dir,
            pipeline_version=pipeline_version,
        )
        results.append(meta)

    return results
