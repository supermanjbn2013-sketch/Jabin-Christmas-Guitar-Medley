# Jabin Christmas Guitar Medley

A reproducible workflow for one continuous instrumental Christmas-carol medley, using the uploaded relaxing classical-guitar recording as the arrangement reference.

## Sound and arrangement target
- 50 carols, in C major where the melody and guitar voicings permit.
- Gentle, romantic classical-guitar fingerstyle throughout.
- Warm nylon-string classical guitar carries the melody in the foreground.
- Soft arpeggiated guitar harmony, warm bass, and restrained sustained accompaniment support the lead.
- No flamenco/gypsy-rumba groove, prominent percussion, hard strumming, or synthetic keyboard-like lead.
- Instrumental only; smooth phrase-aware transitions; one continuous stereo MP3.

The detailed style target is documented in [docs/reference-style.md](docs/reference-style.md).

## Renderer: recorded audio only
The recorded-audio production path is `src/render_audio_medley.py`. It accepts recorded WAV, FLAC or MP3 stems and uses FFmpeg to mix, level, crossfade and encode a 256 kbps MP3. It does not generate notes, use MIDI, or load a SoundFont. The lead must be an actual recorded nylon-guitar performance; optional backing stems can be separately recorded instruments.

Use `data/audio_manifest.example.json` as the manifest template. Paths are relative to the manifest file. Each song requires a `lead` stem; `rhythm`, `bass`, `percussion` and `pad` are optional. Supply only audio you have permission to reuse and keep attribution/license documents beside the assets.

## Production status and limitations
The mixer/encoder combines existing recorded audio; it does not perform the guitar or create a performance from song titles. A direct physical-model audio renderer could generate sound without MIDI, but that output would be synthesized rather than a true recording and must be labelled honestly. A realistic recorded-guitar result requires licensed or permission-cleared guitar performances/stems. Do not claim the medley is ready until the actual audio has been rendered and checked.

The older MIDI/SoundFont renderer is not the production path. Do not use it for the requested deliverable. No copyrighted OPM or Jose Mari Chan melody, published arrangement, or recording is included without the necessary rights.

## GitHub Actions
Run the recorded-audio workflow manually after committing the permitted audio stems and a completed manifest (for example, `data/audio_manifest.json`). The resulting MP3 is uploaded as a workflow artifact.

## Catalog
Filipino/Tagalog requests are tracked in `data/tagalog_carols.json`; the Jose Mari Chan album reference list is in `data/jose_mari_chan_carols.json`. Catalog entries are not completed audio recordings. Every melody, arrangement, and recording must be rights-cleared independently.
