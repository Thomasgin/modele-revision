#!/usr/bin/env python3
"""aide — matière de /revision:aide, tirée des fichiers du plugin (jamais recopiée à la main).

  python3 aide.py liste                 commandes par groupe : construites (description du SKILL.md) et prévues
  python3 aide.py commande NOM          section « ## Aide » du SKILL.md de la commande
  python3 aide.py sujets                sujets disponibles (docs/aide/*.md)
  python3 aide.py sujet NOM             texte d'un sujet
  python3 aide.py --verifier            échoue si une skill n'a pas d'en-tête name/description ou de section « ## Aide »,
                                        ou si une skill construite n'est pas dans docs/aide/commandes.json
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import PLUGIN, die, jload, lire_texte  # noqa: E402

SKILLS = PLUGIN / "skills"
SUJETS = PLUGIN / "docs" / "aide"
PREVUES = jload(SUJETS / "commandes.json", {"groupes": [], "commandes": {}})


def entete(texte: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", texte, re.S)
    if not m:
        return {}
    out = {}
    for ln in m.group(1).splitlines():
        k, sep, v = ln.partition(":")
        if sep and not ln.startswith((" ", "\t")):
            out[k.strip()] = v.strip().strip('"')
    return out


def section_aide(texte: str) -> str | None:
    m = re.search(r"^## Aide\s*\n(.*?)(?=^## |\Z)", texte, re.S | re.M)
    return m.group(1).strip() if m else None


def skills() -> dict[str, dict]:
    out = {}
    for f in sorted(SKILLS.glob("*/SKILL.md")):
        t = lire_texte(f)
        h = entete(t)
        out[f.parent.name] = {"fichier": f, "name": h.get("name"), "description": h.get("description"), "aide": section_aide(t)}
    return out


def cmd_liste():
    construites = skills()
    prevues = PREVUES["commandes"]
    for g in PREVUES["groupes"]:
        noms = [n for n, c in prevues.items() if c["groupe"] == g]
        if not noms:
            continue
        print(f"\n{g.upper()}")
        for n in noms:
            if n in construites:
                d = construites[n]["description"] or prevues[n]["resume"]
                d = d.split(". ")[0].rstrip(".")
                print(f"  /revision:{n:<15} {d}")
            else:
                print(f"  /revision:{n:<15} {prevues[n]['resume'].rstrip('.')}  [prévue en {prevues[n]['version']}]")


def cmd_commande(nom: str):
    nom = nom.removeprefix("/").removeprefix("revision:")
    s = skills().get(nom)
    if s is None:
        c = PREVUES["commandes"].get(nom)
        if c:
            print(f"/revision:{nom} n'est pas encore construite (prévue en {c['version']}). {c['resume']}")
            return
        die(f"commande inconnue {nom!r} — voir : aide.py liste")
    print(s["aide"] or "(pas de section « ## Aide » dans ce SKILL.md)")


def cmd_sujets():
    for f in sorted(SUJETS.glob("*.md")):
        premiere = next((ln.lstrip("# ").strip() for ln in lire_texte(f).splitlines() if ln.strip()), "")
        print(f"  {f.stem:<20} {premiere}")


def cmd_sujet(nom: str):
    f = SUJETS / f"{nom}.md"
    if not f.exists():
        die(f"sujet inconnu {nom!r} — voir : aide.py sujets")
    print(lire_texte(f))


def cmd_verifier() -> int:
    errs = []
    construites = skills()
    for n, s in construites.items():
        if s["name"] != n:
            errs.append(f"{n}: en-tête name absent ou différent du dossier ({s['name']!r})")
        if not s["description"]:
            errs.append(f"{n}: en-tête description absent")
        if not s["aide"]:
            errs.append(f"{n}: section « ## Aide » absente ou vide")
        if n not in PREVUES["commandes"]:
            errs.append(f"{n}: absente de docs/aide/commandes.json")
    for e in errs:
        print("ERREUR:", e)
    print(f"{len(construites)} skill(s) construite(s), {len(PREVUES['commandes'])} prévue(s) — "
          + ("aide à jour" if not errs else f"{len(errs)} erreur(s)"))
    return 1 if errs else 0


def main():
    a = sys.argv[1:]
    if a == ["--verifier"]:
        sys.exit(cmd_verifier())
    if a == ["liste"] or not a:
        return cmd_liste()
    if a == ["sujets"]:
        return cmd_sujets()
    if len(a) == 2 and a[0] == "commande":
        return cmd_commande(a[1])
    if len(a) == 2 and a[0] == "sujet":
        return cmd_sujet(a[1])
    die(__doc__)


if __name__ == "__main__":
    main()
