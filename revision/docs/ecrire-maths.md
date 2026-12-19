# Écrire les formules (Markdown)

Les documents se lisent dans un terminal ou un éditeur Markdown : **les formules s'écrivent en Unicode**, jamais en LaTeX (`$`, `\frac`, `\sum` interdits dans les `.md`). La version PDF, si elle est demandée, les retranscrit en vraie notation.

| Écrire | Pour |
|---|---|
| `x², xᵢ, x_{i+1}` | exposants, indices (forme `_{…}` si l'indice n'existe pas en Unicode) |
| `√2, ∑ᵢ, ∏, ∫` | racine, somme, produit, intégrale |
| `≤ ≥ ≠ ≈ ∈ ∉ ⊂ ∪ ∩ ∀ ∃ → ⇒ ⇔ ∞ ×  ·` | relations, quantificateurs, flèches |
| `ℝ, ℕ, ℝⁿ, f : ℝⁿ → ℝᵐ` | ensembles, fonctions |
| `(a − b)/(c + d)` | fractions sur une ligne, parenthèses explicites |
| `‖x‖, |x|, ⌈x⌉` | normes, valeurs absolues, arrondis |
| `α β γ δ ε λ μ σ φ ω` | lettres grecques |
| `argmin_{x ∈ X} f(x)` | opérateurs avec indice |

- Un calcul de plusieurs étapes va dans un bloc de code, une étape par ligne, alignée sur `=`, la règle à droite entre parenthèses.
- Matrices et tableaux de valeurs : bloc de code aligné, ou tableau Markdown.
- Pseudo-code d'un algorithme : bloc de code, lignes numérotées, mots-clés en minuscules (`pour`, `si`, `tant que`, `retourner`).
