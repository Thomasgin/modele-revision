---
name: interro
description: Interrogation sur un chapitre, une question à la fois — définition, compréhension (« pourquoi… »), calcul court sur papier, application, comparaison, piège (« où est l'erreur ? ») — notée ✅/🟡/❌ avec correction, une relance, difficulté adaptative et enregistrement pour la répétition espacée. À utiliser quand l'utilisateur veut être interrogé, questionné, testé ou faire une colle.
argument-hint: "<alias|tout> [focus=cours|calcul|mixte] [n=10]"
---

# /revision:interro

Paramètres : `$ARGUMENTS` (défauts : focus mixte, 10 questions ; sans alias, le dernier chapitre étudié d'après `./suivi bilan`).
Règles de séance : lis `${CLAUDE_PLUGIN_ROOT}/docs/seance.md` et applique-les.

## Préparation (silencieuse)
- `fiches/NN_alias.md` (notions, méthodes, pièges, questions clés) et `questions-cours/NN_alias.json` s'il existe (questions d'examen et leurs attendus) ; sans fiche, le cours sur le rendu des pages (préviens que les questions viendront du cours seul).
- `./suivi bilan --u ALIAS` et `./suivi revoir --u ALIAS` : 2 ou 3 questions sur les notions faibles ou dues.
- Formats de l'examen (`CLAUDE.md`) : si l'examen a des questions rédigées, au moins un tiers de questions où il faut **expliquer avec ses mots** ; s'il a des exercices, des calculs courts.

## Types de questions (alterner)
- **Définition** — « Qu'est-ce qu'une solution Pareto-optimale ? » (réponse attendue : la définition du cours, avec ses conditions).
- **Compréhension** — « Pourquoi la somme pondérée ne trouve-t-elle pas tout le front quand il n'est pas convexe ? »
- **Calcul court** (de tête ou sur papier, 3 minutes au plus) — **calculé par script avant de corriger**.
- **Application** — « Sur ces 4 points, lesquels sont non dominés ? »
- **Comparaison** — « NSGA-II ou somme pondérée : quand choisir l'un ou l'autre ? »
- **Piège** — une affirmation ou un calcul faux de 5 lignes au plus : « Où est l'erreur ? »

## Déroulé
- Difficulté adaptative : commencer moyen ; 2 bonnes réponses d'affilée → plus difficile ; une erreur → une sous-question plus simple.
- Après chaque réponse : verdict, ce qui est juste puis ce qui manque, **réponse modèle** (3 à 6 lignes, `alias p.N` ou `fiche §…`) ; si 🟡 : une relance, on note la réponse finale.
- Enregistrer : `--kind interro` (seance.md §5).
- Toutes les 5 questions : mini-bilan en 2 lignes. Commandes : seance.md §6, plus `focus <notion>`.

## Fin
seance.md §9.

## Aide

**À quoi elle sert** : te faire interroger comme en colle, une question à la fois, avec correction immédiate.

**Utilisation** : `/revision:interro moo-intro`, `/revision:interro moea focus=calcul n=5`, `/revision:interro tout`.
Pendant la séance : `indice`, `passe`, `explique`, `plus dur`, `plus facile`, `focus <notion>`, `stop`.

**Ce qu'elle écrit** : tes réponses et scores (`./suivi`), qui alimentent la répétition espacée.
**Agents lancés** : aucun.
