# LeapMultix free voices

**English** · [Français](README.fr.md)

Recorded voices for [LeapMultix](https://github.com/jls42/leapmultix), a free, ad-free game for
learning times tables and mental arithmetic:
<!-- total -->10 languages, 123,639 clips, about 99 hours of audio<!-- /total -->.

**⬇️ Download the voices from the [Releases](https://github.com/jls42/leapmultix-voix-libres/releases)**, not from the file list above.

**These are synthetic voices**, made with artificial intelligence services. They are not recordings of
real people. Please say so too if you reuse them.

## Download

The audio is in the [releases](https://github.com/jls42/leapmultix-voix-libres/releases), one archive
per voice and language. Each one contains the MP3 files, their index and the licence.

<!-- voix -->

| Language | Voice | Service | Phrases | Length | Size | Archive |
| --- | --- | --- | --- | --- | --- | --- |
| French | Marie | Mistral | 10,292 | 7.3 h | 216 MB | [`leapmultix-voix-fr-marie-v1-3.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-fr-marie-v1-3.zip) |
| French | Sulafat | Google | 10,292 | 7.3 h | 217 MB | [`leapmultix-voix-fr-sulafat-v1-4.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-fr-sulafat-v1-4.zip) |
| English | Sulafat | Google | 10,291 | 7.5 h | 222 MB | [`leapmultix-voix-en-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-en-sulafat-v1-1.zip) |
| English | Jane | Mistral | 10,291 | 9.0 h | 264 MB | [`leapmultix-voix-en-jane-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-en-jane-v1-1.zip) |
| Spanish | Sulafat | Google | 10,291 | 7.6 h | 226 MB | [`leapmultix-voix-es-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-es-sulafat-v1-1.zip) |
| Portuguese | Sulafat | Google | 10,227 | 8.9 h | 262 MB | [`leapmultix-voix-pt-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-pt-sulafat-v1-1.zip) |
| German | Sulafat | Google | 10,748 | 9.4 h | 277 MB | [`leapmultix-voix-de-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-de-sulafat-v1-1.zip) |
| Italian | Sulafat | Google | 10,227 | 7.2 h | 214 MB | [`leapmultix-voix-it-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-it-sulafat-v1-1.zip) |
| Hindi | Sulafat | Google | 10,299 | 7.7 h | 228 MB | [`leapmultix-voix-hi-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-hi-sulafat-v1-1.zip) |
| Arabic | Sulafat | Google | 10,227 | 10.7 h | 315 MB | [`leapmultix-voix-ar-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-ar-sulafat-v1-1.zip) |
| Japanese | Sulafat | Google | 10,227 | 7.6 h | 226 MB | [`leapmultix-voix-ja-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-ja-sulafat-v1-1.zip) |
| Korean | Sulafat | Google | 10,227 | 9.1 h | 267 MB | [`leapmultix-voix-ko-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-ko-sulafat-v1-1.zip) |

<!-- /voix -->

Archive checksums are in [`SHA256SUMS`](SHA256SUMS): `sha256sum -c --ignore-missing SHA256SUMS`.

## Hear these voices in the game

You need Python 3 and a copy of the game that is ready to run (see its README).

```bash
git clone https://github.com/jls42/leapmultix-voix-libres.git
cd leapmultix-voix-libres
# put the downloaded archives here, then:
unzip -o 'leapmultix-voix-*.zip'
python3 outils/verifier.py                  # checks every clip against its index
python3 outils/brancher.py ../leapmultix    # creates the game's voice/ folder
```

In the game's folder, run `npm run serve`, then open
<http://localhost:8080/index.html?voix=local>. The voice is chosen in the game's settings.

`brancher.py` creates links to the clips. With `--copier` it copies them instead, which helps on
Windows or if you plan to move the game. Without these voices the game still speaks: it uses the
device's own speech synthesis.

## Reuse them elsewhere

Each phrase is one MP3 file (mono). The index `manifests/<language>/<version>.json` gives, for each
file:

- `text`: the phrase shown in the game;
- `said`: the text given to the voice, sometimes spelled differently so it is pronounced correctly;
- `duration`, `bytes`, `sha256`: length in seconds, size and checksum.

For example, `clips/en/sulafat-v1-1/100072jhmby.mp3` says “19 minus 11 equals 8”.

**Watch out for wrong sums.** The game asks “true or false” questions, so in every language many
phrases state a wrong result on purpose (“8 minus 3 equals 6”). Check the sum in `text` before reusing
a phrase of this kind.

## Licence

The clips, indexes and tools are released under the **AGPL v3 or later**, like the game: see
[LICENSE](LICENSE). The text and settings used to make them are in the indexes and in the game's
`scripts/voice/` folder.

The voices were generated with Google Cloud Text-to-Speech (Sulafat) and Mistral Voxtral TTS (Marie
and Jane). Neither company is affiliated with this project. If you use their services yourself, their
terms apply to that use.

**Not** in this repository, and not covered by this licence: the French voice “Lucie”. The game's sound
effects and welcome videos are in the [game's repository](https://github.com/jls42/leapmultix), under the
same licence as the game.

## When the game gets a new voice

The list of voices comes from the game's registry (`scripts/voice/voices.json` and
`alternatives.json`), and a voice is only published here if its provider's terms allow it. With the
game's repository next to this one, and the original voices in `LEAPMULTIX_VOICES` (Python 3.11 or
later):

```bash
python3 outils/preparer.py --verifier          # says what is missing here, writes nothing
python3 outils/preparer.py --release v1.1.0    # indexes, archives, catalogue and the table above
python3 outils/preparer.py --refaire           # rebuilds every archive: the same, byte for byte
```

The catalogue [`voix.json`](voix.json) gives the release, size and checksum of each archive: scripts
should read that file.

The game's F-Droid app ships two of these voices in Opus, about three times lighter (the `-opus.zip`
archives of v1.1.0). `outils/archiver_opus.py` rebuilds those archives, also byte for byte.
