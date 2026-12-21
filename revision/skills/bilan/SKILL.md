---
name: bilan
description: Tableau de bord de la révision — fiches et banques produites, corrigés préparés, autonomie par TD, scores par chapitre et par notion, éléments à revoir, étapes en attente, J-n, et la prochaine étape conseillée. Contrôle aussi que l'installation du projet est saine (scripts d'appel, originaux). À utiliser quand l'utilisateur demande où il en est, sa progression, ses points faibles ou quoi faire ensuite.
argument-hint: "[alias]"
---

# /revision:bilan

Paramètres : `$ARGUMENTS` (une source pour un bilan détaillé, facultatif). Réponds en français, en tutoyant l'utilisateur. Lecture seule, sauf les réparations du §1.

## 1. Santé du projet (silencieux, sauf problème)
- `./doc environnement` : si `./doc` ou `./suivi` signale « plugin introuvable », si un script d'appel manque ou si le système a changé (projet copié entre Linux et Windows : « DIFFÉRENT »), relance `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" installer.py .` (réécrit les scripts d'appel, ajoute ce qui manque, ne remplace rien) et dis-le.
- `./doc empreintes` : un original modifié ou absent se signale en premier.
- `./pdf etat` : PDF périmés (le `.md` a changé depuis).
- `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" claude_md.py` : remet à jour les blocs automatiques de `CLAUDE.md` (sources, agents et outils d'une nouvelle version du plugin) ; les décisions de l'utilisateur ne sont pas touchées. Signale-le seulement si le fichier a changé.

## 2. Données
`./suivi etat`, `./suivi bilan [--u ALIAS]`, `./suivi revoir --n 5`, `./suivi attente`, `./suivi plan` ; `journal/analyses/examen.json` s'il existe (priorités).

## 3. Présenter (20 lignes au plus)
- **Production** : fiches validées x / cours, banques de QCM validées, banques de questions de cours, corrigés préparés y / (TD + annales).
- **Entraînement** : autonomie par TD (non fait / guidé / seul), notes d'examens blancs ; score global, meilleurs et moins bons chapitres ; les 3 notions les plus faibles (étiquette, score, nombre de réponses).
- **Oral** (épreuve orale) : préparation (`./suivi etat` : `preparation` des consignes), diaporama généré et fidèle (`./pdf fidelite oral/diaporama.md oral/diaporama.pptx`), répétitions faites (`./suivi historique --u CONSIGNES --kind oral`) et score moyen aux questions du jury.
- **Examens blancs** : notes successives /20 (tendance) et partie qui coûte le plus (dernière copie de `journal/examens/`).
- **Échéances** : J-n ; éléments à revoir aujourd'hui ; **plan** : tâches faites / prévues, retard éventuel (sans plan : propose `/revision:plan`).
- **Étapes en attente** (`./suivi attente`) : pour chacune, si la commande existe maintenant (`sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" aide.py liste`), propose de la lancer ; sinon dis dans quelle version elle arrive.
- **À faire maintenant** : 1 à 3 actions, dans cet ordre de priorité : éléments dus (`/revision:repetition`) ; prochaine tâche du plan s'il y en a un (sinon la suite ci-après) ; prochain chapitre de `ordre` (fiche + QCM → corrigé caché du TD lié → `/revision:td` → `/revision:interro`) ; `/revision:exercice <notion faible>` ; `/revision:td <TD guidé> seul` pour valider l'autonomie.

S'il n'y a encore aucune donnée : explique-le et propose de commencer (`/revision:cours suivant`).

## Aide

**À quoi elle sert** : savoir où tu en es et quoi faire ensuite.

**Utilisation** : `/revision:bilan`, ou `/revision:bilan moea` pour le détail d'un chapitre.

**Ce qu'elle montre** : ce qui est produit (fiches, QCM, questions de cours, corrigés), ton autonomie sur chaque TD, tes notes d'examens blancs, tes scores par chapitre et par notion, ce qui est à revoir aujourd'hui, les jours restants, l'avancement du plan, les étapes en attente, et 1 à 3 actions conseillées.
**Ce qu'elle répare** : si le plugin a été déplacé, elle réécrit les scripts `./doc`, `./suivi`, `./verif`, `./pdf` ; après une mise à jour du plugin, elle met à jour les parties automatiques de `CLAUDE.md`.
**Agents lancés** : aucun.
