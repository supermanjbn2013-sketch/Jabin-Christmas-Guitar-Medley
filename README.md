# Jabin Christmas Guitar Medley

A reproducible open-source workflow for one continuous instrumental Christmas-carol medley.

## Arrangement target
- 50 traditional Christmas carols, arranged in C major.
- Spanish Gypsy / flamenco-rumba rhythm.
- Nylon-string classical guitar carries the recognizable melody.
- Spanish acoustic rhythm guitar, bass, light hand percussion and restrained strings are supporting parts only.
- Instrumental only; no vocals.
- Smooth musical transitions and one final MP3.

## Rendering
The project uses MIDI arrangement data rendered with FluidSynth and a General MIDI SoundFont, then encoded with FFmpeg. This keeps the actual carol melodies deterministic and verifiable, unlike unconstrained text-to-music generation. The lead track uses the GM nylon-string guitar patch.

FluidSynth is an open-source SoundFont synthesizer. GeneralUser GS is a FluidSynth-compatible SoundFont whose author permits use for private and commercial music creation. Retain its license and attribution when configuring the soundfont.

## Status
Repository foundation and rendering workflow are in progress. The 50 verified melody arrangements and final audio are separate deliverables. An empty template is not represented as a finished medley.

## Local use
1. Install Python 3.11+, FluidSynth and FFmpeg.
2. Install dependencies with `pip install -r requirements.txt`.
3. Put a compatible SoundFont at `assets/GeneralUser_GS.sf2` (do not commit the large binary).
4. Add verified tune data to `data/carols.json`.
5. Run `python src/render_medley.py`.

## GitHub Actions
Run the manual workflow after adding a repository Actions secret named `SOUNDFONT_BASE64` containing the base64-encoded SF2. The MP3 is uploaded as a workflow artifact. The hosted runner is CPU-only; this deterministic MIDI renderer does not need an AI GPU service.

## Sound
The SoundFont determines instrument realism. MIDI is not a live guitarist, but careful articulation, strumming, velocity, dynamics and mixing can make a convincing synthesized nylon-guitar arrangement.
