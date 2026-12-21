"""Tests V1 : complétude, maj, domaines, fusion des permissions, CLAUDE.md, nouveau_projet, .docx."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from test_v0 import TOOLS, pdf, projet, run  # noqa: F401  (fixture réutilisée)

sys.path.insert(0, str(TOOLS))
from commun import programme  # noqa: E402  (trouve aussi LibreOffice hors du PATH, Windows)

RACINE = TOOLS.parent.parent


def classer_tout(p: Path):
    run(p, "doctool.py", "classer", "depot/3-Cours Pareto.pdf", "--type", "cours", "--alias", "pareto")
    run(p, "doctool.py", "classer", "depot/TD 1.pdf", "--type", "td", "--alias", "td1")


def test_completude(projet: Path):
    r = run(projet, "doctool.py", "completude", ok=False)
    assert r.returncode == 1 and "pas encore classé" in r.stdout
    classer_tout(projet)
    (projet / "depot" / "scan.pdf").unlink()
    r = run(projet, "doctool.py", "completude", ok=False)
    assert r.returncode == 1 and "td sans source liée" in r.stdout
    run(projet, "doctool.py", "maj", "td1", "--liee-a", "pareto")
    pdf(projet / "depot" / "exam.pdf", ["Examen 1h30"])
    run(projet, "doctool.py", "classer", "depot/exam.pdf", "--type", "annale", "--alias", "exam")
    r = run(projet, "doctool.py", "completude", ok=False)
    assert "annale sans date" in r.stdout
    run(projet, "doctool.py", "maj", "exam", "--date", "2025-2026")
    r = run(projet, "doctool.py", "completude")
    assert "Sources complètes" in r.stdout
    run(projet, "doctool.py", "maj", "td1", "--liee-a", "inconnu", ok=False)
    # un fichier glissé dans sources/ à la main est signalé
    shutil.copy(projet / "sources/cours/3-Cours Pareto.pdf", projet / "sources/cours/intrus.pdf")
    assert "absent du registre" in run(projet, "doctool.py", "completude", ok=False).stdout


def test_domaines_et_permissions(projet: Path):
    s = projet / ".claude/settings.json"
    s.write_text(json.dumps({"permissions": {"allow": ["Bash(ls)"], "deny": ["Edit(x)"]}, "model": "opus"}), encoding="utf-8")
    subprocess.run([sys.executable, str(TOOLS / "installer.py"), str(projet), "--sans-venv",
                    "--domaine", "sources,calcul-sympy"], check=True, capture_output=True)
    cfg = json.loads(s.read_text(encoding="utf-8"))
    assert cfg["model"] == "opus" and cfg["permissions"]["allow"] == ["Bash(ls)"]
    assert "Edit(x)" in cfg["permissions"]["deny"] and "Edit(sources/cours/**)" in cfg["permissions"]["deny"]
    dom = json.loads((projet / "domaine/domaine.json").read_text(encoding="utf-8"))
    assert dom["modules"] == ["sources", "calcul-sympy"] and "sympy" in dom["dependances"]
    assert (projet / "domaine/lib/verif.py").exists()
    conv = (projet / "domaine/conventions.md").read_text(encoding="utf-8")
    assert "<!-- module:sources -->" in conv and "<!-- module:calcul-sympy -->" in conv
    assert json.loads((projet / "projet.json").read_text(encoding="utf-8"))["domaine"] == ["sources", "calcul-sympy"]
    # relance : rien n'est dupliqué
    subprocess.run([sys.executable, str(TOOLS / "installer.py"), str(projet), "--sans-venv",
                    "--domaine", "sources"], check=True, capture_output=True)
    assert (projet / "domaine/conventions.md").read_text(encoding="utf-8").count("<!-- module:sources -->") == 1
    r = subprocess.run([sys.executable, str(TOOLS / "installer.py"), str(projet), "--sans-venv", "--domaine", "inconnu"],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "inconnu" in r.stderr


def test_claude_md(projet: Path):
    classer_tout(projet)
    run(projet, "claude_md.py")
    f = projet / "CLAUDE.md"
    t = f.read_text(encoding="utf-8")
    assert "# Essai" in t and "`pareto`" in t and "{{" not in t
    f.write_text(t.replace("- (aucune pour l'instant)", "- Toujours minimiser."), encoding="utf-8")
    pdf(projet / "depot" / "exam.pdf", ["Examen"])
    run(projet, "doctool.py", "classer", "depot/exam.pdf", "--type", "annale", "--alias", "exam")
    run(projet, "claude_md.py")
    t = f.read_text(encoding="utf-8")
    assert "- Toujours minimiser." in t and "`exam`" in t


def test_nouveau_projet(tmp_path: Path):
    docs = tmp_path / "docs"
    (docs / "cours").mkdir(parents=True)
    pdf(docs / "cours" / "c1.pdf", ["Cours"])
    dest = tmp_path / "Projet é"
    r = subprocess.run([sys.executable, str(RACINE / "nouveau_projet.py"), str(dest), "--depuis", str(docs), "--sans-plugin"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert (dest / "depot/cours/c1.pdf").exists() and (docs / "cours/c1.pdf").exists()
    r = subprocess.run([sys.executable, str(RACINE / "nouveau_projet.py"), str(docs / "x"), "--depuis", str(docs), "--sans-plugin"],
                       capture_output=True, text=True)
    assert r.returncode != 0


@pytest.mark.skipif(not programme("soffice", "libreoffice"), reason="LibreOffice absent")
def test_docx(projet: Path):
    docx = pytest.importorskip("docx")
    d = docx.Document()
    d.add_paragraph("Consignes de l'oral : quinze minutes")
    d.save(projet / "depot" / "consignes.docx")
    run(projet, "doctool.py", "classer", "depot/consignes.docx", "--type", "consignes", "--alias", "oral")
    assert "quinze minutes" in run(projet, "doctool.py", "view", "oral").stdout
    assert (projet / "sources/convertis/70_oral.pdf").exists()


def test_sous_dossier_depot_vide(projet: Path):
    (projet / "depot/td").mkdir()
    pdf(projet / "depot/td/td2.pdf", ["TD 2"])
    run(projet, "doctool.py", "classer", "depot/td/td2.pdf", "--type", "td", "--alias", "td2")
    assert not (projet / "depot/td").exists() and (projet / "depot").exists()
