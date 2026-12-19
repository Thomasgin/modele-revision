---
name: plan
description: Planning de révision à rebours depuis la date de l'examen — séances semaine par semaine (fiches, corrigés, TD, QCM, questions de cours, interros, répétition, examens blancs) selon le temps disponible, l'ordre de travail, les priorités de l'analyse de l'examen et l'avancement ; à valider, puis suivi et réajusté. À utiliser quand l'utilisateur veut un planning, demande s'il est en retard, ou change sa date d'examen ou son temps disponible.
argument-hint: "[voir|refaire] [heures=6]"
---

# /revision:plan

Paramètres : `$ARGUMENTS`. Réponds en français, en tutoyant l'utilisateur. Format : `${CLAUDE_PLUGIN_ROOT}/docs/formats/plan.md`.

## Plan validé existant (sans `refaire`)
`./suivi plan` : semaine en cours, avancement, retard. Présente-le en 10 lignes au plus.
- En retard de plus d'une semaine, ou temps disponible changé : propose de le refaire (ci-dessous, avec `--remplacer`).
- Sinon : la prochaine tâche, et c'est tout.

## Proposer un plan
1. **Préalables** : date d'examen (`./suivi examen`) ; sans date, demande-la (`./suivi examen AAAA-MM-JJ`). Temps disponible : `projet.json` (`temps_disponible.heures_par_semaine`) ou `heures=`. Analyse de l'examen : si `journal/analyses/examen.json` manque et qu'il y a une annale ou une consigne, propose `/revision:analyser` d'abord (le plan s'en sert pour les priorités) ; continue si l'utilisateur préfère.
2. **Calcul** : `./suivi plan proposer [--heures H] [--remplacer]` (l'outil compte le temps de l'utilisateur, pas celui des agents).
3. **Ajuster avant de montrer** (outil Edit sur `journal/plan.json`, puis `./suivi valider journal/plan.json`) :
   - notions faibles (`./suivi bilan`) : remplace une `/revision:interro <chapitre>` par `/revision:exercice <notion>` quand une notion du chapitre est sous 60 % ;
   - priorités de l'analyse : un chapitre peu présent à l'examen peut passer en fin de plan ;
   - « Décisions de l'utilisateur » de `CLAUDE.md` (jours indisponibles, préférences).
4. **Présenter** semaine par semaine (une ligne par séance : commande, durée, pourquoi) et les **alertes** (temps insuffisant : dis ce qui saute ou ce qu'il faudrait de plus, en heures par semaine).
5. **Valider** : « Valider » / « Je modifie » (AskUserQuestion, ou texte). Modifications → Edit, `./suivi valider journal/plan.json`, nouvelle présentation. Puis `./suivi plan valider`.
6. `./suivi attente retirer plan` si l'étape y était ; note dans *Décisions de l'utilisateur* (`CLAUDE.md`) les choix faits (heures par semaine, ce qui a été retiré).

## Suivi
Chaque skill coche sa séance à la fin (`./suivi plan fait "<commande sans /revision:>"`). Le message de début de session affiche la prochaine tâche du plan.

## Aide

**À quoi elle sert** : savoir quoi faire chaque semaine jusqu'à l'examen, avec le temps que tu as.

**Utilisation** : `/revision:plan` (propose un plan, ou montre où tu en es), `/revision:plan refaire heures=8` (nouveau plan avec 8 h par semaine).

**Ce qu'elle écrit** : `journal/plan.json`, après ta validation.
**Comment le plan est construit** : chapitre par chapitre dans ton ordre de travail (fiche et QCM, corrigé caché puis TD guidé puis TD seul, questions de cours, interro), 30 minutes de répétition espacée chaque semaine, et les examens blancs à la fin.
**Agents lancés** : aucun.
