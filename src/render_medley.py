#!/usr/bin/env python3
"""Render 50 arranged carols into one MIDI, then WAV/MP3 via FluidSynth/FFmpeg.

Each melody event: {"n": MIDI_pitch, "d": quarter_note_beats, "v": velocity?}
Each song: {"title": str, "melody": [...], "chords": ["C","G","Am","F"], "bars": int}
"""
from __future__ import annotations
import argparse, json, shutil, subprocess, tempfile
from pathlib import Path
import pretty_midi

GM_NYLON = 24       # GM program numbers are zero-based.
GM_STEEL = 25
GM_BASS = 32
GM_STRINGS = 48
CHORDS = {
    "C": [48,52,55], "G": [43,47,50], "Am": [45,48,52],
    "F": [41,45,48], "Dm": [50,53,57], "Em": [52,55,59],
    "E7": [40,44,47,50], "G7": [43,47,50,53],
    "A7": [45,49,52,55], "D7": [50,54,57,60],
}

def note(track, pitch, start, duration, velocity):
    track.notes.append(pretty_midi.Note(
        velocity=max(1, min(127, int(velocity))),
        pitch=max(0, min(127, int(pitch))),
        start=max(0.0, start), end=max(start + 0.035, start + duration)))

def build_midi(data, bpm_override=None, allow_partial=False):
    songs = data.get("songs", [])
    if not songs:
        raise ValueError("No carol arrangements found.")
    if len(songs) != 50 and not allow_partial:
        raise ValueError(f"Final medley requires exactly 50 carols; got {len(songs)}. Use --allow-partial only for a clearly labelled development preview.")
    midi = pretty_midi.PrettyMIDI(initial_tempo=float(data.get("tempo", 112)))
    lead = pretty_midi.Instrument(program=GM_NYLON, name="Nylon-string melody")
    rhythm = pretty_midi.Instrument(program=GM_STEEL, name="Spanish rhythm guitar")
    bass = pretty_midi.Instrument(program=GM_BASS, name="Warm bass")
    strings = pretty_midi.Instrument(program=GM_STRINGS, name="Soft strings")
    drums = pretty_midi.Instrument(program=0, is_drum=True, name="Light hand percussion")
    cursor = 0.0
    for ix, song in enumerate(songs, 1):
        title = song.get("title", f"Carol {ix}")
        bpm = int(bpm_override or song.get("tempo") or data.get("tempo", 112))
        if bpm < 50 or bpm > 180:
            raise ValueError(f"{title}: tempo {bpm} is outside 50-180 BPM.")
        beat = 60.0 / bpm
        melody = song.get("melody", [])
        if not melody:
            raise ValueError(f"{title}: melody data is missing.")
        local_beats = 0.0
        for event in melody:
            dur = float(event["d"])
            if dur <= 0:
                raise ValueError(f"{title}: melody duration must be positive.")
            if not event.get("rest"):
                note(lead, int(event["n"]), cursor + local_beats*beat,
                     dur*beat*0.94, event.get("v", 96))
            local_beats += dur
        progression = song.get("chords") or ["C","G","Am","F"]
        bars = int(song.get("bars") or max(1, round(local_beats/4)))
        if bars < 1:
            raise ValueError(f"{title}: bars must be positive.")
        for bar in range(bars):
            t = cursor + bar*4*beat
            chord_name = progression[bar % len(progression)]
            if chord_name not in CHORDS:
                raise ValueError(f"{title}: unsupported chord {chord_name}.")
            tones = CHORDS[chord_name]
            note(bass, tones[0]-12, t, beat*0.78, 72)
            # Short offbeat chord attacks suggest flamenco-rumba rasgueado.
            for offset in (0.5, 1.5, 2.5, 3.5):
                for tone in tones:
                    note(rhythm, tone+12, t+offset*beat, beat*0.24, 42)
            for tone in tones:
                note(strings, tone+12, t, beat*3.75, 22)
            # Soft cajón-like kick/tap pattern on the percussion channel.
            note(drums, 36, t, beat*0.10, 32)
            note(drums, 38, t+beat, beat*0.10, 25)
            note(drums, 38, t+beat*3, beat*0.10, 24)
        # Brief overlap is avoided; the next tune begins on the following downbeat.
        cursor += max(local_beats, bars*4)*beat + 0.5*beat
    midi.instruments.extend([lead, rhythm, bass, strings, drums])
    return midi

def main():
    root = Path(__file__).resolve().parents[1]
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, default=root/"data/carols.json")
    ap.add_argument("--output", type=Path, default=root/"dist/christmas-medley.mp3")
    ap.add_argument("--soundfont", type=Path, default=root/"assets/GeneralUser_GS.sf2")
    ap.add_argument("--bpm", type=int)
    ap.add_argument("--allow-partial", action="store_true", help="Permit fewer than 50 carols for a development preview only.")
    args = ap.parse_args()
    if not args.input.is_file():
        raise SystemExit(f"Arrangement file not found: {args.input}")
    if not args.soundfont.is_file():
        raise SystemExit(f"SoundFont not found: {args.soundfont}")
    data = json.loads(args.input.read_text(encoding="utf-8"))
    midi = build_midi(data, args.bpm, args.allow_partial)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fluidsynth, ffmpeg = shutil.which("fluidsynth"), shutil.which("ffmpeg")
    if not fluidsynth or not ffmpeg:
        raise SystemExit("Install FluidSynth and FFmpeg before rendering.")
    with tempfile.TemporaryDirectory() as tmp:
        mid = Path(tmp)/"medley.mid"
        wav = Path(tmp)/"medley.wav"
        midi.write(str(mid))
        subprocess.run([fluidsynth,"-ni","-g","0.75","-r","44100","-F",str(wav),
                        str(args.soundfont),str(mid)], check=True)
        subprocess.run([ffmpeg,"-y","-i",str(wav),"-codec:a","libmp3lame",
                        "-b:a","192k","-ar","44100","-ac","2",str(args.output)],
                       check=True)
    print(f"MP3 ready: {args.output} ({args.output.stat().st_size:,} bytes)")

if __name__ == "__main__":
    main()
