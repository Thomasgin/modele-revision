---
name: aide
description: Explique le plugin de révision et son utilisation. Vue d'ensemble des commandes, détail d'une commande, explication d'une notion (dépôt, sources, corrigés cachés, répétition espacée…), conseil sur quoi faire maintenant selon l'état du projet, ou réponse à une question libre sur le plugin. À utiliser quand l'utilisateur demande de l'aide, comment faire quelque chose avec le plugin, ou par où reprendre.
argument-hint: "[commande | sujet | que-faire | question]"
---

# /revision:aide

Tu expliques le plugin `revision` à l'utilisateur. **Tu ne produis rien et tu ne modifies aucun fichier** : cette skill ne fait que lire.
Réponds en français (ou dans la `langue_sortie` du projet), brièvement, en tutoyant l'utilisateur. Termine toujours par **la commande à lancer**.

L'argument reçu est : `$ARGUMENTS`

## Sources de vérité (ne rien affirmer d'autre)

- Liste des commandes, construites et prévues : `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" aide.py liste`
- Détail d'une commande : `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" aide.py commande NOM`
- Sujets : `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" aide.py sujets`, puis `… sujet NOM`
- Règles générales : `${CLAUDE_PLUGIN_ROOT}/docs/methode.md`
- Dans un projet (présence de `projet.json`) : `./suivi etat`, `./suivi revoir --n 5`, `./suivi attente`, `./doc inventaire`, `projet.json`.

Une commande marquée « prévue en Vn » **n'existe pas encore** : dis-le, et donne ce qu'on peut faire à la place avec les commandes existantes. N'invente ni commande, ni option, ni comportement.

## Selon l'argument

1. **Aucun argument** : en trois lignes, le principe (déposer ses documents dans `depot/` → le plugin produit fiches, corrigés et QCM vérifiés → on s'entraîne et le suivi programme les révisions). Puis la sortie de `aide.py liste`, telle quelle ou mise en forme en tableau par groupe. Si le dossier courant n'est pas un projet (pas de `projet.json`), dis comment en créer un (`/revision:demarrer`).
2. **Un nom de commande** (`td`, `/revision:qcm`…) : la sortie de `aide.py commande NOM`, mise en forme.
3. **Un nom de sujet** (voir `aide.py sujets`) : la sortie de `aide.py sujet NOM`, résumée si elle est longue.
4. **`que-faire`** : lis l'état du projet, puis propose **1 à 3 commandes**, chacune avec sa raison tirée de l'état réel. Priorités, dans l'ordre :
   - fichiers en attente dans `depot/` (`./doc inventaire`) → les classer ;
   - éléments à revoir aujourd'hui (`./suivi revoir`) → `/revision:repetition` ;
   - examen proche (J-n faible) et annale non faite → `/revision:annale` ;
   - chapitre sans fiche validée, dans l'ordre de `projet.json` → `/revision:cours` ;
   - TD non corrigé ou autonomie `non_fait` → `/revision:corriger` puis `/revision:td` ;
   - étapes en attente (`./suivi attente`) devenues disponibles → les lancer.
   Si une commande utile n'est pas encore construite, dis-le et propose la meilleure commande existante. Sans projet, propose `/revision:demarrer`.
5. **Une question libre** : réponds en t'appuyant uniquement sur les sources ci-dessus, en 3 à 6 lignes, puis donne la commande à lancer.

## Aide

**À quoi elle sert** : comprendre le plugin et savoir quoi faire, sans rien modifier.

**Utilisation**
- `/revision:aide` : vue d'ensemble et liste des commandes (construites ou prévues).
- `/revision:aide td` : détail d'une commande.
- `/revision:aide corriges-caches` : explication d'une notion ; `/revision:aide sujets` pour la liste.
- `/revision:aide que-faire` : les 1 à 3 commandes les plus utiles maintenant, d'après l'état du projet.
- `/revision:aide comment j'ajoute un nouveau cours ?` : question libre.

**Ce qu'elle écrit** : rien.
**Agents lancés** : aucun.
**Bon à savoir** : au démarrage de chaque session dans un projet, une ligne d'état rappelle `/revision:aide que-faire`.
