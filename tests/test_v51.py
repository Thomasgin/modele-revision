"""Tests V5.1 : modules de vérification créés à la demande (catalogue, création, contrôle) et figures des documents."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pymupdf
import pytest
from test_v0 import TOOLS, projet, run  # noqa: F401

PLUGIN = TOOLS.parent
matplotlib = pytest.importorskip("matplotlib")


def catalogue() -> list[dict]:
    return json.loads((PLUGIN / "domaines" / "catalogue.json").read_text(encoding="utf-8"))["modules"]


# ----------------------------------------------------------------------------- modules
def test_catalogue():
    fournis = {p.name for p in (PLUGIN / "domaines").iterdir() if (p / "domaine.json").exists()}
    assert fournis == {"calcul-sympy", "sources"}                       # quantique n'est pas fourni
    noms = [m["nom"] for m in catalogue()]
    assert len(noms) == len(set(noms)) and "quantique" in noms and "optimisation" in noms
    for m in catalogue():
        assert re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9]+)*", m["nom"]) and m["nom"] not in fournis
        assert m["pour"] and m["verification"] and m["lib"] and m["exemple"] and len(m["mots_cles"]) >= 5
        assert isinstance(m["dependances"], list)


def test_domaine_proposer_et_catalogue(projet):
    (projet / "sources" / "txt" / "04_graphes.txt").write_text(
        "Algorithme de Dijkstra : plus court chemin dans un graphe. Arbre couvrant de Kruskal. Graph, shortest path.",
        encoding="utf-8")
    r = run(projet, "suivi.py", "domaine", "proposer")
    lignes = [ln.split()[0] for ln in r.stdout.splitlines()[1:] if ln.strip()]
    assert lignes[0] == "graphes"
    r = run(projet, "suivi.py", "domaine", "catalogue")
    assert "calcul-sympy, sources" in r.stdout and "quantique" in r.stdout and "sql" in r.stdout


LIB = 'def double(x):\n    """Double de x."""\n    return 2 * x\n'
EXEMPLE = 'from optimisation import double\n\nassert double(3) == 3 + 3          # autre voie\nassert double(0) == 0              # cas limite\nprint("OK")\n'


def test_domaine_creation(projet):
    r = run(projet, "suivi.py", "domaine", "ajouter", "optimisation", "--sans-pip")
    assert "catalogue" in r.stdout and "NON installées" in r.stdout and "pulp" in r.stdout
    dom = projet / "domaine"
    cfg = json.loads((dom / "domaine.json").read_text(encoding="utf-8"))
    assert "optimisation" in cfg["modules"] and "pulp" in cfg["dependances"]
    assert cfg["crees"]["optimisation"]["statut"] == "a_construire" and cfg["crees"]["optimisation"]["catalogue"]
    assert json.loads((projet / "projet.json").read_text(encoding="utf-8"))["domaine"] == cfg["modules"]
    assert "module-optimisation" in run(projet, "suivi.py", "attente").stdout
    for f in ("conventions.md", "grille.md"):
        t = (dom / f).read_text(encoding="utf-8")
        assert "<!-- module:optimisation -->" in t and "À ÉCRIRE" in t
    # une seconde fois : rien de dupliqué
    run(projet, "suivi.py", "domaine", "ajouter", "optimisation", "--sans-pip")
    assert (dom / "grille.md").read_text(encoding="utf-8").count("module:optimisation") == 1

    # pas prêt : rien d'écrit
    r = run(projet, "suivi.py", "domaine", "pret", "optimisation", ok=False)
    assert r.returncode == 1 and "absent : domaine/lib/optimisation.py" in r.stdout and "pas encore écrite" in r.stdout
    (dom / "lib" / "optimisation.py").write_text(LIB, encoding="utf-8")
    (dom / "exemples" / "optimisation_exemple.py").write_text(EXEMPLE.replace("3 + 3", "7"), encoding="utf-8")
    for f in ("conventions.md", "grille.md"):
        p = dom / f
        p.write_text(p.read_text(encoding="utf-8").replace("À ÉCRIRE (module-maker)", "- Minimisation (cours p.1) *(à valider)*"),
                     encoding="utf-8")
    r = run(projet, "suivi.py", "domaine", "pret", "optimisation", ok=False)
    assert "optimisation_exemple.py échoue" in r.stdout                   # l'exemple doit passer
    (dom / "exemples" / "optimisation_exemple.py").write_text(EXEMPLE, encoding="utf-8")
    r = run(projet, "suivi.py", "domaine", "pret", "optimisation")
    assert "prêt" in r.stdout and "module-optimisation" not in run(projet, "suivi.py", "attente").stdout
    assert "créé, pret" in run(projet, "suivi.py", "domaine", "liste").stdout


def test_domaine_nom_libre_et_refus(projet):
    r = run(projet, "suivi.py", "domaine", "ajouter", "mecanique-fluides", "--dependances", "scipy", "--sans-pip")
    assert "nom libre" in r.stdout
    cfg = json.loads((projet / "domaine" / "domaine.json").read_text(encoding="utf-8"))
    assert cfg["crees"]["mecanique-fluides"] == {**cfg["crees"]["mecanique-fluides"], "catalogue": False, "dependances": ["scipy"]}
    assert "nom de module invalide" in run(projet, "suivi.py", "domaine", "ajouter", "Mon Module", ok=False).stderr
    assert "module fourni" in run(projet, "suivi.py", "domaine", "ajouter", "sources", ok=False).stderr
    assert "pas un module créé" in run(projet, "suivi.py", "domaine", "pret", "inconnu", ok=False).stderr
    r = run(projet, "installer.py", str(projet), "--sans-venv", "--domaine", "graphes", ok=False)
    assert "./suivi domaine ajouter graphes" in r.stderr


def test_skill_et_agent_v51():
    s = (PLUGIN / "skills" / "domaine" / "SKILL.md").read_text(encoding="utf-8")
    assert "revision:module-maker" in s and "## Aide" in s and "./suivi domaine pret" in s
    a = (PLUGIN / "agents" / "module-maker.md").read_text(encoding="utf-8")
    assert "name: module-maker" in a and "./suivi domaine pret NOM" in a and "figures.md" in a
    assert "/revision:domaine" in (PLUGIN / "skills" / "demarrer" / "SKILL.md").read_text(encoding="utf-8")
    for ag in ("redacteur-fiche", "correcteur", "exo-maker", "relecteur", "latexeur"):
        assert "figure" in (PLUGIN / "agents" / f"{ag}.md").read_text(encoding="utf-8").lower(), ag
    assert "graphicx" in (PLUGIN / "latex" / "preambule-revision.tex").read_text(encoding="utf-8")


# ----------------------------------------------------------------------------- figures
SCRIPT = '''import numpy as np
import networkx as nx
from figures import figure, enregistrer

f1 = np.linspace(0, 1, 11)
f2 = 1 - f1**2
assert f2[0] == 1 and abs(f2[-1]) < 1e-12
fig, ax = figure()
ax.plot(f1, f2, label="front")
enregistrer(fig, "fiches/figures/04_x_front.png", source="pareto p.1")

G = nx.path_graph(4)
assert nx.shortest_path_length(G, 0, 3) == 3
fig, ax = figure(4, 3)
nx.draw(G, {i: (i, 0) for i in G}, ax=ax, with_labels=True)
enregistrer(fig, "fiches/figures/04_x_graphe.png")
'''
DOC = "# Fiche\n\nLe front est concave.\n\n![Front de Pareto exact, concave](figures/04_x_front.png)\n\n![Chemin à 4 sommets](figures/04_x_graphe.png)\n"


def test_figures(projet):
    (projet / "scripts" / "figures" / "04_x.py").write_text(SCRIPT, encoding="utf-8")
    r = run(projet, "verif.py", "scripts/figures")
    assert "OK scripts/figures/04_x.py" in r.stdout
    md = projet / "fiches" / "04_x.md"
    md.write_text(DOC, encoding="utf-8")
    r = run(projet, "pdf.py", "figures", "fiches/04_x.md")
    assert "FIGURES : OK (2 figure(s))" in r.stdout and "← scripts/figures/04_x.py (d'après pareto p.1)" in r.stdout
    from PIL import Image
    Image.new("RGB", (20, 20), "white").save(projet / "fiches" / "figures" / "main.png")   # dessinée « à la main »
    md.write_text(DOC + "\n![](figures/04_x_front.png)\n\n![Faite à la main](figures/main.png)\n\n![Absente](figures/rien.png)\n",
                  encoding="utf-8")
    r = run(projet, "pdf.py", "figures", "fiches/04_x.md", ok=False)
    assert r.returncode == 1 and "légende vide" in r.stdout and "non marquée" in r.stdout and "introuvable" in r.stdout
    (projet / "scripts" / "figures" / "04_x.py").unlink()                                  # script disparu
    md.write_text(DOC, encoding="utf-8")
    assert "script scripts/figures/04_x.py introuvable" in run(projet, "pdf.py", "figures", "fiches/04_x.md", ok=False).stdout


def test_figure_schemdraw(projet):
    pytest.importorskip("schemdraw")
    (projet / "scripts" / "figures" / "05_circuit.py").write_text(
        "import schemdraw\nimport schemdraw.elements as elm\nfrom figures import enregistrer\n"
        "R1, R2 = 100, 200\nassert R1 + R2 == 300\n"
        "d = schemdraw.Drawing(show=False)\nd += elm.Resistor().label('R1')\nd += elm.Resistor().label('R2')\n"
        "enregistrer(d, 'corriges/figures/05_circuit.png')\n", encoding="utf-8")
    run(projet, "verif.py", "scripts/figures/05_circuit.py")
    (projet / "corriges" / "05_c.md").write_text("# C\n\n![Deux résistances en série](figures/05_circuit.png)\n",
                                                 encoding="utf-8")
    assert "FIGURES : OK" in run(projet, "pdf.py", "figures", "corriges/05_c.md").stdout


def test_fidelite_compte_les_figures(projet):
    (projet / "scripts" / "figures" / "04_x.py").write_text(SCRIPT, encoding="utf-8")
    run(projet, "verif.py", "scripts/figures")
    (projet / "fiches" / "04_x.md").write_text(DOC, encoding="utf-8")

    def faire(images: int, nom: str):
        d = pymupdf.open()
        pg = d.new_page()
        pg.insert_text((72, 72), "Fiche")
        pg.insert_text((72, 100), "Le front est concave.")
        pg.insert_text((72, 120), "Front de Pareto exact, concave. Chemin à 4 sommets.")
        for k in range(images):
            pg.insert_image(pymupdf.Rect(72, 150 + 160 * k, 272, 300 + 160 * k),
                            filename=str(projet / "fiches" / "figures" / ["04_x_front.png", "04_x_graphe.png"][k]))
        d.save(projet / nom)

    faire(2, "complet.pdf")
    r = run(projet, "pdf.py", "fidelite", "fiches/04_x.md", "complet.pdf")
    assert "figures : 2/2" in r.stdout and "FIDÉLITÉ : OK" in r.stdout
    faire(1, "manque.pdf")
    r = run(projet, "pdf.py", "fidelite", "fiches/04_x.md", "manque.pdf", ok=False)
    assert "1 figure(s) du .md absente(s) du PDF" in r.stdout


def test_pdf_apercu_liste_et_titre_empile(projet):
    md = projet / "fiches" / "06_y.md"
    md.write_text("# Minimiser x₁² + x₂²\n\nUne phrase assez longue pour le contrôle des mots.\n", encoding="utf-8")
    d = pymupdf.open()
    for k in range(3):
        pg = d.new_page()
        pg.insert_text((72, 72), "Minimiser x21 + x22" if k == 0 else f"page {k + 1}")   # x₁² extrait « x21 »
        pg.insert_text((72, 100), "Une phrase assez longue pour le contrôle des mots.")
    d.save(projet / "y.pdf")
    assert "FIDÉLITÉ : OK" in run(projet, "pdf.py", "fidelite", "fiches/06_y.md", "y.pdf").stdout
    r = run(projet, "pdf.py", "apercu", "y.pdf", "1,3", "-r", "20")
    assert r.stdout.split() == ["journal/apercus/y_p1.png", "journal/apercus/y_p3.png"]
