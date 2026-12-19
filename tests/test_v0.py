"""Tests V0 : installer, ./doc (classement, lecture, empreintes) et ./suivi, sur un projet temporaire.

Lancer avec un Python qui a pymupdf et pytest (par exemple le venv d'un projet d'essai) :
    essais/v0/venv/bin/python -m pytest tests -q
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pymupdf
import pytest

TOOLS = Path(__file__).resolve().parent.parent / "revision" / "tools"


def run(projet: Path, outil: str, *args, ok: bool = True) -> subprocess.CompletedProcess:
    env = dict(os.environ, REVISION_PROJET=str(projet), PYTHONUTF8="1")
    r = subprocess.run([sys.executable, str(TOOLS / outil), *args], cwd=projet, env=env,
                       capture_output=True, text=True, encoding="utf-8")
    if ok:
        assert r.returncode == 0, r.stderr + r.stdout
    return r


def pdf(path: Path, pages: list[str]) -> None:
    doc = pymupdf.open()
    for t in pages:
        doc.new_page().insert_text((72, 72), t)
    doc.save(path)


@pytest.fixture
def projet(tmp_path: Path) -> Path:
    root = tmp_path / "Mon projet é"                       # espace et accent dans le chemin
    subprocess.run([sys.executable, str(TOOLS / "installer.py"), str(root), "--sans-venv", "--matiere", "Essai"],
                   check=True, capture_output=True)
    pdf(root / "depot" / "3-Cours Pareto.pdf", ["Front de Pareto", "Crowding distance", ""])
    pdf(root / "depot" / "TD 1.pdf", ["Exercice 1 : dominance"])
    img = pymupdf.open()                                   # une page « scannée » : image, sans texte
    pg = img.new_page()
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 50, 50), False)
    pix.clear_with(200)
    pg.insert_image(pg.rect, pixmap=pix)
    img.save(root / "depot" / "scan.pdf")
    return root


def test_installer(projet: Path):
    for f in ("doc", "suivi", "doc.cmd", "suivi.cmd", "projet.json", ".claude/settings.json"):
        assert (projet / f).exists(), f
    deny = json.loads((projet / ".claude/settings.json").read_text(encoding="utf-8"))["permissions"]["deny"]
    assert "Edit(sources/cours/**)" in deny and "Edit(depot/originaux/**)" in deny
    assert all(r.startswith("Edit(") for r in deny)
    assert b"\r\n" in (projet / "doc.cmd").read_bytes()


def test_classer_et_lire(projet: Path):
    inv = run(projet, "doctool.py", "inventaire").stdout
    assert "cours" in inv and "td " in inv
    out = run(projet, "doctool.py", "classer", "depot/3-Cours Pareto.pdf", "--type", "cours").stdout
    assert "01 3-cours-pareto" in out
    run(projet, "doctool.py", "classer", "depot/TD 1.pdf", "--type", "td", "--alias", "td1", "--liee-a", "3-cours-pareto")
    reg = json.loads((projet / "sources/registre.json").read_text(encoding="utf-8"))
    assert [(e["id"], e["alias"]) for e in reg] == [("01", "3-cours-pareto"), ("15", "td1")]
    assert reg[0]["pages"] == 3 and len(reg[0]["sha256"]) == 64
    assert (projet / "depot/originaux/TD 1.pdf").exists() and not (projet / "depot/TD 1.pdf").exists()
    assert "3-cours-pareto p.2: Crowding distance" in run(projet, "doctool.py", "grep", "crowding", "-i").stdout
    assert "Front de Pareto" in run(projet, "doctool.py", "view", "01", "-p", "1").stdout
    png = run(projet, "doctool.py", "page", "td1", "1").stdout.strip()
    assert (projet / png).stat().st_size > 0
    assert "Tous les originaux sont intacts" in run(projet, "doctool.py", "empreintes").stdout
    assert "[surtout des images" not in out
    assert "[surtout des images" in run(projet, "doctool.py", "classer", "depot/scan.pdf", "--type", "notes").stdout


def test_refus(projet: Path):
    run(projet, "doctool.py", "classer", "depot/TD 1.pdf", "--type", "td")
    # même contenu déposé à nouveau
    shutil.copy(projet / "sources/td/TD 1.pdf", projet / "depot" / "copie.pdf")
    r = run(projet, "doctool.py", "classer", "depot/copie.pdf", "--type", "td", ok=False)
    assert r.returncode == 2 and "déjà au registre" in r.stderr
    # original modifié
    with open(projet / "sources/td/TD 1.pdf", "ab") as f:
        f.write(b"x")
    r = run(projet, "doctool.py", "empreintes", ok=False)
    assert r.returncode == 1 and "MODIFIÉ" in r.stdout
    # manuscrit : étape pas encore construite
    r = run(projet, "doctool.py", "classer", "depot/copie.pdf", "--type", "manuscrit", ok=False)
    assert r.returncode == 3


def test_suivi(projet: Path):
    run(projet, "doctool.py", "classer", "depot/3-Cours Pareto.pdf", "--type", "cours", "--alias", "pareto")
    (projet / "domaine/etiquettes.txt").write_text("pareto\ncrowding  # commentaire\n", encoding="utf-8")
    run(projet, "suivi.py", "examen", "2099-01-01")
    run(projet, "suivi.py", "set", "pareto", "fiche", "valide")
    assert run(projet, "suivi.py", "set", "pareto", "fiche", "faux", ok=False).returncode == 2
    run(projet, "suivi.py", "record", "--u", "pareto", "--kind", "qcm", "--score", "0", "--tags", "pareto", "--qid", "q1")
    assert run(projet, "suivi.py", "record", "--u", "pareto", "--kind", "qcm", "--score", "1",
               "--tags", "inconnue", ok=False).returncode == 2
    assert "q1" in run(projet, "suivi.py", "revoir").stdout
    run(projet, "suivi.py", "attente", "ajouter", "plan", "prévu en V4")
    court = run(projet, "suivi.py", "etat", "--court").stdout
    assert "fiches validées 1/1" in court and "1 étape(s) en attente" in court and "/revision:aide" in court
    assert run(projet, "suivi.py", "noter", "x", "A", "AC").stdout.strip() == "0.5"


def test_aide():
    r = subprocess.run([sys.executable, str(TOOLS / "aide.py"), "--verifier"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
