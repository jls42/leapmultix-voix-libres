#!/usr/bin/env python3
"""Tient ce dépôt à jour des voix du jeu : index publics, archives, catalogue et README.

    python3 outils/preparer.py --verifier           dit ce qui manque, sans rien écrire
    python3 outils/preparer.py --release v1.1.0     prépare les voix nouvelles ou changées
    python3 outils/preparer.py --refaire            refait toutes les archives et les compare

La liste des voix n'est écrite nulle part ici : elle vient du registre du jeu
(scripts/voice/voices.json et alternatives.json). Une voix est publiable selon son fournisseur
(LIBRES, NON_LIBRES) ; un fournisseur inconnu arrête tout, le temps de lire ses conditions.

- manifests/<langue>/<version>.json : l'index de la voix, sans les numéros de requête, les dates
  ni les coûts des fournisseurs ;
- archives/leapmultix-voix-<langue>-<version>.zip : les clips, leur index et la licence ;
- voix.json : le catalogue (voix, archive, taille, empreinte, « release » qui la porte), dans
  l'ordre du menu du jeu ; SHA256SUMS et les tableaux des README en sont tirés.

Chaque clip est comparé à son index (taille et empreinte) avant d'entrer dans une archive : un
seul écart arrête tout. Les dates sont figées, donc les mêmes sons redonnent la même archive.
"""
import argparse
import hashlib
import json
import os
import re
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
DEPOT = "https://github.com/jls42/leapmultix-voix-libres"
# Fournisseurs dont les conditions, lues le 22/12/2026, laissent publier les sons produits
LIBRES = {"google": "Google", "mistral": "Mistral"}
# Fournisseurs dont les conditions l'interdisent : ces voix ne sortent jamais d'ici
NON_LIBRES = {"elevenlabs"}
CHAMPS = ("text", "said", "duration", "bytes", "sha256")
DATE = (2026, 1, 1, 0, 0, 0)
LANGUES = {
    "fr": ("Français", "French"), "en": ("Anglais", "English"), "es": ("Espagnol", "Spanish"),
    "pt": ("Portugais", "Portuguese"), "de": ("Allemand", "German"), "it": ("Italien", "Italian"),
    "nl": ("Néerlandais", "Dutch"), "sv": ("Suédois", "Swedish"), "pl": ("Polonais", "Polish"),
    "ro": ("Roumain", "Romanian"), "hi": ("Hindi", "Hindi"), "ar": ("Arabe", "Arabic"),
    "ja": ("Japonais", "Japanese"), "ko": ("Coréen", "Korean"), "zh": ("Chinois", "Chinese"),
}


def lire(fichier):
    if not fichier.is_file():
        raise SystemExit(f"Fichier introuvable : {fichier}")
    return json.loads(fichier.read_text("utf-8"))


def modele(entree):
    if entree.get("model"):
        return entree["model"]
    if entree["provider"] == "google" and "-Chirp3-HD-" in entree["voiceId"]:
        return "Chirp 3 HD"
    raise SystemExit(f"{entree['version']} : modèle inconnu")


def voix_publiables(jeu):
    """Les voix du registre du jeu que ce dépôt peut publier, dans l'ordre du menu du jeu."""
    registre = jeu / "scripts" / "voice"
    autres = lire(registre / "alternatives.json")
    voix = []
    for langue, defaut in lire(registre / "voices.json").items():
        for entree in [defaut, *autres.get(langue, [])]:
            fournisseur, version = entree["provider"], entree["version"]
            if fournisseur in NON_LIBRES:
                continue
            if fournisseur not in LIBRES:
                raise SystemExit(
                    f"{langue} {version} : fournisseur « {fournisseur} » inconnu. Lire ses conditions,"
                    " puis l'ajouter à LIBRES ou à NON_LIBRES (outils/preparer.py)"
                )
            if langue not in LANGUES:
                raise SystemExit(f"{langue} : nom de la langue à ajouter à LANGUES (outils/preparer.py)")
            if not re.fullmatch(r"[a-z]+-v[0-9]+-[0-9]+", version):
                raise SystemExit(f"{langue} {version} : nom de version inattendu")
            voix.append({"lang": langue, "version": version, "voice": entree["voice"],
                         "provider": fournisseur, "model": modele(entree)})
    return voix


def index_public(origine, voix):
    """L'index publié d'une voix, tiré de celui du dépôt d'origine : (contenu, texte)."""
    langue, version = voix["lang"], voix["version"]
    index = lire(origine / "manifests" / langue / f"{version}.json")
    if (index["lang"], index["version"]) != (langue, version):
        raise SystemExit(f"{langue}/{version} : l'index décrit une autre voix")
    clips = index.pop("clips")
    index.update(voice=voix["voice"], license="AGPL-3.0-or-later",
                 provider=voix["provider"], model=voix["model"])
    # Les clips en dernier : l'en-tête reste lisible
    index["clips"] = {cle: {champ: clip[champ] for champ in CHAMPS} for cle, clip in sorted(clips.items())}
    return index, json.dumps(index, ensure_ascii=False, indent=1) + "\n"


def ajouter(archive, nom, contenu):
    fiche = zipfile.ZipInfo(nom, DATE)
    fiche.external_attr = 0o644 << 16
    archive.writestr(fiche, contenu, zipfile.ZIP_STORED)


def archiver(origine, voix):
    """Écrit l'archive d'une voix et rend sa fiche de catalogue, sans la « release »."""
    langue, version = voix["lang"], voix["version"]
    index, texte = index_public(origine, voix)
    nom = f"leapmultix-voix-{langue}-{version}.zip"
    dossier = f"clips/{langue}/{version}"
    presents = {fichier.stem for fichier in (origine / dossier).glob("*.mp3")}
    if presents != set(index["clips"]):
        raise SystemExit(f"{langue}/{version} : les clips ne sont pas ceux de l'index")
    chemin = ICI / "archives" / nom
    with zipfile.ZipFile(chemin, "w") as archive:
        ajouter(archive, "LICENSE", (ICI / "LICENSE").read_bytes())
        ajouter(archive, f"manifests/{langue}/{version}.json", texte.encode("utf-8"))
        for cle, clip in index["clips"].items():
            son = (origine / dossier / f"{cle}.mp3").read_bytes()
            if len(son) != clip["bytes"] or hashlib.sha256(son).hexdigest() != clip["sha256"]:
                raise SystemExit(f"{langue}/{version}/{cle}.mp3 ne correspond pas à l'index")
            ajouter(archive, f"{dossier}/{cle}.mp3", son)
    with open(chemin, "rb") as fichier:
        empreinte = hashlib.file_digest(fichier, "sha256").hexdigest()
    return {
        **{champ: voix[champ] for champ in ("lang", "voice", "version", "provider")},
        "clips": len(index["clips"]),
        "duration": round(sum(clip["duration"] for clip in index["clips"].values())),
        "archive": nom, "bytes": chemin.stat().st_size, "sha256": empreinte,
    }


def tout_archiver(origine, voix):
    (ICI / "archives").mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as groupe:
        return list(groupe.map(archiver, [origine] * len(voix), voix))


def cle(fiche):
    return fiche["lang"], fiche["version"]


def comparer(origine, voix, catalogue):
    """(voix nouvelles ou changées, fiches de voix que le jeu n'a plus)."""
    connues = {cle(fiche) for fiche in catalogue}
    a_faire = []
    for v in voix:
        public = ICI / "manifests" / v["lang"] / f"{v['version']}.json"
        if cle(v) not in connues or not public.is_file():
            a_faire.append((v, "nouvelle"))
        elif public.read_text("utf-8") != index_public(origine, v)[1]:
            a_faire.append((v, "changée"))
    du_jeu = {cle(v) for v in voix}
    return a_faire, [fiche for fiche in catalogue if cle(fiche) not in du_jeu]


def nombre(valeur, francais):
    return f"{valeur:,}".replace(",", " ") if francais else f"{valeur:,}"


def tableau(fiches, francais):
    def lignes():
        if francais:
            yield "Langue", "Voix", "Service", "Phrases", "Durée", "Taille", "Archive"
        else:
            yield "Language", "Voice", "Service", "Phrases", "Length", "Size", "Archive"
        for f in fiches:
            heures = f"{f['duration'] / 3600:.1f} h"
            yield (
                LANGUES[f["lang"]][0 if francais else 1], f["voice"].capitalize(), LIBRES[f["provider"]],
                nombre(f["clips"], francais), heures.replace(".", ",") if francais else heures,
                f"{f['bytes'] / 1e6:.0f} {'Mo' if francais else 'MB'}",
                f"[`{f['archive']}`]({DEPOT}/releases/download/{f['release']}/{f['archive']})",
            )

    entete, *reste = lignes()
    return "\n".join("| " + " | ".join(ligne) + " |" for ligne in (entete, ("---",) * 7, *reste))


def total(fiches, francais):
    clips = nombre(sum(f["clips"] for f in fiches), francais)
    heures = sum(f["duration"] for f in fiches) / 3600
    langues = len({f["lang"] for f in fiches})
    if francais:
        return f"{langues} langues, {clips} clips, environ {heures:.0f} heures de son"
    return f"{langues} languages, {clips} clips, about {heures:.0f} hours of audio"


def remplir(texte, repere, contenu):
    motif = re.compile(rf"(<!-- {repere} -->).*?(<!-- /{repere} -->)", re.S)
    texte, combien = motif.subn(lambda m: m[1] + contenu + m[2], texte)
    if combien != 1:
        raise SystemExit(f"Repère « {repere} » introuvable (ou en double) dans un README")
    return texte


def ecrire_catalogue(fiches):
    (ICI / "voix.json").write_text(
        json.dumps({"depot": DEPOT, "voix": fiches}, ensure_ascii=False, indent=2) + "\n", "utf-8")
    sommes = sorted((f["archive"], f["sha256"]) for f in fiches)
    (ICI / "SHA256SUMS").write_text("".join(f"{somme}  {nom}\n" for nom, somme in sommes), "utf-8")
    for nom, francais in (("README.fr.md", True), ("README.md", False)):
        texte = (ICI / nom).read_text("utf-8")
        texte = remplir(texte, "total", total(fiches, francais))
        texte = remplir(texte, "voix", "\n\n" + tableau(fiches, francais) + "\n\n")
        (ICI / nom).write_text(texte, "utf-8")


def refaire(origine, voix, catalogue):
    attendues = {fiche["archive"]: fiche["sha256"] for fiche in catalogue}
    ecarts = 0
    for fiche in tout_archiver(origine, voix):
        pareille = attendues.get(fiche["archive"]) == fiche["sha256"]
        ecarts += not pareille
        print(f"{fiche['archive']} : {'identique' if pareille else 'DIFFÉRENTE de celle du catalogue'}")
    raise SystemExit(1 if ecarts else 0)


def preparer(origine, voix, catalogue, a_faire, release):
    if any(fiche["release"] == release for fiche in catalogue):
        raise SystemExit(f"{release} porte déjà des archives : une archive publiée ne se réécrit pas")
    faites = tout_archiver(origine, [v for v, _ in a_faire])
    for v, _ in a_faire:
        public = ICI / "manifests" / v["lang"] / f"{v['version']}.json"
        public.parent.mkdir(parents=True, exist_ok=True)
        public.write_text(index_public(origine, v)[1], "utf-8")
    fiches = {cle(fiche): fiche for fiche in catalogue}
    fiches.update({cle(fiche): {**fiche, "release": release} for fiche in faites})
    ecrire_catalogue([fiches[cle(v)] for v in voix])
    if faites:
        archives = " ".join(f"archives/{fiche['archive']}" for fiche in faites)
        print(f"\nAprès le commit, et avec l'accord du propriétaire :\n"
              f"gh release create {release} {archives} SHA256SUMS")


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    options.add_argument("--origine", type=Path, help="dépôt des voix d'origine",
                         default=Path(os.environ.get("LEAPMULTIX_VOICES") or ICI.parent / "leapmultix-voices"))
    options.add_argument("--jeu", type=Path, help="dépôt du jeu", default=ICI.parent / "leapmultix")
    action = options.add_mutually_exclusive_group(required=True)
    action.add_argument("--verifier", action="store_true")
    action.add_argument("--refaire", action="store_true")
    action.add_argument("--release", metavar="vX.Y.Z")
    choix = options.parse_args()
    if choix.release and not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", choix.release):
        raise SystemExit("--release attend un nom comme v1.1.0")

    voix = voix_publiables(choix.jeu)
    catalogue = lire(ICI / "voix.json")["voix"] if (ICI / "voix.json").is_file() else []
    if choix.refaire:
        refaire(choix.origine, voix, catalogue)
    a_faire, retirees = comparer(choix.origine, voix, catalogue)
    for v, etat in a_faire:
        print(f"{v['lang']} {v['version']} : {etat}")
    for fiche in retirees:
        print(f"{fiche['lang']} {fiche['version']} : plus dans le jeu")
    if not a_faire and not retirees:
        print(f"À jour : {len(voix)} voix")
        return
    if choix.verifier:
        raise SystemExit(1)
    preparer(choix.origine, voix, catalogue, a_faire, choix.release)
    for fiche in retirees:
        (ICI / "manifests" / fiche["lang"] / f"{fiche['version']}.json").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
