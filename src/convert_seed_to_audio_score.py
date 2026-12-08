#!/usr/bin/env python3
"""Convert verified carol excerpts and chord charts into direct sampled-audio note events."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

CHORDS = {
    "C": [48, 55, 60, 64],
    "G": [43, 50, 55, 59],
    "Am": [45, 52, 57, 60],
    "F": [41, 48, 53, 57],
    "Dm": [50, 57, 62, 65],
    "Em": [40, 47, 52, 55],
    "E7": [40, 47, 50, 56],
    "G7": [43, 50, 53, 59],
    "A7": [45, 52, 55, 61],
    "D7": [50, 54, 57, 60],
}


def convert(source: dict) -> dict:
    songs = []
    for song in source.get("songs", []):
        title = song["title"]
        bpm = int(song.get("tempo", 100))
        if not 50 <= bpm <= 180:
            raise ValueError(f"{title}: tempo must be between 50 and 180 BPM.")
        seconds_per_beat = 60.0 / bpm
        events = []
        beat_cursor = 0.0
        for note in song.get("melody", []):
            pitch = int(note["n"])
            beats = float(note["d"])
            if not 40 <= pitch <= 83 or beats <= 0:
                raise ValueError(f"{title}: invalid melody note or duration.")
            # Original source velocities are normalized into a restrained fingerstyle range.
            velocity = max(38, min(62, round(46 + (int(note.get("v", 88)) - 86) * 0.55)))
            events.append({
                "start": round(beat_cursor * seconds_per_beat, 5),
                "duration": round(beats * seconds_per_beat, 5),
                "note": pitch,
                "velocity": velocity,
                "role": "melody",
            })
            beat_cursor += beats

        progression = song.get("chords", [])
        if not progression:
            raise ValueError(f"{title}: chord progression is missing.")
        bars = int(song.get("bars", max(1, round(beat_cursor / 4))))
        for bar in range(bars):
            chord_name = progression[bar % len(progression)]
            if chord_name not in CHORDS:
                raise ValueError(f"{title}: unsupported chord '{chord_name}'.")
            tones = CHORDS[chord_name]
            bar_start = bar * 4.0 * seconds_per_beat
            root = tones[0]
            if root < 40:
                root += 12
            # Soft bass support on beats one and three.
            for offset in (0.0, 2.0):
                events.append({
                    "start": round(bar_start + offset * seconds_per_beat, 5),
                    "duration": round(1.5 * seconds_per_beat, 5),
                    "note": root,
                    "velocity": 30,
                    "role": "bass",
                })
            # Gentle broken-chord fingerpicking; no drums or dance rhythm.
            pattern = (2, 1, 3, 2)
            for step, tone_index in enumerate(pattern):
                events.append({
                    "start": round(bar_start + (0.5 + step) * seconds_per_beat, 5),
                    "duration": round(0.75 * seconds_per_beat, 5),
                    "note": tones[tone_index],
                    "velocity": 28 + (step % 2) * 2,
                    "role": "arpeggio",
                })

        events.sort(key=lambda item: (item["start"], item["role"] == "melody"))
        songs.append({
            "title": title,
            "tempo": bpm,
            "gap_after": 2.2,
            "events": events,
        })
    if not songs:
        raise ValueError("No verified seed arrangements were found.")
    return {
        "title": "Verified public-domain carol excerpts — sampled nylon guitar",
        "key": source.get("key", "C major"),
        "style": "gentle romantic classical-guitar fingerstyle",
        "source_note": source.get("source_note", ""),
        "songs": songs,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/verified_seed_arrangements.json"))
    parser.add_argument("--output", type=Path, default=Path("dist/seed-audio-score.json"))
    args = parser.parse_args()
    source = json.loads(args.input.read_text(encoding="utf-8"))
    result = convert(source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Converted {len(result['songs'])} verified excerpts into {sum(len(s['events']) for s in result['songs'])} audio note events.")


if __name__ == "__main__":
    main()
