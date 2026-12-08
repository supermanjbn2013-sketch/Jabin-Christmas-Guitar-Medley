# Third-party notices

## Carol melody transcription reference
Four short melody excerpts in `data/verified_seed_arrangements.json` were transcribed from the public-domain carol note arrays in `doohinkus/kris-jangle`, specifically its `kris-jangle/app.c` source. The source project is licensed under MPL-2.0. The carol compositions themselves are traditional/public-domain tunes. Our excerpts have been transposed to C major and re-arranged for this project.

Source: https://github.com/doohinkus/kris-jangle
License: https://github.com/doohinkus/kris-jangle/blob/main/LICENSE

## SoundFont
The rendering workflow downloads GeneralUser GS from `ad-si/GeneralUser` and its accompanying license. GeneralUser GS is by S. Christian Collins and is distributed under GeneralUser GS License v2.0. It permits use in music creation, including commercial recordings. Read the full license in the downloaded artifact before redistributing the SoundFont itself.

Source: https://github.com/ad-si/GeneralUser
License: https://github.com/ad-si/GeneralUser/blob/master/LICENSE.txt

## MIDI renderer
FluidSynth: https://github.com/FluidSynth/fluidsynth
FFmpeg: https://ffmpeg.org/

## Additional traditional carol melody data
The source file `data/sources/nottingham-xmas.abc` is copied from `jukedeck/nottingham-dataset/ABC_original/xmas.abc`. Five traditional melodies are selected and converted to MIDI melody events by `src/import_nottingham_abc.py`: The Boar's Head Carol, Good King Wenceslas, God Rest Ye Merry, Gentlemen, Good Christian Men, Rejoice, and We Three Kings. These converted tune data are treated as GPL-3.0-or-later material and are kept separate from the project's MIT-licensed renderer code. The corresponding license text is included at `data/sources/NOTTINGHAM-DATASET-GPL-3.0.txt`.

Source: https://github.com/jukedeck/nottingham-dataset
Original ABC file: https://github.com/jukedeck/nottingham-dataset/blob/master/ABC_original/xmas.abc
License: https://github.com/jukedeck/nottingham-dataset/blob/master/LICENSE.md

## Filipino / Tagalog carol section
The project now tracks a dedicated Tagalog section in `data/tagalog_carols.json`. It includes Tagalog-name versions of public-domain melodies (Dinggin! Awit ng Anghel, Ang Unang Noel, O Magsaya, and Halina, Halina) for the instrumental arrangement, without reproducing modern Tagalog lyric texts. `Sa May Bahay ang Aming Bati` is listed for source-melody verification. `Ang Pasko ay Sumapit` and `Pasko Na Naman` are held back until melody and rights status are adequately cleared. These Tagalog variants will be included in the final audio once their corresponding core melody arrangements are complete and verified.

## Recorded nylon-string guitar samples
The direct sampled-audio renderer uses the Meta Nylon Guitar multi-sample collection from Meta Open Sound. The collection contains recorded nylon-string classical-guitar notes across six string zones and three dynamic/technique layers. The collection is marked CC0-1.0 in the upstream catalog; the renderer downloads only the sample files it needs and does not redistribute the full library in the repository.

Source: https://github.com/facebookincubator/Meta-open-sound/tree/main/systems/instruments/meta-nylon-guitar
Catalog: https://github.com/facebookincubator/Meta-open-sound/blob/main/catalog.json
License: CC0-1.0 Universal (see the collection's LICENSE file)
