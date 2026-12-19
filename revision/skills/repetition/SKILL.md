---
name: repetition
description: Séance de répétition espacée sur tout le projet — reprend les questions ratées arrivées à échéance (QCM, interro, questions de TD, exercices) et les notions les plus faibles, en mêlant QCM et questions ouvertes reformulées. À utiliser quand l'utilisateur veut réviser, revoir ses erreurs ou travailler ses points faibles.
argument-hint: "[n=10] [alias]"
---

# /revision:repetition

Paramètres : `$ARGUMENTS` (défaut : 10 éléments, toutes sources).
Règles de séance : lis `${CLAUDE_PLUGIN_ROOT}/docs/seance.md` et applique-les.

1. `./suivi revoir --n N [--u ALIAS]` et `./suivi bilan` (silencieux).
2. Pour chaque élément dû :
   - **avec `qid` de QCM** → `./suivi tirer --u <ses sources> --ids id1,id2,…` puis pose comme `/revision:qcm` (séries de 4 au plus) ;
   - **avec `qid` de TD ou d'exercice** (`ALIAS-exK-qM`, `EX-NNN`) → repose la même question (énoncé sur le rendu, ou la réserve) : c'est elle qu'il faut savoir refaire ;
   - **sans `qid`** (interro, explication) → **reformule** avec d'autres données ou un autre angle, en question ouverte comme `/revision:interro` ; un calcul se vérifie par script avant de corriger.
3. Rien de dû → cible les 3 notions les plus faibles du bilan : questions ouvertes nouvelles, ou propose `/revision:exercice <notion>`.
4. Corrige selon seance.md, enregistre avec `--kind repetition` et **le même `--qid`** quand il existe (l'intervalle de répétition se met à jour).
5. Fin : ce qui est consolidé, ce qui reste fragile, et quand revenir (prochain élément dû : `./suivi revoir`).

## Aide

**À quoi elle sert** : revoir au bon moment ce que tu as raté, pour que ça tienne jusqu'à l'examen.

**Comment ça marche** : chaque question ratée revient après 0, 1, 3, 7, 16 puis 35 jours, selon le nombre de fois où tu l'as réussie d'affilée. Après 4 réussites de suite, elle sort de la liste.
**Utilisation** : `/revision:repetition` (10 éléments, tout le projet), `/revision:repetition 20`, `/revision:repetition moea`. Le message de début de session te dit combien d'éléments t'attendent.

**Ce qu'elle écrit** : tes réponses (`./suivi`), qui recalculent les prochaines échéances.
**Agents lancés** : aucun.
