#!/usr/bin/env python3
"""Prépare les index publics et les archives des voix libres de LeapMultix.

    python3 outils/preparer.py <dépôt des voix d'origine>

- manifests/<langue>/<version>.json : l'index de la voix, sans les numéros de requête, les dates
  ni les coûts des fournisseurs ;
- archives/leapmultix-voix-<langue>-<version>.zip : les clips, leur index et la licence ;
- SHA256SUMS : l'empreinte de chaque archive.

Chaque clip est comparé à son index (taille et empreinte) avant d'entrer dans une archive : un
seul écart arrête tout. Les dates sont figées, donc les mêmes sons redonnent la même archive.
"""
import hashlib
import json
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
LANGUES = ("ar", "de", "en", "es", "hi", "it", "ja", "ko", "pt")
VOIX = [("en", "jane-v1-1"), ("fr", "marie-v1-3"), ("fr", "sulafat-v1-4")] + [
    (langue, "sulafat-v1-1") for langue in LANGUES
]
FOURNISSEURS = {
    "sulafat": {"provider": "google", "model": "Chirp 3 HD"},
    "marie": {"provider": "mistral", "model": "voxtral-mini-tts-2603"},
    "jane": {"provider": "mistral", "model": "voxtral-mini-tts-2603"},
}
CHAMPS = ("text", "said", "duration", "bytes", "sha256")
DATE = (2026, 1, 1, 0, 0, 0)


def ajouter(archive, nom, contenu):
    fiche = zipfile.ZipInfo(nom, DATE)
    fiche.external_attr = 0o644 << 16
    archive.writestr(fiche, contenu, zipfile.ZIP_STORED)


def preparer(origine, langue, version):
    index = json.loads((origine / "manifests" / langue / f"{version}.json").read_text("utf-8"))
    if (index["lang"], index["version"]) != (langue, version):
        raise SystemExit(f"{langue}/{version} : l'index décrit une autre voix")
    voix = version.split("-")[0]
    index.update(voice=voix, license="AGPL-3.0-or-later", **FOURNISSEURS[voix])
    index["clips"] = {
        cle: {champ: clip[champ] for champ in CHAMPS} for cle, clip in sorted(index["clips"].items())
    }
    index["clips"] = index.pop("clips")  # les clips en dernier, l'en-tête reste lisible
    public = ICI / "manifests" / langue / f"{version}.json"
    public.parent.mkdir(parents=True, exist_ok=True)
    public.write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", "utf-8")

    nom = f"leapmultix-voix-{langue}-{version}.zip"
    dossier = f"clips/{langue}/{version}"
    presents = {fichier.stem for fichier in (origine / dossier).glob("*.mp3")}
    if presents != set(index["clips"]):
        raise SystemExit(f"{langue}/{version} : les clips ne sont pas ceux de l'index")
    with zipfile.ZipFile(ICI / "archives" / nom, "w") as archive:
        ajouter(archive, "LICENSE", (ICI / "LICENSE").read_bytes())
        ajouter(archive, f"manifests/{langue}/{version}.json", public.read_bytes())
        for cle, clip in index["clips"].items():
            son = (origine / dossier / f"{cle}.mp3").read_bytes()
            if len(son) != clip["bytes"] or hashlib.sha256(son).hexdigest() != clip["sha256"]:
                raise SystemExit(f"{langue}/{version}/{cle}.mp3 ne correspond pas à l'index")
            ajouter(archive, f"{dossier}/{cle}.mp3", son)
    with open(ICI / "archives" / nom, "rb") as fichier:
        empreinte = hashlib.file_digest(fichier, "sha256").hexdigest()
    return nom, empreinte, len(index["clips"])


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    origine = Path(sys.argv[1]).resolve()
    (ICI / "archives").mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as groupe:
        taches = [groupe.submit(preparer, origine, *voix) for voix in VOIX]
        resultats = sorted(tache.result() for tache in taches)
    (ICI / "SHA256SUMS").write_text("".join(f"{e}  {n}\n" for n, e, _ in resultats), "utf-8")
    print(f"{len(resultats)} archives, {sum(c for _, _, c in resultats)} clips")


if __name__ == "__main__":
    main()
