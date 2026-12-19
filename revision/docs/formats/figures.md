# Format : figures dans les documents

Fiches, corrigés, exercices, examens blancs et oral peuvent contenir des figures : courbes, histogrammes, nuages, fronts de Pareto, graphes et arbres, déroulés pas à pas, schémas électriques ou schémas-blocs, circuits. **Seulement quand une figure aide à comprendre** ce qu'un texte ou un tableau dit mal (une forme, une position, une évolution) : jamais pour décorer. Une fiche en a souvent 0 à 3.

## Règles
- **Produite par un script, jamais à la main.** Un script par document (ou par figure) dans `scripts/figures/` (`NN_alias_nom.py`), lancé par `./verif scripts/figures`. Le PNG va dans le dossier `figures/` du document : `fiches/figures/`, `corriges/figures/`, `exercices/figures/` (l'oral garde `oral/figures/` et `scripts/oral/`).
- **Enregistrée par `figures.enregistrer`** (aide commune du plugin, `revision/lib/figures.py`, importable depuis tout script lancé par `./verif`) : style commun, PNG en 200 dpi, et **marque** du script qui l'a produite dans le PNG. Une figure sans marque est refusée.
- **Données vérifiées** : les valeurs tracées viennent des calculs du document et sont contrôlées par des `assert` dans le script (ou importées d'un script vérifié). Une figure reprise d'un cours est **redessinée** par script (pas de copie d'écran), avec `source="alias p.N"` dans `enregistrer` et la référence dans la légende.
- **Dans le `.md`** : `![Légende complète](figures/NN_alias_nom.png)`, sur sa propre ligne, juste après le paragraphe qui la commente. La légende dit ce qu'on voit (axes, couleurs, ce qu'il faut remarquer) ; le texte autour dit ce qu'on doit en retenir. Les nombres importants restent écrits dans le texte : la figure illustre, elle ne remplace pas.
- **Lisible en noir et blanc et par tous** : palette commune, marqueurs ou styles de traits distincts en plus des couleurs, axes nommés avec unités, légende des courbes.

## Outils (bibliothèques `pip`, installées dans tout projet)
| Besoin | Outil |
|---|---|
| courbes, histogrammes, nuages, fronts, surfaces | matplotlib (`fig, ax = figure()`) |
| graphes, arbres, déroulés sur un graphe | networkx dessiné sur `ax` (`nx.draw(G, pos, ax=ax)`), positions fixées pour que la figure ne change pas d'une exécution à l'autre |
| schémas électriques, schémas-blocs, circuits logiques | schemdraw (`Drawing`, passé à `enregistrer`) |
| ce qui est propre à la matière (circuit quantique, automate…) | la bibliothèque du module (`domaine/lib/`), qui passe aussi par `enregistrer` |

Mermaid, Graphviz (`dot`) et TikZ ne sont pas utilisés : ils demandent un programme hors de Python, ou ne se contrôlent pas.

## Exemple de script
```python
import numpy as np
from figures import figure, enregistrer

f1 = np.linspace(0, 1, 101)
f2 = 1 - f1**2                                   # front exact du problème P (fiche §3)
assert f2[0] == 1 and abs(f2[-1]) < 1e-12        # bornes vérifiées
fig, ax = figure()
ax.plot(f1, f2, label="front de Pareto")
ax.set_xlabel("f1 (min)"); ax.set_ylabel("f2 (min)"); ax.legend()
enregistrer(fig, "fiches/figures/05_moea_front.png")
```

## Contrôles
- `./verif scripts/figures` : chaque script passe (et contient des `assert`).
- `./pdf figures DOC.md` : chaque figure a une légende, existe, est un PNG marqué par un script qui existe encore.
- Relecteur : la figure dit-elle la même chose que le texte et que la source (valeurs, axes, légende) ? Une figure fausse est une erreur **bloquante**, comme un calcul faux.
- PDF : le latexeur insère chaque figure (`\includegraphics`, légende en `\caption`) ; `./pdf fidelite` contrôle que le PDF contient autant de figures que le `.md`.
