#!/usr/bin/env python3
"""Archives des voix en Opus que l'appli F-Droid embarque.

    python3 outils/archiver_opus.py <dossier des voix en Opus> <langue>/<version>…

Les mêmes phrases que les archives MP3, en Opus (conteneur Ogg, 24 kb/s) : environ trois fois plus
léger. L'appli doit être refaite à l'identique par F-Droid, donc à partir de ces fichiers-là : un
autre encodeur donnerait d'autres octets.

- archives/leapmultix-voix-<langue>-<version>-opus.zip : LICENSE, opus/<langue>/<version>.json
  (l'empreinte de chaque clip) et opus/<langue>/<version>/<clip>.ogg.

Seule une voix du catalogue (voix.json) est acceptée : elle est donc libre. Chaque clip est comparé à
son empreinte, et la phrase de chacun à celles de l'index public. Les dates sont figées : les mêmes
sons redonnent la même archive.
"""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

from preparer import ICI, ajouter, lire

VOIX = re.compile(r"([a-z]{2})/([a-z]+-v[0-9]+-[0-9]+)")


def sha256(contenu):
    return hashlib.sha256(contenu).hexdigest()


def archiver(source, langue, version):
    """Écrit l'archive d'une voix ; rend son nom, son poids et son empreinte."""
    catalogue = {(voix["lang"], voix["version"]) for voix in lire(ICI / "voix.json")["voix"]}
    if (langue, version) not in catalogue:
        raise SystemExit(f"{langue}/{version} n'est pas une voix du catalogue (voix.json)")
    dossier = source / "opus" / langue / version
    fiche = dossier.with_name(f"{version}.json")
    clips = lire(fiche)["clips"]
    phrases = lire(ICI / "manifests" / langue / f"{version}.json")["clips"]
    presents = {fichier.name for fichier in dossier.iterdir()}
    if set(clips) != set(phrases) or presents != {f"{cle}.ogg" for cle in clips}:
        raise SystemExit(f"{langue}/{version} : les clips en Opus ne sont pas ceux de l'index public")
    chemin = ICI / "archives" / f"leapmultix-voix-{langue}-{version}-opus.zip"
    with zipfile.ZipFile(chemin, "w") as archive:
        ajouter(archive, "LICENSE", (ICI / "LICENSE").read_bytes())
        ajouter(archive, f"opus/{langue}/{version}.json", fiche.read_bytes())
        for cle, clip in sorted(clips.items()):
            son = (dossier / f"{cle}.ogg").read_bytes()
            if sha256(son) != clip["sha256"] or clip["mp3Sha256"] != phrases[cle]["sha256"]:
                raise SystemExit(f"{langue}/{version}/{cle}.ogg : empreinte inattendue")
            ajouter(archive, f"opus/{langue}/{version}/{cle}.ogg", son)
    contenu = chemin.read_bytes()
    return chemin.name, len(contenu), sha256(contenu)


def main():
    source, *voix = sys.argv[1:]
    if not voix:
        raise SystemExit("attendu : <dossier des voix en Opus> <langue>/<version>…")
    for nom in voix:
        trouve = VOIX.fullmatch(nom)
        if not trouve:
            raise SystemExit(f"« {nom} » : <langue>/<version> attendu")
        archive, octets, empreinte = archiver(Path(source), *trouve.groups())
        print(json.dumps({"archive": archive, "octets": octets, "sha256": empreinte}, ensure_ascii=False))


if __name__ == "__main__":
    main()
