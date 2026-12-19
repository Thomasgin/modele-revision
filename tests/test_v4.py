"""Tests V4 : analyse de l'examen, questions de cours, planning, notation d'un examen blanc."""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

from test_v0 import TOOLS, pdf, projet, run  # noqa: F401

PLUGIN = TOOLS.parent


def preparer(p: Path):
    pdf(p / "depot" / "annale.pdf", ["Examen 2025 : QCM", "Questions de réflexion"])
    run(p, "doctool.py", "classer", "depot/3-Cours Pareto.pdf", "--type", "cours", "--alias", "pareto")
    run(p, "doctool.py", "classer", "depot/TD 1.pdf", "--type", "td", "--alias", "td1", "--liee-a", "pareto")
    run(p, "doctool.py", "classer", "depot/annale.pdf", "--type", "annale", "--alias", "exam25", "--date", "2024-2025")
    (p / "domaine" / "etiquettes.txt").write_text("# test\ndominance\nfront\n", encoding="utf-8")
    cfg = json.loads((p / "projet.json").read_text(encoding="utf-8"))
    cfg["examen"] = {"date": (date.today() + timedelta(days=30)).isoformat(),
                     "epreuves": [{"type": "écrit", "duree_min": 90, "formats": ["qcm", "questions-cours"]}]}
    cfg["temps_disponible"] = {"heures_par_semaine": 4}
    (p / "projet.json").write_text(json.dumps(cfg), encoding="utf-8")


def ecrire(p: Path, rel: str, d) -> str:
    f = p / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return rel


QC = {"unite": "pareto", "questions": [{
    "id": "pareto-c01", "type": "definition", "difficulte": 1, "tags": ["dominance"], "ref": "pareto p.1",
    "question": "Définir la dominance.", "longueur": "3 lignes", "bareme": 2,
    "attendus": [{"point": "au moins aussi bon partout", "poids": 1, "mots_cles": ["partout"], "ref": "pareto p.1"},
                 {"point": "strictement meilleur sur un objectif", "poids": 1, "mots_cles": ["strictement"], "ref": "pareto p.1"}],
    "structure": "définition", "erreurs": [], "modele": "x domine y si …"}]}


def test_questions_cours(projet: Path):
    preparer(projet)
    f = ecrire(projet, "questions-cours/01_pareto.json", QC)
    r = run(projet, "suivi.py", "valider", f).stdout
    assert "1 questions de cours" in r and "VALIDE" in r
    mauvais = json.loads(json.dumps(QC))
    mauvais["questions"][0]["bareme"] = 3
    mauvais["questions"][0]["tags"] = ["inconnue"]
    r = run(projet, "suivi.py", "valider", ecrire(projet, "questions-cours/x.json", mauvais), ok=False)
    assert r.returncode == 1 and "somme des poids 2 ≠ bareme 3" in r.stdout and "inconnue" in r.stdout
    tir = json.loads(run(projet, "suivi.py", "tirer", "--banque", "cours", "--u", "pareto").stdout)
    assert tir[0]["id"] == "pareto-c01" and tir[0]["attendus"] and not tir[0]["deja_vue"]


def test_analyse(projet: Path):
    preparer(projet)
    an = {"sources": ["exam25"], "duree_min": 90, "documents": "aucun", "total": 20, "bareme_connu": False,
          "parties": [{"nom": "QCM", "format": "qcm", "questions": 5, "points": 5},
                      {"nom": "Réflexion", "format": "questions-cours", "questions": 5, "points": 15}],
          "notions": {"dominance": {"poids": 3}}, "chapitres": {"pareto": 1.0}, "priorites": ["dominance"],
          "a_confirmer": ["barème déduit"]}
    assert "VALIDE" in run(projet, "suivi.py", "valider", ecrire(projet, "journal/analyses/examen.json", an)).stdout
    an["parties"][1]["points"] = 14
    an["parties"][0]["format"] = "devinette"
    r = run(projet, "suivi.py", "valider", ecrire(projet, "journal/analyses/x.json", an), ok=False).stdout
    assert "≠ total 20" in r and "devinette" in r


def test_plan(projet: Path):
    preparer(projet)
    lundi = date.today() - timedelta(days=date.today().weekday())
    r = run(projet, "suivi.py", "plan", "proposer", "--debut", lundi.isoformat()).stdout
    assert "PROPOSÉ" in r and "pas d'analyse" in r
    plan = json.loads((projet / "journal" / "plan.json").read_text(encoding="utf-8"))
    actions = [t["action"] for s in plan["semaines"] for t in s["taches"]]
    # ordre pédagogique : fiche → corrigé → TD guidé → TD seul ; corrigé de l'annale avant l'examen blanc
    i = actions.index
    assert i("/revision:cours pareto") < i("/revision:corriger td1") < i("/revision:td td1") < i("/revision:td td1 seul")
    assert i("/revision:corriger exam25") < i("/revision:annale exam25") < i("/revision:annale blanc")
    assert "/revision:question-cours pareto" in actions and "/revision:repetition" in actions
    for s in plan["semaines"]:
        assert sum(t["heures"] for t in s["taches"]) <= s["heures"] + 1e-9
    assert "VALIDE" in run(projet, "suivi.py", "valider", "journal/plan.json").stdout
    assert "OK" in run(projet, "suivi.py", "plan", "fait", "td td1").stdout
    plan = json.loads((projet / "journal" / "plan.json").read_text(encoding="utf-8"))
    assert [t for s in plan["semaines"] for t in s["taches"] if t["action"] == "/revision:td td1"][0]["fait"]
    assert "Aucune tâche" in run(projet, "suivi.py", "plan", "fait", "oral").stdout
    run(projet, "suivi.py", "plan", "valider")
    assert run(projet, "suivi.py", "plan", "proposer", ok=False).returncode != 0      # plan validé : --remplacer
    assert "prochaine tâche du plan : /revision:corriger exam25" in run(projet, "suivi.py", "etat", "--court").stdout
    # chapitre presque absent de l'examen (analyse) : sa fiche reste au plan, rien de plus
    pdf(projet / "depot" / "autre.pdf", ["Autre chapitre"])
    run(projet, "doctool.py", "classer", "depot/autre.pdf", "--type", "cours", "--alias", "autre")
    ecrire(projet, "journal/analyses/examen.json", {"chapitres": {"pareto": 0.98, "autre": 0.02}})
    run(projet, "suivi.py", "plan", "proposer", "--remplacer")
    actions = [t["action"] for s in json.loads((projet / "journal" / "plan.json").read_text(encoding="utf-8"))["semaines"]
               for t in s["taches"]]
    assert "/revision:cours autre" in actions and "/revision:interro autre" not in actions
    # trop peu de temps : alerte et tâches hors délai
    run(projet, "suivi.py", "plan", "proposer", "--heures", "1", "--remplacer")
    assert "temps insuffisant" in (projet / "journal" / "plan.json").read_text(encoding="utf-8")


def test_copie_examen_blanc(projet: Path):
    preparer(projet)
    copie = {"sujet": "exam25", "date": "2026-12-19", "duree_min": 90, "temps_min": 80, "total": 4, "questions": [
        {"id": "exam25-q1", "partie": "QCM", "u": "exam25", "max": 1, "points": 1, "tags": ["dominance"], "q": "q1"},
        {"id": "exam25-q2", "partie": "QCM", "u": "exam25", "max": 1, "points": 0, "tags": ["front"], "q": "q2"},
        {"id": "exam25-q3", "partie": "Réflexion", "u": "exam25", "max": 2, "points": 1, "tags": ["dominance"], "q": "q3"}]}
    f = ecrire(projet, "journal/examens/exam25.json", copie)
    r = run(projet, "suivi.py", "copie", f, "--controle").stdout
    assert "2 / 4 soit 10.0/20" in r and "rien d'enregistré" in r and "exam25-q2, exam25-q3" in r
    assert "Aucune réponse" in run(projet, "suivi.py", "bilan").stdout
    r = run(projet, "suivi.py", "copie", f).stdout
    assert "OK enregistré : 3 question(s)" in r
    assert "exam25 2/4" in run(projet, "suivi.py", "etat").stdout
    h = run(projet, "suivi.py", "historique", "--u", "exam25").stdout
    assert "annale" in h and "exam25-q3" in h
    assert run(projet, "suivi.py", "copie", f, ok=False).returncode != 0               # pas deux fois
    assert "exam25-q2" in run(projet, "suivi.py", "revoir").stdout
    copie["questions"][0]["points"] = 3
    copie["questions"][1]["u"] = "inconnu"
    r = run(projet, "suivi.py", "copie", ecrire(projet, "journal/examens/x.json", copie), ok=False).stdout
    assert "0 ≤ points ≤ max" in r and "inconnu" in r


def test_skills_et_agents_v4():
    for nom in ("analyser", "plan", "question-cours", "annale"):
        t = (PLUGIN / "skills" / nom / "SKILL.md").read_text(encoding="utf-8")
        assert "## Aide" in t
    annale = (PLUGIN / "skills" / "annale" / "SKILL.md").read_text(encoding="utf-8")
    assert "./suivi copie" in annale and "aucune aide" in annale.lower()
    for a in ("analyste-examen", "cours-maker"):
        assert (PLUGIN / "agents" / f"{a}.md").exists()
    for f in ("analyse-examen", "questions-cours", "plan"):
        assert (PLUGIN / "docs" / "formats" / f"{f}.md").exists()
    demarrer = (PLUGIN / "skills" / "demarrer" / "SKILL.md").read_text(encoding="utf-8")
    assert "arrive en V4" not in demarrer and "/revision:analyser" in demarrer
