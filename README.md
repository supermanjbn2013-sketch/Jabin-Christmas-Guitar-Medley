# Jabin Christmas Guitar Medley

A reproducible workflow for one continuous instrumental Christmas-carol medley, using the uploaded relaxing classical-guitar recording as the arrangement reference.

## Sound and arrangement target
- 50 carols, in C major where the melody and guitar voicings permit.
- Gentle, romantic classical-guitar fingerstyle throughout.
- Warm nylon-string classical guitar carries the melody in the foreground.
- Soft arpeggiated guitar harmony and warm bass notes support the lead.
- No flamenco/gypsy-rumba groove, prominent percussion, hard strumming, or synthetic keyboard-like lead.
- Instrumental only; smooth phrase-aware transitions; one continuous stereo MP3.

The detailed style target is documented in [docs/reference-style.md](docs/reference-style.md).

## Direct sampled-audio renderer (no MIDI)
The new production engine is `src/render_sampled_guitar.py`. It plays recorded nylon-string guitar note samples directly into a PCM audio mix, then encodes the mix to a 256 kbps stereo MP3 with FFmpeg. It does not create a MIDI file, use a SoundFont, or call a MIDI synthesizer.

The engine uses Meta Nylon Guitar, a 348-sample, 48 kHz / 24-bit multi-sampled classical guitar library released under CC0-1.0. The collection includes six string zones and a dedicated warm fingerstyle layer. The renderer uses the fingerstyle samples, respects the guitar's natural recorded decay, damps a string when a later note is played on that same string, adds subtle stereo room ambience, and keeps the lead ahead of the backing arpeggios.

The upstream sample files are downloaded into a local cache during the GitHub Actions run; the resulting MP3 is a rendered audio file. The project does not bundle the full sample library in Git.

## Renderer test and current score status
`data/audio_score.example.json` is a short C-major fingerstyle test phrase. It is only a renderer smoke test, not a Christmas medley. The current generated score contains 12 entries: four verified 32-note public-domain carol excerpts plus eight selected Nottingham ABC carol arrangements. The ABC arrangements now use the chord symbols printed in their source scores to drive the bass and fingerpicked arpeggio accompaniment. This is still far short of the requested 50 full songs; the four seed entries are excerpts, not full songs.

Run **Render sampled nylon-guitar audio** in GitHub Actions to create a test MP3 artifact. The workflow also runs automatically when its renderer or test-score files change. To render a full medley later, the completed song-by-song score must be supplied as JSON to the same engine.

## Recorded-stem mixer
`src/render_audio_medley.py` remains available when actual recorded lead and backing stems are supplied. It mixes existing WAV, FLAC, or MP3 performances and encodes one MP3. It does not perform instruments or create a guitar performance from song titles.

## Catalog and rights
Filipino/Tagalog requests are tracked in `data/tagalog_carols.json`; the Jose Mari Chan album reference list is in `data/jose_mari_chan_carols.json`. Catalog entries are not completed audio recordings. Every melody, arrangement, and recording must be rights-cleared independently. The four public-domain melody excerpts and the CC0 guitar sample library are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
