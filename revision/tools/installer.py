#!/usr/bin/env python3
"""installer — prépare un dossier de projet de révision : arborescence, projet.json, permissions,
scripts d'appel ./doc, ./suivi, ./verif, ./pdf (+ .cmd pour Windows), venv et dépendances.

  python3 installer.py DOSSIER [--systeme linux|windows] [--matiere "…"] [--domaine sources,calcul-sympy] [--sans-venv]

Utilisé par /revision:demarrer et /revision:bilan. Peut être relancé sans risque : il ne remplace jamais un fichier
existant, sauf les scripts d'appel (qui ne contiennent que le chemin du plugin) ; il ajoute les règles de permission
manquantes à .claude/settings.json sans toucher aux autres réglages ; il ne touche pas à depot/ ni à sources/.
--domaine copie les modules de vérification (revision/domaines/<nom>/) dans domaine/ et installe leurs dépendances.
"""
from __future__ import annotations

import argparse
import platform
import shutil
import stat
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import PLUGIN, TYPES, die, ecrire_texte, jload, jsave, lire_texte  # noqa: E402

MODELES = PLUGIN / "modeles"
DEPENDANCES = ["pymupdf", "pillow", "pytest", "python-docx", "python-pptx",
               "matplotlib", "networkx", "schemdraw"]          # les trois derniers : figures des documents
DOMAINES = PLUGIN / "domaines"
DOSSIERS = ["depot/originaux", "sources/txt", "sources/pages", "domaine", "fiches", "corriges", "qcm",
            "exercices", "questions-cours", "oral", "scripts", "journal/audits", "journal/corrections",
            "journal/revues", "journal/analyses", "journal/apercus", "latex/fiches", "latex/corriges",
            "scripts/fiches", "scripts/qcm", "scripts/exercices", "journal/brouillons", "journal/examens", "oral/figures", "scripts/oral", "journal/oraux",
            "fiches/figures", "corriges/figures", "exercices/figures", "scripts/figures", "domaine/lib", "domaine/exemples"] + [f"sources/{t['dossier']}" for t in TYPES.values()]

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
rem Script d'appel du plugin revision (Windows : PowerShell ou invite de commandes) : .\\{nom} <commande> ...
rem Ecrit par installer.py. Fichier en UTF-8 : la console passe en UTF-8 (chcp 65001) AVANT de lire les chemins,
rem qui peuvent contenir des accents, puis revient a sa page de codes d'origine.
setlocal
for /f "tokens=2 delims=:." %%c in ('chcp') do set "CP=%%c"
chcp 65001 >nul
set "D=%~dp0"
set "REVISION_PROJET=%D:~0,-1%"
set "PYTHONUTF8=1"
set "PLUGIN={plugin}"
if not exist "%PLUGIN%\\tools\\{outil}" (
  echo ERREUR: plugin introuvable ^(%PLUGIN%^) - relancer /revision:bilan pour reecrire ce script 1>&2
  if defined CP chcp %CP: =% >nul
  exit /b 2
)
if not exist "%D%venv\\Scripts\\python.exe" (
  echo ERREUR: venv absent ^(%D%venv^) - relancer l'installation : /revision:bilan 1>&2
  if defined CP chcp %CP: =% >nul
  exit /b 2
)
"%D%venv\\Scripts\\python.exe" "%PLUGIN%\\tools\\{outil}" %*
set "CODE=%ERRORLEVEL%"
if defined CP chcp %CP: =% >nul
exit /b %CODE%
"""


OUTILS = (("doc", "doctool.py"), ("suivi", "suivi.py"), ("verif", "verif.py"), ("pdf", "pdf.py"))


def ecrire_scripts(root: Path) -> None:
    for nom, outil in OUTILS:
        sh = root / nom
        ecrire_texte(sh, SH.format(nom=nom, outil=outil, plugin=PLUGIN.as_posix()))
        sh.chmod(sh.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        cmd = root / f"{nom}.cmd"
        with open(cmd, "w", encoding="utf-8", newline="\r\n") as f:
            f.write(CMD.format(nom=nom, outil=outil, plugin=str(PLUGIN).replace("/", "\\")))


def creer_venv(root: Path, extra: list[str]) -> None:
    venv = root / "venv"
    py = venv / ("Scripts/python.exe" if platform.system() == "Windows" else "bin/python")
    if not venv.exists():
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
    elif not py.exists():                                  # venv venu de l'autre système (projet copié) : refait
        print("  venv d'un autre système : recréé pour celui-ci")
        subprocess.run([sys.executable, "-m", "venv", "--clear", str(venv)], check=True)
    subprocess.run([str(py), "-m", "pip", "install", "-q", "--disable-pip-version-check", *DEPENDANCES, *extra], check=True)


def fusionner_permissions(root: Path) -> int:
    """Ajoute les règles deny du modèle à .claude/settings.json (créé au besoin), sans retirer quoi que ce soit."""
    f = root / ".claude" / "settings.json"
    cfg = jload(f, {})
    deny = cfg.setdefault("permissions", {}).setdefault("deny", [])
    ajout = [r for r in jload(MODELES / "settings.json", {})["permissions"]["deny"] if r not in deny]
    deny.extend(ajout)
    jsave(f, cfg)
    return len(ajout)


def installer_domaines(root: Path, noms: list[str]) -> list[str]:
    """Copie chaque module dans domaine/ et renvoie leurs dépendances Python.
    Fichiers simples (domaine.json, etiquettes.txt) : créés s'ils manquent. conventions.md, grille.md : une section par module.
    lib/ et exemples/ : copiés sans écraser."""
    dom = root / "domaine"
    dom.mkdir(exist_ok=True)
    f = dom / "domaine.json"
    cfg = jload(f, {"modules": [], "verification": [], "dependances": []})
    for n in noms:
        src = DOMAINES / n
        if not (src / "domaine.json").exists():
            die(f"{n!r} n'est pas un module fourni ({', '.join(sorted(p.name for p in DOMAINES.iterdir() if (p / 'domaine.json').exists()))}) : "
                f"les autres se créent à la demande, ./suivi domaine ajouter {n}")
        m = jload(src / "domaine.json", {})
        if n not in cfg["modules"]:
            cfg["modules"].append(n)
        for k in ("verification", "dependances"):
            for v in m.get(k, []):
                if v not in cfg[k]:
                    cfg[k].append(v)
        if m.get("types_qcm"):
            cfg["types_qcm"] = sorted(set(cfg.get("types_qcm", [])) | set(m["types_qcm"]))
        for nomf in ("conventions.md", "grille.md"):
            if (src / nomf).exists():
                cible = dom / nomf
                texte = lire_texte(cible) if cible.exists() else ""
                marque = f"<!-- module:{n} -->"
                if marque not in texte:
                    ecrire_texte(cible, (texte.rstrip() + "\n\n" if texte else "") + f"{marque}\n{lire_texte(src / nomf).strip()}\n")
        for sous in ("lib", "exemples"):
            if (src / sous).exists():
                for x in (src / sous).rglob("*"):
                    if x.is_file() and "__pycache__" not in x.parts:
                        cible = dom / sous / x.relative_to(src / sous)
                        if not cible.exists():
                            cible.parent.mkdir(parents=True, exist_ok=True)
                            shutil.copy2(x, cible)
    if not (dom / "etiquettes.txt").exists():
        ecrire_texte(dom / "etiquettes.txt", "# Étiquettes de notions du projet, une par ligne (validées par l'utilisateur).\n")
    jsave(f, cfg)
    pf = root / "projet.json"
    p = jload(pf, {})
    p["domaine"] = cfg["modules"]
    jsave(pf, p)
    return cfg["dependances"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dossier")
    ap.add_argument("--systeme", choices=["linux", "windows"],
                    default="windows" if platform.system() == "Windows" else "linux")
    ap.add_argument("--matiere", default="")
    ap.add_argument("--domaine", default="", help="modules séparés par des virgules")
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
    else:                                                  # projet copié d'un système à l'autre
        cfg = jload(f, {})
        if cfg.get("systeme") != a.systeme:
            print(f"  système du projet : {cfg.get('systeme')} → {a.systeme}")
            cfg["systeme"] = a.systeme
            jsave(f, cfg)
    n = fusionner_permissions(root)
    if n:
        print(f"  {n} règle(s) de protection des originaux ajoutée(s) à .claude/settings.json")
    g = root / ".gitignore"
    if not g.exists():
        ecrire_texte(g, "venv/\n__pycache__/\n*.tmp\njournal/apercus/\njournal/brouillons/\n")
    ecrire_scripts(root)
    extra = installer_domaines(root, [x.strip() for x in a.domaine.split(",") if x.strip()]) if a.domaine else []
    if not a.sans_venv:
        creer_venv(root, extra)
    print(f"OK projet prêt : {root}")
    print("  ./doc environnement    pour contrôler l'installation")


if __name__ == "__main__":
    main()
