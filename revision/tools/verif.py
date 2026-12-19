#!/usr/bin/env python3
"""verif — lance les scripts de vérification du projet et dit lesquels passent.

  ./verif                          tous les scripts de scripts/ (sauf ceux du relecteur, rev_*.py)
  ./verif scripts/15_td-moo-1/     un dossier (ses .py, triés)
  ./verif scripts/fiches/04_x.py   un script
  ./verif --rev scripts/15_td/     seulement les scripts du relecteur (rev_*.py)
  ./verif --tous …                 auteur et relecteur

Chaque script tourne depuis la racine du projet, avec le Python du venv, et peut importer directement
les bibliothèques du domaine (domaine/lib/), les modules de scripts/ et l'aide aux figures du plugin
(revision/lib/figures.py) (PYTHONPATH).
Un script réussit s'il se termine sans erreur. Il est signalé « sans assert » s'il ne contient aucun assert
ni appel à verifier() : il ne vérifie alors rien (docs/methode.md §4).
Code de sortie : 0 si tout passe, 1 sinon.
"""
from __future__ import annotations

import argparse
import ast
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import PLUGIN, Projet, die, lire_texte  # noqa: E402


def nb_controles(f: Path) -> int:
    try:
        arbre = ast.parse(lire_texte(f))
    except SyntaxError:
        return -1
    n = 0
    for nd in ast.walk(arbre):
        if isinstance(nd, ast.Assert):
            n += 1
        elif isinstance(nd, ast.Call) and getattr(nd.func, "id", getattr(nd.func, "attr", "")) == "verifier":
            n += 1
    return n


def choisir(P: Projet, cibles: list[str], mode: str) -> list[Path]:
    fichiers: list[Path] = []
    for c in cibles or ["scripts"]:
        p = (P.root / c).resolve()
        if not p.exists():
            die(f"introuvable : {c}")
        fichiers += sorted(p.rglob("*.py")) if p.is_dir() else [p]
    garder = []
    for f in fichiers:
        if "__pycache__" in f.parts or f.name.startswith("_"):
            continue
        rev = f.name.startswith("rev_")
        if (mode == "auteur" and rev) or (mode == "rev" and not rev):
            continue
        garder.append(f)
    return garder


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cibles", nargs="*")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--rev", action="store_const", const="rev", dest="mode")
    g.add_argument("--tous", action="store_const", const="tous", dest="mode")
    ap.add_argument("-v", "--voir", action="store_true", help="afficher la sortie de chaque script")
    ap.add_argument("--delai", type=int, default=300, help="secondes par script (défaut 300)")
    a = ap.parse_args()
    P = Projet()
    fichiers = choisir(P, a.cibles, a.mode or "auteur")
    if not fichiers:
        print("aucun script à lancer")
        return
    env = dict(os.environ, PYTHONUTF8="1",
               PYTHONPATH=os.pathsep.join([str(P.root / "domaine" / "lib"), str(P.root / "scripts"), str(PLUGIN / "lib"),
                                           os.environ.get("PYTHONPATH", "")]).rstrip(os.pathsep))
    echecs = sans = 0
    for f in fichiers:
        rel = f.relative_to(P.root).as_posix()
        n = nb_controles(f)
        try:
            r = subprocess.run([sys.executable, str(f)], cwd=P.root, env=env, capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=a.delai)
            ok, sortie = r.returncode == 0, (r.stdout + r.stderr)
        except subprocess.TimeoutExpired:
            ok, sortie = False, f"délai dépassé ({a.delai} s)"
        if not ok:
            echecs += 1
            print(f"ÉCHEC {rel}")
            print("  " + "\n  ".join(sortie.strip().splitlines()[-8:]))
        elif n == 0:
            sans += 1
            print(f"SANS ASSERT {rel} (ne vérifie rien)")
        else:
            print(f"OK {rel} ({n} contrôle(s))")
        if a.voir and ok:
            print("  " + "\n  ".join(sortie.strip().splitlines()))
    print(f"{len(fichiers)} script(s) : {len(fichiers) - echecs - sans} OK, {echecs} échec(s), {sans} sans assert")
    sys.exit(1 if echecs or sans else 0)


if __name__ == "__main__":
    main()
