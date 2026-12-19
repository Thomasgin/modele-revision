"""verif — égalités robustes pour les scripts de vérification (module calcul-sympy).

Utilisation dans un script de scripts/ :
    import sys; sys.path.insert(0, "domaine/lib")
    from verif import egal, proche, verifier

Règle : un résultat n'est vérifié que par un assert (ou verifier(), qui affiche puis vérifie).
"""
from __future__ import annotations

import math

import numpy as np
import sympy as sp


def egal(a, b) -> bool:
    """Égalité exacte de deux expressions sympy (ou nombres), après simplification."""
    try:
        return sp.simplify(sp.sympify(a) - sp.sympify(b)) == 0
    except (sp.SympifyError, TypeError):
        return a == b


def proche(a, b, rel: float = 1e-9, abs_: float = 1e-12) -> bool:
    """Égalité numérique à une tolérance près ; accepte scalaires, listes, tableaux, expressions sympy numériques."""
    a = np.asarray([float(sp.N(x)) for x in np.ravel(a)], dtype=float) if not np.isscalar(a) else float(sp.N(a))
    b = np.asarray([float(sp.N(x)) for x in np.ravel(b)], dtype=float) if not np.isscalar(b) else float(sp.N(b))
    return bool(np.allclose(a, b, rtol=rel, atol=abs_)) if isinstance(a, np.ndarray) else math.isclose(a, b, rel_tol=rel, abs_tol=abs_)


def verifier(nom: str, obtenu, attendu, exact: bool = True) -> None:
    """Affiche le résultat puis l'assert : « OK nom : obtenu » ou une AssertionError explicite."""
    ok = egal(obtenu, attendu) if exact else proche(obtenu, attendu)
    assert ok, f"{nom} : obtenu {obtenu!r}, attendu {attendu!r}"
    print(f"OK {nom} : {obtenu}")
