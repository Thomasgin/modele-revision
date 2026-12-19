"""figures — aide commune aux scripts qui produisent les figures des documents (fiches, corrigés, exercices, oral).

Règle (docs/formats/figures.md) : une figure est produite par un script, jamais à la main ; ses données viennent
de calculs vérifiés (assert) ; elle est enregistrée par `enregistrer`, qui marque le PNG avec le script qui l'a
produite (contrôlé par ./pdf figures).

Utilisation, dans scripts/figures/NN_alias_nom.py (lancé par ./verif, depuis la racine du projet) :

    from figures import figure, enregistrer
    fig, ax = figure()                      # matplotlib, style commun
    ax.plot(x, y, label="front")
    assert abs(y[-1]) < 1e-12               # les données sont vérifiées, pas seulement tracées
    enregistrer(fig, "fiches/figures/05_moea_front.png", source="moea p.21")

Graphes : networkx dessine sur `ax` (nx.draw(G, pos, ax=ax)). Schémas : schemdraw (Drawing), passé tel quel
à enregistrer.
"""
from __future__ import annotations

import sys
from pathlib import Path

PALETTE = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#000000"]   # lisible par tous
CLE_SCRIPT, CLE_SOURCE = "revision-script", "revision-source"


def style() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from cycler import cycler
    plt.rcParams.update({
        "figure.dpi": 100, "savefig.dpi": 200, "savefig.bbox": "tight",
        "font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11, "legend.fontsize": 9,
        "axes.grid": True, "grid.alpha": 0.3, "axes.spines.top": False, "axes.spines.right": False,
        "axes.prop_cycle": cycler(color=PALETTE), "lines.linewidth": 1.8,
    })


def figure(largeur: float = 6.4, hauteur: float = 4.0, **kw):
    """(fig, ax) matplotlib au style commun. kw passés à plt.subplots (nrows, ncols…)."""
    style()
    import matplotlib.pyplot as plt
    return plt.subplots(figsize=(largeur, hauteur), **kw)


def _script() -> str:
    s = Path(sys.argv[0]).resolve()
    try:
        return s.relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return s.as_posix()


def marquer(chemin: str | Path, source: str = "", script: str | None = None) -> Path:
    """Inscrit dans un PNG déjà écrit le script qui l'a produit (et la source reprise, s'il y en a une)."""
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo
    p = Path(chemin)
    with Image.open(p) as im:
        assert im.format == "PNG", f"{p} : PNG attendu (format {im.format})"
        im.load()
        info = PngInfo()
        for k, v in im.info.items():
            if isinstance(v, str) and k not in (CLE_SCRIPT, CLE_SOURCE):
                info.add_text(k, v)
        info.add_text(CLE_SCRIPT, script or _script())
        if source:
            info.add_text(CLE_SOURCE, source)
        im.save(p, pnginfo=info)
    return p


def enregistrer(obj, chemin: str | Path, source: str = "") -> Path:
    """Écrit la figure en PNG (matplotlib Figure ou schemdraw Drawing) et la marque. `source` : `alias p.N`
    quand la figure redessine celle d'un cours."""
    p = Path(chemin)
    assert p.suffix.lower() == ".png", f"{p} : une figure s'enregistre en .png"
    p.parent.mkdir(parents=True, exist_ok=True)
    if hasattr(obj, "savefig"):
        obj.savefig(p)
        import matplotlib.pyplot as plt
        plt.close(obj)
    elif hasattr(obj, "save"):                       # schemdraw.Drawing
        obj.save(str(p), dpi=200)
    else:
        raise TypeError("enregistrer attend une figure matplotlib ou un dessin schemdraw")
    marquer(p, source)
    print(f"OK figure {p.as_posix()}")
    return p


def lire_marque(chemin: str | Path) -> dict:
    """{'script': …, 'source': …} lus dans le PNG (vide si la figure n'a pas été marquée)."""
    from PIL import Image
    with Image.open(chemin) as im:
        return {"script": im.info.get(CLE_SCRIPT, ""), "source": im.info.get(CLE_SOURCE, ""), "format": im.format}
