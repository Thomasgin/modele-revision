---
name: oral-prep
description: Prépare l'oral selon les consignes — document de travail (critères du jury, fil conducteur, concepts à maîtriser, plan minuté, sources), questions probables du jury avec réponses, et diaporama oral/diaporama.md relu puis généré en .pptx avec contrôle de fidélité — oral-maker → relecteur → ./pdf diaporama. À utiliser quand l'utilisateur prépare un oral, une soutenance, un exposé ou une présentation, ou veut son diaporama.
argument-hint: "[sujet…] [diaporama] [refaire]"
---

# /revision:oral-prep

Paramètres : `$ARGUMENTS` — le sujet s'il n'est pas encore choisi ; `diaporama` (seulement régénérer et contrôler le `.pptx` après une retouche de `oral/diaporama.md`) ; `refaire` (repartir de zéro, après confirmation). Réponds en français, en tutoyant l'utilisateur.
Tu es l'**orchestrateur** : tu ne rédiges ni la préparation, ni les questions, ni les diapositives (sauf retouche triviale d'une ligne). Règles : `${CLAUDE_PLUGIN_ROOT}/docs/methode.md`. Formats : `${CLAUDE_PLUGIN_ROOT}/docs/formats/oral.md` et `diaporama.md`.
Agents (outil Agent, `subagent_type`) : `revision:oral-maker`, `revision:relecteur`. Retouches par le même agent (SendMessage si l'outil existe, sinon un nouvel agent du même type avec le chemin de la revue).

## 0. Préparer
- `./suivi etat`, `./doc list`. L'épreuve orale est dans `projet.json` (`examen.epreuves`, `type: "oral"` : `duree_min`, `consignes`). Pas d'épreuve orale : demande la durée (présentation et questions), seul ou à plusieurs, la date, et l'alias des consignes ; ajoute l'épreuve à `projet.json` (Edit) et dis-le.
- **Consignes absentes** du registre (type `consignes`) : demande-les (`/revision:ajouter`) ; sans consignes, on peut préparer sur le sujet seul, mais dis que les critères du jury seront ceux d'un oral standard (exactitude, compréhension, clarté, temps, questions) et marque-le « à confirmer ».
- **Support** : pas d'annexe ni de diapositive de références sauf si les consignes ou l'utilisateur les demandent ; style par défaut, sauf design demandé par l'utilisateur (son modèle `.pptx` dans `oral/`, noté dans les Décisions). Passe ces deux points à l'agent.
- **Sujet** : donné en argument, dans les consignes ou dans `oral/preparation.md` (§8 Décisions). Sinon, propose 2 ou 3 sujets compatibles avec les consignes et le cours, et fais choisir (AskUserQuestion, sinon en texte). **Ne lance rien sans sujet.**
- `oral/` déjà rempli et pas `refaire` : on reprend (l'agent met à jour) ; les décisions « décidé » sont gardées.
- `./suivi set CONSIGNES preparation en_cours`.

## 1. Préparation — `revision:oral-maker`
Consigne : « Prépare l'oral : consignes `ALIAS`, sujet « … », durée N min (+ M min de questions), seul / à deux (orateurs A, B), fiches validées : …, articles : …. » Préviens : 20 à 40 minutes ; propose de faire autre chose en attendant (agent en arrière-plan si possible).
Contrôles **toi-même** à son retour : `./verif scripts/oral` ; `./suivi valider oral/questions.json` → VALIDE ; `./pdf diaporama controler oral/diaporama.md` → VALIDE.

## 2. Relecture — `revision:relecteur` (mode oral)
Consigne : « Revue de oral/ (preparation.md, questions.json, diaporama.md), mode oral, consignes `ALIAS`. Revue dans journal/revues/NN_ALIAS_oral.md. »
Règle de retouche de `/revision:cours` §2 : tu **vérifies toi-même** chaque point bloquant ou important avant de le transmettre ; deux revues au plus. Après retouche, refais les trois contrôles du §1.

## 3. Décisions de l'utilisateur
Présente `oral/preparation.md` §8 : chaque décision « à confirmer » avec la recommandation de l'agent ; fais trancher (AskUserQuestion, sinon en texte). Une décision qui change le contenu (durée, angle, répartition) repart à l'oral-maker (§1, mise à jour) puis au contrôle. Note les décisions dans `oral/preparation.md` (statut « décidé », date) par l'agent, et dans `CLAUDE.md` (section État, une ligne).

## 4. Diaporama `.pptx`
- `./pdf diaporama construire oral/diaporama.md` → `oral/diaporama.pptx`.
- `./pdf fidelite oral/diaporama.md oral/diaporama.pptx` → FIDÈLE. Sinon on régénère ; **on ne retouche jamais le `.pptx`** (le `.md` est la vérité).
- Aperçu si LibreOffice est là : `./pdf apercu oral/diaporama.pptx 1-N` puis regarde chaque PNG (texte qui déborde, figure illisible) ; un défaut de mise en page se corrige dans le `.md` (points plus courts, figure plus simple) par l'oral-maker, puis on régénère.
- Argument `diaporama` : seulement cette étape (après une retouche du `.md` relue).
- Si l'utilisateur veut partir de **son propre** `.pptx` : on ne le modifie pas ; l'oral-maker en fait un audit (diapositive par diapositive : erreurs, sources, temps) dans `journal/audits/oral_pptx.md`, et propose `oral/diaporama.md` comme version corrigée.

## 5. Fin
- `./suivi set CONSIGNES preparation pret` ; `./suivi plan fait "/revision:oral-prep"` ; si `./suivi attente` contient `oral` : `./suivi attente retirer oral`.
- Résumé : sujet et fil conducteur (2 lignes), plan minuté, nombre de questions du jury par type, fichiers (`oral/preparation.md`, `oral/diaporama.pptx`), points à vérifier.
- Suite : lire `oral/preparation.md` §3 (concepts) et `/revision:explique` sur ce qui n'est pas clair ; puis `/revision:oral questions`, puis `/revision:oral` (répétition complète).

## Aide

**À quoi elle sert** : préparer un oral de bout en bout à partir des consignes : comprendre ce qu'on présente, un plan minuté, les questions probables du jury avec leurs réponses, et un diaporama PowerPoint vérifié.

**Utilisation** : `/revision:oral-prep` (sujet lu dans les consignes ou proposé), `/revision:oral-prep "NSGA-II et la distance de crowding"`, `/revision:oral-prep diaporama` (regénérer le `.pptx` après une retouche), `/revision:oral-prep refaire`.

**Ce qu'elle écrit** : `oral/preparation.md` (document de travail), `oral/questions.json` (questions du jury), `oral/diaporama.md` et `oral/diaporama.pptx`, les figures `oral/figures/` et leurs scripts `scripts/oral/`, la revue dans `journal/revues/`.
**Agents lancés** : oral-maker (20 à 40 minutes), puis relecteur.
**Le `.pptx`** est généré depuis `oral/diaporama.md` et contrôlé (mêmes titres, points, notes et figures) : pour le changer, on change le `.md`.
