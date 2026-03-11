"""MLT XML generation for Shotcut/OpenShot video composition.

Generates MLT framework XML files that describe video compositions
with transitions, filters, and text overlays. These XML files can be
opened directly in Shotcut or processed via the `melt` CLI.
"""

from pathlib import Path
from xml.etree import ElementTree as ET


def create_mlt_profile(
    width: int = 1920,
    height: int = 1080,
    fps: int = 30,
) -> ET.Element:
    """Create an MLT profile element."""
    profile = ET.Element("profile")
    profile.set("description", f"{width}x{height} {fps}fps")
    profile.set("width", str(width))
    profile.set("height", str(height))
    profile.set("progressive", "1")
    profile.set("sample_aspect_num", "1")
    profile.set("sample_aspect_den", "1")
    profile.set("display_aspect_num", str(width))
    profile.set("display_aspect_den", str(height))
    profile.set("frame_rate_num", str(fps))
    profile.set("frame_rate_den", "1")
    return profile


def create_color_producer(
    mlt_root: ET.Element,
    producer_id: str,
    color: str = "#000000",
    duration_frames: int = 150,
) -> ET.Element:
    """Create a solid color producer (clip)."""
    producer = ET.SubElement(mlt_root, "producer", id=producer_id)
    ET.SubElement(producer, "property", name="length").text = str(duration_frames)
    ET.SubElement(producer, "property", name="resource").text = color
    ET.SubElement(producer, "property", name="mlt_service").text = "color"
    return producer


def create_text_producer(
    mlt_root: ET.Element,
    producer_id: str,
    text: str,
    font_size: int = 72,
    color: str = "#FFFFFF",
    bg_color: str = "#00000000",
    duration_frames: int = 150,
) -> ET.Element:
    """Create a text overlay producer using the pango service."""
    producer = ET.SubElement(mlt_root, "producer", id=producer_id)
    ET.SubElement(producer, "property", name="length").text = str(duration_frames)
    ET.SubElement(producer, "property", name="mlt_service").text = "pango"
    ET.SubElement(producer, "property", name="text").text = text
    ET.SubElement(producer, "property", name="fgcolour").text = color
    ET.SubElement(producer, "property", name="bgcolour").text = bg_color
    ET.SubElement(producer, "property", name="size").text = str(font_size)
    return producer


def create_transition(
    mlt_root: ET.Element,
    transition_type: str = "fade",
    a_track: int = 0,
    b_track: int = 1,
    in_frame: int = 0,
    out_frame: int = 30,
) -> ET.Element:
    """Create a transition between two tracks."""
    transition = ET.SubElement(mlt_root, "transition")
    ET.SubElement(transition, "property", name="a_track").text = str(a_track)
    ET.SubElement(transition, "property", name="b_track").text = str(b_track)
    ET.SubElement(transition, "property", name="in").text = str(in_frame)
    ET.SubElement(transition, "property", name="out").text = str(out_frame)

    if transition_type == "fade":
        ET.SubElement(transition, "property", name="mlt_service").text = "luma"
    elif transition_type == "dissolve":
        ET.SubElement(transition, "property", name="mlt_service").text = "luma"
        ET.SubElement(transition, "property", name="softness").text = "1.0"
    elif transition_type == "wipe":
        ET.SubElement(transition, "property", name="mlt_service").text = "luma"
        ET.SubElement(transition, "property", name="resource").text = "%luma01.pgm"
    else:  # cut
        ET.SubElement(transition, "property", name="mlt_service").text = "mix"

    return transition


def create_brightness_filter(
    mlt_root: ET.Element,
    track: int = 0,
    brightness: float = 1.0,
) -> ET.Element:
    """Create a brightness/contrast filter for color grading."""
    filt = ET.SubElement(mlt_root, "filter")
    ET.SubElement(filt, "property", name="mlt_service").text = "brightness"
    ET.SubElement(filt, "property", name="track").text = str(track)
    ET.SubElement(filt, "property", name="start").text = str(brightness)
    return filt


def build_composition(
    scenes: list[dict],
    resolution: tuple[int, int] = (1920, 1080),
    fps: int = 30,
) -> ET.Element:
    """Build a complete MLT XML composition from scene descriptions.

    Args:
        scenes: List of scene dicts with keys:
            - color: background color hex string
            - duration_frames: scene duration in frames
            - text: optional overlay text
            - transition_to_next: transition type (fade/dissolve/wipe/cut)
        resolution: (width, height) tuple.
        fps: Frames per second.

    Returns:
        Root MLT XML Element.
    """
    mlt = ET.Element("mlt")
    mlt.append(create_mlt_profile(resolution[0], resolution[1], fps))

    # Create producers for each scene
    for i, scene in enumerate(scenes):
        create_color_producer(
            mlt,
            producer_id=f"bg_{i}",
            color=scene.get("color", "#000000"),
            duration_frames=scene.get("duration_frames", fps * 3),
        )
        if scene.get("text"):
            create_text_producer(
                mlt,
                producer_id=f"text_{i}",
                text=scene["text"],
                duration_frames=scene.get("duration_frames", fps * 3),
            )

    # Create playlist (timeline)
    playlist = ET.SubElement(mlt, "playlist", id="main")
    frame_cursor = 0
    for i, scene in enumerate(scenes):
        dur = scene.get("duration_frames", fps * 3)
        entry = ET.SubElement(playlist, "entry", producer=f"bg_{i}")
        entry.set("in", "0")
        entry.set("out", str(dur - 1))

        # Add transition to next scene
        if i < len(scenes) - 1:
            trans_type = scene.get("transition_to_next", "cut")
            trans_frames = min(fps, dur // 2)
            create_transition(
                mlt,
                transition_type=trans_type,
                in_frame=frame_cursor + dur - trans_frames,
                out_frame=frame_cursor + dur,
            )
        frame_cursor += dur

    return mlt


def save_mlt(mlt_element: ET.Element, output_path: str | Path) -> Path:
    """Save MLT XML to file."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tree = ET.ElementTree(mlt_element)
    ET.indent(tree, space="  ")
    tree.write(str(output_path), xml_declaration=True, encoding="utf-8")
    return output_path
