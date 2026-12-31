# Les voix libres de LeapMultix

[English](README.md) · **Français**

Des voix enregistrées pour [LeapMultix](https://github.com/jls42/leapmultix), un jeu gratuit et sans
publicité pour apprendre les tables de multiplication et le calcul mental :
<!-- total -->10 langues, 123 639 clips, environ 99 heures de son<!-- /total -->.

**⬇️ Les voix sont à télécharger dans les [Releases](https://github.com/jls42/leapmultix-voix-libres/releases)**, pas dans la liste des fichiers ci-dessus.

**Ce sont des voix de synthèse**, produites avec des services d'intelligence artificielle. Ce ne sont
pas des enregistrements de personnes. Merci de le dire aussi si vous les réutilisez.

## Télécharger

Les sons sont dans les [« releases »](https://github.com/jls42/leapmultix-voix-libres/releases), une
archive par voix et par langue. Chacune contient les fichiers MP3, leur index et la licence.

<!-- voix -->

| Langue | Voix | Service | Phrases | Durée | Taille | Archive |
| --- | --- | --- | --- | --- | --- | --- |
| Français | Marie | Mistral | 10 292 | 7,3 h | 216 Mo | [`leapmultix-voix-fr-marie-v1-3.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-fr-marie-v1-3.zip) |
| Français | Sulafat | Google | 10 292 | 7,3 h | 217 Mo | [`leapmultix-voix-fr-sulafat-v1-4.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-fr-sulafat-v1-4.zip) |
| Anglais | Sulafat | Google | 10 291 | 7,5 h | 222 Mo | [`leapmultix-voix-en-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-en-sulafat-v1-1.zip) |
| Anglais | Jane | Mistral | 10 291 | 9,0 h | 264 Mo | [`leapmultix-voix-en-jane-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-en-jane-v1-1.zip) |
| Espagnol | Sulafat | Google | 10 291 | 7,6 h | 226 Mo | [`leapmultix-voix-es-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-es-sulafat-v1-1.zip) |
| Portugais | Sulafat | Google | 10 227 | 8,9 h | 262 Mo | [`leapmultix-voix-pt-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-pt-sulafat-v1-1.zip) |
| Allemand | Sulafat | Google | 10 748 | 9,4 h | 277 Mo | [`leapmultix-voix-de-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-de-sulafat-v1-1.zip) |
| Italien | Sulafat | Google | 10 227 | 7,2 h | 214 Mo | [`leapmultix-voix-it-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-it-sulafat-v1-1.zip) |
| Hindi | Sulafat | Google | 10 299 | 7,7 h | 228 Mo | [`leapmultix-voix-hi-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-hi-sulafat-v1-1.zip) |
| Arabe | Sulafat | Google | 10 227 | 10,7 h | 315 Mo | [`leapmultix-voix-ar-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-ar-sulafat-v1-1.zip) |
| Japonais | Sulafat | Google | 10 227 | 7,6 h | 226 Mo | [`leapmultix-voix-ja-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-ja-sulafat-v1-1.zip) |
| Coréen | Sulafat | Google | 10 227 | 9,1 h | 267 Mo | [`leapmultix-voix-ko-sulafat-v1-1.zip`](https://github.com/jls42/leapmultix-voix-libres/releases/download/v1.0.0/leapmultix-voix-ko-sulafat-v1-1.zip) |

<!-- /voix -->

Les empreintes des archives sont dans [`SHA256SUMS`](SHA256SUMS) : `sha256sum -c --ignore-missing SHA256SUMS`.

## Écouter ces voix dans le jeu

Il faut Python 3 et une copie du jeu, prête à être lancée (voir son README).

```bash
git clone https://github.com/jls42/leapmultix-voix-libres.git
cd leapmultix-voix-libres
# placer ici les archives téléchargées, puis :
unzip -o 'leapmultix-voix-*.zip'
python3 outils/verifier.py                  # compare chaque clip à son index
python3 outils/brancher.py ../leapmultix    # crée le dossier voice/ du jeu
```

Dans le dossier du jeu, lancer `npm run serve`, puis ouvrir
<http://localhost:8080/index.html?voix=local>. La voix se choisit dans les réglages du jeu.

`brancher.py` pose des liens vers les clips. Avec `--copier`, il les copie : c'est utile sous Windows,
ou pour déplacer le jeu ensuite. Sans ces voix, le jeu parle quand même : il utilise la synthèse
vocale de l'appareil.

## Les réutiliser ailleurs

Chaque phrase est un fichier MP3 (mono). L'index `manifests/<langue>/<version>.json` donne pour chaque
fichier :

- `text` : la phrase affichée dans le jeu ;
- `said` : le texte donné à la voix, parfois écrit autrement pour être bien prononcé ;
- `duration`, `bytes`, `sha256` : durée en secondes, taille et empreinte.

`clips/fr/marie-v1-3/1009navgsti.mp3` dit ainsi « Combien font 14 plus 10 ? ».

**Attention aux calculs faux.** Le jeu pose des questions « vrai ou faux » : dans chaque langue, de
nombreuses phrases annoncent donc volontairement un mauvais résultat (« 7 fois 8 égale 57 »). Vérifiez
le calcul de `text` avant de réutiliser une phrase de ce genre.

## Licence

Les clips, les index et les outils sont publiés sous licence **AGPL v3 ou ultérieure**, comme le jeu :
voir [LICENSE](LICENSE). Le texte et les réglages qui ont servi à les produire sont dans les index et
dans le dossier `scripts/voice/` du jeu.

Les voix ont été générées avec Google Cloud Text-to-Speech (Sulafat) et Mistral Voxtral TTS (Marie et
Jane). Ces deux entreprises ne sont pas associées au projet. Si vous utilisez vous-même leurs
services, leurs conditions s'appliquent à cet usage.

N'est **pas** dans ce dépôt, et n'est pas couverte par cette licence : la voix française « Lucie ». Les
bruitages et les vidéos d'accueil du jeu sont dans le [dépôt du jeu](https://github.com/jls42/leapmultix),
sous la même licence que lui.

## Quand le jeu gagne une voix

La liste des voix vient du registre du jeu (`scripts/voice/voices.json` et `alternatives.json`), et une
voix n'est publiée ici que si les conditions de son fournisseur le permettent. Avec le dépôt du jeu à
côté de celui-ci, et les voix d'origine dans `LEAPMULTIX_VOICES` (Python 3.11 ou plus) :

```bash
python3 outils/preparer.py --verifier          # dit ce qui manque ici, sans rien écrire
python3 outils/preparer.py --release v1.1.0    # index, archives, catalogue et tableaux ci-dessus
python3 outils/preparer.py --refaire           # refait toutes les archives : les mêmes, à l'octet près
```

Le catalogue [`voix.json`](voix.json) donne, pour chaque archive, la « release » qui la porte, sa
taille et son empreinte : c'est lui qu'un script doit lire.

L'appli F-Droid du jeu embarque deux de ces voix en Opus, environ trois fois plus léger (archives
`-opus.zip` de la v1.1.0). `outils/archiver_opus.py` refait ces archives, elles aussi à l'octet près.
