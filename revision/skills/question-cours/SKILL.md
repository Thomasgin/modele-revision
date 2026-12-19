---
name: question-cours
description: Entraînement aux questions de cours à réponse rédigée — l'utilisateur rédige une réponse comme à l'examen, notée selon la grille d'attendus de la banque (points présents, partiels, manquants ou faux, structure), puis réponse modèle et enregistrement pour la répétition espacée. Mode plan pour les dissertations. À utiliser quand l'utilisateur veut s'entraîner à rédiger, aux questions de réflexion ou de cours.
argument-hint: "[alias|tout|notion] [n=3] [plan]"
---

# /revision:question-cours

Paramètres : `$ARGUMENTS` (défauts : le chapitre de la prochaine tâche du plan, sinon le dernier étudié ; 3 questions).
Règles de séance : lis `${CLAUDE_PLUGIN_ROOT}/docs/seance.md` et applique-les. Format de la banque : `${CLAUDE_PLUGIN_ROOT}/docs/formats/questions-cours.md`.

## 1. Préparer (silencieux)
- Banque absente (`questions-cours/NN_alias.json`) : la fiche doit être validée (sinon propose `/revision:cours ALIAS`). Lance `revision:cours-maker` : « Crée questions-cours/NN_alias.json à partir de fiches/NN_alias.md et des annales. » Contrôle `./suivi valider questions-cours/NN_alias.json` → VALIDE, puis relecture `revision:relecteur` (mode questions-cours) avec la même règle de retouche que `/revision:cours` §2. Préviens : 10 à 15 minutes. Puis, si `./suivi attente` contient `questions-cours` : `./suivi attente retirer questions-cours`.
- Tirage : `./suivi tirer --banque cours --u ALIAS --n N [--type …]` (inédites et ratées d'abord) ; notion donnée → filtre sur l'étiquette. **Ne montre jamais la grille ni le modèle avant la réponse.**

## 2. Poser
La question telle qu'à l'examen, la longueur attendue (« 6 à 10 lignes ») et, si l'examen a une durée, le temps conseillé (points de la question × durée / total). Une question à la fois.

## 3. Noter selon la grille
- Pour **chaque attendu** : ✅ présent (son poids), 🟡 partiel ou imprécis (la moitié), ❌ absent (0). Une affirmation **fausse** ajoutée : signalée, −0,5 au plus. Ce qui est juste mais hors grille : signalé, sans point.
- Présente : la note `x / bareme`, le tableau des attendus (✅/🟡/❌ et une ligne d'explication pour ce qui manque), la **structure** (l'ordre suivait-il la logique attendue ?), puis la **réponse modèle** et les `erreurs` classiques pertinentes.
- Pas de relance ici : l'examen n'en donne pas. L'utilisateur peut demander `refaire` pour réécrire sa réponse (notée à nouveau, la première note compte).
- Enregistre : `./suivi record --u ALIAS --kind question-cours --qid ID --score S --tags "…" --q "résumé"` avec **S = 1 si note ≥ 80 % du barème, 0,5 si ≥ 40 %, 0 sinon**.

## 4. Mode `plan` (dissertation)
L'utilisateur donne seulement son plan (titres et idées) ; notation sur les attendus de type `plan` ; puis le plan modèle.

## 5. Fin
seance.md §9, avec la moyenne en % du barème. `./suivi plan fait "question-cours ALIAS"`.

## Aide

**À quoi elle sert** : t'entraîner aux questions de cours rédigées (« Comment… ? », « Que fait… ? », définitions), notées comme le ferait un correcteur, point par point.

**Utilisation** : `/revision:question-cours moea`, `/revision:question-cours tout n=5`, `/revision:question-cours crowding-distance`, `/revision:question-cours moea plan` (dissertation : seulement le plan).
Pendant la séance : `refaire` (réécrire ta réponse), `passe`, `explique`, `stop`.

**Ce qu'elle écrit** : tes notes (`./suivi`) ; la banque `questions-cours/` la première fois.
**Agents lancés** : cours-maker puis relecteur, seulement si la banque du chapitre n'existe pas (10 à 15 minutes).
**Barème** : chaque point attendu compte selon son importance ; partiel = moitié ; une erreur ajoutée coûte jusqu'à 0,5 point.
