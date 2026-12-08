# Carol arrangement data

The production audio input is a JSON score consumed by `src/render_sampled_guitar.py`. Each song contains timed note events with integer pitch numbers, durations, velocities, and musical roles. These are direct audio-rendering instructions; the production renderer does not write, read, or play MIDI files.

`carol_catalog.json` is the 50-title checklist, not the rendered score. Titles are not treated as completed arrangements. Each melody must be verified against an appropriate source before it is marked complete.

`verified_seed_arrangements.json` currently contains four verified 32-note excerpts of traditional public-domain carol tunes. They are excerpts, not full songs. `src/convert_seed_to_audio_score.py` turns those melody and chord excerpts into sampled-guitar audio events, with a gentle bass pulse and broken-chord fingerpicking.

Keep the requested arrangements in C major where musically appropriate, preserve recognizable melodies, and follow the gentle romantic nylon-string fingerstyle reference. Do not add a flamenco/gypsy-rumba pulse, prominent percussion, or synthetic keyboard lead. Do not pad the runtime by looping a tune without musical justification.

The requested OPM and modern Filipino Christmas compositions remain separate from the verified public-domain seed material until their melody and arrangement rights are cleared.
