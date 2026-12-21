"""domaines — modules de vérification : catalogue, proposition d'après les sources, création à la demande.

Deux sortes de modules (docs/aide/domaine.md) :
- fournis : dossiers de revision/domaines/ (calcul-sympy, sources), copiés par installer.py ;
- créés à la demande : entrée du catalogue (revision/domaines/catalogue.json, non exhaustif) ou nom libre.
  `ajouter` pose le squelette dans domaine/ et installe les dépendances pip dans le venv du projet ;
  l'agent module-maker écrit ensuite domaine/lib/<nom>.py, domaine/exemples/<nom>_exemple.py et les sections
  « module:<nom> » de conventions.md et grille.md ; `pret` contrôle le tout et lève l'étape en attente.

Commandes (./suivi domaine …) : catalogue | proposer | liste | ajouter NOM [--dependances a,b] [--sans-pip] | pret NOM
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

from commun import PLUGIN, Projet, die, ecrire_texte, jload, jsave, lire_texte

DOMAINES = PLUGIN / "domaines"
A_ECRIRE = "À ÉCRIRE (module-maker)"
NOM = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")


def catalogue() -> list[dict]:
    return jload(DOMAINES / "catalogue.json", {"modules": []})["modules"]


def fournis() -> list[str]:
    return sorted(p.name for p in DOMAINES.iterdir() if (p / "domaine.json").exists())


def nom_py(nom: str) -> str:
    return nom.replace("-", "_")


def fichiers(root: Path, nom: str) -> tuple[Path, Path]:
    d = root / "domaine"
    return d / "lib" / f"{nom_py(nom)}.py", d / "exemples" / f"{nom_py(nom)}_exemple.py"


def _plat(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def proposer(P: Projet) -> list[tuple[str, int, list[str]]]:
    """Modules du catalogue classés par nombre d'occurrences de leurs mots-clés dans les textes des sources."""
    texte = " ".join(_plat(lire_texte(f)) for f in sorted(P.txt.glob("*.txt")))
    out = []
    for m in catalogue():
        vus = []
        n = 0
        for k in m["mots_cles"]:                     # mot entier (pluriel en s/x admis), pas une sous-chaîne
            c = len(re.findall(r"(?<!\w)" + re.escape(_plat(k)) + r"[sx]?(?!\w)", texte))
            if c:
                n += c
                vus.append(f"{k} ×{c}")
        out.append((m["nom"], n, sorted(vus, key=lambda x: -int(x.split("×")[1]))[:5]))
    return sorted(out, key=lambda x: -x[1])


def config(root: Path) -> dict:
    return jload(root / "domaine" / "domaine.json", {"modules": [], "verification": [], "dependances": []})


def ajouter(P: Projet, nom: str, deps: list[str] | None = None, pip: bool = True) -> list[str]:
    """Crée le squelette d'un module (catalogue ou nom libre) et installe ses dépendances. Renvoie les messages."""
    if not NOM.match(nom):
        die(f"nom de module invalide {nom!r} : minuscules, chiffres et tirets (ex. mecanique-fluides)")
    if nom in fournis():
        die(f"{nom!r} est un module fourni : sh \"$PLUGIN/tools/lancer\" installer.py . --domaine {nom}")
    root = P.root
    cfg = config(root)
    entree = next((m for m in catalogue() if m["nom"] == nom), None)
    deps = list(dict.fromkeys((entree or {}).get("dependances", []) + (deps or [])))
    msgs = []
    if nom not in cfg["modules"]:
        cfg["modules"].append(nom)
    for k, v in (("verification", "script"),):
        if v not in cfg.setdefault(k, []):
            cfg[k].append(v)
    for x in deps:
        if x not in cfg.setdefault("dependances", []):
            cfg["dependances"].append(x)
    crees = cfg.setdefault("crees", {})
    crees.setdefault(nom, {"catalogue": entree is not None, "date": datetime.now().strftime("%Y-%m-%d"),
                           "dependances": deps, "statut": "a_construire"})
    dom = root / "domaine"
    for f, titre in (("conventions.md", "Conventions"), ("grille.md", "Grille du relecteur")):
        cible = dom / f
        texte = lire_texte(cible) if cible.exists() else ""
        marque = f"<!-- module:{nom} -->"
        if marque not in texte:
            corps = (f"{marque}\n## {titre} — module `{nom}`\n\n{A_ECRIRE}"
                     + (f" — vérification visée : {entree['verification']}." if entree else ".") + "\n")
            ecrire_texte(cible, (texte.rstrip() + "\n\n" if texte else "") + corps)
    (dom / "lib").mkdir(parents=True, exist_ok=True)
    (dom / "exemples").mkdir(parents=True, exist_ok=True)
    jsave(dom / "domaine.json", cfg)
    pf = root / "projet.json"
    p = jload(pf, {})
    p["domaine"] = cfg["modules"]
    jsave(pf, p)
    etat_f = P.journal / "etat.json"
    etat = jload(etat_f, {})
    etat.setdefault("_en_attente", {})[f"module-{nom}"] = {
        "raison": f"module {nom} créé, à construire (agent module-maker, puis ./suivi domaine pret {nom})",
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")}
    jsave(etat_f, etat)
    msgs.append(f"OK module {nom} ajouté ({'catalogue' if entree else 'nom libre'}) : squelette dans domaine/, "
                f"étape en attente module-{nom}")
    if deps and pip:
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", *deps],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            die(f"pip install {' '.join(deps)} a échoué :\n{(r.stdout + r.stderr)[-800:]}")
        msgs.append(f"OK dépendances installées dans le venv : {', '.join(deps)}")
    elif deps:
        msgs.append(f"dépendances NON installées (--sans-pip) : {', '.join(deps)}")
    lib, ex = fichiers(root, nom)
    msgs.append(f"à écrire : {lib.relative_to(root).as_posix()}, {ex.relative_to(root).as_posix()}, "
                f"sections module:{nom} de domaine/conventions.md et domaine/grille.md")
    return msgs


def pret(P: Projet, nom: str) -> list[str]:
    """Contrôle un module créé : lib, exemple qui passe avec des assert, sections écrites. Renvoie les problèmes."""
    from verif import nb_controles
    root = P.root
    cfg = config(root)
    if nom not in cfg.get("crees", {}):
        die(f"{nom!r} n'est pas un module créé à la demande dans ce projet ({', '.join(cfg.get('crees', {})) or 'aucun'})")
    lib, ex = fichiers(root, nom)
    pbs = []
    for f in (lib, ex):
        if not f.exists():
            pbs.append(f"absent : {f.relative_to(root).as_posix()}")
    if ex.exists():
        if nb_controles(ex) <= 0:
            pbs.append(f"{ex.name} ne contient aucun assert (ou verifier())")
        env = dict(os.environ, PYTHONUTF8="1",
                   PYTHONPATH=os.pathsep.join([str(root / "domaine" / "lib"), str(PLUGIN / "lib")]))
        r = subprocess.run([sys.executable, str(ex)], cwd=root, env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=600)
        if r.returncode:
            pbs.append(f"{ex.name} échoue : " + " | ".join((r.stdout + r.stderr).strip().splitlines()[-4:]))
    for f in ("conventions.md", "grille.md"):
        t = lire_texte(root / "domaine" / f) if (root / "domaine" / f).exists() else ""
        marque = f"<!-- module:{nom} -->"
        if marque not in t:
            pbs.append(f"section module:{nom} absente de domaine/{f}")
        else:
            sec = t.split(marque, 1)[1].split("<!-- module:", 1)[0]
            if A_ECRIRE in sec:
                pbs.append(f"section module:{nom} de domaine/{f} pas encore écrite")
    if not pbs:
        cfg["crees"][nom]["statut"] = "pret"
        jsave(root / "domaine" / "domaine.json", cfg)
        etat_f = P.journal / "etat.json"
        etat = jload(etat_f, {})
        etat.get("_en_attente", {}).pop(f"module-{nom}", None)
        jsave(etat_f, etat)
    return pbs


def cmd(P: Projet, a) -> None:
    if a.action == "catalogue":
        print("Modules fournis :", ", ".join(fournis()))
        print("Catalogue (non exhaustif ; un autre nom se crée de même) :")
        for m in catalogue():
            print(f"  {m['nom']:<14} {m['pour']}  [pip : {', '.join(m['dependances']) or '—'}]")
    elif a.action == "proposer":
        res = proposer(P)
        print("Mots-clés du catalogue trouvés dans les sources (indice, pas une décision) :")
        for nom, n, vus in res:
            if n:
                print(f"  {nom:<14} {n:>4}  ({'; '.join(vus)})")
        if not any(n for _, n, _ in res):
            print("  aucun : modules fournis (sources, calcul-sympy) ou module au nom libre")
    elif a.action == "liste":
        cfg = config(P.root)
        for m in cfg.get("modules", []):
            c = cfg.get("crees", {}).get(m)
            print(f"  {m:<14} {'fourni' if not c else ('créé, ' + c['statut'])}")
    elif a.action == "ajouter":
        if not a.nom:
            die("./suivi domaine ajouter NOM [--dependances a,b]")
        deps = [x.strip() for x in (a.dependances or "").split(",") if x.strip()]
        print("\n".join(ajouter(P, a.nom, deps, pip=not a.sans_pip)))
    elif a.action == "pret":
        if not a.nom:
            die("./suivi domaine pret NOM")
        pbs = pret(P, a.nom)
        if pbs:
            print("\n".join(f"  ✗ {x}" for x in pbs))
            print(f"MODULE {a.nom} PAS PRÊT")
            sys.exit(1)
        print(f"OK module {a.nom} prêt (exemple vérifié, sections écrites)")
