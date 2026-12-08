#!/usr/bin/env python3
"""Render a continuous MP3 from recorded audio stems (WAV/MP3/FLAC); no MIDI or SoundFont."""
from __future__ import annotations
import argparse, json, shutil, subprocess, tempfile
from pathlib import Path

STEMS = ("lead", "rhythm", "bass", "percussion", "pad")
DEFAULT_GAINS = {"lead": 1.0, "rhythm": 0.52, "bass": 0.62, "percussion": 0.34, "pad": 0.22}

def run(cmd):
    subprocess.run(cmd, check=True)

def probe_duration(ffprobe: str, path: Path) -> float:
    result = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True, capture_output=True, text=True)
    try:
        duration = float(result.stdout.strip())
    except ValueError as exc:
        raise ValueError(f"Cannot read audio duration: {path}") from exc
    if duration <= 0:
        raise ValueError(f"Audio file is empty: {path}")
    return duration

def validate_manifest(data: dict, root: Path) -> list[dict]:
    songs = data.get("songs")
    if not isinstance(songs, list) or not songs:
        raise ValueError("Audio manifest must contain a non-empty 'songs' array.")
    validated = []
    for index, song in enumerate(songs, 1):
        if not song.get("title"):
            raise ValueError(f"Song {index}: missing title.")
        stems = song.get("stems", {})
        if "lead" not in stems:
            raise ValueError(f"{song['title']}: recorded nylon-guitar lead audio is required.")
        resolved = {}
        for stem in STEMS:
            value = stems.get(stem)
            if value:
                path = (root / value).resolve()
                if not path.is_file():
                    raise FileNotFoundError(f"{song['title']} {stem} stem not found: {path}")
                resolved[stem] = path
        validated.append({"title": song["title"], "stems": resolved,
                          "gains": {**DEFAULT_GAINS, **song.get("gains", {})}})
    return validated

def render_song(song: dict, ffmpeg: str, ffprobe: str, output: Path):
    ordered = [(name, path) for name, path in song["stems"].items()]
    inputs = []
    for _, path in ordered:
        inputs += ["-i", str(path)]
    filters = []
    labels = []
    for i, (name, _) in enumerate(ordered):
        label = f"s{i}"
        gain = float(song["gains"].get(name, DEFAULT_GAINS[name]))
        filters.append(f"[{i}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,volume={gain}[{label}]")
        labels.append(f"[{label}]")
    filters.append("".join(labels) + f"amix=inputs={len(labels)}:duration=longest:dropout_transition=0:normalize=0,alimiter=limit=0.95, loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    run([ffmpeg, "-y", *inputs, "-filter_complex", ";".join(filters),
         "-map", "[out]", "-c:a", "pcm_s24le", "-ar", "44100", str(output)])

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--crossfade", type=float, default=2.0)
    args = ap.parse_args()
    if args.crossfade < 0 or args.crossfade > 8:
        raise SystemExit("--crossfade must be between 0 and 8 seconds.")
    ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise SystemExit("Install FFmpeg (including ffprobe) before rendering.")
    manifest_path = args.manifest.resolve()
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    songs = validate_manifest(data, manifest_path.parent)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        tempdir = Path(temp)
        segments = []
        durations = []
        for i, song in enumerate(songs, 1):
            segment = tempdir / f"song-{i:02d}.wav"
            render_song(song, ffmpeg, ffprobe, segment)
            segments.append(segment)
            durations.append(probe_duration(ffprobe, segment))
            print(f"Mixed recorded stems: {song['title']} ({durations[-1]:.1f}s)")
        if len(segments) == 1 or args.crossfade == 0:
            concat = tempdir / "medley.wav"
            listing = tempdir / "concat.txt"
            listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in segments), encoding="utf-8")
            run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
                 "-c:a", "pcm_s24le", str(concat)])
        else:
            current = segments[0]
            current_duration = durations[0]
            for i in range(1, len(segments)):
                merged = tempdir / f"crossfade-{i:02d}.wav"
                fade = min(args.crossfade, current_duration / 2, durations[i] / 2)
                run([ffmpeg, "-y", "-i", str(current), "-i", str(segments[i]),
                     "-filter_complex", f"[0:a][1:a]acrossfade=d={fade}:c1=tri:c2=tri[out]",
                     "-map", "[out]", "-c:a", "pcm_s24le", str(merged)])
                current_duration += durations[i] - fade
                current = merged
            concat = current
        run([ffmpeg, "-y", "-i", str(concat), "-c:a", "libmp3lame",
             "-b:a", "256k", "-ar", "44100", "-ac", "2", str(args.output)])
    print(f"Recorded-audio MP3 ready: {args.output} ({args.output.stat().st_size:,} bytes)")

if __name__ == "__main__":
    main()
