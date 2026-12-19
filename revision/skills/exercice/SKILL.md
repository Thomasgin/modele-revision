---
name: exercice
description: Exercice d'entraînement inédit sur le modèle d'un TD, d'une annale ou d'une méthode du cours — tiré de la réserve exercices/ ou créé par l'exo-maker, solution toujours vérifiée avant d'être posé ; l'utilisateur le fait, Claude corrige après la tentative. À utiliser quand l'utilisateur veut un exercice, s'entraîner sur une notion ou refaire un type de question de TD.
argument-hint: "[notion|alias] [n=1] [diff=1-3]"
---

# /revision:exercice

Paramètres : `$ARGUMENTS` (défauts : 1 exercice, la notion la plus faible, difficulté adaptée).
Règles de séance : lis `${CLAUDE_PLUGIN_ROOT}/docs/seance.md` et applique-les.

## 1. Choisir (silencieux)
- Notion non donnée : `./suivi bilan` → l'étiquette la plus faible (au moins 2 réponses) ; sinon le dernier chapitre étudié.
- Difficulté (sauf `diff=`) : 1 si le score de la notion est < 50 %, 2 si < 80 %, 3 sinon.
- **Réserve** : `exercices/*.md` (Grep de l'étiquette et de `diff N`). Prends un exercice **pas encore fait** (`./suivi historique --u ALIAS --kind exercice` : ses `EX-…`).
- Réserve vide ou épuisée → agent `revision:exo-maker` : « Ajoute N exercices à exercices/NN_alias.md sur <étiquettes>, difficulté d, modèle <ALIAS exK qM> ». Puis `./verif scripts/exercices/NN_alias.py` doit passer **avant** de poser. Pour 3 exercices ou plus d'un coup, fais-les relire (`revision:relecteur`, mode exercices) avant de les poser.
- Exercice très court créé à la volée (sans agent) : écris d'abord la solution et son script dans `journal/brouillons/`, `./verif` doit passer, puis pose.

## 2. Poser
Seulement l'énoncé : jamais les `<details>` (indices, solution). Une question à la fois si l'exercice en a plusieurs.

## 3. Corriger et enregistrer
Selon seance.md. `indice` donne les indices 1, 2, 3 de la réserve, dans l'ordre. Enregistrement : `--kind exercice --qid EX-NNN` (le `--u` est l'unité modèle de l'exercice).

## 4. Fin
Méthode type à retenir (1 ou 2 lignes) ; propose un exercice de difficulté supérieure, ou une autre notion faible.

## Aide

**À quoi elle sert** : t'entraîner sur des exercices nouveaux, du même type que ceux des TD et de l'examen, avec une solution vérifiée.

**Utilisation** : `/revision:exercice` (ta notion la plus faible), `/revision:exercice dominance-pareto`, `/revision:exercice td-moo-1 n=3 diff=2`.
Pendant la séance : `indice`, `solution`, `passe`, `explique`, `plus dur`, `stop`.

**Ce qu'elle écrit** : tes scores (`./suivi`) ; de nouveaux exercices dans `exercices/` et `scripts/exercices/` si la réserve est vide.
**Agents lancés** : exo-maker si la réserve ne suffit pas (quelques minutes) ; relecteur pour un lot de 3 ou plus.
