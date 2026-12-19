"""Tests V5 : diaporama (.md → .pptx, contrôle, fidélité), questions du jury, temps de parole, planning de l'oral."""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

import pytest
from test_v0 import TOOLS, pdf, projet, run  # noqa: F401
from test_v4 import ecrire

PLUGIN = TOOLS.parent
pptx = pytest.importorskip("pptx")

DIAPO = """---
titre: Le front de Pareto en 5 minutes
sous_titre: Essai · Optimisation
auteurs: A & B
duree_min: 5
annexes: oui
references: oui
---

## 1. Le problème
<!-- duree=1:30 orateur=A consigne=1 -->
- Plusieurs objectifs **contradictoires**
- Pas de solution unique
- On cherche des compromis

> Quand deux objectifs s'opposent, aucune solution n'est la meilleure partout (pareto p.1).
> Transition : « Comment comparer deux solutions ? »

## 2. La dominance
<!-- duree=2:00 orateur=B -->
- x domine y : aussi bon partout
  - et strictement meilleur sur un objectif
- Front = solutions non dominées
![Front de Pareto](figures/front.png)

> La dominance est un ordre partiel (pareto p.1).

## 3. Références
<!-- duree=0:30 orateur=A -->
- Cours « Pareto », p. 1

> Une seule source : le cours.

## A1. Annexe · Calcul du front
<!-- annexe orateur=B -->
- Tri par le premier objectif

> Si le jury demande la complexité : O(n log n) en dimension 2.
"""

QJ = {"oral": "consignes", "questions": [
    {"id": "oral-q01", "type": t, "difficulte": 2, "tags": ["dominance"], "diapositive": 2,
     "question": f"Question {t} ?", "attendus": [{"point": "a", "poids": 1, "ref": "pareto p.1"},
                                                 {"point": "b", "poids": 1, "ref": "pareto p.1"}],
     "reponse": "Réponse modèle.", "relances": ["Et alors ?"]} for t in ["comprehension"]]}


def preparer(p: Path):
    from PIL import Image
    pdf(p / "depot" / "consignes.pdf", ["Oral : 5 min, critères : rigueur, clarté"])
    run(p, "doctool.py", "classer", "depot/3-Cours Pareto.pdf", "--type", "cours", "--alias", "pareto")
    run(p, "doctool.py", "classer", "depot/consignes.pdf", "--type", "consignes", "--alias", "consignes")
    (p / "domaine" / "etiquettes.txt").write_text("# test\ndominance\nfront\n", encoding="utf-8")
    (p / "oral" / "figures").mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (400, 300), "white").save(p / "oral" / "figures" / "front.png")
    (p / "oral" / "diaporama.md").write_text(DIAPO, encoding="utf-8")


def test_diaporama_controle_construction_fidelite(projet):
    preparer(projet)
    r = run(projet, "pdf.py", "diaporama", "controler", "oral/diaporama.md")
    assert "VALIDE" in r.stdout and "3 diapositive(s) + 1 annexe(s), 4:00 / 5:00" in r.stdout
    assert "A 2:00" in r.stdout and "B 2:00" in r.stdout
    assert "mots/min" not in r.stdout
    dense = DIAPO.replace("> Une seule source : le cours.", "> " + "mot " * 90)
    (projet / "oral" / "diaporama.md").write_text(dense, encoding="utf-8")
    r = run(projet, "pdf.py", "diaporama", "controler", "oral/diaporama.md")
    assert "diapo 3 (l." in r.stdout and "mots/min pour 0:30" in r.stdout and "VALIDE" in r.stdout
    (projet / "oral" / "diaporama.md").write_text(DIAPO, encoding="utf-8")
    r = run(projet, "pdf.py", "diaporama", "construire", "oral/diaporama.md")
    f = projet / "oral" / "diaporama.pptx"
    assert f.exists() and "5 diapositives" in r.stdout
    prs = pptx.Presentation(str(f))
    s = list(prs.slides)
    assert s[0].shapes.title.text == "Le front de Pareto en 5 minutes"
    assert s[4].shapes.title.text.startswith("Annexe")
    assert s[2].notes_slide.notes_text_frame.text.startswith("[B · 2:00] La dominance")
    assert sum(sh.shape_type == 13 for sh in s[2].shapes) == 1
    assert "FIDÈLE" in run(projet, "pdf.py", "fidelite", "oral/diaporama.md", "oral/diaporama.pptx").stdout

    # le .pptx retouché à la main : la fidélité le voit
    s[1].placeholders[1].text_frame.paragraphs[0].runs[0].text = "Plusieurs objectifs alignés"
    prs.save(str(f))
    r = run(projet, "pdf.py", "fidelite", "oral/diaporama.md", "oral/diaporama.pptx", ok=False)
    assert r.returncode == 1 and "diapo 1: points différents" in r.stdout

    # .md modifié après génération : .pptx périmé
    run(projet, "pdf.py", "diaporama", "construire", "oral/diaporama.md")
    md = projet / "oral" / "diaporama.md"
    md.write_text(DIAPO.replace("Pas de solution unique", "Aucune solution unique"), encoding="utf-8")
    r = run(projet, "pdf.py", "fidelite", "oral/diaporama.md", "oral/diaporama.pptx", ok=False)
    assert r.returncode == 1 and "plus ancien" in r.stdout


@pytest.mark.parametrize("remplacer, attendu", [
    ("<!-- duree=2:00 orateur=B -->", "duree=M:SS manquante"),
    ("![Front de Pareto](figures/front.png)", "figure introuvable"),
    ("> La dominance est un ordre partiel (pareto p.1).", "notes de l'orateur"),
    ("## 3. Références", "numéro attendu 3"),
    ("duree=1:30", "temps : "),
    ("(pareto p.1).\n> Transition", "alias inconnu"),
    ("annexes: oui\n", "annexe sans « annexes: oui »"),
    ("references: oui\n", "références sans « references: oui »"),
])
def test_diaporama_refuse(projet, remplacer, attendu):
    preparer(projet)
    nouveau = {"<!-- duree=2:00 orateur=B -->": "<!-- orateur=B -->",
               "![Front de Pareto](figures/front.png)": "![Front](figures/absent.png)",
               "> La dominance est un ordre partiel (pareto p.1).": "",
               "## 3. Références": "## 4. Références",
               "duree=1:30": "duree=4:30",
               "(pareto p.1).\n> Transition": "(inconnu p.3).\n> Transition",
               "annexes: oui\n": "", "references: oui\n": ""}[remplacer]
    (projet / "oral" / "diaporama.md").write_text(DIAPO.replace(remplacer, nouveau), encoding="utf-8")
    r = run(projet, "pdf.py", "diaporama", "controler", "oral/diaporama.md", ok=False)
    assert r.returncode == 1 and attendu in r.stdout, r.stdout
    r = run(projet, "pdf.py", "diaporama", "construire", "oral/diaporama.md", ok=False)
    assert r.returncode != 0


def test_questions_jury_et_temps(projet):
    preparer(projet)
    ecrire(projet, "oral/questions.json", QJ)
    r = run(projet, "suivi.py", "valider", "oral/questions.json")
    assert "1 questions du jury" in r.stdout and "types absents" in r.stdout
    mauvais = json.loads(json.dumps(QJ))
    mauvais["questions"][0].update(type="question", relances=[], tags=["inconnue"])
    ecrire(projet, "oral/mauvais.json", mauvais)
    r = run(projet, "suivi.py", "valider", "oral/mauvais.json", ok=False)
    assert "type 'question'" in r.stdout and "1 à 3 relances" in r.stdout and "inconnue" in r.stdout + r.stderr
    t = json.loads(run(projet, "suivi.py", "tirer", "--banque", "oral", "--n", "3").stdout)
    assert t[0]["id"] == "oral-q01" and t[0]["u"] == "consignes" and t[0]["deja_vue"] is False
    run(projet, "suivi.py", "record", "--u", "consignes", "--kind", "oral", "--score", "0.5", "--tags", "dominance",
        "--qid", "oral-q01", "--q", "dominance")
    assert json.loads(run(projet, "suivi.py", "tirer", "--banque", "oral").stdout)[0]["historique"] == [0.5]

    copie = projet / "journal" / "oraux" / "essai.md"
    copie.parent.mkdir(parents=True, exist_ok=True)
    copie.write_text("# Répétition\n\n### Diapo 1\n" + "mot " * 195 + "\n### Diapo 2\n" + "mot " * 400
                     + "\n## Questions\nceci ne compte pas " * 50, encoding="utf-8")
    r = run(projet, "suivi.py", "oral", "temps", "journal/oraux/essai.md")
    assert "diapo   1 :  195 mots ≈  1:30 (prévu 1:30)" in r.stdout
    assert "trop long" in r.stdout and "non présentée" in r.stdout
    assert "Total ≈ 4:35 pour 5:00" in r.stdout


def test_plan_oral(projet):
    preparer(projet)
    cfg = json.loads((projet / "projet.json").read_text(encoding="utf-8"))
    cfg["examen"] = {"date": (date.today() + timedelta(days=30)).isoformat(),
                     "epreuves": [{"type": "oral", "duree_min": 15, "questions_min": 10, "formats": ["oral"],
                                   "consignes": "consignes"}]}
    cfg["temps_disponible"] = {"heures_par_semaine": 6}
    (projet / "projet.json").write_text(json.dumps(cfg), encoding="utf-8")
    run(projet, "suivi.py", "plan", "proposer")
    actions = [t["action"] for s in json.loads((projet / "journal" / "plan.json").read_text(encoding="utf-8"))["semaines"]
               for t in s["taches"]]
    assert [a for a in actions if a != "/revision:repetition"][0] == "/revision:oral-prep"
    assert actions.count("/revision:oral") == 2 and "/revision:oral questions" in actions
    assert "/revision:annale blanc" not in actions                 # oral seul : pas d'examen blanc écrit
    assert actions.index("/revision:oral questions") < len(actions) - 2
    r = run(projet, "suivi.py", "plan", "fait", "/revision:oral")
    assert "/revision:oral\n" in r.stdout + "\n" and "oral-prep" not in r.stdout
    # oral avant l'écrit : ses répétitions sont placées avant sa propre date
    d_oral = (date.today() + timedelta(days=16)).isoformat()
    cfg["examen"]["epreuves"] = [{"type": "écrit", "duree_min": 90, "formats": ["qcm"]},
                                 dict(cfg["examen"]["epreuves"][0], date=d_oral)]
    (projet / "projet.json").write_text(json.dumps(cfg), encoding="utf-8")
    run(projet, "suivi.py", "plan", "proposer", "--remplacer")
    plan = json.loads((projet / "journal" / "plan.json").read_text(encoding="utf-8"))
    for s in plan["semaines"]:
        for t in s["taches"]:
            if t["action"].startswith("/revision:oral"):
                assert s["debut"] < d_oral and t["avant"] == d_oral
    assert plan["semaines"][-1]["taches"][-1]["action"] == "/revision:annale blanc"
    # préparation prête : plus de tâche oral-prep
    run(projet, "suivi.py", "set", "consignes", "preparation", "pret")
    run(projet, "suivi.py", "plan", "proposer", "--remplacer")
    actions = [t["action"] for s in json.loads((projet / "journal" / "plan.json").read_text(encoding="utf-8"))["semaines"]
               for t in s["taches"]]
    assert "/revision:oral-prep" not in actions


def test_skills_et_agents_v5():
    for nom in ("oral-prep", "oral"):
        t = (PLUGIN / "skills" / nom / "SKILL.md").read_text(encoding="utf-8")
        assert "## Aide" in t
    prep = (PLUGIN / "skills" / "oral-prep" / "SKILL.md").read_text(encoding="utf-8")
    assert "./pdf fidelite oral/diaporama.md oral/diaporama.pptx" in prep and "jamais" in prep
    oral = (PLUGIN / "skills" / "oral" / "SKILL.md").read_text(encoding="utf-8")
    assert "./suivi oral temps" in oral and "--kind oral" in oral
    agent = (PLUGIN / "agents" / "oral-maker.md").read_text(encoding="utf-8")
    assert "methode.md" in agent and "./pdf diaporama controler" in agent
    assert "## Mode `oral`" in (PLUGIN / "agents" / "relecteur.md").read_text(encoding="utf-8")
    for f in ("oral", "diaporama"):
        assert (PLUGIN / "docs" / "formats" / f"{f}.md").exists()
    assert "prévue en V5" not in (PLUGIN / "docs" / "aide" / "oral.md").read_text(encoding="utf-8")


def test_diaporama_modele(projet):
    """Design demandé par l'utilisateur : son modèle .pptx est repris (format, diapositives du modèle retirées)."""
    from pptx import Presentation
    from pptx.util import Inches
    preparer(projet)
    m = Presentation()                                   # 4:3, avec une diapositive qui ne doit pas rester
    m.slides.add_slide(m.slide_layouts[0]).shapes.title.text = "Diapositive du modèle"
    m.save(str(projet / "oral" / "theme.pptx"))
    md = projet / "oral" / "diaporama.md"
    md.write_text(DIAPO.replace("duree_min: 5\n", "duree_min: 5\nmodele: absent.pptx\n"), encoding="utf-8")
    r = run(projet, "pdf.py", "diaporama", "controler", "oral/diaporama.md", ok=False)
    assert r.returncode == 1 and "modèle 'absent.pptx' introuvable" in r.stdout
    md.write_text(DIAPO.replace("duree_min: 5\n", "duree_min: 5\nmodele: theme.pptx\n"), encoding="utf-8")
    run(projet, "pdf.py", "diaporama", "construire", "oral/diaporama.md")
    p = Presentation(str(projet / "oral" / "diaporama.pptx"))
    assert len(p.slides) == 5 and p.slide_width == Inches(10)
    assert all(sl.shapes.title.text != "Diapositive du modèle" for sl in p.slides)
    r = run(projet, "pdf.py", "fidelite", "oral/diaporama.md", "oral/diaporama.pptx")
    assert "FIDÈLE" in r.stdout
