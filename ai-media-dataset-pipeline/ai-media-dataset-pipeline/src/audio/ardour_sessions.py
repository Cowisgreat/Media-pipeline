"""Ardour session XML generation.

Creates Ardour-compatible session directories with:
- Session XML defining tracks, routing, and plugins
- Audio pool references (interchange directory)
- Mixer state with gain staging
- Export profiles

These sessions can be opened directly in Ardour for further editing,
mixing, or rendering with Ardour's high-quality DSP engine.
"""

from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET


def create_session_xml(
    session_name: str,
    sample_rate: int = 48000,
    tracks: list[dict[str, Any]] | None = None,
) -> ET.Element:
    """Create an Ardour session XML document.

    Args:
        session_name: Name of the Ardour session.
        sample_rate: Session sample rate.
        tracks: List of track dicts with name, gain_db, audio_file keys.

    Returns:
        Root XML Element for the session.
    """
    if tracks is None:
        tracks = []

    # Session root
    session = ET.Element("Session")
    session.set("version", "7000")
    session.set("name", session_name)
    session.set("sample-rate", str(sample_rate))
    session.set("id-counter", str(100 + len(tracks) * 10))

    # Config section
    config = ET.SubElement(session, "Config")
    options = [
        ("output-auto-connect", "2"),
        ("input-auto-connect", "1"),
        ("audio-search-path", "interchange"),
        ("native-file-data-format", "FormatFloat"),
        ("native-file-header-format", "WAVE"),
    ]
    for name, value in options:
        opt = ET.SubElement(config, "Option")
        opt.set("name", name)
        opt.set("value", value)

    # Sources section
    sources = ET.SubElement(session, "Sources")
    for i, track in enumerate(tracks):
        audio_file = track.get("audio_file", f"track_{i}.wav")
        source = ET.SubElement(sources, "Source")
        source.set("id", str(100 + i))
        source.set("name", Path(audio_file).stem)
        source.set("type", "audio")
        source.set("channel", "0")
        source.set("origin", f"interchange/{session_name}/audiofiles/{audio_file}")

    # Routes (tracks)
    routes = ET.SubElement(session, "Routes")
    for i, track in enumerate(tracks):
        route = ET.SubElement(routes, "Route")
        route.set("id", str(200 + i))
        route.set("name", track.get("name", f"Track {i + 1}"))
        route.set("default-type", "audio")
        route.set("active", "yes")

        # Gain processor
        processor = ET.SubElement(route, "Processor")
        processor.set("id", str(300 + i))
        processor.set("name", "Amp")
        processor.set("type", "amp")
        processor.set("active", "yes")

        gain_db = track.get("gain_db", 0.0)
        gain_coeff = 10 ** (gain_db / 20)
        controllable = ET.SubElement(processor, "Controllable")
        controllable.set("name", "gaincontrol")
        controllable.set("value", str(round(gain_coeff, 6)))

        # Pan processor
        panner = ET.SubElement(route, "Processor")
        panner.set("id", str(400 + i))
        panner.set("name", "Panner")
        panner.set("type", "panner")

        pan_value = track.get("pan", 0.5)
        pan_ctrl = ET.SubElement(panner, "Controllable")
        pan_ctrl.set("name", "pan-azimuth")
        pan_ctrl.set("value", str(pan_value))

    # Master bus
    master = ET.SubElement(routes, "Route")
    master.set("id", str(200 + len(tracks)))
    master.set("name", "Master")
    master.set("default-type", "audio")
    master.set("flags", "MasterOut")

    master_amp = ET.SubElement(master, "Processor")
    master_amp.set("name", "Amp")
    master_amp.set("type", "amp")
    master_ctrl = ET.SubElement(master_amp, "Controllable")
    master_ctrl.set("name", "gaincontrol")
    master_ctrl.set("value", "1.0")

    return session


def create_session_directory(
    session_name: str,
    output_dir: Path,
    sample_rate: int = 48000,
    tracks: list[dict[str, Any]] | None = None,
    audio_files: list[str] | None = None,
) -> Path:
    """Create a complete Ardour session directory.

    Args:
        session_name: Session name.
        output_dir: Parent directory for the session.
        sample_rate: Session sample rate.
        tracks: Track configuration list.
        audio_files: Paths to audio files to link into the session pool.

    Returns:
        Path to the created session directory.
    """
    session_dir = output_dir / session_name
    session_dir.mkdir(parents=True, exist_ok=True)

    # Create interchange directory for audio pool
    audio_pool = session_dir / "interchange" / session_name / "audiofiles"
    audio_pool.mkdir(parents=True, exist_ok=True)

    # Create analysis directory
    (session_dir / "analysis").mkdir(exist_ok=True)

    # Create dead directory (for deleted regions)
    (session_dir / "dead").mkdir(exist_ok=True)

    # Create export directory
    (session_dir / "export").mkdir(exist_ok=True)

    # Build track list from audio files if not provided
    if tracks is None and audio_files:
        tracks = []
        for i, af in enumerate(audio_files):
            tracks.append({
                "name": Path(af).stem,
                "audio_file": Path(af).name,
                "gain_db": 0.0,
                "pan": 0.5,
            })

    # Generate session XML
    session_xml = create_session_xml(session_name, sample_rate, tracks or [])
    tree = ET.ElementTree(session_xml)
    ET.indent(tree, space="  ")

    session_file = session_dir / f"{session_name}.ardour"
    tree.write(str(session_file), xml_declaration=True, encoding="utf-8")

    # Create instant.xml (recent state)
    instant = ET.Element("instant")
    ET.SubElement(instant, "just_hierarchical_state")
    instant_tree = ET.ElementTree(instant)
    (session_dir / "instant.xml").write_bytes(
        ET.tostring(instant, xml_declaration=True, encoding="utf-8")
    )

    return session_dir


def generate_ardour_sessions(
    config: dict[str, Any],
    audio_files: list[str],
    output_dir: Path,
    batch_size: int = 10,
) -> list[Path]:
    """Generate multiple Ardour sessions grouping audio files.

    Args:
        config: Ardour config section.
        audio_files: List of generated audio file paths.
        output_dir: Output directory for sessions.
        batch_size: Number of tracks per session.

    Returns:
        List of created session directory paths.
    """
    if not config.get("generate_sessions", False):
        return []

    sample_rate = config.get("sample_rate", 48000)
    ardour_dir = output_dir / "ardour"
    sessions = []

    for i in range(0, len(audio_files), batch_size):
        batch = audio_files[i:i + batch_size]
        session_name = f"session_{i // batch_size + 1:03d}"

        session_path = create_session_directory(
            session_name=session_name,
            output_dir=ardour_dir,
            sample_rate=sample_rate,
            audio_files=batch,
        )
        sessions.append(session_path)

    return sessions
