---
name: domaine
description: Ajoute au projet un module de vérification adapté à la matière (code, SQL, optimisation, graphes, statistiques, apprentissage, logique, quantique… ou un nom libre) — proposé d'après les sources et le catalogue, créé dans domaine/ avec ses dépendances, construit par module-maker et contrôlé. À utiliser quand l'utilisateur veut vérifier autrement (exécuter du code, des requêtes, des déroulés), quand une matière nouvelle arrive, ou quand /revision:demarrer en propose un.
argument-hint: "[NOM | catalogue]"
---

# /revision:domaine

Paramètres : `$ARGUMENTS` — un nom de module (du catalogue ou libre), `catalogue` (seulement le montrer), ou rien (proposer d'après les sources). Réponds en français, en tutoyant l'utilisateur.
Tu es l'**orchestrateur** : la bibliothèque, l'exemple et les sections du module sont écrits par l'agent `revision:module-maker` (outil Agent, `subagent_type`). Règles : `${CLAUDE_PLUGIN_ROOT}/docs/methode.md` ; modules : `${CLAUDE_PLUGIN_ROOT}/docs/aide/domaine.md`.
Si `${CLAUDE_PLUGIN_ROOT}` n'est pas remplacé dans ce texte, le plugin est dans le dossier indiqué par la ligne `PLUGIN=` du script `./doc`.

## 1. Choisir
- `./suivi domaine liste` (modules déjà là), `./suivi domaine catalogue`, `./suivi domaine proposer` (mots-clés du catalogue trouvés dans les sources : un indice, pas une décision).
- Regarde aussi ce que les TD et annales demandent (`./doc list`, `./doc toc ALIAS`) : du code à exécuter, des requêtes, des déroulés sur graphe, des calculs statistiques ? Propose **un ou deux** modules, chacun avec sa raison en une ligne et les bibliothèques `pip` qu'il installera. Le catalogue n'est pas exhaustif : si rien ne convient, propose un **nom libre** (minuscules et tirets) avec des bibliothèques Python installables par `pip`, sans compilateur ni serveur (Windows compris). Rappelle que `sources` et `calcul-sympy` restent là.
- Fais choisir (AskUserQuestion, sinon en texte). **Rien ne s'installe sans accord.** En session non interactive : ne crée rien, `./suivi attente ajouter domaine "module proposé : NOM (raison)"` et arrête-toi.

## 2. Créer
`./suivi domaine ajouter NOM` (nom libre : `--dependances a,b`). Le squelette est posé dans `domaine/`, les dépendances installées dans le `venv/`, l'étape `module-NOM` mise en attente.

## 3. Construire — `revision:module-maker`
« Construis le module NOM (catalogue : oui/non). Matière : … Ce que les TD demandent : … » (10 à 20 minutes ; annonce-le). À son retour, contrôle toi-même : `./suivi domaine pret NOM` → « OK module NOM prêt », puis lis `domaine/exemples/NOM_exemple.py` : vérifie-t-il un résultat par une **autre voie** que la bibliothèque ? Sinon, renvoie-le à l'agent (deux retouches au plus).

## 4. Conventions
Les conventions ajoutées sont « à valider » : présente-les (les plus lourdes de conséquences d'abord, avec leur source `alias p.N`) et fais-les valider comme dans `/revision:demarrer` §5.4 ; ce qui reste à trancher : `./suivi attente ajouter valider-conventions "…"`.

## 5. Fin
- `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" claude_md.py` (le CLAUDE.md liste les modules) ; note le choix dans la section Décisions (date, module, raison).
- Résumé : module, ce que sa bibliothèque sait faire, conventions à valider, et ce qui change pour les agents (les corrigés et exercices de la matière seront vérifiés avec ce module).

## Aide

**À quoi elle sert** : ajouter au projet une façon de vérifier propre à ta matière (exécuter du code ou des requêtes SQL, refaire un déroulé sur un graphe, simuler un circuit quantique, recalculer une statistique…). Les modules ne sont pas écrits d'avance : ils sont créés pour ton projet, d'après tes cours.

**Utilisation** : `/revision:domaine` (proposition d'après tes sources), `/revision:domaine graphes`, `/revision:domaine mecanique-fluides` (nom libre), `/revision:domaine catalogue`.

**Ce qu'elle écrit** : dans `domaine/` : `domaine.json`, `lib/NOM.py`, `exemples/NOM_exemple.py`, une section de `conventions.md` et de `grille.md` ; les bibliothèques Python dans `venv/` (avec ton accord).
**Agent lancé** : module-maker (10 à 20 minutes).
