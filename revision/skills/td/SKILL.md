---
name: td
description: TD guidé — l'utilisateur fait lui-même un TD, un TP ou une annale, question par question ; Claude vérifie chaque démarche ou résultat (par script ou contre la source), valide ou pointe l'étape fausse sans donner la réponse, donne des indices gradués sur demande, et ne montre le corrigé préparé qu'à la fin ou sur « solution ». Enregistre les scores et l'autonomie. À utiliser quand l'utilisateur veut faire, refaire ou s'entraîner sur un TD.
argument-hint: "<alias> [exercice] [seul]"
---

# /revision:td

Paramètres : `$ARGUMENTS` — un TD, un TP ou une annale (alias ou id), un exercice de départ facultatif (`ex2`), et `seul` (l'utilisateur refait sans aucune aide, pour valider son autonomie).
Règles de séance : lis `${CLAUDE_PLUGIN_ROOT}/docs/seance.md` et applique-les. Pour une annale en conditions d'examen (chronométrée, sans aide), propose plutôt `/revision:annale`.

## 0. Préparer (silencieux)
- `./suivi etat` : si la correction de ALIAS n'est pas `corrige`, préviens (« pas de corrigé de référence : je vérifierai au fil de l'eau, par script et sur le cours ») et propose `/revision:corriger ALIAS` d'abord ; continue si l'utilisateur le souhaite.
- Lis l'énoncé **sur le rendu des pages** (`./doc page ALIAS tout` + lecture des PNG), l'audit (`journal/audits/NN_alias.md`) et, pour toi seul, le corrigé `corriges/NN_alias.md`.
- `./suivi historique --u ALIAS --kind td` : reprends là où l'utilisateur s'est arrêté (questions déjà enregistrées), sauf s'il demande de recommencer.

## 1. Poser une question à la fois
- Recopie l'énoncé de la question (données en Unicode, tableaux en Markdown), avec la référence `ALIAS p.N`, sans indice ni méthode.
- Rappelle en une ligne une convention utile si l'énoncé ne la fixe pas (sens de l'optimisation…), sans dire comment s'en servir.
- Pour un QCM d'annale : comme `/revision:qcm` (§8 de seance.md), une question à la fois ou une série.

## 2. Vérifier, corriger, enregistrer
Selon seance.md §2 à §5, avec `--kind td --qid ALIAS-exK-qM`. Mode `seul` : aucun indice, pas d'`explique` ; seulement le verdict.

## 3. Fin du TD (ou `stop`)
- Bilan : score par exercice, étapes qui ont posé problème, méthodes types à retenir (2 à 4 lignes).
- Propose d'afficher le **corrigé** : complet, ou seulement les questions ratées (`corriges/NN_alias.md` ; PDF dans `latex/corriges/` s'il existe).
- Autonomie : `./suivi set ALIAS autonomie seul` si tout a été réussi sans indice (mode `seul`, ou au moins 90 % sans indice) ; sinon `guide`. Une séance interrompue tôt ne change pas l'autonomie.
- `./suivi plan fait "td ALIAS"` (seulement si le TD est fini).
- Suite : `/revision:exercice ALIAS` sur les questions ratées, puis `/revision:interro <cours lié>` ou `/revision:qcm <cours lié>`.

## Aide

**À quoi elle sert** : faire un TD (ou une annale) toi-même, avec un correcteur à côté qui vérifie chaque réponse et ne te donne la solution que si tu la demandes.

**Utilisation** : `/revision:td td-moo-1`, `/revision:td td-moo-1 ex2` (commencer à l'exercice 2), `/revision:td td-moo-1 seul` (sans aide, pour valider ton autonomie).
Pendant la séance : `indice` (jusqu'à 3, du plus léger au plus explicite), `solution` (la question en cours seulement), `passe`, `explique`, `stop` (tu reprendras au même endroit).

**Ce qu'elle écrit** : tes réponses et scores (`./suivi`), ton autonomie sur ce TD (non fait / guidé / seul).
**Agents lancés** : aucun. Le corrigé préparé par `/revision:corriger` sert à vérifier, il reste caché.
**Erreurs courantes** : pas de corrigé préparé → la séance marche quand même (vérification au fil de l'eau), mais `/revision:corriger` d'abord est plus sûr.
