# Format : diaporama de l'oral (`oral/diaporama.md`)

Le `.md` est la vérité : le `.pptx` en est **généré** (`./pdf diaporama construire`), jamais retouché à la main. Pour changer une diapositive, on change le `.md`, on le fait relire, on régénère.

## Structure

```markdown
---
titre: Simuler l'équation de Schrödinger sur un ordinateur quantique
sous_titre: ING3 · Algorithmes quantiques
auteurs: Prénom Nom & Prénom Nom
duree_min: 15
---

## 1. Le problème : faire évoluer une fonction d'onde
<!-- duree=1:30 orateur=A consigne=A -->
- ψ(x, 0) connu, ψ(x, t) cherché
- Solutions exactes rares : on simule
- Coût classique exponentiel en nombre de particules
![Coût de la simulation classique](figures/cout.png)

> ψ(x, t) décrit une particule… (ce que l'orateur dit, phrases complètes)
> Transition : « Voyons comment on le fait classiquement. »

## A1. Annexe · QFT à 2 qubits
<!-- annexe orateur=A -->
- …

> Si le jury demande pourquoi…
```

## Règles (contrôlées par `./pdf diaporama controler`)

- **En-tête** entre `---` : `titre` et `duree_min` obligatoires ; `sous_titre`, `auteurs` facultatifs. Il donne la diapositive de titre (pas de `##` pour elle).
- **Une diapositive = un titre `## N. Titre`** (numéro, point, titre de 80 caractères au plus). Les annexes sont numérotées `A1.`, `A2.`… et vont à la fin.
- **Ligne de réglage** juste sous le titre : `<!-- duree=M:SS orateur=X consigne=Y -->`. `duree` obligatoire hors annexe ; `annexe` marque une diapositive de secours (hors temps) ; `orateur` (oral à plusieurs) et `consigne` (lettre ou numéro du critère des consignes couvert) facultatifs.
- **1 à 6 points** (`- `), 3 à 5 conseillés, 120 caractères au plus chacun ; un sous-point s'écrit `  - ` (deux espaces). Pas de phrase complète : le support accompagne le discours.
- **Au plus une figure** `![légende](chemin)`, chemin relatif à `oral/` ; le fichier doit exister (PNG ou JPEG). Une figure se produit par script (`scripts/oral/`), jamais dessinée à la main.
- **Notes de l'orateur obligatoires** hors titre : lignes `> `, ce qui est dit à l'oral, en phrases complètes, avec les chiffres et les sources (`alias p.N` ou référence bibliographique). Elles finissent par la transition vers la diapositive suivante quand il y en a une.
- **Temps** : alerte si les notes d'une diapositive dépassent 150 mots par minute de sa durée (débit posé ≈ 130). La somme des `duree` hors annexe est au plus `duree_min`, et au moins 80 % de `duree_min` (sinon alerte). Viser une minute de marge.
- **Références** : une diapositive dont le titre contient « Références » ou « Bibliographie » est attendue dès qu'une source extérieure au cours est citée (alerte sinon).

## Génération (`./pdf diaporama construire oral/diaporama.md`)

Diaporama 16:9 sobre : diapositive de titre, puis une diapositive par `##` (titre, points, figure à droite s'il y en a une), notes de l'orateur dans les notes PowerPoint, précédées de `[orateur · durée]`. Les annexes portent « Annexe » en tête du titre. Sortie : `oral/diaporama.pptx` (ou `-o`).

## Fidélité (`./pdf fidelite oral/diaporama.md oral/diaporama.pptx`)

Même nombre de diapositives ; pour chacune, dans l'ordre : même titre, mêmes points, mêmes notes, même nombre de figures. Code 1 au moindre écart : on régénère, on ne corrige jamais le `.pptx`.

## Aperçu (`./pdf apercu oral/diaporama.pptx [1-3]`)

Si LibreOffice est installé : PDF puis PNG dans `journal/apercus/`, pour regarder la mise en page (texte qui déborde, figure trop petite).
