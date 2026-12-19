"""oral — banque de questions du jury (oral/questions.json) et temps de parole d'une répétition.

Utilisé par suivi.py :
  ./suivi valider oral/questions.json
  ./suivi tirer --banque oral [--n 5] [--type piege,limites]
  ./suivi oral temps journal/oraux/AAAA-MM-JJ_HHMM.md [--diaporama oral/diaporama.md]
"""
from __future__ import annotations

import re
from pathlib import Path

import diaporama
from commun import die, jload, lire_texte

TYPES_ORAL = {"comprehension", "piege", "approfondissement", "limites", "chiffre", "ouverture"}
DEBIT = diaporama.DEBIT   # mots par minute à l'oral (débit posé d'un exposé en français)
SECTION = re.compile(r"^###\s+Diapo\s+(A?\d+)\b", re.I)


def fichier(S) -> Path:
    return S.P.root / "oral" / "questions.json"


def banque(S) -> list[dict]:
    d = jload(fichier(S), {"questions": []})
    return [dict(q, u=d.get("oral", "oral")) for q in d.get("questions", [])]


def valider(S, d: dict, tags) -> tuple[list[str], str]:
    errs, ids, types = [], set(), {}
    alias = d.get("oral")
    if not alias:
        errs.append("champ oral (alias des consignes) manquant")
    elif alias not in {e["alias"] for e in S.P.registre}:
        errs.append(f"oral: alias {alias!r} inconnu du registre")
    qs = d.get("questions") or []
    if not qs:
        errs.append("questions : liste non vide")
    for k, q in enumerate(qs):
        w = f"q#{k} ({q.get('id', '?')})"
        for f in ("id", "type", "difficulte", "tags", "question", "attendus", "reponse", "relances"):
            if f not in q:
                errs.append(f"{w}: champ manquant {f}")
        if q.get("id") in ids:
            errs.append(f"{w}: id dupliqué")
        ids.add(q.get("id"))
        types[q.get("type")] = types.get(q.get("type"), 0) + 1
        if q.get("type") not in TYPES_ORAL:
            errs.append(f"{w}: type {q.get('type')!r} ∉ {sorted(TYPES_ORAL)}")
        if q.get("difficulte") not in (1, 2, 3):
            errs.append(f"{w}: difficulte ∈ 1..3")
        if not (q.get("diapositive") is None or isinstance(q.get("diapositive"), int)):
            errs.append(f"{w}: diapositive = numéro ou null")
        tags(S, q.get("tags"), w, errs)
        att = q.get("attendus")
        if not isinstance(att, list) or not 2 <= len(att) <= 6:
            errs.append(f"{w}: 2 à 6 attendus")
        else:
            for j, x in enumerate(att):
                if not (isinstance(x, dict) and x.get("point") and isinstance(x.get("poids"), (int, float))
                        and x["poids"] > 0 and x.get("ref")):
                    errs.append(f"{w}: attendu #{j} = {{point, poids > 0, ref}}")
        rel = q.get("relances")
        if not isinstance(rel, list) or not 1 <= len(rel) <= 3:
            errs.append(f"{w}: 1 à 3 relances")
        if not str(q.get("reponse", "")).strip():
            errs.append(f"{w}: réponse modèle vide")
    manquants = TYPES_ORAL - set(types)
    resume = f"{len(qs)} questions du jury — types : {types}"
    if manquants:
        resume += f" — types absents : {sorted(manquants)}"
    return errs, resume


def temps(S, transcription: str, f_diapo: str | None) -> None:
    """Temps de parole estimé par diapositive (mots / DEBIT), comparé au temps prévu dans le diaporama."""
    f = Path(transcription)
    if not f.exists():
        die(f"introuvable : {transcription}")
    mots, cour = {}, None
    for ln in lire_texte(f).splitlines():
        m = SECTION.match(ln)
        if m:
            cour = m.group(1).upper()
            mots.setdefault(cour, 0)
            continue
        if ln.startswith("#"):
            cour = None
            continue
        if cour is not None:
            mots[cour] += len(re.findall(r"[\w’'-]+", ln))
    if not mots:
        die(f"aucune section « ### Diapo N » dans {transcription}")
    prevu, d_min = {}, None
    md = Path(f_diapo) if f_diapo else S.P.root / "oral" / "diaporama.md"
    if md.exists():
        meta, slides, _ = diaporama.lire(md)
        prevu = {s["num"]: s["duree"] for s in slides if s["duree"]}
        d_min = int(meta["duree_min"]) * 60 if str(meta.get("duree_min", "")).isdigit() else None
    total = 0
    print(f"Temps de parole estimé à {DEBIT} mots/min (texte écrit : l'oral réel est souvent plus long)")
    for num in sorted(set(mots) | set(prevu), key=lambda x: (x.startswith("A"), int(x.lstrip("A")))):
        n = mots.get(num, 0)
        s = round(n * 60 / DEBIT)
        total += s
        p = prevu.get(num)
        ecart = ""
        if p and n:
            r = s / p
            ecart = "  ⚠ trop long" if r > 1.3 else "  ⚠ trop court" if r < 0.6 else ""
        elif p and not n:
            ecart = "  ⚠ non présentée"
        print(f"  diapo {num:>3} : {n:4d} mots ≈ {diaporama.mmss(s):>5}" + (f" (prévu {diaporama.mmss(p)})" if p else "")
              + ecart)
    ligne = f"Total ≈ {diaporama.mmss(total)}"
    if d_min:
        ligne += f" pour {diaporama.mmss(d_min)} disponibles" + ("  ⚠ DÉPASSEMENT" if total > d_min else "")
    print(ligne)
