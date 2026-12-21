#!/usr/bin/env python3
"""pdf — chaîne PDF à la demande : compilation LaTeX, contrôle de fidélité au .md, aperçu des pages.

  ./pdf compiler latex/fiches/04_moo-intro.tex
        LuaLaTeX (latexmk), préambule commun du plugin trouvé automatiquement ; nettoie les fichiers auxiliaires.
        Affiche OK + nombre de pages, ou les erreurs du journal. Signale les débordements (overfull) > 10 pt, avec leur ligne dans le .tex.
  ./pdf fidelite fiches/04_moo-intro.md latex/fiches/04_moo-intro.pdf
        Le PDF dit-il la même chose que le .md ? Contrôles : chaque titre présent et dans l'ordre ; chaque
        référence « alias p.N » présente ; mots du .md retrouvés dans le PDF (≥ 97 %) ; nombres du .md retrouvés.
        Chaque figure du .md (![légende](chemin)) doit aussi être dans le PDF (nombre d'images).
        Code 1 si un contrôle échoue. Le .md reste la référence : on corrige le .tex, jamais l'inverse.
  ./pdf figures fiches/04_moo-intro.md
        Figures d'un document (docs/formats/figures.md) : légende non vide, PNG présent, produit par un script
        (marque de figures.enregistrer) qui existe encore. Code 1 sinon.
  ./pdf apercu latex/fiches/04_moo-intro.pdf [1-3 | 4,8,9] [-r 70]
        Rend des pages en PNG dans journal/apercus/ pour les regarder.
  ./pdf etat
        Les .md de fiches/ et corriges/ qui ont un PDF, et ceux dont le PDF est plus ancien que le .md.

Diaporama de l'oral (docs/formats/diaporama.md) :
  ./pdf diaporama controler oral/diaporama.md       format, 1 à 6 points, notes, figures, temps total ≤ duree_min
  ./pdf diaporama construire oral/diaporama.md [-o oral/diaporama.pptx]
  ./pdf fidelite oral/diaporama.md oral/diaporama.pptx   titres, points, notes et figures identiques, dans l'ordre
  ./pdf apercu oral/diaporama.pptx [1-3]            PNG des diapositives (LibreOffice nécessaire)
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import PLUGIN, WINDOWS, Projet, die, lire_texte, programme  # noqa: E402
import diaporama  # noqa: E402

sys.path.insert(0, str(PLUGIN / "lib"))
import figures  # noqa: E402

IMG = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def images_md(md: str) -> list[tuple[str, str]]:
    """(légende, chemin) des figures d'un .md, hors blocs de code."""
    out, dans_code = [], False
    for ln in md.splitlines():
        if ln.startswith("```") or ln.startswith("~~~"):
            dans_code = not dans_code
        elif not dans_code:
            out += [(m.group(1).strip(), m.group(2)) for m in IMG.finditer(ln)]
    return out


def controler_figures(md_p: Path, root: Path) -> tuple[list[str], list[str]]:
    """(problèmes, lignes OK) pour les figures d'un document."""
    pbs, ok = [], []
    for leg, chemin in images_md(lire_texte(md_p)):
        f = (md_p.parent / chemin)
        if not leg:
            pbs.append(f"{chemin} : légende vide (![légende](chemin))")
        if not f.exists():
            pbs.append(f"{chemin} : fichier introuvable")
            continue
        if f.suffix.lower() != ".png":
            pbs.append(f"{chemin} : PNG attendu (produit par script avec figures.enregistrer)")
            continue
        m = figures.lire_marque(f)
        if not m["script"]:
            pbs.append(f"{chemin} : figure non marquée — elle doit être produite par un script (figures.enregistrer)")
        elif not (root / m["script"]).exists():
            pbs.append(f"{chemin} : script {m['script']} introuvable (la figure ne peut plus être refaite)")
        else:
            ok.append(f"{chemin} ← {m['script']}" + (f" (d'après {m['source']})" if m["source"] else ""))
    return pbs, ok


def cmd_figures(P: Projet, a):
    md_p = Path(a.md)
    if not md_p.exists():
        die(f"introuvable : {a.md}")
    pbs, ok = controler_figures(md_p, P.root)
    for x in ok:
        print("OK", x)
    for x in pbs:
        print("✗", x)
    n = len(images_md(lire_texte(md_p)))
    if pbs:
        print(f"FIGURES : À CORRIGER ({len(pbs)} problème(s) pour {n} figure(s))")
        sys.exit(1)
    print(f"FIGURES : OK ({n} figure(s))")

SEUIL_MOTS = 0.97
REF = re.compile(r"\b([a-z0-9][a-z0-9-]*) p\.\s?(\d+(?:\s?[-–]\s?\d+)?)")


def pymupdf():
    try:
        import pymupdf as m  # type: ignore
    except ImportError:
        die("PyMuPDF manquant dans le venv du projet")
    return m


# ----------------------------------------------------------------------------- compiler
def cmd_compiler(P: Projet, a):
    tex = Path(a.tex).resolve()
    if not tex.exists():
        die(f"introuvable : {a.tex}")
    lua, lmk = programme("lualatex"), programme("latexmk")
    if not lua:
        die("LuaLaTeX introuvable : installer TeX Live (Linux) ou MiKTeX (Windows) — voir /revision:aide pdf")
    env = dict(os.environ, TEXINPUTS=str(PLUGIN / "latex") + "//" + os.pathsep,
               PATH=str(Path(lua).parent) + os.pathsep + os.environ.get("PATH", ""))   # LaTeX hors du PATH (Windows)
    # latexmk de MiKTeX a besoin d'un Perl installé à part ; sans lui, LuaLaTeX est lancé directement
    avec_latexmk = bool(lmk) and not (WINDOWS and "miktex" in lmk.lower() and not programme("perl"))
    opts = ["-interaction=nonstopmode", "-halt-on-error", "-file-line-error"]
    log = tex.with_suffix(".log")
    if avec_latexmk:
        r = subprocess.run([lmk, "-lualatex", *opts, tex.name], cwd=tex.parent, env=env, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=600)
    else:
        for _ in range(3):                                 # références et flottants : jusqu'à trois passes
            r = subprocess.run([lua, *opts, tex.name], cwd=tex.parent, env=env, capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=600)
            if r.returncode != 0 or "Rerun" not in (log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""):
                break
    journal = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    if avec_latexmk:
        subprocess.run([lmk, "-c", tex.name], cwd=tex.parent, env=env, capture_output=True)
    else:
        for ext in (".aux", ".log", ".out", ".toc", ".fls", ".fdb_latexmk"):
            tex.with_suffix(ext).unlink(missing_ok=True)
    pdf = tex.with_suffix(".pdf")
    if r.returncode != 0 or not pdf.exists():
        erreurs = [ln for ln in journal.splitlines() if re.match(r"^(!|.*:\d+: )", ln)][:15]
        print("ÉCHEC de la compilation :")
        print("  " + "\n  ".join(erreurs or (r.stdout + r.stderr).strip().splitlines()[-15:]))
        sys.exit(1)
    gros = [(float(x), lig) for x, lig in
            re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)[^\n]*?lines? (\d+)", journal) if float(x) > 10]
    with pymupdf().open(pdf) as d:
        n = d.page_count
    print(f"OK {pdf.relative_to(P.root).as_posix() if P.root in pdf.parents else pdf} ({n} page(s))")
    if gros:
        print(f"! {len(gros)} débordement(s) de plus de 10 pt : à corriger dans le .tex")
        for x, lig in gros[:10]:
            print(f"  {x:.1f} pt à la ligne {lig} de {tex.name}")
    for ln in journal.splitlines():
        if "Missing character" in ln:
            print("! caractère absent de la police : " + ln.strip()[:120])
            break


# ----------------------------------------------------------------------------- fidélité
def norm(t: str) -> str:
    t = unicodedata.normalize("NFKC", t)                 # 𝑓 → f, ligatures ﬁ → fi
    t = t.replace("’", "'").replace("−", "-").replace("–", "-").replace(" ", " ").replace(" ", " ")
    return t.lower()


def texte_md(md: str) -> str:
    md = re.sub(r"<!--.*?-->", " ", md, flags=re.S)
    md = re.sub(r"</?(details|summary)>", " ", md)
    md = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)     # liens : garder le texte
    return md


def titres_md(md: str) -> list[str]:
    out, dans_code = [], False
    for ln in md.splitlines():
        if ln.startswith("```") or ln.startswith("~~~"):
            dans_code = not dans_code
        elif not dans_code and re.match(r"^#{1,4} ", ln):
            out.append(re.sub(r"[*_`]", "", ln.lstrip("#").strip()))
    for s in re.findall(r"<summary>(.*?)</summary>", md):
        out.append(re.sub(r"[*_`]", "", s).strip())
    return out


def mots(t: str) -> list[str]:
    return re.findall(r"[^\W\d_]{4,}", t)


def nombres(t: str) -> set[str]:
    return set(re.findall(r"(?<![\w.,])\d+(?:[.,]\d+)?(?![\w])", t))


def compact(t: str) -> str:
    return re.sub(r"[\W_]+", "", t)


def cmd_fidelite(P: Projet, a):
    md_p, pdf_p = Path(a.md), Path(a.pdf)
    for p in (md_p, pdf_p):
        if not p.exists():
            die(f"introuvable : {p}")
    if pdf_p.suffix.lower() == ".pptx":
        errs, resume = diaporama.fidelite(md_p, pdf_p)
        print(resume)
        if pdf_p.stat().st_mtime < md_p.stat().st_mtime:
            errs.append("le .pptx est plus ancien que le .md : régénérer (./pdf diaporama construire)")
        print("\n".join(f"  ✗ {e}" for e in errs) or "FIDÈLE")
        if errs:
            print("NON FIDÈLE : régénérer le .pptx depuis le .md (ne jamais retoucher le .pptx)")
            sys.exit(1)
        return
    md = norm(texte_md(lire_texte(md_p)))
    with pymupdf().open(pdf_p) as d:
        flags = pymupdf().TEXT_DEHYPHENATE
        pdf = norm("\n".join(pg.get_text("text", flags=flags) for pg in d))
    pdf_c = compact(pdf)
    pdf_sc = re.sub(r"\d", "", pdf_c)
    problemes = []

    # 1. titres, dans l'ordre
    pos, manquants, desordre = 0, [], []
    for t in titres_md(lire_texte(md_p)):
        c = compact(norm(t))
        if not c:
            continue
        k = pdf_c.find(c, pos)
        if k < 0 and re.sub(r"\d", "", c) and re.sub(r"\d", "", c) in pdf_sc:
            continue                     # indice et exposant empilés (x₁² lu « x21 ») : présent, ordre non contrôlé
        if k < 0:
            if pdf_c.find(c) >= 0:
                desordre.append(t)
            else:
                manquants.append(t)
        else:
            pos = k + len(c)
    nt = len(titres_md(lire_texte(md_p)))
    print(f"titres : {nt - len(manquants) - len(desordre)}/{nt} présents et dans l'ordre")
    for t in manquants:
        problemes.append(f"titre absent du PDF : {t}")
    for t in desordre:
        problemes.append(f"titre hors de sa place : {t}")

    # 2. références
    refs = sorted({f"{m.group(1)} p.{m.group(2)}" for m in REF.finditer(md)})
    pdf_refs = compact(pdf)
    absentes = [r for r in refs if compact(r) not in pdf_refs]
    print(f"références : {len(refs) - len(absentes)}/{len(refs)}")
    problemes += [f"référence absente : {r}" for r in absentes]

    # 3. mots
    mm = mots(md)
    pdf_mots = set(mots(pdf))
    pdf_mots |= {compact(x) for x in pdf_mots}
    absents = [w for w in mm if w not in pdf_mots and compact(w) not in pdf_c]
    taux = 1 - len(absents) / max(1, len(mm))
    print(f"mots : {taux:.1%} des {len(mm)} mots du .md retrouvés (seuil {SEUIL_MOTS:.0%})")
    if taux < SEUIL_MOTS:
        vus = sorted(set(absents), key=absents.index)[:25]
        problemes.append(f"{len(absents)} mot(s) du .md absents du PDF, dont : {', '.join(vus)}")

    # 4. nombres
    nm = nombres(md)
    pdf_n = nombres(pdf) | {x.replace(".", ",") for x in nombres(pdf)} | {x.replace(",", ".") for x in nombres(pdf)}
    absents_n = sorted(x for x in nm if x not in pdf_n and compact(x) not in pdf_c)
    print(f"nombres : {len(nm) - len(absents_n)}/{len(nm)}")
    if absents_n:
        problemes.append(f"nombre(s) du .md absents du PDF : {', '.join(absents_n[:20])}")

    # 5. figures
    n_md = len(images_md(lire_texte(md_p)))
    if n_md:
        with pymupdf().open(pdf_p) as d:
            n_pdf = sum(len(pg.get_images(full=True)) for pg in d)
        print(f"figures : {min(n_pdf, n_md)}/{n_md} dans le PDF")
        if n_pdf < n_md:
            problemes.append(f"{n_md - n_pdf} figure(s) du .md absente(s) du PDF")

    # 6. ajout de contenu
    pm = mots(pdf)
    md_set = set(mm) | {compact(x) for x in mm}
    en_plus = [w for w in pm if w not in md_set and compact(w) not in compact(md)]
    if len(en_plus) > 0.05 * max(1, len(pm)):
        vus = sorted(set(en_plus), key=en_plus.index)[:20]
        print(f"! {len(en_plus)} mot(s) du PDF absents du .md (contenu ajouté ?) : {', '.join(vus)}")

    for x in problemes:
        print("✗", x)
    if problemes:
        print("FIDÉLITÉ : À CORRIGER")
        sys.exit(1)
    print("FIDÉLITÉ : OK")


# ----------------------------------------------------------------------------- aperçu, état
def cmd_apercu(P: Projet, a):
    pdf = Path(a.pdf)
    if not pdf.exists():
        die(f"introuvable : {a.pdf}")
    out = P.root / "journal" / "apercus"
    out.mkdir(parents=True, exist_ok=True)
    if pdf.suffix.lower() == ".pptx":
        try:
            pdf = diaporama.en_pdf(pdf, out)
        except RuntimeError as ex:
            die(str(ex))
    with pymupdf().open(pdf) as d:
        n = d.page_count
        if a.pages:
            pages = []                                   # « 4 », « 8-9 », « 4,8,9 », « 2,5-7 »
            for morceau in a.pages.split(","):
                x, _, y = morceau.strip().partition("-")
                pages += range(int(x), int(y or x) + 1)
        else:
            pages = range(1, min(n, 3) + 1)
        for k in pages:
            if 1 <= k <= n:
                f = out / f"{pdf.stem}_p{k}.png"
                d[k - 1].get_pixmap(dpi=a.r).save(f)
                print(f.relative_to(P.root).as_posix())


def cmd_etat(P: Projet, a):
    for dossier in ("fiches", "corriges"):
        for md in sorted((P.root / dossier).glob("*.md")):
            pdf = P.root / "latex" / dossier / f"{md.stem}.pdf"
            if not pdf.exists():
                etat = "pas de PDF"
            elif pdf.stat().st_mtime < md.stat().st_mtime:
                etat = "PDF PÉRIMÉ (le .md a changé depuis)"
            else:
                etat = "PDF à jour"
            print(f"{dossier}/{md.name:32s} {etat}")


def cmd_diaporama(P: Projet, a):
    md = Path(a.md)
    if not md.exists():
        die(f"introuvable : {a.md}")
    if a.action == "controler":
        errs, alertes, resume = diaporama.controler(md, {e["alias"] for e in P.registre})
        print(resume)
        for x in alertes:
            print(f"  ⚠ {x}")
        for x in errs:
            print(f"  ✗ {x}")
        print("INVALIDE" if errs else "VALIDE")
        sys.exit(1 if errs else 0)
    errs, _, _ = diaporama.controler(md, {e["alias"] for e in P.registre})
    if errs:
        die(f"{len(errs)} erreur(s) dans {a.md} — ./pdf diaporama controler {a.md}")
    sortie = Path(a.o) if a.o else md.with_suffix(".pptx")
    n = diaporama.construire(md, sortie)
    print(f"OK : {sortie.as_posix()} écrit ({n} diapositives) — contrôler : ./pdf fidelite {a.md} {sortie.as_posix()}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("compiler"); s.add_argument("tex"); s.set_defaults(f=cmd_compiler)
    s = sp.add_parser("fidelite"); s.add_argument("md"); s.add_argument("pdf"); s.set_defaults(f=cmd_fidelite)
    s = sp.add_parser("apercu"); s.add_argument("pdf"); s.add_argument("pages", nargs="?")
    s.add_argument("-r", type=int, default=70); s.set_defaults(f=cmd_apercu)
    sp.add_parser("etat").set_defaults(f=cmd_etat)
    s = sp.add_parser("figures"); s.add_argument("md"); s.set_defaults(f=cmd_figures)
    s = sp.add_parser("diaporama"); s.add_argument("action", choices=["controler", "construire"]); s.add_argument("md")
    s.add_argument("-o"); s.set_defaults(f=cmd_diaporama)
    a = ap.parse_args()
    a.f(Projet(), a)


if __name__ == "__main__":
    main()
