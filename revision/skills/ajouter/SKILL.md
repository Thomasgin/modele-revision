---
name: ajouter
description: Ajoute au projet de révision les nouveaux documents déposés dans depot/ (cours, TD, annales, corrigés, consignes…) en cours de route. Classe, inscrit au registre, extrait le texte, contrôle la complétude et met à jour CLAUDE.md. À utiliser quand l'utilisateur a de nouveaux documents à intégrer.
argument-hint: "[indications facultatives : « le nouveau PDF est le corrigé du TD 2 »…]"
---

# /revision:ajouter

Tu intègres de nouveaux documents à un projet **déjà démarré**. Tu orchestres, tu ne rédiges aucun contenu de cours.
Indications de l'utilisateur : `$ARGUMENTS` (à utiliser pour le type, l'alias ou les liens, sans reposer la question).
Réponds en français, en tutoyant l'utilisateur.

## Étapes

1. **Projet** : si `projet.json` ou `./doc` est absent, ce n'est pas un projet démarré → propose `/revision:demarrer` et arrête-toi.
2. **Inventaire** : `./doc inventaire`. Rien à classer → dis-le, rappelle de déposer les fichiers dans `depot/`, arrête-toi. Si l'utilisateur a joint un fichier dans la conversation sans le déposer, demande-lui de le copier dans `depot/` (l'original doit être archivé).
3. **Proposition** : pour chaque fichier, type, alias court (minuscules, tirets, ≤ 20 caractères, unique : voir `./doc list`), titre, et le lien attendu (TD/TP → cours ; corrigé → énoncé ; annale → date). Lis le fichier avec Read si son type n'est pas évident. Fais confirmer le tableau (« Oui » / « Je corrige »).
4. **Classement** : `./doc classer "depot/<fichier>" --type <type> --alias <alias> --titre "<titre>" [--liee-a <alias>] [--date <AAAA-AAAA>]`.
   - Manuscrits et photos : ils restent dans `depot/` (numérisation en V8) → `./suivi attente ajouter numerisation "…"` en mettant à jour le nombre de fichiers.
   - Source « surtout des images » : `./doc page <alias> tout`.
5. **Complétude** : `./doc completude` ; corrige chaque problème bloquant (`./doc maj …`), en demandant à l'utilisateur en cas de doute. Relance jusqu'à « Sources complètes ».
6. **Effets sur le projet** :
   - nouveau cours : propose de l'insérer dans `ordre` (`projet.json`) et de compléter `domaine/etiquettes.txt` avec ses notions (liste validée par l'utilisateur) ;
   - consignes d'oral : propose `/revision:oral-prep` (et retire l'étape en attente `oral` si elle existe) ;
   - nouvelle annale ou consigne : propose `/revision:analyser` (l'analyse de l'examen et les priorités changent), puis de refaire le plan s'il y en a un ;
   - corrigé officiel d'un TD déjà corrigé : il faudra le confronter au corrigé produit (V2) → `./suivi set <alias-du-td> note "corrigé officiel ajouté : à confronter"`.
7. **CLAUDE.md** : `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" claude_md.py` (met à jour le tableau des sources, conserve les décisions).
8. **Résumé** : ce qui a été ajouté (id, alias, type, pages), ce qui reste dans `depot/` et pourquoi, et la prochaine étape conseillée (`/revision:aide que-faire`).

## Aide

**À quoi elle sert** : ajouter de nouveaux documents à un projet déjà démarré.

**Utilisation** : dépose les fichiers dans `depot/` du projet, puis `/revision:ajouter`. Tu peux préciser : `/revision:ajouter le PDF est le corrigé du TD 2`.

**Ce qu'elle fait** : propose un classement (type, nom court, liens), te le fait confirmer, copie les originaux dans `sources/`, les archive dans `depot/originaux/`, extrait le texte, contrôle la complétude et met à jour `CLAUDE.md`.
**Ce qu'elle écrit** : `sources/` (originaux, registre, textes), `depot/originaux/`, `CLAUDE.md`, éventuellement `projet.json` et `domaine/etiquettes.txt`.
**Agents lancés** : aucun.
**Erreurs courantes** :
- « déjà au registre » : le même fichier (même contenu) est déjà classé ;
- « existe déjà » : un original du même nom est déjà dans `sources/` ; renomme le fichier dans `depot/` ;
- photos manuscrites : elles attendent la numérisation (V8).
