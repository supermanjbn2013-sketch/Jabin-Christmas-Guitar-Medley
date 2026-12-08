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
Repository foundation and rendering workflow are committed. Four 32-note melody excerpts (Jingle Bells, Deck the Halls, Ding Dong Merrily on High, and O Christmas Tree) have been transcribed from an open-source public-domain carol melody reference and transposed to C major. The other 46 entries still need verified arrangements. A four-carol preview can be rendered through the Actions workflow; the final workflow rejects fewer than 50 arrangements. No MP3 is claimed as finished yet.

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

## Filipino / Tagalog carol section
The project tracks Filipino/Tagalog Christmas repertoire in `data/tagalog_carols.json`, including the requested OPM and Filipino song titles, plus a separate heading for Tagalog translations of Western carols. The expanded request adds 30 song entries and two collection headings. These are catalog entries, not completed audio arrangements. Each melody/source and any required translation or arrangement rights must be verified before a track is rendered. For Western carols, use verified public-domain source melodies and independently prepared arrangements; the existence of a public-domain melody does not automatically make a modern Tagalog translation public domain. Existing verified public-domain tune mappings include Dinggin! Awit ng Anghel, Ang Unang Noel, O Magsaya / Magalak ang Mundo, and Halina, Halina. The catalog avoids copying modern lyric texts, sheet music, or recordings.
## Jose Mari Chan Christmas repertoire
The project also catalogs the 16 tracks from Jose Mari Chan's *Christmas in Our Hearts* album in `data/jose_mari_chan_carols.json`. This is a reference list only: those tracks have not been transcribed, arranged, or included in the MP3. Copyrighted melodies, sheet music, and recordings will not be copied without appropriate rights clearance. The catalog is kept separate from the 50 traditional-carol arrangement target.
