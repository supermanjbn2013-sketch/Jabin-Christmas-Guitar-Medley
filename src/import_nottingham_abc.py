#!/usr/bin/env python3
"""Convert selected traditional Nottingham ABC carols into C-major MIDI melody JSON.

The source ABC collection is separately GPL-3.0 licensed. Converted tune data
remain under GPL-3.0; this script is project code and does not change the
license of the rest of the renderer.
"""
from __future__ import annotations
import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pretty_midi

# ABC reference number -> (catalog number, public-facing title, semitone shift).
# Major keys are moved to C; E-minor is moved to A-minor, sharing C major's
# key signature and diatonic pitch collection.
SELECTED = {
    1: (32, "The Boar's Head Carol", 0),             # C major
    3: (13, "Good King Wenceslas", -7),              # G -> C
    4: (11, "God Rest Ye Merry, Gentlemen", 5),      # E minor -> A minor
    5: (12, "Good Christian Men, Rejoice", -5),      # F -> C
    13: (44, "We Three Kings", 5),                   # E minor -> A minor
}
DEFAULT_CHORDS = ["C", "G7", "Am", "F", "C", "Dm", "G7", "C"]


def split_tunes(source: str) -> dict[int, str]:
    chunks = re.split(r"(?m)(?=^X:\s*\d+\s*$)", source)
    found = {}
    for chunk in chunks:
        match = re.search(r"(?m)^X:\s*(\d+)\s*$", chunk)
        if match:
            found[int(match.group(1))] = chunk.strip() + "\n"
    return found


def make_single_tune(chunk: str, transpose: int) -> str:
    lines = chunk.splitlines()
    # Each extracted file contains exactly one tune. Renumber it X:1 because
    # abc2midi's positional tune selector is the ABC X: reference number,
    # not the tune's position in the extracted source collection.
    for index, line in enumerate(lines):
        if re.match(r"^X:\\s*\\d+\\s*$", line):
            lines[index] = "X:1"
            break
    # Put the MIDI transpose directive after the first K: field, before music.
    key_index = next((i for i, line in enumerate(lines) if line.startswith("K:")), None)
    if key_index is None:
        raise ValueError("Selected ABC tune has no K: key field.")
    lines.insert(key_index + 1, f"%%MIDI transpose {transpose}")
    return "\n".join(lines) + "\n"


def midi_events(path: Path) -> list[dict]:
    midi = pretty_midi.PrettyMIDI(str(path))
    notes = sorted((n for inst in midi.instruments if not inst.is_drum
                    for n in inst.notes), key=lambda n: (n.start, n.pitch))
    if not notes:
        raise ValueError(f"No melody notes produced from {path.name}")
    # The selected ABC tunes are single-line melodies. Collapse any parser
    # overlap to a clean lead line and preserve explicit gaps as rests.
    resolution = midi.resolution
    result = []
    previous_end = 0.0
    for note in notes:
        start = midi.time_to_tick(note.start) / resolution
        end = midi.time_to_tick(note.end) / resolution
        if start < previous_end - 0.02:
            continue
        if start > previous_end + 0.04:
            result.append({"rest": True, "d": round(start - previous_end, 4)})
        duration = max(0.08, end - start)
        result.append({"n": int(note.pitch), "d": round(duration, 4), "v": 94})
        previous_end = end
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("data/sources/nottingham-xmas.abc"))
    parser.add_argument("--output", type=Path, default=Path("dist/nottingham-carols.json"))
    args = parser.parse_args()
    converter = shutil.which("abc2midi")
    if not converter:
        raise SystemExit("abc2midi is required (install the abcmidi package).")
    source = args.input.read_text(encoding="utf-8")
    tunes = split_tunes(source)
    songs = []
    with tempfile.TemporaryDirectory() as temp:
        tempdir = Path(temp)
        for ref, (catalog, title, transpose) in SELECTED.items():
            if ref not in tunes:
                raise SystemExit(f"ABC tune X:{ref} is missing.")
            abc_path = tempdir / f"tune-{ref}.abc"
            midi_path = tempdir / f"tune-{ref}.mid"
            abc_path.write_text(make_single_tune(tunes[ref], transpose), encoding="utf-8")
            completed = subprocess.run([converter, str(abc_path), "1", "-Q", "112",
                                        "-NGUI", "-o", str(midi_path)],
                                       check=True, capture_output=True, text=True)
            if not midi_path.exists():
                raise RuntimeError(
                    f"abc2midi did not create {midi_path.name}. "
                    f"stdout={completed.stdout!r} stderr={completed.stderr!r}"
                )
            melody = midi_events(midi_path)
            pitches = [event["n"] for event in melody if "n" in event]
            non_diatonic = sorted({p % 12 for p in pitches} - {0, 2, 4, 5, 7, 9, 11})
            if non_diatonic:
                raise ValueError(f"{title}: unexpected non-C-major pitch classes {non_diatonic}")
            total_beats = sum(float(event["d"]) for event in melody)
            songs.append({
                "catalog_number": catalog,
                "title": title,
                "source": "Nottingham Music Database Christmas ABC collection",
                "source_tune_number": ref,
                "source_key_transposed_to": "C major / A minor",
                "tempo": 112,
                "bars": max(1, round(total_beats / 4)),
                "chords": DEFAULT_CHORDS,
                "melody": melody,
            })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({
        "key": "C major",
        "license": "GPL-3.0-or-later (derived tune data)",
        "songs": songs,
    }, indent=2) + "\n", encoding="utf-8")
    print(f"Converted {len(songs)} traditional carols to {args.output}")


if __name__ == "__main__":
    main()
