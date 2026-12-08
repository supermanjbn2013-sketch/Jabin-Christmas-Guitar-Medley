#!/usr/bin/env python3
"""Parse selected Nottingham ABC carols into sampled-audio events.

No MIDI files, MIDI libraries, or ABC-to-MIDI tools are used. Chord symbols
from the ABC source are retained and transposed with the melody.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

SELECTED = {
    1: ("The Boar's Head Carol", 0),
    3: ("Good King Wenceslas", -7),
    4: ("God Rest Ye Merry, Gentlemen", 5),
    5: ("Good Christian Men, Rejoice", -5),
    13: ("We Three Kings", 5),
    6: ("The Holly and the Ivy", -5),
    8: ("Nos Galan", -5),
    9: ("On Christmas Night", -7),
    2: ("Ding Dong Merrily on High", -2),
    11: ("Wassail Song", 0),
}
NATURAL = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
KEY_SIGS = {
    "C": {}, "G": {"F": 1}, "D": {"F": 1, "C": 1}, "F": {"B": -1},
    "Bb": {"B": -1, "E": -1}, "Em": {"F": 1}, "Am": {},
}
CHORD_INTERVALS = {
    "": (0, 4, 7), "m": (0, 3, 7), "min": (0, 3, 7),
    "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10),
    "maj7": (0, 4, 7, 11), "dim": (0, 3, 6),
    "aug": (0, 4, 8), "sus2": (0, 2, 7), "sus4": (0, 5, 7),
}

def split_tunes(src):
    chunks = re.split(r"(?m)(?=^X:\s*\d+\s*$)", src)
    out = {}
    for chunk in chunks:
        m = re.search(r"(?m)^X:\s*(\d+)\s*$", chunk)
        if m:
            out[int(m.group(1))] = chunk
    return out

def length_factor(s):
    if not s:
        return 1.0
    if "/" not in s:
        return float(s)
    a, b = s.split("/", 1)
    return (float(a) if a else 1.0) / (float(b) if b else 2.0)

def chord_pitch_classes(symbol, transpose):
    symbol = symbol.strip().replace("+", "#").replace("-", "b")
    m = re.fullmatch(r"([A-Ga-g])([#b]?)([^/]*)?(?:/([A-Ga-g])([#b]?))?", symbol)
    if not m:
        raise ValueError(f"Unsupported ABC chord symbol: {symbol}")
    root, accidental, quality, bass, bass_acc = m.groups()
    root = root.upper()
    root_pc = (NATURAL[root] + (1 if accidental == "#" else -1 if accidental == "b" else 0) + transpose) % 12
    quality = quality or ""
    if quality not in CHORD_INTERVALS:
        raise ValueError(f"Unsupported ABC chord quality in {symbol}")
    tones = [(root_pc + interval) % 12 for interval in CHORD_INTERVALS[quality]]
    bass_pc = root_pc
    if bass:
        bass_pc = (NATURAL[bass.upper()] + (1 if bass_acc == "#" else -1 if bass_acc == "b" else 0) + transpose) % 12
    return bass_pc, tones

def nearest_pitch(pc, low, high):
    candidates = [n for n in range(low, high + 1) if n % 12 == pc]
    if not candidates:
        raise ValueError(f"No guitar voicing for pitch class {pc}")
    center = (low + high) / 2
    return min(candidates, key=lambda n: abs(n - center))

def parse_tune(chunk, transpose):
    fields, music = {}, []
    for raw in chunk.splitlines():
        line = raw.strip()
        if not line or line.startswith("%"):
            continue
        if re.match(r"^[A-Za-z]:", line):
            k, v = line.split(":", 1)
            fields[k] = v.strip()
            continue
        if line.startswith("%%"):
            continue
        music.append(line)
    meter = fields.get("M", "4/4")
    unit = fields.get("L")
    if unit:
        a, b = map(int, unit.split("/"))
        unit_quarters = 4 * a / b
    else:
        unit_quarters = 0.5 if meter in ("3/4", "6/8", "9/8", "12/8") else 0.25
    key = fields.get("K", "C").split()[0]
    sig = KEY_SIGS.get(key, {})
    text = " ".join(music)
    text = re.sub(r"\[[A-Za-z]:[^]]*\]", " ", text)
    text = re.sub(r"!.*?!|\+.*?\+", " ", text)
    text = text.replace("\\", " ")
    if "|:" in text and ":|" in text:
        left, rest = text.split("|:", 1)
        body, right = rest.split(":|", 1)
        text = left + body + body + right
    tokens = re.findall(
        r'"[^"]*"|\(3|\{[^}]*\}|(?:\^\^|__|\^|_|=)?[A-Ga-g][,\']*[0-9]*(?:/[0-9]*)?|[zZxX][0-9]*(?:/[0-9]*)?|\|:\||\|\]|\[\d|\|:|\||[-<>]',
        text,
    )
    notes, chord_changes = [], []
    cursor, accidental, pending_tie = 0.0, {}, False
    for tok in tokens:
        if tok.startswith('"') and tok.endswith('"'):
            symbol = tok[1:-1]
            if symbol:
                chord_changes.append({"beat": cursor, "symbol": symbol})
            continue
        if tok in ("|", "|:", ":|", "||", "[1", "[2", "|]"):
            accidental = {}
            continue
        if tok == "(3":
            continue
        if tok == "-":
            pending_tie = True
            continue
        if tok in (">", "<"):
            continue
        m = re.fullmatch(r"(\^\^|__|\^|_|=)?([A-Ga-g])([,']*)([0-9]*(?:/[0-9]*)?)", tok)
        if not m:
            if tok[:1].lower() in ("z", "x"):
                cursor += unit_quarters * length_factor(tok[1:])
            continue
        accidental_token, letter, octaves, length = m.groups()
        dur = unit_quarters * length_factor(length)
        octave = (5 if letter.islower() else 4) + octaves.count("'") - octaves.count(",")
        explicit = {"^^": 2, "^": 1, "_": -1, "__": -2, "=": 0}
        if accidental_token:
            accidental[letter.upper()] = explicit[accidental_token]
        pitch = 12 * (octave + 1) + NATURAL[letter.upper()] + accidental.get(letter.upper(), sig.get(letter.upper(), 0)) + transpose
        if not 40 <= pitch <= 83:
            raise ValueError(f"Transposed pitch {pitch} outside guitar lead range in {fields.get('T', 'tune')}")
        if pending_tie:
            if not notes:
                raise ValueError("Tie encountered before first note")
            notes[-1]["duration_beats"] += dur
        else:
            notes.append({"note": pitch, "duration_beats": dur})
        pending_tie = False
        cursor += dur
    if not notes:
        raise ValueError(f"No notes parsed for {fields.get('T', 'selected tune')}")
    return notes, chord_changes, fields, cursor

def make_song(title, transpose, chunk):
    notes, chord_changes, fields, total_beats = parse_tune(chunk, transpose)
    bpm = 104 if fields.get("M") == "6/8" else 100
    spb = 60.0 / bpm
    events, t = [], 0.0
    for n in notes:
        dur = n["duration_beats"] * spb
        events.append({"start": round(t, 5), "duration": round(dur * 0.91, 5),
                       "note": n["note"], "velocity": 48, "role": "melody"})
        t += dur

    # Each source chord label governs the interval until the next label.
    for index, change in enumerate(chord_changes):
        start = change["beat"]
        end = chord_changes[index + 1]["beat"] if index + 1 < len(chord_changes) else total_beats
        span = max(0.0, end - start)
        if span <= 0:
            continue
        bass_pc, tones = chord_pitch_classes(change["symbol"], transpose)
        bass = nearest_pitch(bass_pc, 40, 52)
        upper = [nearest_pitch(pc, 52, 68) for pc in tones]
        # Gentle alternating bass with a flowing, soft fingerpicked arpeggio.
        bass_offsets = [0.0, 2.0] if span >= 3.0 else [0.0]
        for off in bass_offsets:
            if off < span:
                events.append({"start": round((start + off) * spb, 5),
                               "duration": round(min(1.65, span - off) * spb, 5),
                               "note": bass, "velocity": 30, "role": "bass"})
        pattern = [upper[0], upper[-1], upper[1] if len(upper) > 2 else upper[0], upper[-1]]
        offset = 0.5
        step = 0.75
        i = 0
        while offset < span:
            events.append({"start": round((start + offset) * spb, 5),
                           "duration": round(min(0.62, span - offset) * spb, 5),
                           "note": pattern[i % len(pattern)], "velocity": 29,
                           "role": "arpeggio"})
            offset += step
            i += 1
    events.sort(key=lambda e: (e["start"], e["role"] == "melody"))
    return {
        "title": title, "tempo": bpm, "gap_after": 2.5, "events": events,
        "source": "Nottingham Music Database Christmas ABC collection",
        "source_tune_number": int(re.search(r"(?m)^X:\s*(\d+)", chunk).group(1)),
        "source_license": "GPL-3.0-or-later",
        "accompaniment_note": "Bass and fingerpicked arpeggios follow the chord symbols printed in the source ABC; chord voicings are transposed to the selected guitar key.",
    }

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, default=Path("data/sources/nottingham-xmas.abc"))
    p.add_argument("--score", type=Path, default=Path("dist/seed-audio-score.json"))
    p.add_argument("--output", type=Path, default=Path("dist/full-audio-score.json"))
    a = p.parse_args()
    score = json.loads(a.score.read_text(encoding="utf-8"))
    tunes = split_tunes(a.input.read_text(encoding="utf-8"))
    for ref, (title, shift) in SELECTED.items():
        if ref not in tunes:
            raise SystemExit(f"Missing ABC tune X:{ref}")
        score["songs"].append(make_song(title, shift, tunes[ref]))
    score["title"] = "Traditional Christmas carols — sampled nylon guitar"
    score["source_note"] = "Includes four verified seed melody excerpts and ten selected Nottingham ABC arrangements. ABC chord symbols drive the accompaniment."
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(score, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Added {len(SELECTED)} direct-ABC arrangements; total songs: {len(score['songs'])}")

if __name__ == "__main__":
    main()
