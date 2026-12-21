"""Tests V2 : ./verif, ./pdf (compilation, fidélité), agents bien formés, CLAUDE.md liste les agents."""
from __future__ import annotations

import json

import re
from pathlib import Path

import pytest

from test_v0 import TOOLS, pdf, projet, run  # noqa: F401

import sys  # noqa: E402
sys.path.insert(0, str(TOOLS))
from commun import programme  # noqa: E402

PLUGIN = TOOLS.parent


def test_verif(projet: Path):
    d = projet / "scripts" / "15_td1"
    d.mkdir(parents=True)
    (d / "ex1.py").write_text("x = 2 + 2\nassert x == 4\nprint('ok')\n", encoding="utf-8")
    assert "OK scripts/15_td1/ex1.py (1 contrôle" in run(projet, "verif.py", "scripts/15_td1").stdout
    (d / "ex2.py").write_text("print('rien')\n", encoding="utf-8")
    r = run(projet, "verif.py", "scripts/15_td1", ok=False)
    assert r.returncode == 1 and "SANS ASSERT scripts/15_td1/ex2.py" in r.stdout
    (d / "ex2.py").write_text("assert 1 == 2, 'faux'\n", encoding="utf-8")
    r = run(projet, "verif.py", "scripts/15_td1", ok=False)
    assert "ÉCHEC scripts/15_td1/ex2.py" in r.stdout and "faux" in r.stdout
    (d / "ex2.py").unlink()
    # les scripts du relecteur sont à part ; domaine/lib est importable
    (projet / "domaine" / "lib").mkdir(parents=True, exist_ok=True)
    (projet / "domaine" / "lib" / "outil.py").write_text("def deux():\n    return 2\n", encoding="utf-8")
    (d / "rev_corrige_1.py").write_text("from outil import deux\nassert deux() == 2\n", encoding="utf-8")
    assert "rev_corrige_1" not in run(projet, "verif.py").stdout
    assert "OK scripts/15_td1/rev_corrige_1.py" in run(projet, "verif.py", "--rev").stdout


MD = """# 04 — Dominance de Pareto
> Source : `moea` (p.1-5)

## 1. En bref
Une solution domine une autre si elle est au moins aussi bonne partout (`moea p.4`).

## 2. Calcul
```
f(x) = (x − 2)² + 1      (forme canonique)
f(2) = 1                 (minimum)
```
Il y a 3 objectifs et 0,5 point par question.

<details><summary>Q1. Qu'est-ce que le front de Pareto ?</summary>

L'ensemble des images des solutions non dominées (`moea p.5`).
</details>
"""

TEX = r"""\documentclass[11pt]{article}
\input{preambule-revision}
\begin{document}
\section*{04 — Dominance de Pareto}
Source : \texttt{moea} (p.1-5)
\section*{1. En bref}
\begin{enbref}Une solution domine une autre si elle est au moins aussi bonne partout \source{moea p.4}.\end{enbref}
\section*{2. Calcul}
\begin{align*}
f(x) &= (x - 2)^2 + 1 && \text{(forme canonique)}\\
f(2) &= 1 && \text{(minimum)}
\end{align*}
Il y a 3 objectifs et 0,5 point par question.
\begin{reponse}{Q1. Qu'est-ce que le front de Pareto ?}
L'ensemble des images des solutions non dominées \source{moea p.5}.
\end{reponse}
\end{document}
"""


@pytest.mark.skipif(not programme("lualatex"), reason="LaTeX absent")
def test_pdf_compiler_et_fidelite(projet: Path):
    (projet / "fiches").mkdir(exist_ok=True)
    md = projet / "fiches" / "04_moea.md"
    md.write_text(MD, encoding="utf-8")
    tex = projet / "latex" / "fiches" / "04_moea.tex"
    tex.parent.mkdir(parents=True, exist_ok=True)
    tex.write_text(TEX, encoding="utf-8")
    r = run(projet, "pdf.py", "compiler", "latex/fiches/04_moea.tex")
    assert "OK latex/fiches/04_moea.pdf (1 page" in r.stdout
    assert not (projet / "latex/fiches/04_moea.aux").exists()
    r = run(projet, "pdf.py", "fidelite", "fiches/04_moea.md", "latex/fiches/04_moea.pdf")
    assert "FIDÉLITÉ : OK" in r.stdout, r.stdout
    # un PDF qui oublie un passage, une référence et un nombre est refusé
    tex.write_text(TEX.replace(r"Il y a 3 objectifs et 0,5 point par question.", "")
                   .replace(r" \source{moea p.5}", ""), encoding="utf-8")
    run(projet, "pdf.py", "compiler", "latex/fiches/04_moea.tex")
    r = run(projet, "pdf.py", "fidelite", "fiches/04_moea.md", "latex/fiches/04_moea.pdf", ok=False)
    assert r.returncode == 1 and "moea p.5" in r.stdout and "0,5" in r.stdout and "À CORRIGER" in r.stdout
    assert "04_moea_p1.png" in run(projet, "pdf.py", "apercu", "latex/fiches/04_moea.pdf").stdout
    assert "PDF à jour" in run(projet, "pdf.py", "etat").stdout


def entete(f: Path) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n", f.read_text(encoding="utf-8"), re.S)
    assert m, f"{f.name} : en-tête absent"
    return dict(ln.split(":", 1) for ln in m.group(1).splitlines() if ":" in ln)


def test_agents_bien_formes():
    noms = set()
    for f in sorted((PLUGIN / "agents").glob("*.md")):
        h = {k.strip(): v.strip() for k, v in entete(f).items()}
        assert h["name"] == f.stem
        assert h["model"] in {"opus", "sonnet"} and h["effort"] in {"medium", "high"}
        assert len(h["description"]) > 80
        texte = f.read_text(encoding="utf-8")
        assert "methode.md" in texte or f.stem == "latexeur"
        noms.add(f.stem)
    assert {"auditeur", "correcteur", "relecteur", "redacteur-fiche", "qcm-maker", "latexeur"} <= noms
    # chaque agent cité par une skill existe
    commandes = set(json.loads((PLUGIN / "docs" / "aide" / "commandes.json").read_text(encoding="utf-8"))["commandes"])
    for s in (PLUGIN / "skills").glob("*/SKILL.md"):
        for a in re.findall(r"revision:([a-z-]+)`", s.read_text(encoding="utf-8")):
            if a in commandes:                         # une commande (skill), pas un agent
                continue
            assert a in noms, f"{s.parent.name} cite l'agent inconnu {a}"


def test_claude_md_agents(projet: Path):
    run(projet, "claude_md.py")
    t = (projet / "CLAUDE.md").read_text(encoding="utf-8")
    assert "`revision:relecteur` | opus / high" in t and "`revision:correcteur` | sonnet / high" in t
    for w in ("verif", "pdf"):
        assert (projet / w).exists() and (projet / f"{w}.cmd").exists()


def test_claude_md_migration_outils(projet: Path):
    run(projet, "claude_md.py")
    f = projet / "CLAUDE.md"
    ancien = f.read_text(encoding="utf-8").replace("<!-- auto:outils -->\n", "").replace("<!-- /auto:outils -->\n", "")
    f.write_text(ancien, encoding="utf-8")
    run(projet, "claude_md.py")
    t = f.read_text(encoding="utf-8")
    assert t.count("<!-- auto:outils -->") == 1 and "`./verif`" in t and t.count("## Outils") == 1
