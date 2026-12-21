#!/usr/bin/env python3
"""doctool — les sources du projet : classement, registre, lecture page par page. Utiliser via ./doc.

Classement (depot/ → sources/)
  ./doc inventaire                    fichiers de depot/ pas encore classés, avec un type proposé
  ./doc classer FICHIER --type T [--alias A] [--titre "…"] [--liee-a ALIAS]
                                      copie l'original dans sources/<type>/ (jamais d'écrasement), l'archive
                                      dans depot/originaux/, l'inscrit au registre (id, sha256) et l'extrait
                                      types : cours td tp annale corrige consignes article notes manuscrit
                                      .docx/.pptx/.odt… : convertis en PDF par LibreOffice (sources/convertis/)
  ./doc maj ALIAS [--titre "…"] [--liee-a ALIAS] [--date AAAA-AAAA]
                                      corrige une entrée du registre (lien TD → cours, date d'une annale…)
  ./doc completude                    tout est-il classé, extrait, lié et daté ? (code 1 s'il manque quelque chose)
  ./doc empreintes                    recontrôle le sha256 de chaque original (modifié / absent)

Lecture
  ./doc list                          registre (id, alias, type, pages, fichier)
  ./doc extract [ALIAS|tout]          texte → sources/txt/<NN_alias>.txt ("=== page N ===" par page)
  ./doc view ALIAS [-p 3-7]           texte des pages demandées (toutes par défaut)
  ./doc grep MOTIF [-i] [--u a,b]     recherche (regex) dans les textes extraits → alias p.N: ligne
  ./doc page ALIAS N|3-7|tout [-r 110]     rendu PNG → sources/pages/<NN_alias>_pN.png, à ouvrir avec Read
                                      (figures, schémas, formules, diapositives qui sont des images)
  ./doc toc ALIAS                     première ligne de chaque page

Environnement
  ./doc environnement [--rapport]     Python, bibliothèques, programmes facultatifs (LaTeX, LibreOffice…)

Référence à une source : `alias p.N`. Le texte extrait abîme souvent les formules et les figures :
elles se lisent toujours sur le rendu PNG de la page (./doc page).
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import TYPES, WINDOWS, Projet, die, ecrire_texte, lire_texte, programme, sha256, slug  # noqa: E402

MARK = re.compile(r"^=== page (\d+) ===$", re.M)
EXT_LISIBLES = {".pdf"}
EXT_BUREAU = {".docx", ".doc", ".odt", ".pptx", ".ppt", ".odp", ".rtf"}   # convertis en PDF (LibreOffice)
EXT_IMAGES = {".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff"}         # numérisation (V8)
SEUIL_TEXTE = 30                            # en dessous : page considérée « surtout image »


def pymupdf():
    try:
        import pymupdf as m  # type: ignore
    except ImportError:
        die("PyMuPDF manquant dans le venv du projet (pip install pymupdf) — voir ./doc environnement")
    return m


def nom(e: dict) -> str:
    return f"{e['id']}_{e['alias']}"


# ----------------------------------------------------------------------------- lecture
def soffice() -> str | None:
    return programme("soffice", "libreoffice")


def pdf_de(P: Projet, e: dict) -> Path | None:
    """PDF à lire pour une source : l'original, ou sa conversion (sources/convertis/NN_alias.pdf). None si impossible."""
    src = P.chemin(e)
    ext = src.suffix.lower()
    if ext in EXT_LISIBLES:
        return src
    if ext not in EXT_BUREAU:
        return None
    out = P.sources / "convertis" / f"{nom(e)}.pdf"
    if out.exists():
        return out
    so = soffice()
    if not so:
        return None
    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as prof:
        # profil LibreOffice à part : la conversion marche même si LibreOffice est déjà ouvert (Windows surtout)
        r = subprocess.run([so, "-env:UserInstallation=" + Path(prof).as_uri(), "--headless", "--convert-to", "pdf",
                            "--outdir", tmp, str(src)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)   # Windows : messages en cp1252
        produit = Path(tmp) / f"{src.stem}.pdf"
        if r.returncode != 0 or not produit.exists():
            print(f"-- {e['alias']}: conversion LibreOffice échouée ({r.stderr.strip()[:200]})", file=sys.stderr)
            return None
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(produit), out)
    return out


def textes_sans_pdf(src: Path) -> list[str] | None:
    """Repli sans LibreOffice : texte d'un .docx (une page) ou d'un .pptx (une page par diapositive)."""
    ext = src.suffix.lower()
    try:
        if ext == ".docx":
            import docx  # type: ignore
            return ["\n".join(p.text for p in docx.Document(str(src)).paragraphs)]
        if ext == ".pptx":
            import pptx  # type: ignore
            return ["\n".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)
                    for sl in pptx.Presentation(str(src)).slides]
    except ImportError:
        return None
    return None


def npages(P: Projet, e: dict) -> int:
    if e.get("pages"):
        return e["pages"]
    with pymupdf().open(pdf_de(P, e)) as doc:
        return doc.page_count


def extract(P: Projet, e: dict, quiet: bool = False) -> None:
    src = pdf_de(P, e)
    if src is None:
        orig = P.chemin(e)
        textes = textes_sans_pdf(orig)
        if textes is None:
            raison = ("numérisation prévue en V8" if orig.suffix.lower() in EXT_IMAGES
                      else "installer LibreOffice (ou python-docx / python-pptx)")
            print(f"-- {e['alias']}: pas de texte extrait pour {orig.suffix} ({raison})")
            return
        e["sans_rendu"] = True
        corps = "".join(f"=== page {i} ===\n{t.strip()}\n" for i, t in enumerate(textes, 1))
        ecrire_texte(P.txt / f"{nom(e)}.txt", corps)
        e["pages"], e["image_majoritaire"] = len(textes), False
        if not quiet:
            print(f"OK {e['alias']}: {len(textes)} page(s), texte seul (sans LibreOffice : pas de rendu des pages)")
        return
    with pymupdf().open(src) as doc:
        textes = [p.get_text("text", sort=True) for p in doc]
        # « surtout image » : presque pas de texte ET une image sur la page (scan, diapositive en image)
        vides = sum(1 for p, t in zip(doc, textes) if len(t.strip()) < SEUIL_TEXTE and p.get_images())
    propres = [re.sub(r"[ \t]+$", "", t, flags=re.M).strip("\n") for t in textes]   # sans backslash en f-string (3.11)
    corps = "".join(f"=== page {i} ===\n{t}\n" for i, t in enumerate(propres, 1))
    out = P.txt / f"{nom(e)}.txt"
    ecrire_texte(out, corps)
    e["pages"] = len(textes)
    e["image_majoritaire"] = vides > len(textes) / 2
    if not quiet:
        alerte = f" — {vides} page(s) en image : lire les rendus PNG" if vides else ""
        print(f"OK {e['alias']}: {len(textes)} pages → {out.relative_to(P.root).as_posix()}{alerte}")


def pages_de(P: Projet, e: dict) -> dict[int, str]:
    p = P.txt / f"{nom(e)}.txt"
    if not p.exists():
        extract(P, e, quiet=True)
        P.sauver_registre()
    if not p.exists():
        die(f"pas de texte pour {e['alias']} ({Path(e['fichier']).suffix})")
    parts = MARK.split(lire_texte(p))
    return {int(parts[i]): parts[i + 1].strip("\n") for i in range(1, len(parts), 2)}


def parse_range(spec: str | None, n: int) -> list[int]:
    if not spec or spec == "tout":
        return list(range(1, n + 1))
    out: list[int] = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out.extend(range(int(a), int(b or a) + 1) if "-" in part else [int(a)])
    bad = [i for i in out if not 1 <= i <= n]
    if bad:
        die(f"pages hors limites {bad} (1..{n})")
    return out


def cmd_list(P, a):
    if not P.registre:
        print("Registre vide — ./doc inventaire puis ./doc classer")
        return
    for e in P.registre:
        img = " (images)" if e.get("image_majoritaire") else ""
        lien = f"  ↔ {e['liee_a']}" if e.get("liee_a") else ""
        print(f"{e['id']}  {e['alias']:<24} {e['type']:<9} {e.get('pages', '?'):>3} p.{img}  {e['fichier']}{lien}")


def cmd_extract(P, a):
    for e in (P.registre if a.alias in (None, "tout") else [P.entree(a.alias)]):
        extract(P, e)
    P.sauver_registre()


def cmd_view(P, a):
    e = P.entree(a.alias)
    pages = pages_de(P, e)
    for i in parse_range(a.pages, len(pages)):
        print(f"=== {e['alias']} p.{i} ===\n{pages[i]}\n")


def cmd_grep(P, a):
    rx = re.compile(a.motif, re.I if a.i else 0)
    entries = [P.entree(x) for x in a.u.split(",")] if a.u else P.registre
    n = 0
    for e in entries:
        if not (P.txt / f"{nom(e)}.txt").exists():
            continue
        for i, text in pages_de(P, e).items():
            for ln in text.splitlines():
                if rx.search(ln):
                    print(f"{e['alias']} p.{i}: {' '.join(ln.split())[:160]}")
                    n += 1
    print(f"# {n} ligne(s)")


def cmd_page(P, a):
    e = P.entree(a.alias)
    m = pymupdf()
    src = pdf_de(P, e)
    if src is None:
        die(f"pas de rendu possible pour {e['alias']} ({Path(e['fichier']).suffix}) — voir ./doc environnement")
    P.pages.mkdir(parents=True, exist_ok=True)
    with m.open(src) as doc:
        for k in parse_range(a.n, doc.page_count):
            out = P.pages / f"{nom(e)}_p{k}.png"
            if not out.exists() or a.r != 110:
                doc[k - 1].get_pixmap(dpi=a.r).save(out)
            print(out.relative_to(P.root).as_posix())


def cmd_toc(P, a):
    e = P.entree(a.alias)
    for i, text in pages_de(P, e).items():
        lines = [" ".join(ln.split()) for ln in text.splitlines() if ln.strip()]
        print(f"p.{i:<3} {' / '.join(lines[:2])[:110] if lines else '<page sans texte : voir ./doc page>'}")


# ----------------------------------------------------------------------------- classement
def a_classer(P: Projet) -> list[Path]:
    if not P.depot.exists():
        return []
    return sorted(p for p in P.depot.rglob("*")
                  if p.is_file() and P.originaux not in p.parents and not p.name.startswith("."))


def type_propose(p: Path) -> str:
    t = " ".join(x.lower() for x in (*p.parent.parts[-2:], p.stem))
    if p.suffix.lower() in EXT_IMAGES:
        return "manuscrit"
    for motif, typ in ((r"corrig|correction|solution", "corrige"), (r"annale|exam|partiel|\bds\b", "annale"),
                       (r"\btd\b|td[-_ ]?\d", "td"), (r"\btp\b|tp[-_ ]?\d", "tp"),
                       (r"consigne", "consignes"), (r"article|arxiv|paper", "article"), (r"note", "notes")):
        if re.search(motif, t):
            return typ
    return "cours"


def cmd_inventaire(P, a):
    fichiers = a_classer(P)
    if not fichiers:
        print("depot/ ne contient aucun fichier à classer.")
        return
    print(f"{len(fichiers)} fichier(s) à classer (type proposé, à confirmer) :")
    for p in fichiers:
        print(f"  {type_propose(p):<9}  {p.relative_to(P.root).as_posix()}")


def prochain_id(P: Projet, typ: str) -> str:
    lo, hi = TYPES[typ]["plage"]
    pris = {int(e["id"]) for e in P.registre}
    for i in range(lo, hi + 1):
        if i not in pris:
            return f"{i:02d}"
    die(f"plage d'id {lo:02d}-{hi:02d} pleine pour le type {typ} — passage aux id à trois chiffres "
        "(./doc renumeroter, pas encore construit)")


def cmd_classer(P, a):
    src = Path(a.fichier)
    src = (src if src.is_absolute() else Path.cwd() / src).resolve()
    if not src.is_file():
        die(f"fichier introuvable : {a.fichier}")
    if P.depot.resolve() not in src.parents or P.originaux.resolve() in src.parents:
        die("le fichier doit être dans depot/ (hors depot/originaux/)")
    if a.type not in TYPES:
        die(f"type inconnu {a.type!r} : {', '.join(TYPES)}")
    if a.type == "manuscrit":
        die("manuscrit : la numérisation (/revision:numeriser) est prévue en V8 — le fichier reste dans depot/", 3)
    empreinte = sha256(src)
    for e in P.registre:
        if e.get("sha256") == empreinte:
            die(f"ce fichier est déjà au registre ({e['id']} {e['alias']})")
    dest = P.sources / TYPES[a.type]["dossier"] / src.name
    if dest.exists():
        die(f"{dest.relative_to(P.root).as_posix()} existe déjà : un original n'est jamais écrasé")
    alias = slug(a.alias or src.stem)
    if any(e["alias"] == alias for e in P.registre):
        die(f"alias {alias!r} déjà pris — en donner un autre avec --alias")
    if a.liee_a:
        P.entree(a.liee_a)
    ident = prochain_id(P, a.type)

    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)                                    # copie de l'original
    if sha256(dest) != empreinte:
        dest.unlink()
        die("copie corrompue (empreinte différente), rien n'a été classé")
    arch = P.originaux / src.relative_to(P.depot)
    if arch.exists():
        arch = arch.with_name(f"{arch.stem}.{datetime.now():%Y%m%d-%H%M%S}{arch.suffix}")
    arch.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), arch)                                # archivage dans depot/originaux/
    for d in src.parents:                                       # sous-dossiers de depot/ devenus vides
        if d == P.depot or P.depot not in d.parents or any(d.iterdir()):
            break
        d.rmdir()

    e = {"id": ident, "alias": alias, "type": a.type, "fichier": dest.relative_to(P.root).as_posix(),
         "titre": a.titre or src.stem, "liee_a": a.liee_a, "date": a.date, "origine": "fourni", "sha256": empreinte,
         "pages": None, "image_majoritaire": None, "ajout": datetime.now().strftime("%Y-%m-%d %H:%M")}
    P.registre.append(e)
    extract(P, e, quiet=True)
    P.sauver_registre()
    print(f"OK {ident} {alias} ({a.type}, {e.get('pages') or '?'} p.) → {e['fichier']}"
          + ("  [surtout des images : lire les rendus PNG]" if e.get("image_majoritaire") else ""))


def cmd_empreintes(P, a):
    if not P.registre:
        print("Registre vide.")
        return
    pb = 0
    for e in P.registre:
        f = P.chemin(e)
        if not f.exists():
            etat, pb = "ABSENT", pb + 1
        elif not e.get("sha256"):
            etat = "sans empreinte"
        elif sha256(f) != e["sha256"]:
            etat, pb = "MODIFIÉ", pb + 1
        else:
            etat = "ok"
        print(f"{e['id']}  {e['alias']:<24} {etat}")
    if pb:
        die(f"{pb} original(aux) absent(s) ou modifié(s) depuis leur classement", 1)
    print("Tous les originaux sont intacts.")


def cmd_maj(P, a):
    e = P.entree(a.alias)
    if a.liee_a:
        P.entree(a.liee_a)
    for champ in ("titre", "liee_a", "date"):
        v = getattr(a, champ)
        if v is not None:
            e[champ] = v or None
    P.sauver_registre()
    print(f"OK {e['id']} {e['alias']} : titre={e.get('titre')!r} liee_a={e.get('liee_a')} date={e.get('date')}")


LIENS = {"td": {"cours"}, "tp": {"cours"}, "corrige": {"td", "tp", "annale"}}


def cmd_completude(P, a):
    """Tout ce qui empêche les agents de travailler sur des sources complètes (CONCEPTION.md §9 étape 4)."""
    bloquants, avertissements = [], []
    for f in a_classer(P):
        if type_propose(f) == "manuscrit":
            avertissements.append(f"{f.relative_to(P.root).as_posix()} : manuscrit en attente de numérisation (V8)")
        else:
            bloquants.append(f"{f.relative_to(P.root).as_posix()} : pas encore classé → ./doc classer")
    connus = {P.chemin(e).resolve() for e in P.registre}
    for t in {v["dossier"] for v in TYPES.values()}:
        d = P.sources / t
        if d.exists():
            for f in sorted(d.rglob("*")):
                if f.is_file() and f.resolve() not in connus and not f.name.startswith("."):
                    bloquants.append(f"{f.relative_to(P.root).as_posix()} : dans sources/ mais absent du registre")
    par_alias = {e["alias"]: e for e in P.registre}
    for e in P.registre:
        w = f"{e['id']} {e['alias']}"
        if not P.chemin(e).exists():
            bloquants.append(f"{w} : fichier original absent ({e['fichier']})")
            continue
        if not (P.txt / f"{nom(e)}.txt").exists():
            bloquants.append(f"{w} : texte non extrait → ./doc extract {e['alias']}")
        if e.get("sans_rendu"):
            avertissements.append(f"{w} : texte seul, pages non rendues (installer LibreOffice puis ./doc extract {e['alias']})")
        if e.get("image_majoritaire") and e.get("pages"):
            manquantes = [k for k in range(1, e["pages"] + 1) if not (P.pages / f"{nom(e)}_p{k}.png").exists()]
            if manquantes:
                avertissements.append(f"{w} : surtout des images, {len(manquantes)} page(s) non rendue(s) → ./doc page {e['alias']} tout")
        attendu = LIENS.get(e["type"])
        if attendu:
            lien = par_alias.get(e.get("liee_a") or "")
            if lien is None:
                bloquants.append(f"{w} : {e['type']} sans source liée ({'/'.join(sorted(attendu))}) → ./doc maj {e['alias']} --liee-a ALIAS")
            elif lien["type"] not in attendu:
                bloquants.append(f"{w} : liée à {lien['alias']} ({lien['type']}), attendu {'/'.join(sorted(attendu))}")
        if e["type"] == "annale" and not e.get("date"):
            bloquants.append(f"{w} : annale sans date → ./doc maj {e['alias']} --date 2025-2026")
    if not P.registre:
        bloquants.append("registre vide : aucune source classée")
    for x in bloquants:
        print("✗", x)
    for x in avertissements:
        print("!", x)
    types = {}
    for e in P.registre:
        types[e["type"]] = types.get(e["type"], 0) + 1
    print(f"{len(P.registre)} source(s) ({', '.join(f'{k} {v}' for k, v in sorted(types.items()))}) — "
          f"{len(bloquants)} problème(s), {len(avertissements)} avertissement(s)")
    if bloquants:
        sys.exit(1)
    print("Sources complètes.")


# ----------------------------------------------------------------------------- environnement
BIBLIOTHEQUES = [("pymupdf", "pymupdf", True, "lecture et rendu des PDF"),
                 ("PIL", "pillow", True, "images"),
                 ("pytest", "pytest", False, "tests du plugin"),
                 ("pillow_heif", "pillow-heif", False, "photos HEIC (V8)"),
                 ("pptx", "python-pptx", False, "diaporama de l'oral (V5)"),
                 ("docx", "python-docx", False, "documents .docx (V1)")]
PROGRAMMES = [(("latexmk",), "PDF à la demande"), (("lualatex", "pdflatex", "xelatex"), "PDF à la demande"),
              (("soffice", "libreoffice"), ".docx/.pptx → PDF"), (("pandoc",), ".docx → Markdown"),
              (("git",), "versions")]
INSTALLER = {                               # commande d'installation d'un programme absent, par système
    "linux": {"latexmk": "sudo apt install texlive-luatex texlive-lang-french latexmk",
              "lualatex": "sudo apt install texlive-luatex texlive-lang-french",
              "soffice": "sudo apt install libreoffice", "pandoc": "sudo apt install pandoc", "git": "sudo apt install git"},
    "windows": {"latexmk": "winget install MiKTeX.MiKTeX (latexmk demande aussi Perl : winget install StrawberryPerl.StrawberryPerl ; "
                           "sans lui, ./pdf lance LuaLaTeX directement)",
                "lualatex": "winget install MiKTeX.MiKTeX", "soffice": "winget install TheDocumentFoundation.LibreOffice",
                "pandoc": "winget install JohnMacFarlane.Pandoc", "git": "winget install Git.Git"},
}


def controles_windows(P) -> tuple[list[str], list[str]]:
    """Points propres à Windows (CONCEPTION.md §3.4) : lignes du rapport et problèmes bloquants."""
    lignes, bloquants = [], []
    bash = os.environ.get("CLAUDE_CODE_GIT_BASH_PATH") or programme("bash")
    lignes.append(f"- Git Bash (shell de Claude Code et des hooks) : {bash or 'ABSENT'}")
    if not bash:
        bloquants.append("Git Bash (winget install Git.Git)")
    py = shutil.which("python")
    if py and "WindowsApps" in py:
        lignes.append(f"- « python » du PATH : {py}  ← alias du Microsoft Store, à désactiver "
                      "(Paramètres > Applications > Alias d'exécution) ; le plugin utilise `py -3` ou le venv")
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\FileSystem") as k:
            longs = winreg.QueryValueEx(k, "LongPathsEnabled")[0] == 1
    except OSError:
        longs = False
    lignes.append("- Chemins longs (> 260 caractères) : " + ("activés" if longs else
                  "non activés — garder le projet et le plugin dans des dossiers courts (ex. C:\\cours\\matiere)"))
    git = programme("git")
    if git:                     # git ignore le réglage de Windows : sans core.longpaths, un clone profond échoue
        r = subprocess.run([git, "config", "--get", "core.longpaths"], capture_output=True, text=True)
        if r.stdout.strip().lower() != "true":
            lignes.append("- git core.longpaths : non — `git config --global core.longpaths true` "
                          "(sinon « Filename too long » au clone dans un dossier profond)")
    manquants = [n for n, _ in OUTILS_PROJET if not (P.root / f"{n}.cmd").exists()]
    lignes.append("- Scripts .cmd (PowerShell : .\\doc …) : " + (f"MANQUANTS {', '.join(manquants)} — /revision:bilan"
                                                                if manquants else "présents"))
    lignes.append(f"- Encodage de la sortie : {sys.stdout.encoding} (PYTHONUTF8={os.environ.get('PYTHONUTF8', 'non posé')})")
    return lignes, bloquants


OUTILS_PROJET = (("doc", "doctool.py"), ("suivi", "suivi.py"), ("verif", "verif.py"), ("pdf", "pdf.py"))


def cmd_environnement(P, a):
    lignes = []
    systeme = P.config.get("systeme", "?")
    reel = {"Linux": "linux", "Windows": "windows", "Darwin": "macos"}.get(platform.system(), platform.system())
    lignes.append(f"- Système : {reel} (projet.json : {systeme})"
                  + ("" if systeme in ("?", reel) else "  ← DIFFÉRENT : refaire le venv (/revision:bilan)"))
    ok_py = sys.version_info >= (3, 11)
    lignes.append(f"- Python : {platform.python_version()} ({sys.executable})" + ("" if ok_py else "  ← 3.11 requis"))
    manque = []
    for mod, pip, requis, role in BIBLIOTHEQUES:
        present = importlib.util.find_spec(mod) is not None
        if requis and not present:
            manque.append(pip)
        lignes.append(f"- {pip} : {'ok' if present else ('MANQUANT' if requis else 'absent (facultatif)')} — {role}")
    conseils = INSTALLER.get(reel, INSTALLER["linux"])
    for noms, role in PROGRAMMES:
        trouve = programme(*noms)
        lignes.append(f"- {'/'.join(noms)} : {trouve or 'absent (facultatif)'} — {role}"
                      + ("" if trouve else f" · installer : {conseils.get(noms[0], '?')}"))
    bloquants = []
    if WINDOWS:
        lw, bloquants = controles_windows(P)
        lignes += lw
    texte = "\n".join(lignes)
    print(texte)
    if a.rapport:
        out = P.journal / "environnement.md"
        ecrire_texte(out, f"# Environnement du projet\n\nContrôle du {datetime.now():%Y-%m-%d %H:%M}\n\n{texte}\n")
        print(f"→ {out.relative_to(P.root).as_posix()}")
    if manque or not ok_py:
        die(f"à installer dans le venv : {' '.join(manque) or '(Python 3.11+)'}", 1)
    if bloquants:
        die(f"à installer : {', '.join(bloquants)}", 1)


def main():
    ap = argparse.ArgumentParser(prog="./doc", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("list").set_defaults(f=cmd_list)
    sp.add_parser("inventaire").set_defaults(f=cmd_inventaire)
    s = sp.add_parser("classer"); s.add_argument("fichier"); s.add_argument("--type", required=True)
    s.add_argument("--alias"); s.add_argument("--titre"); s.add_argument("--liee-a", dest="liee_a")
    s.add_argument("--date", help="année ou date (annales)"); s.set_defaults(f=cmd_classer)
    sp.add_parser("empreintes").set_defaults(f=cmd_empreintes)
    sp.add_parser("completude").set_defaults(f=cmd_completude)
    s = sp.add_parser("maj"); s.add_argument("alias"); s.add_argument("--titre"); s.add_argument("--liee-a", dest="liee_a")
    s.add_argument("--date"); s.set_defaults(f=cmd_maj)
    s = sp.add_parser("extract"); s.add_argument("alias", nargs="?"); s.set_defaults(f=cmd_extract)
    s = sp.add_parser("view"); s.add_argument("alias"); s.add_argument("-p", "--pages"); s.set_defaults(f=cmd_view)
    s = sp.add_parser("grep"); s.add_argument("motif"); s.add_argument("-i", action="store_true"); s.add_argument("--u")
    s.set_defaults(f=cmd_grep)
    s = sp.add_parser("page"); s.add_argument("alias"); s.add_argument("n"); s.add_argument("-r", type=int, default=110)
    s.set_defaults(f=cmd_page)
    s = sp.add_parser("toc"); s.add_argument("alias"); s.set_defaults(f=cmd_toc)
    s = sp.add_parser("environnement"); s.add_argument("--rapport", action="store_true"); s.set_defaults(f=cmd_environnement)
    a = ap.parse_args()
    a.f(Projet(), a)


if __name__ == "__main__":
    main()
