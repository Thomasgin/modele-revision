---
name: cours
description: Produit la fiche de révision d'un chapitre (fiches/NN_alias.md) puis sa banque de QCM (qcm/NN_alias.json), chacune relue par un relecteur indépendant — redacteur-fiche → relecteur → qcm-maker → relecteur. À utiliser quand l'utilisateur demande une fiche, un cours, un résumé ou le support de révision d'un chapitre.
argument-hint: "<alias|id|suivant|tout> [--sans-qcm] [en anglais…]"
---

# /revision:cours

Cibles : `$ARGUMENTS`. Tu es l'**orchestrateur** : tu lances les agents, tu lis leurs comptes rendus, tu décides. Tu ne rédiges ni la fiche ni les QCM (sauf retouche triviale d'une ligne).
Règles générales : `${CLAUDE_PLUGIN_ROOT}/docs/methode.md` (§5 travail par lots). Réponds en français, en tutoyant l'utilisateur.

Agents (outil Agent, `subagent_type`) : `revision:redacteur-fiche`, `revision:relecteur`, `revision:qcm-maker`, `revision:auditeur`, `revision:latexeur`.
Les retouches passent par **le même agent** : SendMessage à son identifiant si l'outil existe (ToolSearch `select:SendMessage`), sinon un nouvel agent du même type à qui tu donnes le chemin de la revue.

## 0. Préparation
- `./suivi etat` et `./doc list`. Cible `suivant` : le premier cours de `ordre` (`projet.json`) dont la fiche n'est pas `valide`. Un alias qui n'est pas de type `cours` : pour un TD ou une annale, propose `/revision:corriger`.
- Fiche précédente dans l'ordre pas encore `valide` : signale-le (chaque fiche renvoie aux précédentes), sans bloquer.
- **Conventions** : si `./suivi attente` contient `conventions`, lance d'abord `revision:auditeur` : « Mode conventions : complète domaine/conventions.md à partir des cours du projet. » Puis `./suivi attente retirer conventions`. Montre à l'utilisateur les conventions ajoutées (« à valider ») et demande-lui de les valider ou de les corriger ; passe les validées en « validée » dans `domaine/conventions.md`. S'il ne peut pas répondre maintenant (ou session non interactive) : `./suivi attente ajouter valider-conventions "conventions à valider dans domaine/conventions.md"`, et continue.
- `tout` : dans l'ordre de `ordre`, **au plus 3 chapitres en parallèle**, jamais deux agents sur le même fichier ; propose une pause entre deux lots.
- Langue : « en anglais » (ou autre) dans les arguments → transmets-la aux agents ; sinon `langue_sortie`.
- `./suivi set ALIAS fiche brouillon`.

## 1. Fiche — `revision:redacteur-fiche`
Consigne : « Rédige fiches/NN_alias.md pour le chapitre ALIAS (source `alias`, TD liés : …, fiches déjà écrites : …). »
Contrôles toi-même : `./verif scripts/fiches/NN_alias.py` (si le fichier existe) ; `grep -nE '\$|\\frac|\\sum|\\sqrt' fiches/NN_alias.md` doit être vide.

## 2. Relecture — `revision:relecteur` (mode fiche)
Consigne : « Revue de fiches/NN_alias.md, mode fiche. »
- **À CORRIGER** : vérifie **toi-même** chaque point bloquant ou important (page lue sur le rendu `./doc page`, ou petit calcul avec `./verif`) avant de le transmettre au rédacteur. Un point que tu ne confirmes pas ne part pas (note-le). Une passe de retouche ; une seconde revue seulement s'il y avait du bloquant. **Deux revues au plus**, puis fais le point avec l'utilisateur.
- Mineurs seuls : une passe de retouche, sans nouvelle revue.
- « Erreurs à reporter ailleurs » : transmets-les à l'agent du document concerné (correcteur pour un corrigé…).
- Puis `./suivi set ALIAS fiche valide`.

## 3. QCM — `revision:qcm-maker` puis `revision:relecteur` (mode qcm) — sauf `--sans-qcm` ou si `qcm` n'est pas un format de l'examen et que l'utilisateur n'en veut pas
`./suivi set ALIAS qcm brouillon`. Consigne : « Crée la banque qcm/NN_alias.json à partir de fiches/NN_alias.md. » Contrôles : `./suivi valider qcm/NN_alias.json` → VALIDE ; `./verif scripts/qcm/NN_alias.py` si le fichier existe.
Relecture : « Revue de qcm/NN_alias.json, mode qcm. » Même règle de retouche. Puis `./suivi set ALIAS qcm valide`.
Peut démarrer dès que la fiche est valide.

## 4. Questions de cours
Si `questions-cours` fait partie des formats de l'examen : le `cours-maker` arrive en V4. Si ce n'est pas déjà noté : `./suivi attente ajouter questions-cours "banque de questions de cours avec grilles (V4)"`.

## 5. PDF (seulement si `pdf: true` dans `projet.json`, ou si l'utilisateur l'a demandé dans les arguments)
Suis `/revision:pdf fiches/NN_alias.md` (latexeur → compilation → fidélité).

## 6. Compte rendu
- Chemin de la fiche (et du PDF s'il existe), plan en une ligne par section, verdicts des revues, nombre de questions de la banque (dont ♣).
- Ce que les revues ont corrigé, en 1 à 3 puces (utile pour savoir où sont les pièges).
- **Première fiche du projet** : demande si la forme convient (longueur, niveau de détail, formules en Unicode) ; note les préférences dans *Décisions de l'utilisateur* de `CLAUDE.md` avant la fiche suivante.
- Suite : lire la fiche, puis `/revision:corriger <td lié>` (préparé, caché) ; ou le chapitre suivant (`/revision:cours suivant`). Propose `/revision:pdf` en une ligne si l'utilisateur préfère lire sur papier.

## Aide

**À quoi elle sert** : produire la fiche de révision d'un chapitre et sa banque de QCM, toutes deux vérifiées par un relecteur indépendant.

**Utilisation** :
- `/revision:cours moea` : un chapitre (alias ou id, voir `./doc list`) ;
- `/revision:cours suivant` : le prochain chapitre de l'ordre de travail ;
- `/revision:cours tout` : tous les chapitres, par lots de 3 ;
- options : `--sans-qcm`, une langue (« en anglais »).

**Ce qu'elle écrit** : `fiches/NN_alias.md`, `qcm/NN_alias.json`, `scripts/fiches/`, `scripts/qcm/`, `journal/revues/`, l'état dans `./suivi` ; au premier appel, `domaine/conventions.md`.
**Agents lancés** : auditeur (conventions, une fois), redacteur-fiche, relecteur, qcm-maker ; latexeur si PDF.
**Durée** : 10 à 30 minutes par chapitre.
**Erreurs courantes** : alias d'un TD (utiliser `/revision:corriger`) ; un relecteur qui demande deux fois des corrections : le point est fait avec toi avant d'aller plus loin.
