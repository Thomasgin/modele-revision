#!/usr/bin/env python3
"""claude_md — écrit ou met à jour le CLAUDE.md du projet à partir de projet.json, du registre et des agents du plugin.

  ./doc … n'est pas nécessaire : appeler   python3 claude_md.py [--projet DOSSIER]

Les parties générées sont entre des marques <!-- auto:NOM --> … <!-- /auto:NOM --> et sont réécrites à chaque appel.
Tout le reste (en particulier « Décisions de l'utilisateur ») est conservé tel quel. Le tableau des agents est tiré
des en-têtes des fichiers agents/*.md : il ne peut pas devenir faux (CONCEPTION.md §10).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import PLUGIN, Projet, ecrire_texte, jload, lire_texte  # noqa: E402

OUTILS = """- `./doc` : sources (classement, extraction, lecture, rendu des pages, complétude). `./doc -h`
- `./suivi` : état, progression, répétition espacée, QCM, étapes en attente. `./suivi -h`
- `./verif` : lance les scripts de vérification (`scripts/`), avec le Python du projet. `./verif -h`
- `./pdf` : PDF à la demande (compilation, contrôle de fidélité au `.md`, aperçu). `./pdf -h`"""

AUTO = re.compile(r"<!-- auto:(\w+) -->\n.*?<!-- /auto:\1 -->", re.S)


def entete(texte: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", texte, re.S)
    out = {}
    for ln in (m.group(1).splitlines() if m else []):
        k, sep, v = ln.partition(":")
        if sep and not ln.startswith((" ", "\t")):
            out[k.strip()] = v.strip().strip('"')
    return out


def table_agents() -> str:
    lignes = []
    for f in sorted((PLUGIN / "agents").glob("*.md")):
        h = entete(lire_texte(f))
        phrases = (h.get("description") or "").split(". ")
        role = phrases[0] if len(phrases[0]) >= 60 or len(phrases) == 1 else f"{phrases[0]}. {phrases[1]}"
        role = role.split(" — ")[0].rstrip(".")
        lignes.append(f"| `revision:{h.get('name', f.stem)}` | {h.get('model', '?')} / {h.get('effort', '?')} | {role} |")
    if not lignes:
        return "Aucun agent dans cette version du plugin (les agents de production arrivent en V2)."
    return "| Agent | Modèle / effort | Rôle |\n|---|---|---|\n" + "\n".join(lignes)


def table_sources(P: Projet) -> str:
    if not P.registre:
        return "Aucune source classée pour l'instant (`./doc inventaire`)."
    lignes = ["| id | alias | type | pages | titre | liée à |", "|---|---|---|---|---|---|"]
    for e in P.registre:
        img = " (images)" if e.get("image_majoritaire") else ""
        titre = e.get("titre") or ""
        if e.get("date"):
            titre += f" ({e['date']})"
        lignes.append(f"| {e['id']} | `{e['alias']}` | {e['type']} | {e.get('pages') or '?'}{img} | {titre} | {e.get('liee_a') or ''} |")
    return "\n".join(lignes)


def bloc_examen(cfg: dict) -> str:
    ex = cfg.get("examen") or {}
    out = [f"- Date : {ex.get('date') or 'non fixée'}"]
    for ep in ex.get("epreuves") or []:
        bits = [ep.get("type", "?")]
        if ep.get("date"):
            bits.append(f"le {ep['date']}")
        if ep.get("duree_min"):
            bits.append(f"{ep['duree_min']} min" + (f" + {ep['questions_min']} min de questions" if ep.get("questions_min") else ""))
        if ep.get("consignes"):
            bits.append(f"consignes : `{ep['consignes']}`")
        if ep.get("documents"):
            bits.append(f"documents : {ep['documents']}")
        if ep.get("formats"):
            bits.append("formats : " + ", ".join(ep["formats"]))
        out.append("- Épreuve : " + " · ".join(bits))
    out.append(f"- Langue des documents produits : {cfg.get('langue_sortie', 'fr')} · PDF : {'oui' if cfg.get('pdf') else 'à la demande'}"
               f" · système : {cfg.get('systeme', '?')} · domaine : {', '.join(cfg.get('domaine') or []) or 'non choisi'}")
    if cfg.get("ordre"):
        out.append("- Ordre de travail : " + " → ".join(cfg["ordre"]))
    return "\n".join(out)


def contenus(P: Projet) -> dict[str, str]:
    cfg = P.config
    version = jload(PLUGIN / ".claude-plugin" / "plugin.json", {}).get("version", "?")
    obj = cfg.get("objectifs") or []
    return {
        "titre": f"# {cfg.get('matiere') or 'Projet'} — projet de révision\n\n"
                 f"> Projet géré par le plugin `revision` (version {version}). Les parties marquées `auto` sont régénérées "
                 "par `claude_md.py` ; le reste se modifie librement.\n"
                 "> En cas de doute : `/revision:aide`, ou `/revision:aide que-faire` pour savoir par où reprendre.",
        "objectifs": "\n".join(f"{i}. {o}" for i, o in enumerate(obj, 1)) or "(non renseignés)",
        "examen": bloc_examen(cfg),
        "sources": table_sources(P),
        "agents": table_agents(),
        "outils": OUTILS,
    }


def rendre(P: Projet) -> str:
    c = contenus(P)
    f = P.root / "CLAUDE.md"
    if f.exists():
        texte = lire_texte(f)
        if "<!-- auto:outils -->" not in texte:          # projets créés avant V2 : section Outils fixe → auto
            texte, n = re.subn(r"(## Outils\n\n).*?(?=\n## |\Z)", lambda m: m.group(1) + "<!-- auto:outils -->\n\n<!-- /auto:outils -->\n",
                               texte, count=1, flags=re.S)
            if not n:
                texte = texte.rstrip() + "\n\n## Outils\n\n<!-- auto:outils -->\n\n<!-- /auto:outils -->\n"
        return AUTO.sub(lambda m: f"<!-- auto:{m.group(1)} -->\n{c.get(m.group(1), '')}\n<!-- /auto:{m.group(1)} -->"
                        if m.group(1) in c else m.group(0), texte)
    modele = lire_texte(PLUGIN / "modeles" / "CLAUDE.md.tmpl")
    for k, v in c.items():
        modele = modele.replace("{{" + k + "}}", f"<!-- auto:{k} -->\n{v}\n<!-- /auto:{k} -->")
    return modele.replace("{{decisions}}", "- (aucune pour l'instant)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projet")
    a = ap.parse_args()
    P = Projet(Path(a.projet).resolve() if a.projet else None)
    ecrire_texte(P.root / "CLAUDE.md", rendre(P))
    print(f"OK {(P.root / 'CLAUDE.md')}")


if __name__ == "__main__":
    main()
