"""Tests V7 : Windows. Lanceur Python portable, programmes hors du PATH, scripts .cmd, BOM, ./doc environnement.

Les tests marqués « Windows » ne tournent que sous Windows ; les autres tournent partout.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import venv
from pathlib import Path

import pytest

from test_v0 import TOOLS, run

PLUGIN = TOOLS.parent
WINDOWS = sys.platform == "win32"
SH = shutil.which("sh") or shutil.which("bash")
sys.path.insert(0, str(TOOLS))
import commun  # noqa: E402


@pytest.fixture
def projet(tmp_path: Path) -> Path:
    root = tmp_path / "Mes cours é" / "optim"                 # espace et accent
    subprocess.run([sys.executable, str(TOOLS / "installer.py"), str(root), "--sans-venv", "--matiere", "Essai"],
                   check=True, capture_output=True)
    return root


# ----------------------------------------------------------------------------- lanceur
@pytest.mark.skipif(not SH, reason="pas de sh")
def test_lancer_trouve_python_et_lance_un_outil(tmp_path: Path):
    lancer = str(TOOLS / "lancer")
    r = subprocess.run([SH, lancer, "--python"], capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.strip() in ("python3", "py -3", "python"), r.stderr
    r = subprocess.run([SH, lancer, "aide.py", "--verifier"], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0 and "aide à jour" in r.stdout, r.stderr
    r = subprocess.run([SH, lancer, "inexistant.py"], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 2 and "outil inconnu" in r.stderr
    vide = tmp_path / "vide"                                   # aucun Python dans le PATH : message clair
    vide.mkdir()
    env = dict(os.environ, PATH=str(vide), REVISION_PYTHON="")
    r = subprocess.run([SH, lancer, "aide.py", "liste"], capture_output=True, text=True, encoding="utf-8", env=env)
    assert r.returncode != 0


def test_skills_sans_python3_en_dur():
    """Sous Windows, `python3` n'existe pas (ou c'est l'alias du Store) : les skills passent par tools/lancer."""
    for f in list((PLUGIN / "skills").rglob("SKILL.md")) + list((PLUGIN / "agents").glob("*.md")):
        t = f.read_text(encoding="utf-8")
        assert 'python3 "${CLAUDE_PLUGIN_ROOT}' not in t, f
        for outil in re.findall(r'tools/lancer" ([a-z_]+\.py)', t):
            assert (TOOLS / outil).exists(), (f, outil)
    assert "lancer" in (TOOLS / "lancer").read_text(encoding="utf-8")
    assert b"\r\n" not in (TOOLS / "lancer").read_bytes()       # script sh : fins de ligne LF


# ----------------------------------------------------------------------------- programmes hors du PATH
def test_programme_hors_path(tmp_path: Path, monkeypatch):
    pf = tmp_path / "Program Files"
    exe = pf / "LibreOffice" / "program" / "soffice.exe"
    exe.parent.mkdir(parents=True)
    exe.write_bytes(b"")
    monkeypatch.setenv("PATH", str(tmp_path / "rien"))
    monkeypatch.setenv("ProgramFiles", str(pf))
    monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path / "x86"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    monkeypatch.setattr(commun, "WINDOWS", True)
    assert commun.programme("soffice", "libreoffice") == str(exe)
    assert commun.programme("pandoc") is None
    monkeypatch.setattr(commun, "WINDOWS", False)               # sous Linux : le PATH seulement
    assert commun.programme("soffice") is None


# ----------------------------------------------------------------------------- fichiers venus de Windows
def test_bom_tolere(projet: Path):
    """Bloc-notes et PowerShell 5 écrivent un BOM : projet.json reste lisible."""
    f = projet / "projet.json"
    cfg = json.loads(f.read_text(encoding="utf-8"))
    cfg["examen"] = cfg.get("examen") or {}
    f.write_bytes(b"\xef\xbb\xbf" + json.dumps(cfg, ensure_ascii=False).encode("utf-8"))
    (projet / "domaine" / "etiquettes.txt").write_bytes("\ufeffdominance\nfront\n".encode("utf-8"))
    run(projet, "suivi.py", "etat", "--court")
    assert commun.Projet(projet).etiquettes() == {"dominance", "front"}


def test_systeme_change_au_reinstall(projet: Path):
    """Projet copié de Linux vers Windows (ou l'inverse) : relancer l'installateur met à jour le système."""
    f = projet / "projet.json"
    cfg = json.loads(f.read_text(encoding="utf-8"))
    autre = "linux" if cfg["systeme"] == "windows" else "windows"
    cfg["systeme"] = autre
    f.write_text(json.dumps(cfg), encoding="utf-8")
    r = run(projet, "doctool.py", "environnement", ok=False)
    assert "DIFFÉRENT" in r.stdout
    subprocess.run([sys.executable, str(TOOLS / "installer.py"), str(projet), "--sans-venv"], check=True, capture_output=True)
    assert json.loads(f.read_text(encoding="utf-8"))["systeme"] != autre


def test_gabarit_cmd(projet: Path):
    t = (projet / "doc.cmd").read_bytes().decode("utf-8")
    assert "\r\n" in t
    assert t.index("chcp 65001") < t.index('set "PLUGIN=')        # UTF-8 avant de lire un chemin accentué
    assert "venv absent" in t and "plugin introuvable" in t and "exit /b %CODE%" in t
    for nom in ("doc", "suivi", "verif", "pdf"):
        assert (projet / f"{nom}.cmd").exists()


# ----------------------------------------------------------------------------- Windows seulement
@pytest.mark.skipif(not WINDOWS, reason="Windows seulement")
def test_cmd_lance_les_outils(projet: Path):
    cmd = os.environ.get("ComSpec", "cmd.exe")
    r = subprocess.run([cmd, "/c", str(projet / "doc.cmd"), "list"], capture_output=True, cwd=projet)
    assert r.returncode == 2 and b"venv absent" in r.stderr
    # venv minimal ; les bibliothèques viennent du Python qui lance les tests (PYTHONPATH)
    venv.EnvBuilder(with_pip=False).create(projet / "venv")
    site = [p for p in sys.path if p.endswith("site-packages")]
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(site))
    r = subprocess.run([cmd, "/c", "chcp 850 >nul & .\\suivi.cmd etat --court & chcp"], capture_output=True, cwd=projet, env=env)
    sortie = r.stdout.decode("utf-8", errors="replace")
    assert "[revision] Essai" in sortie and "date d'examen non fixée" in sortie, sortie + r.stderr.decode("utf-8", "replace")
    assert re.search(r"850\s*$", r.stdout.decode("cp850", errors="replace").strip())   # page de codes rétablie
    r = subprocess.run([cmd, "/c", ".\\doc.cmd", "alias-inconnu"], capture_output=True, cwd=projet, env=env)
    assert r.returncode == 2


@pytest.mark.skipif(not WINDOWS, reason="Windows seulement")
def test_environnement_windows(projet: Path):
    r = run(projet, "doctool.py", "environnement", "--rapport", ok=False)
    for x in ("Git Bash", "Chemins longs", "Scripts .cmd (PowerShell", "Encodage de la sortie"):
        assert x in r.stdout, x
    assert "winget install" in r.stdout or "absent" not in r.stdout
    assert (projet / "journal" / "environnement.md").exists()


@pytest.mark.skipif(not (WINDOWS and SH), reason="Windows seulement")
def test_hook_session_start_sous_git_bash(projet: Path):
    commande = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]["SessionStart"][0]["hooks"][0]["command"]
    venv.EnvBuilder(with_pip=False).create(projet / "venv")
    site = [p for p in sys.path if p.endswith("site-packages")]
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(projet), PYTHONPATH=os.pathsep.join(site))
    r = subprocess.run([SH, "-c", commande], capture_output=True, text=True, encoding="utf-8", env=env)
    assert r.returncode == 0 and "[revision] Essai" in r.stdout, r.stderr
    env["CLAUDE_PROJECT_DIR"] = str(projet.parent)               # hors projet : rien, sans erreur
    r = subprocess.run([SH, "-c", commande], capture_output=True, text=True, encoding="utf-8", env=env)
    assert r.returncode == 0 and r.stdout == ""
