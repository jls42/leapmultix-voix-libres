#!/usr/bin/env python3
"""Essais des outils sur un petit jeu et de petites voix inventés, dans un dossier temporaire.

    python3 -m unittest discover outils
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

DEPOT = Path(__file__).resolve().parent.parent


def entree(voix, version, fournisseur="google"):
    return {"voice": voix, "version": version, "provider": fournisseur,
            "voiceId": f"xx-Chirp3-HD-{voix}", "model": "" if fournisseur == "google" else "essai"}


class Outils(unittest.TestCase):
    def setUp(self):
        self.racine = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.racine)
        self.depot, self.jeu = self.racine / "voix-libres", self.racine / "leapmultix"
        self.origine = self.racine / "leapmultix-voices"
        shutil.copytree(DEPOT / "outils", self.depot / "outils", ignore=shutil.ignore_patterns("__pycache__"))
        for nom in ("LICENSE", "README.md", "README.fr.md"):
            shutil.copy(DEPOT / nom, self.depot / nom)
        (self.jeu / "scripts" / "voice").mkdir(parents=True)
        (self.jeu / "index.html").write_text("", "utf-8")
        self.registre({"fr": entree("lucie", "lucie-v1-1", "elevenlabs"), "en": entree("sulafat", "sulafat-v1-1")},
                      {"fr": [entree("marie", "marie-v1-1", "mistral")]})
        for langue, version in (("fr", "lucie-v1-1"), ("fr", "marie-v1-1"), ("en", "sulafat-v1-1")):
            self.enregistrer(langue, version, ["un", "deux"])
        self.lancer("preparer", "--release", "v1.0.0")

    def registre(self, defauts, autres):
        dossier = self.jeu / "scripts" / "voice"
        (dossier / "voices.json").write_text(json.dumps(defauts), "utf-8")
        (dossier / "alternatives.json").write_text(json.dumps(autres), "utf-8")

    def enregistrer(self, langue, version, phrases):
        clips = {}
        for phrase in phrases:
            son = f"{langue}{version}{phrase}".encode()
            fichier = self.origine / "clips" / langue / version / f"{phrase}.mp3"
            fichier.parent.mkdir(parents=True, exist_ok=True)
            fichier.write_bytes(son)
            clips[phrase] = {"text": phrase, "said": phrase, "duration": 1.5, "bytes": len(son),
                             "sha256": hashlib.sha256(son).hexdigest(), "requestId": "privé"}
        index = self.origine / "manifests" / langue / f"{version}.json"
        index.parent.mkdir(parents=True, exist_ok=True)
        index.write_text(json.dumps({"schema": "s", "lang": langue, "version": version, "clips": clips}), "utf-8")

    def lancer(self, outil, *options, code=0):
        if outil == "preparer":
            options += ("--origine", self.origine, "--jeu", self.jeu)
        fini = subprocess.run([sys.executable, self.depot / "outils" / f"{outil}.py", *options],
                              capture_output=True, text=True, cwd=self.depot, check=False)
        self.assertEqual(fini.returncode, code, fini.stdout + fini.stderr)
        return fini.stdout + fini.stderr

    def catalogue(self):
        return {(v["lang"], v["version"]): v for v in json.loads((self.depot / "voix.json").read_text("utf-8"))["voix"]}

    def test_premiere_publication(self):
        self.assertEqual(list(self.catalogue()), [("fr", "marie-v1-1"), ("en", "sulafat-v1-1")])
        self.assertIn("2 langues, 4 clips", (self.depot / "README.fr.md").read_text("utf-8"))
        self.assertNotIn("privé", (self.depot / "manifests/fr/marie-v1-1.json").read_text("utf-8"))
        self.assertIn("À jour : 2 voix", self.lancer("preparer", "--verifier"))
        self.assertIn("identique", self.lancer("preparer", "--refaire"))

    def test_nouvelle_voix(self):
        avant = self.catalogue()
        self.registre({"fr": entree("lucie", "lucie-v1-1", "elevenlabs"), "en": entree("sulafat", "sulafat-v1-1"),
                       "nl": entree("zoe", "zoe-v1-1")},
                      {"fr": [entree("anna", "anna-v1-1"), entree("marie", "marie-v1-1", "mistral")]})
        self.enregistrer("fr", "anna-v1-1", ["un"])
        self.enregistrer("nl", "zoe-v1-1", ["un"])
        oubli = self.lancer("preparer", "--verifier", code=1)
        self.assertIn("fr anna-v1-1 : nouvelle", oubli)
        self.assertIn("nl zoe-v1-1 : nouvelle", oubli)
        self.assertEqual(self.catalogue(), avant)
        sortie = self.lancer("preparer", "--release", "v1.1.0")
        self.assertIn("gh release create v1.1.0", sortie)
        self.assertNotIn("marie", sortie)
        apres = self.catalogue()
        self.assertEqual(apres["fr", "marie-v1-1"], avant["fr", "marie-v1-1"])
        self.assertEqual(apres["fr", "anna-v1-1"]["release"], "v1.1.0")
        self.assertIn("/v1.1.0/leapmultix-voix-nl-zoe-v1-1.zip", (self.depot / "README.md").read_text("utf-8"))
        self.lancer("preparer", "--verifier")

    def test_phrases_ajoutees_puis_voix_retiree(self):
        self.enregistrer("en", "sulafat-v1-1", ["un", "deux", "trois"])
        self.assertIn("en sulafat-v1-1 : changée", self.lancer("preparer", "--verifier", code=1))
        self.assertIn("ne se réécrit pas", self.lancer("preparer", "--release", "v1.0.0", code=1))
        self.lancer("preparer", "--release", "v1.1.0")
        self.assertEqual(self.catalogue()["en", "sulafat-v1-1"]["clips"], 3)
        self.registre({"en": entree("sulafat", "sulafat-v1-1")}, {})
        self.assertIn("plus dans le jeu", self.lancer("preparer", "--verifier", code=1))
        self.lancer("preparer", "--release", "v1.2.0")
        self.assertEqual(list(self.catalogue()), [("en", "sulafat-v1-1")])
        self.assertFalse((self.depot / "manifests/fr/marie-v1-1.json").exists())

    def test_voix_jamais_publiee(self):
        contenu = "".join(f.read_text("utf-8") for f in (self.depot / "manifests").rglob("*.json"))
        self.assertNotIn("lucie", contenu + (self.depot / "voix.json").read_text("utf-8"))
        self.registre({"en": entree("nova", "nova-v1-1", "inconnu")}, {})
        self.assertIn("fournisseur « inconnu » inconnu", self.lancer("preparer", "--verifier", code=1))

    def test_clip_abime(self):
        (self.origine / "clips/en/sulafat-v1-1/un.mp3").write_bytes(b"autre")
        self.assertIn("ne correspond pas", self.lancer("preparer", "--refaire", code=1))

    def test_brancher_une_voix_au_nom_nouveau(self):
        self.test_nouvelle_voix()
        for archive in (self.depot / "archives").glob("*.zip"):
            shutil.unpack_archive(archive, self.depot)
        self.lancer("verifier")
        self.lancer("brancher", str(self.jeu), "--copier")
        langues = json.loads((self.jeu / "voice/index.json").read_text("utf-8"))["languages"]
        self.assertEqual(langues["fr"]["voice"], "anna")
        self.assertEqual([v["voice"] for v in langues["fr"]["alternatives"]], ["marie"])
        self.assertEqual(langues["nl"]["voice"], "zoe")
        self.assertTrue((self.jeu / "voice/nl/zoe-v1-1/un.mp3").is_file())


if __name__ == "__main__":
    unittest.main()
