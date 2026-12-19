# Format : audit d'un énoncé (`journal/audits/NN_alias.md`)

Cahier des charges vérifiable d'un TD, d'un TP ou d'une annale, écrit par `auditeur` **sans aucune solution**. Il sert au `correcteur` (quoi produire) puis au `relecteur` (quoi contrôler).

```markdown
# Audit — NN alias (<fichier>)
_date_ · pages : N · cours liés : `alias` · type : td | tp | annale

## Objectif pédagogique
3 à 6 puces : ce que l'énoncé entraîne à faire, notions clés (`alias p.N`).

## Format (annale seulement)
Durée, documents autorisés, parties, barème connu, nombre de questions par type (QCM simple, QCM ♣, question rédigée, exercice).

## Données recopiées du rendu
Tableaux, valeurs, graphes, matrices, schémas : **exactement** comme sur le rendu des pages (`./doc page`), en texte.
Toute différence avec le texte extrait est signalée.

## Conventions à appliquer
Sens de l'optimisation, notations, définitions qui varient selon les auteurs… chacune avec sa source (`alias p.N`) et son statut dans `domaine/conventions.md` (validée / à valider / nouvelle).

## Tâches
### T1 — calcul | concept | qcm | redaction | algorithme | code — Ex 1 Q1 (p.N)
- Énoncé reformulé (1 ou 2 lignes)
- Attendu : forme du livrable et ce qui doit être vérifié (assert ou source) — **sans la valeur**
- Notions : `alias p.N` · étiquettes : `etiquette-1`, `etiquette-2`
- Méthode type : (nom de la recette)
- Ambiguïté et lecture retenue : …

## Points de vigilance pour la relecture
Pièges prévisibles (signe, sens min/max, ordre, unités, définition non standard).
```

Mode `conventions` (appelé une fois par projet) : l'auditeur parcourt les cours et complète `domaine/conventions.md` (statut « à valider ») au lieu d'écrire un audit.
