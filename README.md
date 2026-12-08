# Jabin Christmas Guitar Medley

A reproducible workflow for one continuous instrumental Christmas-carol medley.

## Sound and arrangement target
- 50 carols, arranged in C major where the source melody permits.
- Spanish Gypsy / flamenco-rumba feel.
- Recorded nylon-string classical guitar carries the melody.
- Recorded Spanish rhythm guitar, bass, cajón/hand percussion and optional soft strings support it.
- Instrumental only, no vocals; seamless crossfades; one MP3.

## Renderer: recorded audio only
The production workflow is now `src/render_audio_medley.py`. It accepts real recorded WAV, FLAC or MP3 stems and uses FFmpeg to mix, level, crossfade and encode them to a 256 kbps MP3. It does not generate notes, use MIDI, or load a SoundFont. The nylon-guitar lead must be an actual recorded performance. Each backing stem can be a separately recorded instrument track.

Use `data/audio_manifest.example.json` as the manifest template. Paths are relative to the manifest file. Each song requires a `lead` stem; `rhythm`, `bass`, `percussion` and `pad` are optional. Supply files only when you have permission to reuse them. Keep attribution and license documents beside the audio assets.

## Important production status
The previous MIDI/SoundFont renderer is not the production path and is no longer called by the GitHub Actions workflow. The new renderer is an audio mixer/encoder, not a synthesizer or an instrument performer. It cannot create a real guitar performance from a title or from a MIDI file. Recorded performances/stems are still required before a genuine instrumental MP3 can be rendered. No copyrighted OPM or Jose Mari Chan melody/recording is included without appropriate rights.

## GitHub Actions
Run **Render recorded Christmas audio medley** manually after committing the licensed audio stems and a completed manifest (for example, `data/audio_manifest.json`). The resulting MP3 is uploaded as a workflow artifact.

## Catalog
Filipino/Tagalog requests are tracked in `data/tagalog_carols.json`; the Jose Mari Chan album reference list is in `data/jose_mari_chan_carols.json`. Catalog entries are not completed audio recordings. Every melody and recording must be rights-cleared independently.
