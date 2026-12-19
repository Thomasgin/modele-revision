#!/usr/bin/env python3
"""nouveau_projet — prépare un dossier pour un nouveau projet de révision, avant /revision:demarrer.

  python3 ~/modele-revision/nouveau_projet.py DOSSIER [--depuis DOSSIER_DE_DOCUMENTS] [--sans-plugin]

1. crée DOSSIER et DOSSIER/depot/ ;
2. copie (sans les modifier) les documents de --depuis dans depot/, en gardant les sous-dossiers
   (leurs noms — cours/, td/, annales/… — aident à proposer le type de chaque document) ;
3. déclare la place de marché locale et active le plugin `revision` pour ce dossier seulement
   (claude plugin marketplace add … --scope project ; claude plugin install … --scope project).

Ensuite : ouvrir Claude Code dans DOSSIER et lancer /revision:demarrer.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

DEPOT_PLUGIN = Path(__file__).resolve().parent          # ~/modele-revision (contient .claude-plugin/marketplace.json)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dossier")
    ap.add_argument("--depuis", help="dossier dont les documents sont copiés dans depot/")
    ap.add_argument("--sans-plugin", action="store_true", help="ne pas activer le plugin (tests)")
    a = ap.parse_args()

    root = Path(a.dossier).expanduser().resolve()
    if (root / "sources" / "registre.json").exists():
        sys.exit(f"ERREUR: {root} est déjà un projet démarré — utiliser /revision:ajouter")
    depot = root / "depot"
    depot.mkdir(parents=True, exist_ok=True)

    n = 0
    if a.depuis:
        src = Path(a.depuis).expanduser().resolve()
        if not src.is_dir():
            sys.exit(f"ERREUR: dossier introuvable : {src}")
        if root == src or root in src.parents or src in root.parents:
            sys.exit("ERREUR: le dossier du projet et le dossier des documents ne doivent pas être l'un dans l'autre")
        for f in sorted(src.rglob("*")):
            if f.is_file() and not f.name.startswith("."):
                cible = depot / f.relative_to(src)
                if cible.exists():
                    print(f"  déjà présent, ignoré : {cible.relative_to(root)}")
                    continue
                cible.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, cible)
                n += 1
        print(f"OK {n} document(s) copié(s) dans {depot}")

    if not a.sans_plugin:
        if not shutil.which("claude"):
            sys.exit("ERREUR: commande `claude` introuvable — installer Claude Code, puis relancer")
        for cmd in (["claude", "plugin", "marketplace", "add", str(DEPOT_PLUGIN), "--scope", "project"],
                    ["claude", "plugin", "install", "revision@modele-revision", "--scope", "project"]):
            r = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
            if r.returncode != 0:
                sys.exit(f"ERREUR: {' '.join(cmd)}\n{r.stdout}{r.stderr}")
        print("OK plugin revision activé pour ce dossier")

    print(f"\nÉtape suivante :\n  cd \"{root}\" && claude\n  puis tape : /revision:demarrer")


if __name__ == "__main__":
    main()
