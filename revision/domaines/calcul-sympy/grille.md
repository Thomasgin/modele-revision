## Grille du relecteur — module `calcul-sympy`

1. **Recalcul indépendant** : refaire chaque résultat dans `scripts/**/rev_*.py`, **sans lire** les scripts de l'auteur, puis comparer.
2. **Assert** : chaque résultat annoncé dans le document correspond à un `assert` (ou `verifier()`) qui passe. Un résultat seulement affiché ne compte pas.
3. **Conventions** : sens de l'optimisation, notations et définitions conformes à `conventions.md` (une convention « à valider » utilisée est signalée).
4. **Étapes** : chaque étape du raisonnement est justifiée ; pas de saut qui cache une erreur.
5. **Cas limites** : domaine de définition, division par zéro, solutions multiples, contraintes actives.
6. **Résultats numériques** : précision suffisante et cohérente avec l'énoncé.

Classement : résultat faux = **bloquant** ; étape non justifiée ou convention non conforme = **important** ; présentation = **mineur**.
