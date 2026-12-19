"""Exemple de script de vérification (module calcul-sympy) : un énoncé, un calcul refait, des assert.

Énoncé fictif : minimiser f(x) = (x - 2)^2 + 1 sur R ; puis dire si a = (1, 3) domine b = (2, 3)
(deux objectifs à minimiser).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
import sympy as sp  # noqa: E402

from verif import verifier  # noqa: E402

x = sp.symbols("x", real=True)
f = (x - 2) ** 2 + 1
xs = sp.solve(sp.diff(f, x), x)
verifier("point critique", xs, [2])
verifier("minimum de f", f.subs(x, 2), 1)
assert sp.diff(f, x, 2) > 0                     # convexe : le point critique est bien un minimum


def domine(a, b):
    """a domine b (minimisation) : a ≤ b partout et a < b au moins une fois."""
    return all(u <= v for u, v in zip(a, b)) and any(u < v for u, v in zip(a, b))


assert domine((1, 3), (2, 3)) and not domine((2, 3), (1, 3))
assert not domine((1, 4), (2, 3)) and not domine((2, 3), (1, 4))   # incomparables
print("OK dominance")
