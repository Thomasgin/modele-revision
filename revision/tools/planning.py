"""planning — examen : planning à rebours (journal/plan.json), contrôle des fichiers de V4.

Utilisé par suivi.py (./suivi plan …, ./suivi valider …). Formats : docs/formats/plan.md,
analyse-examen.md, questions-cours.md.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from commun import die, jload, jsave

FORMATS_EXAMEN = {"qcm", "questions-cours", "exercices", "probleme", "dissertation", "code", "oral"}
TYPES_QC = {"definition", "explication", "comparaison", "methode", "exemple", "plan"}

# Temps de l'utilisateur (heures) par séance ; la production par les agents ne compte que pour la lecture.
DUREES = {"cours": 1.0, "corriger": 0.25, "td": 1.5, "td-seul": 1.0, "qcm": 0.5, "question-cours": 0.75,
          "interro": 0.5, "exercice": 0.5, "repetition": 0.5,
          "oral-prep": 1.5, "oral-questions": 0.5}


# ----------------------------------------------------------------------------- contrôles
def _tags(S, tags, w, errs):
    autorisees = S.P.etiquettes()
    if not isinstance(tags, list) or not tags:
        errs.append(f"{w}: tags = liste non vide")
    elif autorisees is not None and set(tags) - autorisees:
        errs.append(f"{w}: étiquette(s) inconnue(s) {sorted(set(tags) - autorisees)}")


def valider_questions_cours(S, qs: list[dict]) -> tuple[list[str], str]:
    errs, ids, types = [], set(), {}
    for k, q in enumerate(qs):
        w = f"q#{k} ({q.get('id', '?')})"
        for f in ("id", "type", "difficulte", "tags", "ref", "question", "longueur", "bareme", "attendus", "modele"):
            if f not in q:
                errs.append(f"{w}: champ manquant {f}")
        if q.get("id") in ids:
            errs.append(f"{w}: id dupliqué")
        ids.add(q.get("id"))
        types[q.get("type")] = types.get(q.get("type"), 0) + 1
        if q.get("type") not in TYPES_QC:
            errs.append(f"{w}: type {q.get('type')!r} ∉ {sorted(TYPES_QC)}")
        if q.get("difficulte") not in (1, 2, 3):
            errs.append(f"{w}: difficulte ∈ 1..3")
        _tags(S, q.get("tags"), w, errs)
        att = q.get("attendus")
        if not isinstance(att, list) or not 2 <= len(att) <= 8:
            errs.append(f"{w}: 2 à 8 attendus")
            continue
        total = 0.0
        for j, x in enumerate(att):
            if not (isinstance(x, dict) and x.get("point") and isinstance(x.get("poids"), (int, float)) and x["poids"] > 0):
                errs.append(f"{w}: attendu #{j} = {{point, poids > 0, mots_cles, ref}}")
                continue
            if not x.get("ref"):
                errs.append(f"{w}: attendu #{j} sans ref (alias p.N)")
            total += x["poids"]
        if isinstance(q.get("bareme"), (int, float)) and abs(total - q["bareme"]) > 1e-9:
            errs.append(f"{w}: somme des poids {total:g} ≠ bareme {q['bareme']:g}")
    return errs, f"{len(qs)} questions de cours — types : {types}"


def valider_analyse(S, d: dict) -> tuple[list[str], str]:
    errs = []
    for f in ("sources", "duree_min", "total", "bareme_connu", "parties", "notions", "chapitres", "priorites", "a_confirmer"):
        if f not in d:
            errs.append(f"champ manquant {f}")
    parties = d.get("parties") or []
    if not parties:
        errs.append("parties : liste non vide")
    for k, p in enumerate(parties):
        if p.get("format") not in FORMATS_EXAMEN:
            errs.append(f"partie #{k}: format {p.get('format')!r} ∉ {sorted(FORMATS_EXAMEN)}")
        if not isinstance(p.get("points"), (int, float)):
            errs.append(f"partie #{k}: points manquants")
    pts = sum(p.get("points", 0) for p in parties if isinstance(p.get("points"), (int, float)))
    if isinstance(d.get("total"), (int, float)) and abs(pts - d["total"]) > 1e-6:
        errs.append(f"somme des points des parties {pts:g} ≠ total {d['total']:g}")
    autorisees = S.P.etiquettes()
    noms = set(d.get("notions") or {}) | set(d.get("priorites") or [])
    if autorisees is not None and noms - autorisees:
        errs.append(f"étiquette(s) inconnue(s) : {sorted(noms - autorisees)}")
    alias = {e["alias"] for e in S.P.registre}
    inconnus = (set(d.get("chapitres") or {}) | set(d.get("sources") or [])) - alias
    if inconnus:
        errs.append(f"alias inconnus du registre : {sorted(inconnus)}")
    ch = d.get("chapitres") or {}
    if ch and not 0.9 <= sum(ch.values()) <= 1.1:
        errs.append(f"parts des chapitres : somme {sum(ch.values()):.2f} (≈ 1 attendu)")
    return errs, (f"analyse : {len(parties)} partie(s), total {d.get('total')}, barème "
                  f"{'connu' if d.get('bareme_connu') else 'déduit'}, {len(d.get('notions') or {})} notion(s)")


def valider_plan(S, d: dict) -> tuple[list[str], str]:
    errs, ids, n = [], set(), 0
    for f in ("cree", "examen", "heures_semaine", "semaines"):
        if f not in d:
            errs.append(f"champ manquant {f}")
    prec = None
    for s in d.get("semaines", []):
        try:
            deb = date.fromisoformat(s["debut"])
        except (KeyError, ValueError):
            errs.append(f"semaine sans date valide : {s.get('debut')!r}")
            continue
        if prec and deb <= prec:
            errs.append(f"semaines pas dans l'ordre : {s['debut']}")
        prec = deb
        for t in s.get("taches", []):
            n += 1
            if not t.get("id") or t["id"] in ids:
                errs.append(f"tâche sans id ou id dupliqué : {t.get('id')!r}")
            ids.add(t.get("id"))
            if not str(t.get("action", "")).startswith("/revision:"):
                errs.append(f"{t.get('id')}: action = une commande /revision:…")
            if not isinstance(t.get("heures"), (int, float)):
                errs.append(f"{t.get('id')}: heures manquantes")
    return errs, f"plan : {len(d.get('semaines', []))} semaine(s), {n} tâche(s)"


def detecter(d) -> str:
    if isinstance(d, dict) and "oral" in d and "questions" in d:
        return "oral"
    if isinstance(d, dict) and "semaines" in d:
        return "plan"
    if isinstance(d, dict) and "parties" in d:
        return "analyse"
    qs = d.get("questions") if isinstance(d, dict) else None
    if isinstance(qs, list) and qs and isinstance(qs[0], dict) and "attendus" in qs[0]:
        return "questions-cours"
    return "qcm"


# ----------------------------------------------------------------------------- planning
def _f_plan(S):
    return S.P.journal / "plan.json"


def _analyse(S) -> dict:
    return jload(S.P.journal / "analyses" / "examen.json", {})


def taches_a_faire(S) -> list[dict]:
    """Liste ordonnée des séances restantes, d'après projet.json, le registre, l'état et l'analyse."""
    cfg = S.P.config
    formats = {f for ep in (cfg.get("examen") or {}).get("epreuves", []) for f in ep.get("formats", [])}
    an = _analyse(S)
    poids = an.get("chapitres") or {}
    reg = S.P.registre
    cours = [e["alias"] for e in reg if e["type"] == "cours"]
    ordre = [a for a in cfg.get("ordre") or [] if a in cours] + [a for a in cours if a not in (cfg.get("ordre") or [])]
    et = lambda a, c: S.etat.get(a, {}).get(c)  # noqa: E731
    out = []

    def t(action, cle, pourquoi, chap=None):
        out.append({"action": action, "heures": DUREES[cle], "pourquoi": pourquoi, "chapitre": chap})

    for c in ordre:
        w = poids.get(c)
        pq = f" ({100 * w:.0f} % de l'examen)" if w else ""
        if et(c, "fiche") != "valide":
            t(f"/revision:cours {c}", "cours", f"fiche et QCM du chapitre{pq}", c)
        if poids and (w is None or w < 0.05):
            continue                                       # chapitre (presque) absent de l'examen : sa fiche seulement
        for e in reg:
            if e["type"] in ("td", "tp") and e.get("liee_a") == c:
                if et(e["alias"], "correction") != "corrige":
                    t(f"/revision:corriger {e['alias']}", "corriger", "corrigé caché avant de faire le TD", c)
                aut = et(e["alias"], "autonomie") or "non_fait"
                if aut == "non_fait":
                    t(f"/revision:td {e['alias']}", "td", "TD guidé", c)
                if aut != "seul":
                    t(f"/revision:td {e['alias']} seul", "td-seul", "refaire seul pour valider l'autonomie", c)
        if "questions-cours" in formats or "dissertation" in formats:
            t(f"/revision:question-cours {c}", "question-cours", f"réponses rédigées{pq}", c)
        if "qcm" in formats:
            t(f"/revision:qcm {c}", "qcm", f"QCM du chapitre{pq}", c)
        t(f"/revision:interro {c}", "interro", "colle sur le chapitre", c)
        if w and w >= 0.25:
            t(f"/revision:interro {c} focus=calcul" if formats & {"exercices", "probleme"} else f"/revision:question-cours {c}",
              "interro", f"chapitre lourd{pq} : une séance de plus", c)
    epreuves = (cfg.get("examen") or {}).get("epreuves", [])
    oraux = [ep for ep in epreuves if ep.get("type") == "oral" or "oral" in ep.get("formats", [])]
    ecrits = [ep for ep in epreuves if ep not in oraux]
    duree = max([ep.get("duree_min", 120) for ep in ecrits] or [120]) / 60
    annales = [e for e in reg if e["type"] == "annale"]
    for e in reversed(annales):                        # en tête : 15 min de l'utilisateur, prêt bien avant l'examen blanc
        if et(e["alias"], "correction") != "corrige":
            out.insert(0, {"action": f"/revision:corriger {e['alias']}", "heures": DUREES["corriger"],
                           "pourquoi": "corrigé caché de l'annale (avant l'examen blanc)", "chapitre": None})
    finales = [(f"/revision:annale {e['alias']}", f"examen blanc sur l'annale {e.get('date') or ''}".strip())
               for e in annales if not any(n["u"] == e["alias"] for n in S.etat.get("_notes_annales", []))]
    if ecrits or not oraux:
        finales.append(("/revision:annale blanc", "examen blanc inédit, au format de l'examen"))
    for act, pq in finales:
        out.append({"action": act, "heures": round(duree + 0.5, 2), "pourquoi": pq, "chapitre": None, "fin": True})
    for ep in oraux:                                   # oral : préparation tôt, entraînement aux questions, puis 2 répétitions
        alias = ep.get("consignes")
        if not alias or et(alias, "preparation") != "pret":
            out.insert(0, {"action": "/revision:oral-prep", "heures": DUREES["oral-prep"], "chapitre": None,
                           "pourquoi": "préparer l'oral (plan, questions du jury, diaporama) bien avant la date"})
        d_oral = round((ep.get("duree_min", 15) + ep.get("questions_min", 10)) / 60 + 0.5, 2)
        avant = ep.get("date") or (cfg.get("examen") or {}).get("date")
        for x in out:
            if x["action"] == "/revision:oral-prep":
                x["avant"] = avant
        for act, h, pq in (("/revision:oral questions", DUREES["oral-questions"], "questions du jury, sans support"),
                           ("/revision:oral", d_oral, "répétition complète chronométrée devant le jury"),
                           ("/revision:oral", d_oral, "seconde répétition, après correction")):
            out.append({"action": act, "heures": h, "pourquoi": pq, "chapitre": None, "fin": True, "avant": avant})
    d_ecrit = min([ep["date"] for ep in ecrits if ep.get("date")] or [(cfg.get("examen") or {}).get("date")])
    for x in out:
        x.setdefault("avant", d_ecrit)               # chaque tâche doit être faite avant la date de son épreuve
    return out


def proposer(S, heures: float | None, debut: str | None, remplacer: bool) -> None:
    f = _f_plan(S)
    ancien = jload(f, None)
    if ancien and ancien.get("valide") and not remplacer:
        die("un plan validé existe déjà (journal/plan.json) — ajouter --remplacer pour en proposer un nouveau")
    cfg = S.P.config
    d_exam = (cfg.get("examen") or {}).get("date")
    if not d_exam:
        die("date d'examen non fixée (./suivi examen AAAA-MM-JJ)")
    dates = [d_exam] + [ep["date"] for ep in (cfg.get("examen") or {}).get("epreuves", []) if ep.get("date")]
    exam = max(date.fromisoformat(x) for x in dates)          # le plan court jusqu'à la dernière épreuve
    jour = date.fromisoformat(debut) if debut else date.today()
    h = heures or (cfg.get("temps_disponible") or {}).get("heures_par_semaine") or 6
    if exam <= jour:
        die("l'examen est déjà passé ou aujourd'hui")
    # semaines : la première du jour au dimanche, puis du lundi au dimanche ; la dernière s'arrête la veille de l'examen
    semaines, d = [], jour
    while d < exam:
        fin = min(d + timedelta(days=6 - d.weekday()), exam - timedelta(days=1))
        cap = round(h * ((fin - d).days + 1) / 7, 2)
        semaines.append({"debut": d.isoformat(), "heures": cap, "taches": []})
        d = fin + timedelta(days=1)
    taches = taches_a_faire(S)
    for k, x in enumerate(taches):
        x["_k"] = k
    fin_taches = [x for x in taches if x.get("fin")]
    taches = [x for x in taches if not x.get("fin")]
    reste = [s["heures"] for s in semaines]
    # répétition espacée : 0,5 h réservée chaque semaine qui a au moins 1,5 h
    for i, s in enumerate(semaines):
        if reste[i] >= 1.5:
            s["taches"].append({"action": "/revision:repetition", "heures": DUREES["repetition"],
                                "pourquoi": "erreurs arrivées à échéance"})
            reste[i] -= DUREES["repetition"]
    # examens blancs : à partir de la fin (le dernier la dernière semaine, les autres avant)
    def avant(x, i):                                   # la semaine i commence-t-elle avant la date de l'épreuve ?
        return not x.get("avant") or semaines[i]["debut"] < x["avant"]
    groupe, j = object(), len(semaines) - 1
    for x in sorted(fin_taches, key=lambda x: (x.get("avant") or "", x["_k"]), reverse=True):
        if x.get("avant") != groupe:                   # une épreuve à la fois, en partant de la fin : l'ordre est gardé
            groupe, j = x.get("avant"), len(semaines) - 1
        while j >= 0 and (reste[j] < x["heures"] - 1e-9 or not avant(x, j)):
            j -= 1
        if j < 0:
            taches.append(x)
            continue
        semaines[j]["taches"].append(x)
        reste[j] -= x["heures"]
    # le reste dans l'ordre, au plus tôt
    i, non_places = 0, []
    for x in taches:
        while i < len(semaines) and reste[i] < x["heures"] - 1e-9:
            i += 1
        k = next((k for k in range(i, len(semaines)) if reste[k] >= x["heures"] - 1e-9), len(semaines))
        if k == len(semaines) or not avant(x, k):
            non_places.append(x)
            continue
        semaines[k]["taches"].append(x)
        reste[k] -= x["heures"]
    n = 0
    for s in semaines:
        s["taches"].sort(key=lambda x: (x.get("fin", False), x["action"] == "/revision:repetition", x.get("_k", 0)))
        for x in s["taches"]:
            n += 1
            x["id"] = f"T{n:02d}"
            x["fait"] = False
            x.pop("fin", None)
            x.pop("_k", None)
            if x.get("avant") == d_exam:
                x.pop("avant", None)
    alertes = []
    if non_places:
        chap = sorted({x["chapitre"] for x in non_places if x.get("chapitre")})
        alertes.append(f"temps insuffisant : {len(non_places)} tâche(s) ne tiennent pas avant l'examen "
                       f"({sum(x['heures'] for x in non_places):g} h)" + (f" — chapitres touchés : {', '.join(chap)}" if chap else ""))
    an = _analyse(S)
    if not an:
        alertes.append("pas d'analyse de l'examen (journal/analyses/examen.json) : priorités par l'ordre de travail seul")
    plan = {"cree": jour.isoformat(), "examen": d_exam, "heures_semaine": h, "valide": False,
            "semaines": semaines, "non_places": [{k: v for k, v in x.items() if k not in ("fin", "_k")} for x in non_places],
            "derniere_epreuve": exam.isoformat(),
            "alertes": alertes}
    jsave(f, plan)
    afficher(S, plan, tout=True)


def afficher(S, plan: dict | None = None, tout: bool = False) -> None:
    plan = plan or jload(_f_plan(S), None)
    if not plan:
        print("Pas de plan (journal/plan.json) — /revision:plan pour en proposer un.")
        return
    auj = date.today()
    taches = [t for s in plan["semaines"] for t in s["taches"]]
    faites = sum(t["fait"] for t in taches)
    print(f"Plan {'validé' if plan.get('valide') else 'PROPOSÉ (pas encore validé)'} — examen le {plan['examen']} — "
          f"{faites}/{len(taches)} tâche(s) faites, {plan['heures_semaine']:g} h/semaine")
    retard = []
    for s in plan["semaines"]:
        deb = date.fromisoformat(s["debut"])
        fin = deb + timedelta(days=6 - deb.weekday())
        courante = deb <= auj <= fin
        if fin < auj:
            retard += [t for t in s["taches"] if not t["fait"]]
        if not (tout or courante):
            continue
        h = sum(t["heures"] for t in s["taches"])
        print(f"\nSemaine du {s['debut']}{'  ← cette semaine' if courante else ''} ({h:g} h / {s['heures']:g} h)")
        for t in s["taches"]:
            print(f"  [{'x' if t['fait'] else ' '}] {t['id']} {t['action']:<42} {t['heures']:>4g} h  {t.get('pourquoi', '')}")
    if retard:
        print(f"\nEn retard ({len(retard)}) : " + ", ".join(f"{t['id']} {t['action']}" for t in retard))
    for t in plan.get("non_places", []) if tout else []:
        print(f"  hors délai : {t['action']} ({t['heures']:g} h)")
    for x in plan.get("alertes", []):
        print("ALERTE :", x)


def prochaine(S) -> str | None:
    plan = jload(_f_plan(S), None)
    if not plan:
        return None
    for s in plan["semaines"]:
        for t in s["taches"]:
            if not t["fait"]:
                return t["action"]
    return None


def fait(S, texte: str) -> None:
    f = _f_plan(S)
    plan = jload(f, None)
    if not plan:
        print("Pas de plan : rien à cocher.")
        return
    taches = [t for s in plan["semaines"] for t in s["taches"] if not t["fait"]]
    # l'action exacte d'abord (« /revision:oral » ne doit pas cocher « /revision:oral-prep »), puis le texte contenu
    for t in [t for t in taches if t["action"] == texte.strip()] + [t for t in taches if texte in t["action"]]:
        t["fait"] = True
        t["date"] = date.today().isoformat()
        jsave(f, plan)
        print(f"OK {t['id']} fait : {t['action']}")
        return
    print(f"Aucune tâche non faite du plan ne correspond à {texte!r}.")


def valider(S) -> None:
    f = _f_plan(S)
    plan = jload(f, None)
    if not plan:
        die("pas de plan à valider")
    errs, resume = valider_plan(S, plan)
    if errs:
        for x in errs:
            print("  ERREUR :", x)
        raise SystemExit(1)
    plan["valide"] = True
    jsave(f, plan)
    print(f"{resume} — VALIDÉ")



# ----------------------------------------------------------------------------- copie d'examen blanc
def copie(S, chemin, dry: bool) -> None:
    """Contrôle la notation d'une copie (journal/examens/*.json), affiche la note, enregistre chaque question."""
    from pathlib import Path
    f = Path(chemin)
    d = jload(f, None)
    if not isinstance(d, dict):
        die(f"fichier introuvable ou JSON invalide : {chemin}")
    errs = []
    for k in ("sujet", "total", "questions"):
        if k not in d:
            errs.append(f"champ manquant {k}")
    qs = d.get("questions") or []
    alias = {e["alias"] for e in S.P.registre}
    autorisees = S.P.etiquettes()
    ids = set()
    for q in qs:
        w = q.get("id", "?")
        for k in ("id", "partie", "u", "max", "points", "tags"):
            if k not in q:
                errs.append(f"{w}: champ manquant {k}")
        if w in ids:
            errs.append(f"{w}: id dupliqué")
        ids.add(w)
        if q.get("u") not in alias:
            errs.append(f"{w}: u = alias du registre (chapitre ou annale), pas {q.get('u')!r}")
        mx, pt = q.get("max"), q.get("points")
        if not (isinstance(mx, (int, float)) and mx > 0 and isinstance(pt, (int, float)) and 0 <= pt <= mx):
            errs.append(f"{w}: 0 ≤ points ≤ max attendu (points={pt}, max={mx})")
        if autorisees is not None and set(q.get("tags") or []) - autorisees:
            errs.append(f"{w}: étiquette(s) inconnue(s) {sorted(set(q.get('tags') or []) - autorisees)}")
    if d.get("sujet") != "blanc" and d.get("sujet") not in alias:
        errs.append(f"sujet = alias d'annale ou « blanc », pas {d.get('sujet')!r}")
    if errs:
        for x in errs:
            print("  ERREUR :", x)
        raise SystemExit(1)
    tot_max = sum(q["max"] for q in qs)
    tot = sum(q["points"] for q in qs)
    if abs(tot_max - d["total"]) > 1e-6:
        die(f"somme des max {tot_max:g} ≠ total {d['total']:g} (barème)")
    parties: dict[str, list[float]] = {}
    for q in qs:
        p = parties.setdefault(q["partie"], [0.0, 0.0])
        p[0] += q["points"]
        p[1] += q["max"]
    sur20 = 20 * tot / tot_max
    print(f"Copie {d['sujet']} — {tot:g} / {tot_max:g} soit {sur20:.1f}/20"
          + (f" — temps {d['temps_min']} min / {d['duree_min']} min" if d.get("temps_min") and d.get("duree_min") else ""))
    for nom, (pt, mx) in parties.items():
        print(f"  {nom:<28} {pt:>5g} / {mx:g}")
    faibles = [q for q in qs if q["points"] < 0.8 * q["max"]]
    print(f"  {len(faibles)} question(s) sous 80 % : " + ", ".join(q["id"] for q in faibles))
    if dry:
        print("(contrôle seul : rien d'enregistré)")
        return
    if d.get("enregistre"):
        die("cette copie est déjà enregistrée")
    data = jload(S.f_prog, {"events": []})
    for q in qs:
        r = q["points"] / q["max"]
        score = 1.0 if r >= 0.8 else 0.5 if r >= 0.4 else 0.0
        data["events"].append({"date": datetime.now().strftime("%Y-%m-%d %H:%M"), "u": q["u"], "kind": "annale", "qid": q["id"], "score": score,
                               "tags": q["tags"], "q": (q.get("q") or "")[:200]})
    jsave(S.f_prog, data)
    S.etat.setdefault("_notes_annales", []).append({"u": d["sujet"], "note": round(tot, 2), "sur": tot_max, "date": datetime.now().strftime("%Y-%m-%d %H:%M")})
    S.sauver()
    d["enregistre"] = True
    d["note_sur_20"] = round(sur20, 2)
    jsave(f, d)
    print(f"OK enregistré : {len(qs)} question(s) dans la progression, note {sur20:.1f}/20")
