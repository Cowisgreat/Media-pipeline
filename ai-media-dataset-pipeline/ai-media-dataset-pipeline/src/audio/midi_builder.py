"""MIDI file generation for LMMS-compatible project creation.

Generates MIDI files with controlled musical parameters (key, tempo,
instrument) that can be imported into LMMS for rendering.
"""

from pathlib import Path

import mido

# MIDI note numbers for C4 octave
NOTE_MAP = {
    "C": 60, "D": 62, "E": 64, "F": 65,
    "G": 67, "A": 69, "B": 71,
}

# Common scale intervals (semitones from root)
SCALES = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "pentatonic": [0, 2, 4, 7, 9],
    "blues": [0, 3, 5, 6, 7, 10],
}

# GM instrument program numbers
INSTRUMENTS = {
    "piano": 0,
    "electric_piano": 4,
    "organ": 19,
    "guitar": 25,
    "bass": 33,
    "strings": 48,
    "synth_lead": 80,
    "synth_pad": 88,
}


def build_scale(root: str, scale_type: str = "major", octave_range: int = 2) -> list[int]:
    """Build a list of MIDI note numbers for a given root and scale."""
    root_note = NOTE_MAP.get(root, 60)
    intervals = SCALES.get(scale_type, SCALES["major"])
    notes = []
    for octave_offset in range(-1, octave_range):
        for interval in intervals:
            note = root_note + interval + (octave_offset * 12)
            if 0 <= note <= 127:
                notes.append(note)
    return sorted(set(notes))


def generate_melody(
    scale_notes: list[int],
    num_notes: int = 16,
    rng: "np.random.Generator | None" = None,
) -> list[tuple[int, int, int]]:
    """Generate a simple random melody from scale notes.

    Returns:
        List of (note, velocity, duration_ticks) tuples.
    """
    import numpy as np

    if rng is None:
        rng = np.random.default_rng()

    melody = []
    durations = [120, 240, 480, 960]  # 16th, 8th, quarter, half (at 480 tpb)

    for _ in range(num_notes):
        note = int(rng.choice(scale_notes))
        velocity = int(rng.integers(60, 110))
        duration = int(rng.choice(durations))
        melody.append((note, velocity, duration))

    return melody


def create_midi(
    key: str = "C",
    tempo_bpm: int = 120,
    instrument: str = "piano",
    scale_type: str = "major",
    num_notes: int = 16,
    seed: int | None = None,
    output_path: str | Path | None = None,
) -> mido.MidiFile:
    """Create a MIDI file with a generated melody.

    Args:
        key: Root note (C, D, E, F, G, A, B).
        tempo_bpm: Tempo in beats per minute.
        instrument: GM instrument name.
        scale_type: Scale type (major, minor, pentatonic, blues).
        num_notes: Number of notes to generate.
        seed: Random seed for reproducibility.
        output_path: If provided, save the MIDI file here.

    Returns:
        mido.MidiFile object.
    """
    import numpy as np

    rng = np.random.default_rng(seed)
    ticks_per_beat = 480

    mid = mido.MidiFile(ticks_per_beat=ticks_per_beat)
    track = mido.MidiTrack()
    mid.tracks.append(track)

    # Set tempo
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(tempo_bpm), time=0))

    # Set instrument
    program = INSTRUMENTS.get(instrument, 0)
    track.append(mido.Message("program_change", program=program, time=0))

    # Generate melody
    scale_notes = build_scale(key, scale_type)
    melody = generate_melody(scale_notes, num_notes, rng)

    # Write notes
    for note, velocity, duration in melody:
        track.append(mido.Message("note_on", note=note, velocity=velocity, time=0))
        track.append(mido.Message("note_off", note=note, velocity=0, time=duration))

    # End of track
    track.append(mido.MetaMessage("end_of_track", time=0))

    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        mid.save(str(output_path))

    return mid


def midi_to_duration_sec(mid: mido.MidiFile) -> float:
    """Calculate the total duration of a MIDI file in seconds."""
    return mid.length
