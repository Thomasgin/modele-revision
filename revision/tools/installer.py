#!/usr/bin/env python3
"""installer — prépare un dossier de projet de révision : arborescence, projet.json, permissions,
scripts d'appel ./doc et ./suivi (+ .cmd pour Windows), venv et dépendances.

  python3 installer.py DOSSIER [--systeme linux|windows] [--matiere "…"] [--sans-venv]

Utilisé par /revision:demarrer (V1). Ne remplace jamais un fichier existant, sauf les scripts d'appel
(qui ne contiennent que le chemin du plugin). Sans effet sur depot/ et sources/ s'ils existent.
"""
from __future__ import annotations

import argparse
import platform
import stat
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import PLUGIN, TYPES, ecrire_texte, jload, jsave, lire_texte  # noqa: E402

MODELES = PLUGIN / "modeles"
DEPENDANCES = ["pymupdf", "pillow", "pytest"]
DOSSIERS = ["depot/originaux", "sources/txt", "sources/pages", "domaine", "fiches", "corriges", "qcm",
            "exercices", "questions-cours", "oral", "scripts", "journal/audits", "journal/corrections",
            "journal/revues", "journal/analyses"] + [f"sources/{t['dossier']}" for t in TYPES.values()]

SH = """#!/usr/bin/env sh
# Script d'appel du plugin revision : ./{nom} <commande> …  (./{nom} -h). Écrit par installer.py.
D="$(cd "$(dirname "$0")" && pwd)"
PLUGIN="{plugin}"
if [ -x "$D/venv/bin/python" ]; then PY="$D/venv/bin/python"; else PY="$D/venv/Scripts/python.exe"; fi
if [ ! -f "$PLUGIN/tools/{outil}" ]; then
  echo "ERREUR: plugin introuvable ($PLUGIN) — relancer /revision:bilan pour réécrire ce script" >&2; exit 2
fi
REVISION_PROJET="$D" PYTHONUTF8=1 exec "$PY" "$PLUGIN/tools/{outil}" "$@"
"""

CMD = """@echo off
rem Script d'appel du plugin revision (Windows) : {nom} <commande> ...  Écrit par installer.py.
setlocal
set "D=%~dp0"
set "REVISION_PROJET=%D:~0,-1%"
set "PYTHONUTF8=1"
"%D%venv\\Scripts\\python.exe" "{plugin}\\tools\\{outil}" %*
"""


def ecrire_scripts(root: Path) -> None:
    for nom, outil in (("doc", "doctool.py"), ("suivi", "suivi.py")):
        sh = root / nom
        ecrire_texte(sh, SH.format(nom=nom, outil=outil, plugin=PLUGIN.as_posix()))
        sh.chmod(sh.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        cmd = root / f"{nom}.cmd"
        with open(cmd, "w", encoding="utf-8", newline="\r\n") as f:
            f.write(CMD.format(nom=nom, outil=outil, plugin=str(PLUGIN).replace("/", "\\")))


def creer_venv(root: Path) -> None:
    venv = root / "venv"
    if not venv.exists():
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
    py = venv / ("Scripts/python.exe" if platform.system() == "Windows" else "bin/python")
    subprocess.run([str(py), "-m", "pip", "install", "-q", "--disable-pip-version-check", *DEPENDANCES], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dossier")
    ap.add_argument("--systeme", choices=["linux", "windows"],
                    default="windows" if platform.system() == "Windows" else "linux")
    ap.add_argument("--matiere", default="")
    ap.add_argument("--sans-venv", action="store_true")
    a = ap.parse_args()
    root = Path(a.dossier).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    for d in DOSSIERS:
        (root / d).mkdir(parents=True, exist_ok=True)

    f = root / "projet.json"
    if not f.exists():
        cfg = jload(MODELES / "projet.json", {})
        cfg["matiere"] = a.matiere or cfg.get("matiere", "")
        cfg["systeme"] = a.systeme
        jsave(f, cfg)
    s = root / ".claude" / "settings.json"
    if not s.exists():
        ecrire_texte(s, lire_texte(MODELES / "settings.json"))
    g = root / ".gitignore"
    if not g.exists():
        ecrire_texte(g, "venv/\n__pycache__/\n*.tmp\n")
    ecrire_scripts(root)
    if not a.sans_venv:
        creer_venv(root)
    print(f"OK projet prêt : {root}")
    print("  ./doc environnement    pour contrôler l'installation")


if __name__ == "__main__":
    main()
