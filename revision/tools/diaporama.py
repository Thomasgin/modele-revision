"""diaporama — oral/diaporama.md → .pptx (python-pptx), contrôle du .md, fidélité .pptx ↔ .md, aperçu.

Utilisé par pdf.py :
  ./pdf diaporama controler oral/diaporama.md      format de docs/formats/diaporama.md, temps total, figures
  ./pdf diaporama construire oral/diaporama.md [-o oral/diaporama.pptx]
  ./pdf fidelite oral/diaporama.md oral/diaporama.pptx
  ./pdf apercu oral/diaporama.pptx [1-3]           (LibreOffice → PDF → PNG)
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import programme  # noqa: E402

TITRE = re.compile(r"^##\s+(A?\d+)\.\s+(.+?)\s*$")
REGLAGE = re.compile(r"^<!--(.*)-->\s*$")
POINT = re.compile(r"^( {0,4})[-*]\s+(.+)$")
FIGURE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$")
REF = re.compile(r"\b([a-z0-9][a-z0-9-]*) p\.\s?\d+")
MAX_TITRE, MAX_POINT = 80, 120
DEBIT, DEBIT_MAX = 130, 150      # mots par minute : débit posé, au-delà la diapositive est trop dense
REFS = re.compile(r"r[ée]f[ée]rences|bibliographie", re.I)
MOT = re.compile(r"[\w’'-]+")


def secondes(s: str) -> int | None:
    m = re.fullmatch(r"(\d+)(?::(\d{1,2}))?", s.strip())
    if not m:
        return None
    return int(m.group(1)) * 60 + int(m.group(2) or 0)


def mmss(s: int) -> str:
    return f"{s // 60}:{s % 60:02d}"


def plat(t: str) -> str:
    """Texte sans balises Markdown en ligne, espaces normalisés (ce qui est comparé au .pptx)."""
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", t)
    t = t.replace("`", "")
    return " ".join(t.split())


# ----------------------------------------------------------------------------- lecture du .md
def lire(md: Path) -> tuple[dict, list[dict], list[str]]:
    """(en-tête, diapositives, erreurs de syntaxe)."""
    lignes = md.read_text(encoding="utf-8-sig").splitlines()
    meta, errs, slides = {}, [], []
    i = 0
    if lignes and lignes[0].strip() == "---":
        try:
            fin = lignes.index("---", 1)
        except ValueError:
            return {}, [], ["en-tête : ligne --- de fin manquante"]
        for ln in lignes[1:fin]:
            if ":" in ln:
                k, v = ln.split(":", 1)
                meta[k.strip()] = v.strip()
        i = fin + 1
    else:
        errs.append("en-tête --- (titre, duree_min) manquant en première ligne")
    cour = None
    for n, ln in enumerate(lignes[i:], start=i + 1):
        m = TITRE.match(ln)
        if m:
            cour = {"num": m.group(1), "titre": m.group(2), "annexe": m.group(1).startswith("A"), "ligne": n,
                    "duree": None, "orateur": None, "consigne": None, "points": [], "figure": None, "notes": [],
                    "reglage": False}
            slides.append(cour)
            continue
        if ln.startswith("## ") or ln.startswith("# "):
            errs.append(f"l.{n}: titre hors format « ## N. Titre » : {ln[:60]!r}")
            continue
        if cour is None:
            if ln.strip():
                errs.append(f"l.{n}: texte avant la première diapositive : {ln[:60]!r}")
            continue
        r = REGLAGE.match(ln.strip())
        if r:
            cour["reglage"] = True
            for tok in r.group(1).split():
                if tok == "annexe":
                    cour["annexe"] = True
                elif "=" in tok:
                    k, v = tok.split("=", 1)
                    if k == "duree":
                        cour["duree"] = secondes(v)
                        if cour["duree"] is None:
                            errs.append(f"l.{n}: duree={v!r} : attendu M:SS")
                    elif k in ("orateur", "consigne"):
                        cour[k] = v
                    else:
                        errs.append(f"l.{n}: réglage inconnu {k!r}")
            continue
        p = POINT.match(ln)
        if p:
            cour["points"].append((1 if len(p.group(1)) >= 2 else 0, p.group(2).strip()))
            continue
        f = FIGURE.match(ln.strip())
        if f:
            if cour["figure"]:
                errs.append(f"l.{n}: une seule figure par diapositive")
            cour["figure"] = (f.group(1), f.group(2))
            continue
        if ln.startswith(">"):
            cour["notes"].append(ln[1:].strip())
            continue
        if ln.strip():
            errs.append(f"l.{n}: ligne non reconnue (points « - », figure « ![…](…) », notes « > ») : {ln[:60]!r}")
    for s in slides:
        s["notes"] = " ".join(x for x in s["notes"] if x)
    return meta, slides, errs


# ----------------------------------------------------------------------------- contrôle
def controler(md: Path, aliases: set[str] | None = None) -> tuple[list[str], list[str], str]:
    meta, slides, errs = lire(md)
    alertes = []
    if not meta.get("titre"):
        errs.append("en-tête : titre manquant")
    d_min = int(meta["duree_min"]) * 60 if meta.get("duree_min", "").isdigit() else None
    if d_min is None:
        errs.append("en-tête : duree_min (minutes, entier) manquant")
    if not slides:
        errs.append("aucune diapositive (## N. Titre)")
    vu_annexe, attendu = False, 1
    for s in slides:
        w = f"diapo {s['num']} (l.{s['ligne']})"
        if s["annexe"]:
            vu_annexe = True
        else:
            if vu_annexe:
                errs.append(f"{w}: diapositive après une annexe (les annexes vont à la fin)")
            if s["num"] != str(attendu):
                errs.append(f"{w}: numéro attendu {attendu}")
            attendu += 1
            if s["duree"] is None:
                errs.append(f"{w}: duree=M:SS manquante (<!-- duree=1:30 -->)")
        if len(s["titre"]) > MAX_TITRE:
            errs.append(f"{w}: titre de plus de {MAX_TITRE} caractères")
        if not 1 <= len(s["points"]) <= 6:
            errs.append(f"{w}: {len(s['points'])} point(s) — 1 à 6")
        elif not 3 <= len(s["points"]) <= 5 and not s["annexe"]:
            alertes.append(f"{w}: {len(s['points'])} point(s) — 3 à 5 conseillés")
        for niv, t in s["points"]:
            if len(plat(t)) > MAX_POINT:
                errs.append(f"{w}: point de plus de {MAX_POINT} caractères : {t[:40]!r}…")
        if not s["notes"]:
            errs.append(f"{w}: notes de l'orateur (lignes « > ») manquantes")
        if s["duree"] and s["notes"]:
            debit = len(MOT.findall(s["notes"])) * 60 / s["duree"]
            if debit > DEBIT_MAX:
                alertes.append(f"{w}: notes à {debit:.0f} mots/min pour {mmss(s['duree'])} (débit posé ≈ {DEBIT}) : "
                               "raccourcir les notes ou allonger la durée")
        if s["figure"]:
            f = (md.parent / s["figure"][1])
            if not f.exists():
                errs.append(f"{w}: figure introuvable : {s['figure'][1]} (chemin relatif à {md.parent.name}/)")
            elif f.suffix.lower() not in (".png", ".jpg", ".jpeg"):
                errs.append(f"{w}: figure {f.name} : PNG ou JPEG")
        if aliases is not None:
            for a in REF.findall(" ".join([s["notes"]] + [t for _, t in s["points"]])):
                if a not in aliases:
                    errs.append(f"{w}: référence « {a} p.N » : alias inconnu du registre")
    total = sum(s["duree"] or 0 for s in slides if not s["annexe"])
    mots = sum(len(MOT.findall(s["notes"])) for s in slides if not s["annexe"])
    if d_min and mots * 60 / DEBIT > d_min:
        alertes.append(f"temps : {mots} mots de notes ≈ {mmss(round(mots * 60 / DEBIT))} à {DEBIT} mots/min, "
                       f"plus que {mmss(d_min)}")
    if d_min:
        if total > d_min:
            errs.append(f"temps : {mmss(total)} prévues pour {mmss(d_min)} disponibles")
        elif total < 0.8 * d_min:
            alertes.append(f"temps : {mmss(total)} prévues, moins de 80 % de {mmss(d_min)}")
    orateurs = sorted({s["orateur"] for s in slides if s["orateur"]})
    oui = lambda k: meta.get(k, "non").lower() in ("oui", "yes", "true")
    for s in slides:
        w = f"diapo {s['num']} (l.{s['ligne']})"
        if s["annexe"] and not oui("annexes"):
            errs.append(f"{w}: annexe sans « annexes: oui » en tête (seulement si les consignes ou l'utilisateur en demandent)")
        if REFS.search(s["titre"]) and not oui("references"):
            errs.append(f"{w}: diapositive de références sans « references: oui » en tête "
                        "(seulement si les consignes ou l'utilisateur en demandent ; sinon les sources vont dans les notes)")
    if meta.get("modele") and not (md.parent / meta["modele"]).is_file():
        errs.append(f"en-tête : modèle {meta['modele']!r} introuvable (chemin relatif à oral/)")
    n_annexes = sum(s["annexe"] for s in slides)
    rep = "".join(f", {o} {mmss(sum(s['duree'] or 0 for s in slides if s['orateur'] == o and not s['annexe']))}"
                  for o in orateurs)
    resume = (f"{len(slides) - n_annexes} diapositive(s) + {n_annexes} annexe(s), "
              f"{mmss(total)} / {mmss(d_min or 0)}{rep}")
    return errs, alertes, resume


# ----------------------------------------------------------------------------- génération
def _runs(par, texte: str, taille: int):
    from pptx.util import Pt
    for k, morceau in enumerate(re.split(r"\*\*", texte.replace("`", ""))):
        if not morceau:
            continue
        r = par.add_run()
        r.text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", morceau)
        if taille:
            r.font.size = Pt(taille)
        r.font.bold = bool(k % 2)


def construire(md: Path, sortie: Path) -> int:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    meta, slides, errs = lire(md)
    if errs:
        raise ValueError("; ".join(errs[:5]))
    modele = meta.get("modele")          # design demandé par l'utilisateur : son modèle .pptx, sinon le style par défaut
    if modele:
        prs = Presentation(str(md.parent / modele))
        ids = prs.slides._sldIdLst          # le modèle peut contenir des diapositives : on les retire
        for sid in list(ids):
            prs.part.drop_rel(sid.rId)
            ids.remove(sid)
    else:
        prs = Presentation()
        prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    W = prs.slide_width
    t = prs.slides.add_slide(prs.slide_layouts[0])
    t.shapes.title.text = plat(meta.get("titre", ""))
    sous = [x for x in (meta.get("sous_titre"), meta.get("auteurs")) if x]
    t.placeholders[1].text = "\n".join(sous)
    if not modele:                       # avec un modèle, sa mise en page est gardée telle quelle
        for ph, haut, h in ((t.shapes.title, 2.0, 1.8), (t.placeholders[1], 4.0, 1.5)):   # les 4 cotes, sinon top = 0
            ph.left, ph.top, ph.width, ph.height = Inches(0.8), Inches(haut), W - Inches(1.6), Inches(h)
    for s in slides:
        sl = prs.slides.add_slide(prs.slide_layouts[1])
        titre = plat(s["titre"])
        if s["annexe"] and not titre.lower().startswith("annexe"):
            titre = "Annexe · " + titre
        sl.shapes.title.text = titre
        ti = sl.shapes.title
        corps = sl.placeholders[1]
        if not modele:
            ti.left, ti.top, ti.width, ti.height = Inches(0.6), Inches(0.35), W - Inches(1.2), Inches(1.1)
            for p in ti.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(32)
            larg = Inches(6.6) if s["figure"] else W - Inches(1.2)
            corps.left, corps.top, corps.width, corps.height = Inches(0.6), Inches(1.6), larg, Inches(5.4)
        elif s["figure"]:                    # place pour la figure à droite
            corps.width = int(W * 0.5) - corps.left
        tf = corps.text_frame
        tf.word_wrap = True
        for k, (niv, texte) in enumerate(s["points"]):
            par = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            par.level = niv
            _runs(par, texte, (24 if niv == 0 else 20) if not modele else None)
        if s["figure"]:
            from PIL import Image
            leg, chemin = s["figure"]
            f = md.parent / chemin
            with Image.open(f) as im:
                w, h = im.size
            H = prs.slide_height
            bw, bh = int(W * 0.42), int(H * 0.61)
            k = min(bw / w, bh / h)
            pw, ph = int(w * k), int(h * k)
            xg, yh = int(W * 0.548), int(H * 0.227)
            sl.shapes.add_picture(str(f), xg + (bw - pw) // 2, yh, pw, ph)
            if leg:
                tb = sl.shapes.add_textbox(xg, yh + ph + Inches(0.05), bw, Inches(0.6))
                tb.name = "legende"
                tb.text_frame.word_wrap = True
                _runs(tb.text_frame.paragraphs[0], leg, 14)
        tete = " · ".join(x for x in (s["orateur"], mmss(s["duree"]) if s["duree"] else "secours") if x)
        sl.notes_slide.notes_text_frame.text = f"[{tete}] " + plat(s["notes"])
    sortie.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(sortie))
    return len(prs.slides)


# ----------------------------------------------------------------------------- fidélité
def lire_pptx(f: Path) -> list[dict]:
    from pptx import Presentation
    out = []
    for sl in Presentation(str(f)).slides:
        titre = sl.shapes.title.text if sl.shapes.title is not None else ""
        points, legende, images = [], "", 0
        for sh in sl.shapes:
            if sh.shape_type == 13:
                images += 1
            elif sh.is_placeholder and sh.placeholder_format.idx == 1 and sh.has_text_frame:
                points = [(p.level, "".join(r.text for r in p.runs)) for p in sh.text_frame.paragraphs if p.runs]
            elif sh.name == "legende" and sh.has_text_frame:
                legende = sh.text_frame.text
        notes = sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else ""
        out.append({"titre": titre, "points": points, "images": images, "legende": legende,
                    "notes": re.sub(r"^\[[^\]]*\]\s*", "", notes)})
    return out


def fidelite(md: Path, pptx: Path) -> tuple[list[str], str]:
    meta, slides, errs = lire(md)
    if errs:
        return [f".md : {e}" for e in errs], ""
    pp = lire_pptx(pptx)
    errs = []
    if len(pp) != len(slides) + 1:
        errs.append(f"{len(pp)} diapositive(s) dans le .pptx pour 1 + {len(slides)} dans le .md")
    if pp and plat(pp[0]["titre"]) != plat(meta.get("titre", "")):
        errs.append(f"titre : {pp[0]['titre']!r} ≠ {meta.get('titre')!r}")
    for s, p in zip(slides, pp[1:]):
        w = f"diapo {s['num']}"
        t = plat(s["titre"])
        if plat(p["titre"]) not in (t, plat("Annexe · " + t)):
            errs.append(f"{w}: titre {p['titre']!r} ≠ {t!r}")
        att = [(n, plat(x)) for n, x in s["points"]]
        vu = [(n, plat(x)) for n, x in p["points"]]
        if att != vu:
            manq = [x for x in att if x not in vu]
            errs.append(f"{w}: points différents" + (f" (absent : {manq[0][1][:50]!r})" if manq else " (ordre, niveau ou ajout)"))
        if plat(p["notes"]) != plat(s["notes"]):
            errs.append(f"{w}: notes de l'orateur différentes")
        if p["images"] != (1 if s["figure"] else 0):
            errs.append(f"{w}: {p['images']} figure(s) dans le .pptx, {1 if s['figure'] else 0} dans le .md")
        if s["figure"] and plat(p["legende"]) != plat(s["figure"][0]):
            errs.append(f"{w}: légende de la figure différente")
    return errs, f"{len(pp)} diapositive(s) comparées (titre, points, notes, figures)"


# ----------------------------------------------------------------------------- aperçu
def en_pdf(pptx: Path, dossier: Path) -> Path:
    soffice = programme("soffice", "libreoffice")
    if not soffice:
        raise RuntimeError("LibreOffice introuvable : pas d'aperçu du .pptx (le contrôle de fidélité suffit)")
    dossier.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([soffice, "-env:UserInstallation=" + Path(prof).as_uri(), "--headless", "--convert-to", "pdf",
                        "--outdir", str(dossier), str(pptx)], capture_output=True, timeout=300)
    out = dossier / f"{pptx.stem}.pdf"
    if not out.exists():
        raise RuntimeError("conversion LibreOffice échouée")
    return out
