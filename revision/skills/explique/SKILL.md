---
name: explique
description: Explication claire et ciblée d'un point du cours — une notion, une page (alias p.N), une question de TD (td-x ex2 q3) ou un calcul collé — intuition, définition du cours, petit exemple vérifié, piège, puis une question pour vérifier la compréhension. À utiliser quand l'utilisateur demande « pourquoi… », « explique… », « je ne comprends pas… ».
argument-hint: "<notion> | <alias p.N> | <td ex q> | <calcul collé> [plus simple|plus formel|exemple]"
---

# /revision:explique

Cible : `$ARGUMENTS`. Règles de séance : lis `${CLAUDE_PLUGIN_ROOT}/docs/seance.md` (§2 vérifier, §7 corrigés cachés).

## Localiser (silencieux)
- `alias p.N` → `./doc page ALIAS N` puis lecture du PNG (et `./doc view ALIAS -p N`).
- Notion → Grep dans `fiches/*.md`, puis `./doc grep -i 'motif'` et `./doc toc` ; lis les pages trouvées sur le rendu.
- Question de TD ou d'annale → l'énoncé sur le rendu. **Si l'utilisateur ne l'a pas encore réussie** (`./suivi etat` : autonomie `non_fait` ou `guide`), explique la notion et la méthode **sans résoudre la question** (propose `/revision:td`) ; ne cite jamais `corriges/`.
- Calcul collé → refais-le ligne par ligne (script dans `journal/brouillons/`, `./verif`), pointe l'étape fausse s'il y en a une.

## Structure (concise : 15 à 30 lignes, formules en Unicode)
**En bref** — 1 ou 2 phrases.
**Intuition** — l'image mentale ; une analogie, et où elle s'arrête.
**Définition du cours** — telle que le cours la donne (`alias p.N`), chaque symbole défini.
**Montrer** — un petit exemple concret ; s'il y a un calcul, il est vérifié par script avant d'être affiché.
**Lien** — fiche (`fiche NN §x`), question de TD ou d'annale qui l'utilise.
**Piège** — 1 ou 2 erreurs classiques.
**Vérifie-toi** — une question courte ; attends la réponse, puis corrige (seance.md §3).

Ce qui ne vient pas des sources du projet est dit « hors cours ».

## Ajuster
« plus simple » → analogie concrète, sans formule ; « plus formel » → définitions et raisonnement complets ; « exemple » → un cas chiffré minuscule, à la main, puis vérifié.
Score enregistré seulement pour « Vérifie-toi » : `./suivi record --u ALIAS --kind interro --score … --tags … --q "…"`.

## Aide

**À quoi elle sert** : comprendre un point précis (une notion, une page du cours, une question, un calcul qui ne marche pas).

**Utilisation** : `/revision:explique crowding distance`, `/revision:explique moea p.12`, `/revision:explique td-moo-1 ex2 q3`, ou colle ton calcul après la commande. Ajoute `plus simple`, `plus formel` ou `exemple` pour changer de niveau.

**Ce qu'elle écrit** : ton score à la petite question de fin (`./suivi`).
**Agents lancés** : aucun.
**À savoir** : pour une question de TD pas encore réussie, l'explication porte sur la méthode, sans donner la réponse.
