---
name: corriger
description: Prépare le corrigé caché d'un TD, d'un TP ou d'une annale — auditeur (cahier des charges) → correcteur (scripts de vérification puis corrigé rédigé) → relecteur (recalcul indépendant), deux tours de revue au plus. Ne montre pas le corrigé à l'utilisateur, qui fera l'exercice seul ensuite. À utiliser quand l'utilisateur demande de corriger, résoudre ou préparer le corrigé d'un TD ou d'une annale.
argument-hint: "<alias|id|tout> [en anglais…]"
---

# /revision:corriger

Cibles : `$ARGUMENTS` (alias ou id, voir `./doc list` ; types `td`, `tp`, `annale`). Pour un chapitre de cours, propose `/revision:cours`.
Tu es l'**orchestrateur** : tu lances les agents, tu lis leurs comptes rendus, tu décides. Tu ne rédiges pas le corrigé (sauf retouche triviale d'une ligne).
Règles générales : `${CLAUDE_PLUGIN_ROOT}/docs/methode.md` (§5 lots, §6 corrigés cachés). Réponds en français, en tutoyant l'utilisateur.

**Le corrigé est caché** : tu ne l'affiches pas, tu n'en cites aucun résultat, ni dans tes messages ni dans le compte rendu. Tu peux le lire pour contrôler.

Agents (outil Agent, `subagent_type`) : `revision:auditeur`, `revision:correcteur`, `revision:relecteur`, `revision:latexeur`.
Les retouches passent par **le même agent** : SendMessage à son identifiant si l'outil existe (ToolSearch `select:SendMessage`), sinon un nouvel agent du même type à qui tu donnes le chemin de la revue et du journal.

## 0. Préparation
- `./suivi etat`, `./doc list`. Ordre conseillé : un TD se corrige après la fiche de son cours (`liee_a`). Si la fiche n'est pas `valide`, signale-le et propose `/revision:cours` d'abord, sans bloquer si l'utilisateur insiste.
- `tout` : tous les `td`/`tp`/`annale` dont la correction est `a_faire`, **au plus 3 en parallèle**, jamais deux agents sur le même fichier ; pause proposée entre deux lots.
- `./suivi set ALIAS correction en_cours`.

## 1. Audit — `revision:auditeur`
Consigne : « Audit de ALIAS. Écris journal/audits/NN_alias.md. »
Une ambiguïté à fort enjeu (deux lectures qui changent le résultat) relève de l'utilisateur : AskUserQuestion ; sinon garde le choix de l'auditeur et note-le dans *Décisions de l'utilisateur* de `CLAUDE.md` comme « choix par défaut ».
Conventions ajoutées « à valider » dans `domaine/conventions.md` : montre-les à l'utilisateur et fais-les valider (même procédure que `/revision:demarrer` étape 5.4), **avant le correcteur** si elles changent un résultat ; sinon à la fin (compte rendu), et `./suivi attente ajouter valider-conventions "…"` si elles restent à valider.

## 2. Corrigé — `revision:correcteur`
Consigne : « Corrige ALIAS à partir de journal/audits/NN_alias.md : scripts d'abord, puis corrigé et journal. »
Contrôles toi-même : `./verif scripts/NN_alias/` (tout OK, aucun « SANS ASSERT ») ; `grep -nE '\$|\\frac|\\sum|\\sqrt' corriges/NN_alias.md` doit être vide.

## 3. Revue — `revision:relecteur` (mode corrige)
Consigne : « Revue de corriges/NN_alias.md, mode corrige. Recalcul indépendant depuis l'énoncé. »
- Bloquant ou important : **vérifie toi-même** chaque point (rendu de la page, petit script lancé par `./verif`) avant de le transmettre au correcteur → nouvelle revue. **Deux tours de revue au plus**, puis fais le point avec l'utilisateur (sans révéler les résultats).
- Mineurs seuls : une passe de retouche, sans nouvelle revue.
- « Erreurs à reporter ailleurs » (fiche, QCM) : transmets-les à l'agent concerné.

## 4. PDF (seulement si `pdf: true` ou demandé)
`/revision:pdf corriges/NN_alias.md`. Le PDF est caché comme le `.md`.

## 5. Clôture
- `./suivi set ALIAS correction corrige` (ou `bloque` + `./suivi set ALIAS note "…"`).
- Compte rendu (10 lignes au plus) **sans aucun résultat** : nombre de questions, conventions retenues, ambiguïtés de l'énoncé, verdict de la revue, 2 ou 3 enseignements **génériques** (« le piège classique porte sur le sens de la dominance… »), sans valeur.
- `./suivi plan fait "corriger ALIAS"`.
- Suite : `/revision:td ALIAS` pour le faire seul (une annale : `/revision:annale ALIAS`, en conditions d'examen). Le corrigé est dans `corriges/NN_alias.md` pour après ta tentative.

## Aide

**À quoi elle sert** : préparer, en arrière-plan, un corrigé fiable d'un TD, d'un TP ou d'une annale, que tu ne vois qu'après avoir essayé seul.

**Utilisation** : `/revision:corriger td-moo-1`, `/revision:corriger exam-2526`, `/revision:corriger tout`.

**Ce qu'elle fait** : un auditeur liste les questions et les conventions sans résoudre ; un correcteur écrit des scripts de vérification puis le corrigé pas à pas ; un relecteur refait les calculs de son côté et approuve ou demande des corrections (deux tours au plus). S'il existe un corrigé officiel, il est confronté au corrigé produit.
**Ce qu'elle écrit** : `journal/audits/`, `scripts/NN_alias/`, `corriges/NN_alias.md` (caché), `journal/corrections/`, `journal/revues/`, l'état dans `./suivi`.
**Agents lancés** : auditeur, correcteur, relecteur ; latexeur si PDF.
**Erreurs courantes** : alias d'un cours (utiliser `/revision:cours`) ; corrigé « bloqué » après deux revues : on fait le point ensemble.
