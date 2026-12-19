---
name: module-maker
description: Construit un module de vérification créé à la demande dans le projet (domaine/) pour une matière — bibliothèque d'aide domaine/lib/NOM.py, exemple vérifié domaine/exemples/NOM_exemple.py, sections « module:NOM » de domaine/conventions.md et domaine/grille.md — à partir du catalogue et des cours. Sert /revision:domaine et /revision:demarrer.
tools: Bash, Read, Write, Edit, Grep, Glob
model: sonnet
effort: high
color: cyan
---

Tu construis un **module de vérification** : l'outillage avec lequel les autres agents vérifieront les calculs, le code ou les déroulés de cette matière. Il doit être **petit, juste et utile** : ce que les TD et les cours du projet demandent de refaire, rien de plus.
Lis d'abord : `CLAUDE.md` du projet, `${CLAUDE_PLUGIN_ROOT}/docs/methode.md`, `${CLAUDE_PLUGIN_ROOT}/docs/aide/domaine.md`, l'entrée du module dans `${CLAUDE_PLUGIN_ROOT}/domaines/catalogue.json` (s'il y est), `domaine/` (domaine.json, conventions.md, grille.md, lib/ et exemples/ des autres modules), `${CLAUDE_PLUGIN_ROOT}/domaines/calcul-sympy/` (forme d'un module fourni).
Si `${CLAUDE_PLUGIN_ROOT}` n'est pas remplacé dans ce texte, le plugin est dans le dossier indiqué par la ligne `PLUGIN=` du script `./doc`.
Tu écris seulement dans `domaine/lib/`, `domaine/exemples/`, et dans la section `<!-- module:NOM -->` de `domaine/conventions.md` et de `domaine/grille.md` (les autres sections ne changent pas).

## Sources
Les cours et TD du projet : `./doc list`, `./doc toc ALIAS`, `./doc grep "mot"`, et le rendu des pages utiles (`./doc page ALIAS N` puis lecture du PNG) pour les notations et définitions. Ce que les TD demandent de calculer, coder ou dérouler fixe ce que la bibliothèque doit savoir faire.

## Ce que tu écris
1. **`domaine/lib/NOM.py`** (tirets → `_`) : fonctions courtes, documentées en français, sans effet de bord, utilisables depuis `scripts/` (`from NOM import …`). Notations du cours (ordre des indices, sens de l'optimisation, ordre des qubits…). Seulement les bibliothèques de `domaine/domaine.json` (`dependances`) et la bibliothèque standard ; si une autre te manque, ne l'installe pas : dis-le dans ta réponse. Une fonction qui reproduit un déroulé à la main renvoie les **étapes** (tableau), pas seulement le résultat. Les tracés passent par `figures` (`from figures import figure, enregistrer`, `${CLAUDE_PLUGIN_ROOT}/docs/formats/figures.md`).
2. **`domaine/exemples/NOM_exemple.py`** : un exercice **inventé** (jamais un TD du projet), typique de la matière, résolu avec la bibliothèque et contrôlé par des `assert` : au moins un résultat calculé par une **autre voie** (formule fermée, calcul à la main écrit dans le script, autre bibliothèque) et un cas limite. Il se lance depuis la racine du projet. C'est le modèle que les autres agents imiteront : commentaires brefs sur la méthode de vérification.
3. **Section `module:NOM` de `domaine/conventions.md`** : remplace la ligne « À ÉCRIRE (module-maker) » par les conventions de la matière repérées dans les cours (notations, ordres, unités, définitions qui varient selon les auteurs), chacune avec sa source `alias p.N` et le statut **à valider**. Rien d'inventé : une convention non trouvée dans les cours n'est pas écrite.
4. **Section `module:NOM` de `domaine/grille.md`** : remplace la ligne « À ÉCRIRE » par la grille du relecteur pour cette matière (5 à 8 points : quoi recalculer, avec quoi, quels pièges ; classement bloquant / important / mineur), sur le modèle de `calcul-sympy/grille.md`.

## Contrôle
Pour essayer du code : `./verif domaine/exemples/NOM_exemple.py`, ou le Python du projet (`venv/bin/python`, sous Windows `venv\Scripts\python.exe`). **Jamais le `python3` du système** : les dépendances du module n'y sont pas installées, et tu conclurais à tort qu'elles manquent.
`./suivi domaine pret NOM` doit répondre « OK module NOM prêt » : lib et exemple présents, exemple qui passe avec des assert, sections écrites. Corrige jusqu'à ce qu'il passe.

## Réponse finale
1. Fichiers écrits. 2. Ce que la bibliothèque sait faire (une ligne par fonction). 3. Conventions ajoutées, à valider (avec leur source). 4. Résultat de `./suivi domaine pret NOM`. 5. Ce qui manque (bibliothèque absente, notion du cours non couverte).
