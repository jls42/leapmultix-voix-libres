#!/usr/bin/env python3
"""Compare les clips décompressés à leur index : présence, taille et empreinte.

    python3 outils/verifier.py [dossier où les archives ont été décompressées]

Code 0 si tout correspond, 1 sinon. Une voix qui n'a pas été téléchargée est signalée, sans erreur.
"""
import hashlib
import json
import re
import sys
from pathlib import Path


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


def ecarts(dossier, clips):
    presents = {fichier.stem for fichier in dossier.glob("*.mp3")}
    for cle in sorted(presents - set(clips)):
        yield f"{cle}.mp3 n'est pas dans l'index"
    for cle, clip in clips.items():
        if cle not in presents:
            yield f"{cle}.mp3 manque"
            continue
        son = (dossier / f"{cle}.mp3").read_bytes()
        if len(son) != clip["bytes"] or hashlib.sha256(son).hexdigest() != clip["sha256"]:
            yield f"{cle}.mp3 est différent"


def main():
    racine = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    index = sorted(racine.glob("manifests/*/*.json"))
    if not index:
        raise SystemExit(f"Aucun index dans {racine}/manifests")
    controles = fautes = 0
    for fichier in index:
        voix = lire_index(fichier)
        dossier = racine / "clips" / voix["lang"] / voix["version"]
        if not dossier.is_dir():
            print(f"{voix['lang']} {voix['version']} : pas téléchargée")
            continue
        controles += 1
        trouves = list(ecarts(dossier, voix["clips"]))
        fautes += len(trouves)
        print(f"{voix['lang']} {voix['version']} : {len(voix['clips'])} clips, {len(trouves)} écart(s)")
        for ecart in trouves[:5]:
            print(f"  {ecart}")
    if not controles:
        raise SystemExit("Aucun clip trouvé : décompresser d'abord une archive ici")
    raise SystemExit(1 if fautes else 0)


if __name__ == "__main__":
    main()
