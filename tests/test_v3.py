"""Tests V3 : reprise d'une séance (historique), cycle complet QCM → répétition espacée, skills d'apprentissage."""
from __future__ import annotations

import json
import re
from pathlib import Path

from test_v0 import TOOLS, pdf, projet, run  # noqa: F401

PLUGIN = TOOLS.parent
APPRENTISSAGE = ["td", "exercice", "explique", "interro", "qcm", "repetition"]
COMMANDES_SUIVI = set(re.findall(r'add_parser\("([\w-]+)"', (TOOLS / "suivi.py").read_text(encoding="utf-8")))


def preparer(p: Path):
    run(p, "doctool.py", "classer", "depot/3-Cours Pareto.pdf", "--type", "cours", "--alias", "pareto")
    run(p, "doctool.py", "classer", "depot/TD 1.pdf", "--type", "td", "--alias", "td1", "--liee-a", "pareto")
    (p / "domaine" / "etiquettes.txt").write_text("# test\ndominance\nfront\n", encoding="utf-8")
    banque = {"unite": "pareto", "questions": [
        {"id": f"pareto-00{k}", "type": "concept", "difficulte": 1, "tags": ["dominance"], "question": f"Q{k}",
         "options": ["a", "b", "c", "d"], "reponse": 0, "explication": "e"} for k in (1, 2, 3)]}
    (p / "qcm").mkdir(exist_ok=True)
    (p / "qcm" / "01_pareto.json").write_text(json.dumps(banque), encoding="utf-8")


def test_historique_et_reprise(projet: Path):
    preparer(projet)
    assert "Aucune réponse" in run(projet, "suivi.py", "historique", "--u", "td1").stdout
    for q, s in (("td1-ex1-q1", "1"), ("td1-ex1-q2", "0.5")):
        run(projet, "suivi.py", "record", "--u", "td1", "--kind", "td", "--qid", q, "--score", s,
            "--tags", "dominance", "--q", f"question {q}")
    run(projet, "suivi.py", "record", "--u", "pareto", "--kind", "interro", "--score", "1", "--tags", "front", "--q", "x")
    r = run(projet, "suivi.py", "historique", "--u", "td1", "--kind", "td").stdout
    assert "2 réponse(s), 2 question(s)" in r and "td1-ex1-q2" in r and "interro" not in r
    run(projet, "suivi.py", "record", "--u", "td1", "--kind", "td", "--score", "1", "--tags", "inconnue", ok=False)


def test_cycle_qcm_repetition(projet: Path):
    preparer(projet)
    tir = json.loads(run(projet, "suivi.py", "tirer", "--u", "pareto", "--n", "3", "--seed", "1").stdout)
    assert len(tir) == 3 and all(len(q["bonnes"]) == 1 for q in tir)
    rate = tir[0]
    mauvaise = next(l for l in "ABCD" if l not in rate["bonnes"])
    assert run(projet, "suivi.py", "noter", rate["id"], mauvaise, rate["bonnes"][0]).stdout.strip() == "0.0"
    assert run(projet, "suivi.py", "noter", "x", "A", "A", "--multi").stdout.strip() == "1.0"
    run(projet, "suivi.py", "record", "--u", "pareto", "--kind", "qcm", "--qid", rate["id"], "--score", "0", "--tags", "dominance")
    for q in tir[1:]:
        run(projet, "suivi.py", "record", "--u", "pareto", "--kind", "qcm", "--qid", q["id"], "--score", "1", "--tags", "dominance")
    r = run(projet, "suivi.py", "revoir").stdout
    assert "1 élément(s) à revoir" in r and rate["id"] in r
    # la question ratée revient en tête du tirage suivant (inédites d'abord, puis ratées)
    tir2 = json.loads(run(projet, "suivi.py", "tirer", "--u", "pareto", "--n", "1", "--ids", rate["id"]).stdout)
    assert tir2[0]["deja_vue"] and tir2[0]["historique"] == [0.0]
    run(projet, "suivi.py", "record", "--u", "pareto", "--kind", "repetition", "--qid", rate["id"], "--score", "1", "--tags", "dominance")
    assert "Rien à revoir" in run(projet, "suivi.py", "revoir").stdout       # réussie : prochaine échéance dans 1 jour
    b = run(projet, "suivi.py", "bilan").stdout
    assert "dominance" in b and "repetition=1" in b


def test_skills_apprentissage():
    seance = (PLUGIN / "docs" / "seance.md").read_text(encoding="utf-8")
    assert "journal/brouillons/" in seance and "AskUserQuestion" in seance
    for nom in APPRENTISSAGE:
        t = (PLUGIN / "skills" / nom / "SKILL.md").read_text(encoding="utf-8")
        assert "docs/seance.md" in t, nom
        assert "## Aide" in t
        for cmd in re.findall(r"\./suivi (\w[\w-]*)", t):
            assert cmd in COMMANDES_SUIVI, (nom, cmd)
    for f in (PLUGIN / "skills").glob("*/SKILL.md"):                 # toutes les skills : commandes ./suivi existantes
        for cmd in re.findall(r"\./suivi (\w[\w-]*)", f.read_text(encoding="utf-8")):
            assert cmd in COMMANDES_SUIVI, (f.parent.name, cmd)
    assert "corriges/" in (PLUGIN / "skills" / "td" / "SKILL.md").read_text(encoding="utf-8")
    assert (PLUGIN / "agents" / "exo-maker.md").exists() and (PLUGIN / "docs" / "formats" / "exercice.md").exists()


def test_installer_v3(projet: Path):
    for d in ("scripts/exercices", "journal/brouillons"):
        assert (projet / d).is_dir()
    assert "journal/brouillons/" in (projet / ".gitignore").read_text(encoding="utf-8")
