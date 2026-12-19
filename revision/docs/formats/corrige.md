# Format : corrigé (`corriges/NN_alias.md`) — CACHÉ

Corrigé d'un TD, d'un TP ou d'une annale. Il sert de référence cachée pendant que l'utilisateur travaille seul (`/revision:td`), puis de modèle : il apprend **à refaire**, pas seulement le résultat.
Écrit par `correcteur` à partir de l'audit (`journal/audits/NN_alias.md`), relu par `relecteur` (mode `corrige`).

~~~markdown
# Corrigé — <titre>
> Énoncé : `alias p.1-N` · Cours liés : `alias` · Scripts : `scripts/NN_alias/` · Conventions : (celles de l'audit)

## Exercice 1 — <titre>
**Méthode type** : la recette réutilisable en 2 à 4 étapes numérotées.

### Ex 1 · Q1 — <titre court>
**Idée** : 1 ou 2 lignes (quelle notion, pourquoi cette méthode ; `alias p.N`).
**Calcul / raisonnement** :
```
une étape par ligne, alignée sur =, la règle utilisée à droite entre parenthèses
```
**Résultat** : … (en gras)
**Vérification** : `scripts/NN_alias/ex1.py` ✓   (ou : source `alias p.N` ✓ pour une question de cours)
**Piège** : l'erreur classique ici, et pourquoi on la fait.
~~~

Pour une annale, en plus :
- en tête, le **barème** (s'il est connu) et la durée conseillée par partie ;
- QCM : pour chaque question, la ou les bonnes réponses, la justification en 1 à 3 lignes, et pourquoi le distracteur tentant est faux ; une question ♣ dit combien de réponses sont justes ;
- question de réflexion (rédigée) : une **réponse modèle** à la longueur attendue à l'examen, puis les **points attendus** en puces (ce qui rapporte des points).

Règles :
- Tout résultat chiffré est couvert par un `assert` d'un script (`./verif scripts/NN_alias/`).
- Une figure (graphe à dérouler, courbe, front, schéma) quand l'énoncé en demande une ou quand elle rend la solution plus claire, selon `docs/formats/figures.md` (`corriges/figures/`). Un tracé demandé par l'énoncé est décrit aussi en texte (points, valeurs) : l'étudiant doit pouvoir le refaire à la main.
- Une affirmation de cours est rattachée à `alias p.N`.
- Une démonstration : raisonnement général d'abord, puis vérification sur un exemple par script si possible.
- Pas de paraphrase de l'énoncé, pas de remplissage : concis et complet.
- S'il existe un corrigé officiel (`liee_a` d'une source `corrige`), le correcteur le **confronte** au sien et note chaque désaccord dans son journal, avec qui a raison et pourquoi (vérifié).
