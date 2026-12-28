#!/usr/bin/env python3
"""Branche les voix décompressées sur une copie du jeu LeapMultix.

    python3 outils/brancher.py <dossier du jeu> [--source <dossier>] [--copier]

Crée <dossier du jeu>/voice/ : un lien vers les clips de chaque voix trouvée (une vraie copie avec
--copier) et l'index que lit le jeu. Un dossier voice/ déjà présent n'est jamais écrasé.
"""
import argparse
import json
import re
import shutil
from pathlib import Path

CATALOGUE = Path(__file__).resolve().parent.parent / "voix.json"


def rangs():
    """L'ordre du menu du jeu, lu dans le catalogue : la première voix trouvée d'une langue est sa
    voix par défaut. Une voix absente du catalogue passe après les autres."""
    voix = json.loads(CATALOGUE.read_text("utf-8"))["voix"] if CATALOGUE.is_file() else []
    return {(fiche["lang"], fiche["version"]): rang for rang, fiche in enumerate(voix)}


def lire_index(fichier):
    """L'index, si sa langue et sa version sont bien celles de son chemin : elles servent à
    construire des dossiers, un index modifié ne doit pas pouvoir en désigner un autre."""
    index = json.loads(fichier.read_text("utf-8"))
    langue, version = fichier.parent.name, fichier.stem
    if not (re.fullmatch(r"[a-z]{2}", langue) and re.fullmatch(r"[a-z]+-v[0-9]+-[0-9]+", version)):
        raise SystemExit(f"{fichier} : nom d'index inattendu")
    if (index.get("lang"), index.get("version")) != (langue, version):
        raise SystemExit(f"{fichier} : l'index décrit une autre voix")
    return index


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    options.add_argument("jeu", type=Path)
    options.add_argument("--source", type=Path, default=Path("."))
    options.add_argument("--copier", action="store_true")
    choix = options.parse_args()
    if not (choix.jeu / "index.html").is_file():
        raise SystemExit(f"{choix.jeu} n'est pas le dossier du jeu (index.html absent)")
    cible = choix.jeu.resolve() / "voice"
    if cible.exists():
        raise SystemExit(f"{cible} existe déjà : le retirer ou le renommer d'abord")

    langues = {}
    schemas = set()
    for fichier in sorted(choix.source.glob("manifests/*/*.json")):
        index = lire_index(fichier)
        clips = (choix.source / "clips" / index["lang"] / index["version"]).resolve()
        if clips.is_dir():
            schemas.add(index["schema"])
            langues.setdefault(index["lang"], []).append((index, clips))
    if not langues:
        raise SystemExit(f"Aucun clip dans {choix.source}/clips : décompresser d'abord une archive")
    if len(schemas) != 1:
        raise SystemExit("Ces voix n'ont pas toutes le même schéma d'index")

    entrees, ordre = {}, rangs()
    for langue, voix in sorted(langues.items()):
        voix.sort(key=lambda v: (ordre.get((langue, v[0]["version"]), len(ordre)), v[0]["version"]))
        fiches = []
        for index, clips in voix:
            dossier = cible / langue / index["version"]
            dossier.parent.mkdir(parents=True, exist_ok=True)
            if choix.copier:
                shutil.copytree(clips, dossier)
            else:
                dossier.symlink_to(clips, target_is_directory=True)
            fiches.append(
                {"voice": index["voice"], "version": index["version"], "format": "mp3",
                 "audience": "all", "provider": index["provider"]}
            )
        entrees[langue] = {**fiches[0], "defaultOn": True}
        if fiches[1:]:
            entrees[langue]["alternatives"] = fiches[1:]
        print(f"{langue} : {', '.join(f['voice'] for f in fiches)}")
    contenu = {"schema": schemas.pop(), "languages": entrees}
    (cible / "index.json").write_text(json.dumps(contenu, indent=2) + "\n", "utf-8")


if __name__ == "__main__":
    main()
