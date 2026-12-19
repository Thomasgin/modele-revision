#!/usr/bin/env python3
"""suivi — état du projet et progression d'apprentissage. Utiliser via ./suivi.

État du projet
  ./suivi etat [--court]                         tableau par source + J-n avant l'examen (--court : 2 lignes)
  ./suivi set ALIAS CHAMP VALEUR                 champs selon le type (docs/formats/etats.json) ; tous : note
  ./suivi examen [AAAA-MM-JJ]                    lit / fixe la date de l'examen (projet.json)
  ./suivi attente [ajouter ETAPE "raison" | retirer ETAPE]
                                                 étapes sautées car pas encore construites (§11)
  ./suivi note-annale ALIAS NOTE/SUR             note d'un examen blanc (ex. 13.5/20)
  ./suivi copie journal/examens/FICHIER.json [--controle]
                                                 contrôle la notation d'un examen blanc, note /20, enregistre chaque question

Planning (journal/plan.json)
  ./suivi plan                                   semaine en cours, avancement, retard
  ./suivi plan proposer [--heures 6] [--debut AAAA-MM-JJ] [--remplacer]
                                                 planning à rebours (projet.json, état, journal/analyses/examen.json)
  ./suivi plan tout | valider | fait "td td-moo-1"

Progression
  ./suivi record --u ALIAS --kind TYPE --score 0|0.5|1 --tags t1,t2 [--qid ID] [--q "résumé"]
      TYPE : qcm interro td exercice repetition question-cours annale oral examen
  ./suivi bilan [--u ALIAS]                      scores par source et par notion, notions faibles
  ./suivi revoir [--n 10] [--u ALIAS]            éléments à revoir aujourd'hui (répétition espacée)
  ./suivi historique --u ALIAS [--kind td] [--n 50]
                                                 dernières réponses (pour reprendre une séance là où elle s'est arrêtée)

QCM (banques qcm/NN_alias.json)
  ./suivi tirer --u ALIAS|tout [--banque cours|oral] [--n 8] [--type concept,calcul] [--diff 2] [--multi|--simple] [--ids a,b] [--seed S]
  ./suivi noter ID LETTRES_COCHEES LETTRES_JUSTES   ♣ : 1 exact, 0.5 partiel sans faute, 0 sinon
  ./suivi valider FICHIER.json                   vérifie le schéma : banque de QCM ou de questions de cours,
                                                 analyse de l'examen, plan, questions du jury (et les étiquettes)

Oral
  ./suivi tirer --banque oral [--n 5] [--type piege,limites]   questions du jury (oral/questions.json)
  ./suivi oral temps journal/oraux/FICHIER.md [--diaporama oral/diaporama.md]

Modules de vérification (domaine/)
  ./suivi domaine catalogue | proposer | liste     catalogue non exhaustif, indices tirés des sources, modules du projet
  ./suivi domaine ajouter NOM [--dependances a,b] [--sans-pip]   module créé à la demande (catalogue ou nom libre)
  ./suivi domaine pret NOM                          contrôle le module écrit par module-maker (lib, exemple, sections)
                                                 temps de parole estimé par diapositive (sections « ### Diapo N »)
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import FORMATS, Projet, die, jload, jsave, lire_texte  # noqa: E402
import planning  # noqa: E402
import domaines  # noqa: E402
import oral  # noqa: E402

ETATS = jload(FORMATS / "etats.json", {})
CHAMPS: dict[str, dict[str, list[str]]] = {k: v for k, v in ETATS.items() if not k.startswith("_")}
EVENEMENTS = ETATS["_evenements"]
INTERVALS = [0, 1, 3, 7, 16, 35]  # jours, selon le nombre de réussites consécutives
LETTERS = "ABCDE"


def maintenant() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


class Suivi:
    def __init__(self):
        self.P = Projet()
        self.f_etat = self.P.journal / "etat.json"
        self.f_prog = self.P.journal / "progression.json"
        self.etat = jload(self.f_etat, {})

    def sauver(self):
        jsave(self.f_etat, self.etat)

    def events(self) -> list[dict]:
        return jload(self.f_prog, {"events": []})["events"]

    def bank(self, e: dict, banque: str = "qcm") -> list[dict]:
        d = "qcm" if banque == "qcm" else "questions-cours"
        return jload(self.P.root / d / f"{e['id']}_{e['alias']}.json", {"questions": []})["questions"]

    def types_qcm(self) -> set[str]:
        dom = jload(self.P.root / "domaine" / "domaine.json", {})
        return set(dom.get("types_qcm") or ETATS["_types_qcm"])

    def verifier_tags(self, tags: list[str]) -> None:
        autorisees = self.P.etiquettes()
        if autorisees is None:
            return
        inconnues = [t for t in tags if t not in autorisees]
        if inconnues:
            die(f"étiquette(s) inconnue(s) {inconnues} — liste dans domaine/etiquettes.txt")

    def jours_examen(self) -> str:
        d = (self.P.config.get("examen") or {}).get("date")
        if not d:
            return "date d'examen non fixée (./suivi examen AAAA-MM-JJ)"
        n = (date.fromisoformat(d) - date.today()).days
        return f"examen le {d} : J-{n}" if n >= 0 else f"examen passé ({d})"


def good_set(q: dict) -> set[int]:
    r = q["reponse"]
    return set(r) if isinstance(r, list) else {r}


def score_answer(cochees: set[int], justes: set[int], multi: bool) -> float:
    """Ensemble exact = 1 ; ♣ partiel sans réponse fausse = 0.5 ; sinon 0."""
    if cochees == justes:
        return 1.0
    if multi and cochees and cochees < justes:
        return 0.5
    return 0.0


def _key(x: dict) -> str:
    return x["qid"] or f"{x['u']}::{x['q']}"


def item_stats(ev: list[dict]) -> dict[str, dict]:
    items: dict[str, dict] = {}
    for x in ev:
        it = items.setdefault(_key(x), {"u": x["u"], "qid": x["qid"], "q": x["q"], "tags": x["tags"], "scores": [], "dates": []})
        it["scores"].append(x["score"])
        it["dates"].append(x["date"])
    for it in items.values():
        streak = 0
        for s in reversed(it["scores"]):
            if s < 1:
                break
            streak += 1
        it["streak"] = streak
        last = datetime.strptime(it["dates"][-1], "%Y-%m-%d %H:%M").date()
        it["due_in"] = (last - date.today()).days + INTERVALS[min(streak, len(INTERVALS) - 1)]
        it["mean"] = sum(it["scores"]) / len(it["scores"])
    return items


def a_revoir(ev: list[dict]) -> list[dict]:
    items = [it for it in item_stats(ev).values() if min(it["scores"]) < 1 and it["streak"] < 4 and it["due_in"] <= 0]
    items.sort(key=lambda it: (it["streak"], it["mean"], it["due_in"]))
    return items


# ----------------------------------------------------------------------------- état du projet
def cmd_etat(S: Suivi, a):
    ev = S.events()
    attente = S.etat.get("_en_attente", {})
    if a.court:
        reg = S.P.registre
        cours = [e for e in reg if e["type"] == "cours"]
        exos = [e for e in reg if e["type"] in ("td", "tp", "annale")]
        fiches = sum(1 for e in cours if S.etat.get(e["alias"], {}).get("fiche") == "valide")
        corriges = sum(1 for e in exos if S.etat.get(e["alias"], {}).get("correction") == "corrige")
        print(f"[revision] {S.P.config.get('matiere', 'projet')} — {S.jours_examen()} — {len(reg)} source(s), "
              f"fiches validées {fiches}/{len(cours)}, TD/annales corrigés {corriges}/{len(exos)}, "
              f"{len(a_revoir(ev))} élément(s) à revoir aujourd'hui"
              + (f", {len(attente)} étape(s) en attente" if attente else ""))
        nxt = planning.prochaine(S)
        if nxt:
            print(f"[revision] prochaine tâche du plan : {nxt}")
        print("[revision] /revision:aide que-faire pour savoir par où reprendre.")
        return
    print(S.jours_examen())
    if not S.P.registre:
        print("Registre vide — classer les documents de depot/ (./doc inventaire).")
    tous = sorted({c for e in S.P.registre for c in CHAMPS.get(e["type"], {})})
    print(f"{'id':<3} {'alias':<24} {'type':<9} " + " ".join(f"{c:<13}" for c in tous) + f" {'qcm':>4} {'réponses':>8} {'score':>6}  note")
    for e in S.P.registre:
        s = S.etat.get(e["alias"], {})
        champs = CHAMPS.get(e["type"], {})
        cols = " ".join(f"{(s.get(c, champs[c][0]) if c in champs else '—'):<13}" for c in tous)
        mine = [x for x in ev if x["u"] == e["alias"]]
        sc = f"{100 * sum(x['score'] for x in mine) / len(mine):.0f}%" if mine else "-"
        print(f"{e['id']:<3} {e['alias']:<24} {e['type']:<9} {cols} {len(S.bank(e)):>4} {len(mine):>8} {sc:>6}  {s.get('note', '')}")
    if attente:
        print("\nÉtapes en attente (pas encore construites) :")
        for k, v in attente.items():
            print(f"  {k} — {v['raison']} (depuis le {v['date']})")
    notes = S.etat.get("_notes_annales", [])
    if notes:
        print("\nExamens blancs :", ", ".join(f"{n['u']} {n['note']:g}/{n['sur']:g} ({n['date'][:10]})" for n in notes))


def cmd_set(S: Suivi, a):
    e = S.P.entree(a.alias)
    champs = CHAMPS.get(e["type"], {})
    if a.champ != "note":
        if a.champ not in champs:
            die(f"champ {a.champ!r} invalide pour une source {e['type']} : {sorted(champs) + ['note']}")
        if a.valeur not in champs[a.champ]:
            die(f"valeur invalide pour {a.champ} : {champs[a.champ]}")
    S.etat.setdefault(e["alias"], {})[a.champ] = a.valeur
    S.etat[e["alias"]]["maj"] = maintenant()
    S.sauver()
    print(f"OK {e['alias']}.{a.champ} = {a.valeur}")


def cmd_examen(S: Suivi, a):
    if a.date:
        date.fromisoformat(a.date)
        f = S.P.root / "projet.json"
        cfg = jload(f, {})
        cfg.setdefault("examen", {})["date"] = a.date
        jsave(f, cfg)
        S.P.config = cfg
    print(S.jours_examen())


def cmd_attente(S: Suivi, a):
    att = S.etat.setdefault("_en_attente", {})
    if a.action == "ajouter":
        if not a.etape:
            die("./suivi attente ajouter ETAPE \"raison\"")
        att[a.etape] = {"raison": a.raison or "", "date": maintenant()}
        S.sauver()
        print(f"OK en attente : {a.etape}")
    elif a.action == "retirer":
        if att.pop(a.etape, None) is None:
            die(f"{a.etape!r} n'est pas en attente")
        S.sauver()
        print(f"OK retiré : {a.etape}")
    elif not att:
        print("Aucune étape en attente.")
    else:
        for k, v in att.items():
            print(f"{k} — {v['raison']} (depuis le {v['date']})")


def cmd_note_annale(S: Suivi, a):
    e = S.P.entree(a.alias)
    try:
        note, sur = (float(x.replace(",", ".")) for x in a.note.split("/"))
    except ValueError:
        die("format attendu NOTE/SUR, par exemple 13.5/20")
    if not 0 <= note <= sur:
        die("la note doit être entre 0 et le total")
    S.etat.setdefault("_notes_annales", []).append({"u": e["alias"], "note": note, "sur": sur, "date": maintenant()})
    S.sauver()
    print(f"OK {e['alias']} : {note:g}/{sur:g} ({20 * note / sur:.1f}/20)")


# ----------------------------------------------------------------------------- progression
def cmd_record(S: Suivi, a):
    e = S.P.entree(a.u)
    if a.score not in (0.0, 0.5, 1.0):
        die("score ∈ {0, 0.5, 1}")
    tags = [t.strip() for t in a.tags.split(",") if t.strip()]
    S.verifier_tags(tags)
    data = jload(S.f_prog, {"events": []})
    data["events"].append({"date": maintenant(), "u": e["alias"], "kind": a.kind, "qid": a.qid, "score": a.score,
                           "tags": tags, "q": (a.q or "")[:200]})
    jsave(S.f_prog, data)
    print(f"OK enregistré ({e['alias']}, {a.kind}, score {a.score})")


def cmd_bilan(S: Suivi, a):
    ev = S.events()
    if a.u:
        ev = [x for x in ev if x["u"] == S.P.entree(a.u)["alias"]]
    print(S.jours_examen())
    if not ev:
        print("Aucune réponse enregistrée pour l'instant.")
        return
    by_u, by_tag = defaultdict(list), defaultdict(list)
    for x in ev:
        by_u[x["u"]].append(x["score"])
        for t in x["tags"]:
            by_tag[t].append((x["score"], x["date"]))
    print("Par source :")
    for e in S.P.registre:
        if e["alias"] in by_u:
            s = by_u[e["alias"]]
            print(f"  {e['id']} {e['alias']:<24} {len(s):>4} réponses  {100 * sum(s) / len(s):5.0f}%")
    print("\nPar notion (du plus faible au plus solide) :")
    rows = sorted(by_tag.items(), key=lambda kv: (sum(s for s, _ in kv[1]) / len(kv[1]), -len(kv[1])))
    for t, v in rows:
        m = sum(s for s, _ in v) / len(v)
        flag = "  ← à retravailler" if m < 0.6 and len(v) >= 2 else ""
        print(f"  {t:<28} {len(v):>3}×  {100 * m:5.0f}%  (dernier : {max(d for _, d in v)}){flag}")
    kinds = defaultdict(int)
    for x in ev:
        kinds[x["kind"]] += 1
    print("\nActivité :", ", ".join(f"{k}={v}" for k, v in kinds.items()), f"— total {len(ev)}")


def cmd_revoir(S: Suivi, a):
    ev = S.events()
    if a.u:
        ev = [x for x in ev if x["u"] == S.P.entree(a.u)["alias"]]
    items = a_revoir(ev)
    if not items:
        print("Rien à revoir aujourd'hui (aucun élément raté arrivé à échéance).")
        return
    print(f"{len(items)} élément(s) à revoir — les {min(a.n, len(items))} plus prioritaires :")
    for it in items[: a.n]:
        print(json.dumps({"u": it["u"], "qid": it["qid"], "q": it["q"], "tags": it["tags"],
                          "historique": it["scores"], "reussites_consecutives": it["streak"]}, ensure_ascii=False))


def cmd_historique(S: Suivi, a):
    alias = S.P.entree(a.u)["alias"]
    ev = [x for x in S.events() if x["u"] == alias and (not a.kind or x["kind"] == a.kind)]
    if not ev:
        print(f"Aucune réponse enregistrée pour {alias}" + (f" ({a.kind})" if a.kind else "") + ".")
        return
    faits = {}
    for x in ev:
        faits[x["qid"] or x["q"]] = x
    print(f"{len(ev)} réponse(s), {len(faits)} question(s) distincte(s) — dernières :")
    for x in ev[-a.n:]:
        print(f"  {x['date']}  {x['kind']:<10} {x['score']:<4g} {x['qid'] or '-':<22} {x['q'][:70]}")


# ----------------------------------------------------------------------------- QCM
def cmd_tirer(S: Suivi, a):
    rng = random.Random(a.seed)
    if a.banque == "oral":
        pool = oral.banque(S)
        if not pool:
            die("pas de questions du jury (oral/questions.json) — les produire avec /revision:oral-prep")
        return tirer_cours(S, a, pool, rng)
    if not a.u:
        die("--u ALIAS|tout obligatoire (sauf --banque oral)")
    entries = S.P.registre if a.u == "tout" else [S.P.entree(x) for x in a.u.split(",")]
    pool = [dict(q, u=e["alias"]) for e in entries for q in S.bank(e, a.banque)]
    if not pool:
        die("aucune banque de questions pour ces sources — la produire avec /revision:cours")
    if a.banque == "cours":
        return tirer_cours(S, a, pool, rng)
    if a.ids:
        wanted = set(a.ids.split(","))
        pool = [q for q in pool if q["id"] in wanted]
    if a.type:
        pool = [q for q in pool if q["type"] in set(a.type.split(","))]
    if a.diff:
        pool = [q for q in pool if q["difficulte"] == a.diff]
    if a.multi:
        pool = [q for q in pool if q.get("multi")]
    if a.simple:
        pool = [q for q in pool if not q.get("multi")]
    stats = item_stats(S.events())

    def prio(q):
        st = stats.get(q["id"])
        if st is None:
            return (0, 0, rng.random())                   # inédite
        if st["scores"][-1] < 1:
            return (1, st["due_in"], rng.random())        # ratée la dernière fois
        return (2, st["due_in"], rng.random())            # déjà réussie
    pool.sort(key=prio)
    chosen = pool[: a.n]
    rng.shuffle(chosen)
    out = []
    for q in chosen:
        idx = list(range(len(q["options"])))
        rng.shuffle(idx)
        good = sorted(LETTERS[idx.index(r)] for r in good_set(q))
        st = stats.get(q["id"])
        out.append({"id": q["id"], "u": q["u"], "type": q["type"], "difficulte": q["difficulte"], "tags": q["tags"],
                    "multi": bool(q.get("multi")), "ref": q.get("ref", ""), "question": q["question"],
                    "options": {LETTERS[i]: q["options"][j] for i, j in enumerate(idx)}, "bonnes": good,
                    "explication": q["explication"], "deja_vue": bool(st), "historique": st["scores"] if st else []})
    print(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"# {len(out)} question(s) tirée(s) sur {len(pool)} disponible(s)", file=sys.stderr)


def tirer_cours(S: Suivi, a, pool: list[dict], rng: random.Random):
    if a.ids:
        pool = [q for q in pool if q["id"] in set(a.ids.split(","))]
    if a.type:
        pool = [q for q in pool if q["type"] in set(a.type.split(","))]
    if a.diff:
        pool = [q for q in pool if q["difficulte"] == a.diff]
    stats = item_stats(S.events())

    def prio(q):
        st = stats.get(q["id"])
        if st is None:
            return (0, 0, rng.random())
        return (1 if st["scores"][-1] < 1 else 2, st["due_in"], rng.random())
    pool.sort(key=prio)
    out = []
    for q in pool[: a.n]:
        st = stats.get(q["id"])
        out.append(dict(q, deja_vue=bool(st), historique=st["scores"] if st else []))
    print(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"# {len(out)} question(s) tirée(s) sur {len(pool)} disponible(s)", file=sys.stderr)


def cmd_oral(S: Suivi, a):
    oral.temps(S, a.fichier, a.diaporama)


def cmd_copie(S: Suivi, a):
    planning.copie(S, a.fichier, a.controle)


def cmd_plan(S: Suivi, a):
    if a.action == "proposer":
        planning.proposer(S, a.heures, a.debut, a.remplacer)
    elif a.action == "valider":
        planning.valider(S)
    elif a.action == "fait":
        if not a.texte:
            die('./suivi plan fait "texte de l\'action"')
        planning.fait(S, a.texte)
    else:
        planning.afficher(S, tout=a.action == "tout")


def cmd_noter(S, a):
    def letters(s: str) -> set[int]:
        s = s.upper().replace(",", "").replace(" ", "")
        if s in ("?", "-", ""):
            return set()
        if any(c not in LETTERS for c in s):
            die(f"lettres attendues parmi {LETTERS} : {s!r}")
        return {LETTERS.index(c) for c in s}
    justes = letters(a.justes)
    print(score_answer(letters(a.cochees), justes, len(justes) > 1 or a.multi))


def cmd_domaine(S: Suivi, a):
    domaines.cmd(S.P, a)


def cmd_valider(S: Suivi, a):
    p = Path(a.file)
    try:
        data = json.loads(lire_texte(p))
    except Exception as ex:  # noqa: BLE001
        die(f"JSON invalide : {ex}")
    genre = planning.detecter(data)
    if genre != "qcm":
        if genre == "questions-cours":
            errs, resume = planning.valider_questions_cours(S, data["questions"])
        elif genre == "analyse":
            errs, resume = planning.valider_analyse(S, data)
        elif genre == "oral":
            errs, resume = oral.valider(S, data, planning._tags)
        else:
            errs, resume = planning.valider_plan(S, data)
        print(resume)
        for x in errs:
            print("  ERREUR :", x)
        if errs:
            sys.exit(1)
        print("VALIDE")
        return
    qs = data.get("questions") if isinstance(data, dict) else None
    if not isinstance(qs, list) or not qs:
        die("attendu : {\"unite\": alias, \"questions\": [...]} non vide")
    types_ok = S.types_qcm()
    autorisees = S.P.etiquettes()
    errs, warns, ids = [], [], set()
    pos, types, nmulti = defaultdict(int), defaultdict(int), 0
    for k, q in enumerate(qs):
        w = f"q#{k} ({q.get('id', '?')})"
        for f in ("id", "type", "difficulte", "tags", "question", "options", "reponse", "explication"):
            if f not in q:
                errs.append(f"{w}: champ manquant {f}")
        if q.get("id") in ids:
            errs.append(f"{w}: id dupliqué")
        ids.add(q.get("id"))
        types[q.get("type")] += 1
        if q.get("type") not in types_ok:
            errs.append(f"{w}: type {q.get('type')!r} ∉ {sorted(types_ok)}")
        if q.get("difficulte") not in (1, 2, 3):
            errs.append(f"{w}: difficulte ∈ 1..3")
        opts = q.get("options", [])
        if not (isinstance(opts, list) and 3 <= len(opts) <= 5):
            errs.append(f"{w}: 3 à 5 options attendues")
            opts = []
        elif len(set(opts)) != len(opts):
            errs.append(f"{w}: options dupliquées")
        r, multi = q.get("reponse"), bool(q.get("multi"))
        if multi:
            nmulti += 1
            ok = (isinstance(r, list) and len(r) >= 1 and len(set(r)) == len(r)
                  and all(isinstance(i, int) and 0 <= i < len(opts) for i in r))
            if not ok:
                errs.append(f"{w}: multi=true → reponse = liste d'indices valides distincts")
            elif len(r) == len(opts):
                errs.append(f"{w}: toutes les options justes (interdit)")
            else:
                for i in r:
                    pos[i] += 1
        elif isinstance(r, list):
            errs.append(f"{w}: reponse en liste → ajouter \"multi\": true")
        elif not (isinstance(r, int) and 0 <= r < len(opts)):
            errs.append(f"{w}: reponse doit être un indice valide")
        else:
            pos[r] += 1
        if any(len(o) > 160 for o in opts if isinstance(o, str)):
            warns.append(f"{w}: option > 160 caractères (lisibilité)")
        tags = q.get("tags")
        if not isinstance(tags, list) or not tags:
            errs.append(f"{w}: tags = liste non vide")
        elif autorisees is not None and set(tags) - autorisees:
            errs.append(f"{w}: étiquette(s) inconnue(s) {sorted(set(tags) - autorisees)}")
    print(f"{len(qs)} questions ({nmulti} ♣ = {100 * nmulti / len(qs):.0f} %) — types : {dict(types)} — "
          f"position des bonnes réponses : {dict(sorted(pos.items()))}")
    for x in warns:
        print("  avertissement :", x)
    if errs:
        for x in errs:
            print("  ERREUR :", x)
        sys.exit(1)
    print("VALIDE")


def main():
    ap = argparse.ArgumentParser(prog="./suivi", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("etat"); s.add_argument("--court", action="store_true"); s.set_defaults(f=cmd_etat)
    s = sp.add_parser("set"); s.add_argument("alias"); s.add_argument("champ"); s.add_argument("valeur"); s.set_defaults(f=cmd_set)
    s = sp.add_parser("examen"); s.add_argument("date", nargs="?"); s.set_defaults(f=cmd_examen)
    s = sp.add_parser("attente"); s.add_argument("action", nargs="?", choices=["ajouter", "retirer"])
    s.add_argument("etape", nargs="?"); s.add_argument("raison", nargs="?"); s.set_defaults(f=cmd_attente)
    s = sp.add_parser("note-annale"); s.add_argument("alias"); s.add_argument("note"); s.set_defaults(f=cmd_note_annale)
    s = sp.add_parser("record"); s.add_argument("--u", required=True)
    s.add_argument("--kind", required=True, choices=EVENEMENTS)
    s.add_argument("--score", type=float, required=True); s.add_argument("--tags", default=""); s.add_argument("--qid"); s.add_argument("--q")
    s.set_defaults(f=cmd_record)
    s = sp.add_parser("bilan"); s.add_argument("--u"); s.set_defaults(f=cmd_bilan)
    s = sp.add_parser("revoir"); s.add_argument("--n", type=int, default=10); s.add_argument("--u"); s.set_defaults(f=cmd_revoir)
    s = sp.add_parser("historique"); s.add_argument("--u", required=True); s.add_argument("--kind")
    s.add_argument("--n", type=int, default=50); s.set_defaults(f=cmd_historique)
    s = sp.add_parser("oral"); s.add_argument("action", choices=["temps"]); s.add_argument("fichier")
    s.add_argument("--diaporama"); s.set_defaults(f=cmd_oral)
    s = sp.add_parser("tirer"); s.add_argument("--u"); s.add_argument("--n", type=int, default=8)
    s.add_argument("--type"); s.add_argument("--diff", type=int); s.add_argument("--ids"); s.add_argument("--seed", type=int)
    s.add_argument("--banque", choices=["qcm", "cours", "oral"], default="qcm")
    g = s.add_mutually_exclusive_group(); g.add_argument("--multi", action="store_true"); g.add_argument("--simple", action="store_true")
    s.set_defaults(f=cmd_tirer)
    s = sp.add_parser("noter"); s.add_argument("id"); s.add_argument("cochees"); s.add_argument("justes")
    s.add_argument("--multi", action="store_true", help="question ♣ même avec une seule bonne réponse")
    s.set_defaults(f=cmd_noter)
    s = sp.add_parser("copie"); s.add_argument("fichier"); s.add_argument("--controle", action="store_true")
    s.set_defaults(f=cmd_copie)
    s = sp.add_parser("plan"); s.add_argument("action", nargs="?", choices=["proposer", "tout", "valider", "fait"])
    s.add_argument("texte", nargs="?"); s.add_argument("--heures", type=float); s.add_argument("--debut")
    s.add_argument("--remplacer", action="store_true"); s.set_defaults(f=cmd_plan)
    s = sp.add_parser("valider"); s.add_argument("file"); s.set_defaults(f=cmd_valider)
    s = sp.add_parser("domaine"); s.add_argument("action", choices=["catalogue", "proposer", "liste", "ajouter", "pret"])
    s.add_argument("nom", nargs="?"); s.add_argument("--dependances"); s.add_argument("--sans-pip", action="store_true")
    s.set_defaults(f=cmd_domaine)
    a = ap.parse_args()
    a.f(None if a.cmd == "noter" else Suivi(), a)


if __name__ == "__main__":
    main()
