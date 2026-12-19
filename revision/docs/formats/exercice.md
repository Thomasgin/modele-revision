# Format : réserve d'exercices (`exercices/NN_alias.md`)

Exercices **inédits** sur le modèle d'un TD, d'une annale ou d'une méthode de fiche, écrits par `exo-maker`, vérifiés par `scripts/exercices/NN_alias.py`, relus par `relecteur` (mode `exercices`). `NN_alias` est l'unité modèle (TD ou cours). On ajoute à la suite ; les identifiants sont continus dans tout le projet (`EX-001`, `EX-002`…).

```markdown
## EX-007 · diff 2 · modèle : td-moo-1 ex1 q2 · tags : dominance-pareto, front-pareto
**Énoncé** : autonome, données complètes, questions numérotées.

<details><summary>Indice 1 — méthode</summary>quelle notion, quelle recette (sans calcul)</details>
<details><summary>Indice 2 — première étape</summary>la première étape écrite</details>
<details><summary>Indice 3 — presque tout</summary>tout sauf la dernière ligne</details>
<details><summary>Solution</summary>

Calcul ou raisonnement pas à pas (une étape par ligne) ; **résultats en gras** ; piège.
Vérifié : `scripts/exercices/NN_alias.py` (EX-007) ✓
</details>
```

- **Difficulté** : 1 = application directe d'une méthode ; 2 = deux méthodes enchaînées ou un paramètre ; 3 = piège ou cas limite (égalités, contrainte active, objectif à maximiser).
- **Données** : choisies pour que le calcul à la main soit faisable et propre ; jamais celles d'un TD ou d'une annale.
- **Indices** : gradués, aucun ne donne la réponse finale.
- **Figures** : un énoncé qui s'appuie sur un graphe, une courbe ou un schéma en donne la figure (selon `docs/formats/figures.md`, `exercices/figures/`) ; la solution aussi si l'exercice demande un tracé.
- **Vérification** : un bloc `# EX-007` + `assert` par résultat dans le script ; `./verif scripts/exercices/NN_alias.py` doit passer avant que l'exercice soit posé.
- **Question de cours ou de réflexion** (pas de calcul) : la solution est une réponse modèle + points attendus, chacun avec `alias p.N`.
