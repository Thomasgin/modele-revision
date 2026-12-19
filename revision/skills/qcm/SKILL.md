---
name: qcm
description: Séance de QCM (questions simples et ♣ à plusieurs bonnes réponses) sur un ou plusieurs chapitres — tirées des banques qcm/ (inédites et ratées d'abord), correction expliquée après chaque série, scores enregistrés pour la répétition espacée. À utiliser quand l'utilisateur veut un QCM, un quiz ou s'entraîner.
argument-hint: "[alias[,alias]|tout] [n=8] [type=…] [diff=1|2|3] [multi|simple]"
---

# /revision:qcm

Paramètres : `$ARGUMENTS` (défauts : le dernier chapitre étudié d'après `./suivi bilan`, sinon demander ; n = 8).
Règles de séance : lis `${CLAUDE_PLUGIN_ROOT}/docs/seance.md` et applique-les (§8 questions à choix).

## 1. Préparer (silencieux)
- Banque absente (`qcm/NN_alias.json`) → propose `/revision:cours ALIAS` (fiche + banque relue) ; si l'utilisateur veut juste des questions tout de suite, lance `revision:qcm-maker` sur le cours seul, puis `./suivi valider`.
- Tirage : `./suivi tirer --u ALIAS --n N [--type …] [--diff …] [--multi|--simple]` → JSON (options mélangées, `bonnes` = lettres justes, `multi`). **Ne montre jamais ce JSON ni les réponses avant que l'utilisateur ait répondu.**
- Premier message, en une ligne : « Si tu ne sais pas, réponds `?` : c'est plus utile qu'un coup au hasard. Les questions ♣ peuvent avoir plusieurs bonnes réponses. »

## 2. Poser — séries de 4 au plus
`header` : `Q3/8` ; question : `[type · ★★] énoncé`, préfixée par **♣** si `multi` ; options : lettres. Voir seance.md §8 (avec ou sans AskUserQuestion).

## 3. Corriger après chaque série
Pour **chaque** question, juste ou fausse : l'énoncé rappelé en italique ; ✅ / 🟡 (♣ partiel) / ❌ et la ou les bonnes lettres avec leur texte ; l'explication (2 à 4 lignes) ; si faux, **la confusion** derrière l'option choisie ; la référence (`alias p.N`, `fiche §…`).
Score : `./suivi noter ID COCHEES BONNES` (`?` = 0 ; ajoute `--multi` pour une ♣ qui n'a qu'une bonne réponse). Puis tout enregistrer en un seul appel Bash :
`./suivi record --u U --kind qcm --qid ID --score S --tags "t1,t2" --q "résumé court" && …`

## 4. Fin
seance.md §9. Banque épuisée (toutes vues et réussies) → propose de l'étendre (`revision:qcm-maker` sur les notions faibles, puis relecture en mode qcm).

## Aide

**À quoi elle sert** : t'entraîner aux QCM, y compris ceux à plusieurs bonnes réponses (♣), comme à l'examen.

**Utilisation** : `/revision:qcm moo-intro`, `/revision:qcm moo-intro,moea n=12`, `/revision:qcm tout multi` (seulement des ♣), `/revision:qcm moea type=calcul diff=3`.
Les questions jamais vues et celles ratées passent en premier. Réponds `?` si tu ne sais pas.

**Ce qu'elle écrit** : tes réponses et scores (`./suivi`).
**Agents lancés** : aucun (qcm-maker seulement si la banque n'existe pas).
**Barème ♣** : 1 si tu coches exactement les bonnes, 0,5 s'il en manque sans réponse fausse, 0 sinon.
