#!/usr/bin/env python3
"""Render a guitar medley directly from recorded nylon-guitar samples. No MIDI or SoundFont.\n\nUses CC0 Meta Nylon Guitar samples; note events are rendered directly into PCM audio."""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

BASE = "https://raw.githubusercontent.com/facebookincubator/Meta-open-sound/main/systems/instruments/meta-nylon-guitar"
MANIFEST_URL = BASE + "/manifest.json"
CATALOG_URL = "https://raw.githubusercontent.com/facebookincubator/Meta-open-sound/main/catalog.json"
SAMPLE_DIR_URL = BASE + "/ogg/"
SAMPLE_RATE = 48000
STRINGS = {
    "StringLowE": (40, -0.22),
    "StringA": (45, -0.13),
    "StringD": (50, -0.04),
    "StringG": (55, 0.04),
    "StringB": (59, 0.13),
    "StringHighE": (64, 0.22),
}
NOTE_RE = re.compile(r"INSGuitarNylon_(String[A-Za-z]+)_(Vel01Finger|Vel02Pick|Vel03Pick)_([A-G](?:s)?[0-9])_01\.wav$")


def note_number(name: str) -> int:
    match = re.fullmatch(r"([A-G])(s?)([0-9])", name)
    if not match:
        raise ValueError(f"Unsupported sample note name: {name}")
    semitones = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    return (int(match.group(3)) + 1) * 12 + semitones[match.group(1)] + (1 if match.group(2) else 0)


def fetch(url: str, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.stat().st_size:
        return
    request = urllib.request.Request(url, headers={"User-Agent": "Jabin-Christmas-Guitar-Medley/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response, target.open("wb") as out:
        shutil.copyfileobj(response, out)


def load_inventory(cache: Path) -> dict:
    manifest_path = cache / "manifest.json"
    fetch(MANIFEST_URL, manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    catalog_path = cache / "catalog.json"
    fetch(CATALOG_URL, catalog_path)
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    entry = next((item for item in catalog.get("collections", []) if item.get("id") == "meta-nylon-guitar"), None)
    if not entry or entry.get("license") != "CC0-1.0":
        raise RuntimeError("The nylon guitar sample collection is not verified as CC0-1.0; refusing automatic use.")
    inventory = {}
    for item in manifest["samples"]:
        wav_name = item["file"]
        match = NOTE_RE.match(wav_name)
        if not match:
            continue
        string_name, layer, note_name = match.groups()
        midi_note = note_number(note_name)
        ogg_name = wav_name[:-4] + ".ogg"
        inventory[(string_name, layer, midi_note)] = cache / "ogg" / ogg_name
    if not inventory:
        raise RuntimeError("No compatible nylon guitar samples found in the upstream manifest.")
    return inventory


def choose_string(pitch: int, inventory: dict) -> str:
    candidates = []
    for string_name, (open_note, _) in STRINGS.items():
        fret = pitch - open_note
        if 0 <= fret <= 4 and (string_name, "Vel01Finger", pitch) in inventory:
            candidates.append((fret, list(STRINGS).index(string_name), string_name))
    if candidates:
        return min(candidates)[2]
    available = [(abs(pitch - key[2]), list(STRINGS).index(key[0]), key[0])
                 for key in inventory if key[1] == "Vel01Finger"]
    if not available:
        raise RuntimeError("No fingerstyle samples are available.")
    return min(available)[2]


def pitch_shift(audio: np.ndarray, semitones: int) -> np.ndarray:
    if semitones == 0:
        return audio
    ratio = 2.0 ** (semitones / 12.0)
    # Change playback rate, preserving the natural pitch/time relationship of a plucked string.
    from fractions import Fraction
    frac = Fraction(1.0 / ratio).limit_denominator(1000)
    return resample_poly(audio, frac.numerator, frac.denominator).astype(np.float32)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", type=Path, required=True, help="JSON score with song titles and timed note events.")
    parser.add_argument("--output", type=Path, default=Path("dist/christmas-medley.mp3"))
    parser.add_argument("--cache", type=Path, default=Path("assets/meta-nylon-guitar"))
    parser.add_argument("--sample-limit", type=int, default=0, help="Optional maximum number of events for a quick test.")
    args = parser.parse_args()

    score = json.loads(args.score.read_text(encoding="utf-8"))
    songs = score.get("songs")
    if not isinstance(songs, list) or not songs:
        raise SystemExit("Score must contain a non-empty songs array.")
    events = []
    cursor = 0.0
    for song in songs:
        title = song.get("title", "Untitled")
        song_events = song.get("events", [])
        if not song_events:
            raise SystemExit(f"{title}: no note events were supplied.")
        for event in song_events:
            pitch = int(event["note"])
            start = float(event["start"]) + cursor
            duration = float(event.get("duration", 0.5))
            velocity = int(event.get("velocity", 54))
            role = event.get("role", "melody")
            if not 40 <= pitch <= 83:
                raise SystemExit(f"{title}: note {pitch} is outside the guitar sample range E2-B5.")
            if start < cursor or duration <= 0 or not 1 <= velocity <= 127:
                raise SystemExit(f"{title}: invalid event timing, duration, or velocity.")
            if role not in ("melody", "arpeggio", "bass", "harmony"):
                raise SystemExit(f"{title}: unsupported role '{role}'.")
            events.append((start, duration, pitch, velocity, role))
        cursor += float(song.get("gap_after", 1.8))
        last = max(float(e["start"]) + float(e.get("duration", 0.5)) for e in song_events)
        cursor += last
    if args.sample_limit:
        events = events[:args.sample_limit]
    if not events:
        raise SystemExit("No playable events remain.")

    inventory = load_inventory(args.cache)
    cache_samples = {}
    end_time = max(e[0] for e in events) + 15.0
    mix = np.zeros((math.ceil(end_time * SAMPLE_RATE), 2), dtype=np.float32)
    role_gain = {"melody": 0.88, "arpeggio": 0.58, "bass": 0.62, "harmony": 0.38}

    assigned = [(event, choose_string(event[2], inventory)) for event in events]
    for index, ((start, duration, pitch, velocity, role), string_name) in enumerate(assigned, 1):
        exact = (string_name, "Vel01Finger", pitch)
        candidates = [(abs(pitch - key[2]), key) for key in inventory
                      if key[0] == string_name and key[1] == "Vel01Finger"]
        sample_key = exact if exact in inventory else min(candidates, key=lambda item: item[0])[1]
        sample_path = inventory[sample_key]
        if sample_path not in cache_samples:
            fetch(SAMPLE_DIR_URL + sample_path.name, sample_path)
            audio, rate = sf.read(sample_path, dtype="float32", always_2d=False)
            if rate != SAMPLE_RATE:
                raise RuntimeError(f"Unexpected sample rate {rate} for {sample_path.name}; expected {SAMPLE_RATE}.")
            if audio.ndim == 2:
                audio = audio.mean(axis=1)
            cache_samples[sample_path] = audio
        audio = pitch_shift(cache_samples[sample_path], pitch - sample_key[2])
        # Keep the full recorded decay. A new note assigned to the same string
        # damps the previous one, as it does on a physical guitar.
        next_start = next((later[0] for later, later_string in assigned[index:]
                           if later_string == string_name), None)
        if next_start is not None:
            audio = audio[:max(1, min(len(audio), int((next_start - start) * SAMPLE_RATE)))].copy()
        else:
            audio = audio.copy()
        fade_len = min(int(0.18 * SAMPLE_RATE), len(audio))
        if fade_len > 0:
            audio[-fade_len:] *= np.linspace(1.0, 0.0, fade_len, dtype=np.float32)
        level = role_gain[role] * (0.55 + 0.45 * velocity / 90.0)
        pan = STRINGS[string_name][1]
        left = math.sqrt((1.0 - pan) / 2.0) * math.sqrt(2.0)
        right = math.sqrt((1.0 + pan) / 2.0) * math.sqrt(2.0)
        offset = int(start * SAMPLE_RATE)
        finish = min(offset + len(audio), len(mix))
        if finish > offset:
            mix[offset:finish, 0] += audio[:finish-offset] * level * left
            mix[offset:finish, 1] += audio[:finish-offset] * level * right
        if index % 100 == 0:
            print(f"Placed {index}/{len(events)} recorded-guitar notes")

    peak = float(np.max(np.abs(mix)))
    if peak > 0.94:
        mix *= 0.94 / peak
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        wav_path = Path(temp) / "nylon-guitar-mix.wav"
        sf.write(wav_path, mix, SAMPLE_RATE, subtype="PCM_24")
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise SystemExit("FFmpeg is required to encode the final MP3.")
        subprocess.run([
            ffmpeg, "-y", "-i", str(wav_path),
            "-af", "aecho=0.82:0.88:55|83:0.10|0.07,loudnorm=I=-16:TP=-1.5:LRA=10",
            "-c:a", "libmp3lame", "-b:a", "256k", "-ar", str(SAMPLE_RATE),
            "-ac", "2", str(args.output)
        ], check=True)
    print(f"Rendered {len(events)} note events to {args.output}")


if __name__ == "__main__":
    main()
