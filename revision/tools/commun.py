"""Fonctions communes aux outils du plugin `revision` (doctool, suivi, aide, installer).

Règles de portabilité (CONCEPTION.md §3.4) : Python seul, `pathlib` pour tous les chemins,
UTF-8 explicite pour toute lecture et écriture, aucun programme Linux appelé.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
import unicodedata
from pathlib import Path
from typing import NoReturn

PLUGIN = Path(__file__).resolve().parent.parent          # racine du plugin (…/revision)
FORMATS = PLUGIN / "docs" / "formats"

# Types de sources : dossier sous sources/ et plage d'id (CONCEPTION.md §4.3)
TYPES = {
    "cours":     {"dossier": "cours",     "plage": (1, 14)},
    "td":        {"dossier": "td",        "plage": (15, 34)},
    "tp":        {"dossier": "tp",        "plage": (15, 34)},
    "annale":    {"dossier": "annales",   "plage": (35, 49)},
    "corrige":   {"dossier": "corriges",  "plage": (50, 69)},
    "consignes": {"dossier": "consignes", "plage": (70, 79)},
    "article":   {"dossier": "articles",  "plage": (70, 79)},
    "notes":     {"dossier": "notes",     "plage": (80, 99)},
    "manuscrit": {"dossier": "numerises", "plage": (80, 99)},
}

for _flux in (sys.stdout, sys.stderr):                     # console Windows (cp1252) : forcer l'UTF-8
    try:
        _flux.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass


WINDOWS = sys.platform == "win32"


def _dossiers_windows() -> list[Path]:
    """Dossiers d'installation habituels sous Windows, que les installateurs n'ajoutent pas toujours au PATH
    (constaté en V7 : LibreOffice installé dans Program Files, absent du PATH)."""
    pf = [Path(os.environ.get(v, d)) for v, d in (("ProgramFiles", r"C:\Program Files"),
                                                   ("ProgramFiles(x86)", r"C:\Program Files (x86)"))]
    local = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    d = [p / "LibreOffice" / "program" for p in pf]
    d += [local / "Programs" / "MiKTeX" / "miktex" / "bin" / "x64"] + [p / "MiKTeX" / "miktex" / "bin" / "x64" for p in pf]
    for tl in sorted(Path("C:/texlive").glob("*/bin/*"), reverse=True):      # C:\texlive\2025\bin\windows
        d.append(tl)
    d += [local / "Pandoc"] + [p / "Pandoc" for p in pf]
    d += [p / "Git" / "bin" for p in pf] + [p / "Git" / "cmd" for p in pf]
    return d


def programme(*noms: str) -> str | None:
    """Chemin du premier programme trouvé : dans le PATH, puis (Windows) dans les dossiers d'installation habituels."""
    for n in noms:
        if (p := shutil.which(n)):
            return p
    if WINDOWS:
        for n in noms:
            for d in _dossiers_windows():
                for ext in (".exe", ".cmd", ".bat", ""):
                    if (d / f"{n}{ext}").is_file():
                        return str(d / f"{n}{ext}")
    return None


def die(msg: str, code: int = 2) -> NoReturn:
    print(f"ERREUR: {msg}", file=sys.stderr)
    sys.exit(code)


def racine_projet() -> Path:
    """Le projet de révision : $REVISION_PROJET (posé par ./doc et ./suivi), sinon le premier dossier
    parent du dossier courant qui contient projet.json."""
    env = os.environ.get("REVISION_PROJET")
    if env:
        return Path(env).resolve()
    here = Path.cwd().resolve()
    for d in (here, *here.parents):
        if (d / "projet.json").is_file():
            return d
    die("aucun projet de révision ici (projet.json introuvable) — créer un projet avec /revision:demarrer")


def lire_texte(p: Path) -> str:
    return p.read_text(encoding="utf-8-sig")              # BOM toléré (Bloc-notes, PowerShell 5 sous Windows)


def ecrire_texte(p: Path, texte: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)


def jload(p: Path, defaut):
    return json.loads(lire_texte(p)) if p.exists() else defaut


def jsave(p: Path, obj) -> None:
    """Écriture atomique (fichier temporaire puis remplacement)."""
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    ecrire_texte(tmp, json.dumps(obj, ensure_ascii=False, indent=1) + "\n")
    os.replace(tmp, p)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def slug(texte: str, maxlen: int = 32) -> str:
    """Alias ASCII minuscule sans espace : « 3-Optimisation multi-objectifs » → « 3-optimisation-multi-objectifs »."""
    t = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    return (t[:maxlen].rstrip("-")) or "document"


class Projet:
    """Accès au projet : chemins, configuration, registre des sources."""

    def __init__(self, root: Path | None = None):
        self.root = root or racine_projet()
        self.sources = self.root / "sources"
        self.txt = self.sources / "txt"
        self.pages = self.sources / "pages"
        self.depot = self.root / "depot"
        self.originaux = self.depot / "originaux"
        self.journal = self.root / "journal"
        self.f_registre = self.sources / "registre.json"
        self.config = jload(self.root / "projet.json", {})
        self.registre: list[dict] = jload(self.f_registre, [])

    def sauver_registre(self) -> None:
        self.registre.sort(key=lambda e: e["id"])
        jsave(self.f_registre, self.registre)

    def entree(self, alias: str) -> dict:
        a = alias.lower()
        for e in self.registre:
            if a in (e["alias"], e["id"], e["id"].lstrip("0")):
                return e
        valides = ", ".join(e["alias"] for e in self.registre) or "(registre vide)"
        die(f"alias inconnu {alias!r} — alias valides : {valides}")

    def chemin(self, e: dict) -> Path:
        return self.root / e["fichier"]

    def etiquettes(self) -> set[str] | None:
        """Étiquettes de notions autorisées (domaine/etiquettes.txt), ou None si la liste n'existe pas encore."""
        p = self.root / "domaine" / "etiquettes.txt"
        if not p.exists():
            return None
        return {ln.split("#")[0].strip() for ln in lire_texte(p).splitlines() if ln.split("#")[0].strip()}
