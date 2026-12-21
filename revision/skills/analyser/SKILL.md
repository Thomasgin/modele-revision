---
name: analyser
description: Analyse de l'examen — lance l'analyste-examen sur les annales, les consignes et les corrigés fournis, puis présente le format, le barème (connu ou déduit), les types de questions, les notions qui reviennent et les priorités, et fait valider ce qui est déduit. Écrit journal/analyses/examen.md et examen.json. À utiliser après le démarrage, quand une annale ou une consigne est ajoutée, ou quand l'utilisateur demande « sur quoi porte l'examen ».
argument-hint: "[alias d'annale ou de consigne…]"
---

# /revision:analyser

Paramètres : `$ARGUMENTS` (par défaut : toutes les sources de type `annale`, `consignes` et `corrige` du registre). Réponds en français, en tutoyant l'utilisateur.

1. **Préalables** : `./doc list`. Sans annale ni consigne : dis-le ; propose de déposer un sujet ou une consigne (`/revision:ajouter`), ou de décrire l'épreuve à la main (elle est dans `projet.json`). Arrête-toi là.
2. **Agent** `revision:analyste-examen` : « Analyse l'examen à partir de : <alias…>. Analyse précédente : journal/analyses/examen.md (à mettre à jour) | aucune. » Durée : 5 à 10 minutes.
3. **Contrôle** : `./suivi valider journal/analyses/examen.json` → VALIDE. Sinon, renvoie les erreurs au même agent (SendMessage), une fois.
4. **Présenter** (20 lignes au plus) : format en une ligne ; barème (connu, ou déduit + sur quoi) ; parties et types de questions ; les 5 notions qui reviennent le plus (étiquette, nombre de questions) ; les priorités.
5. **Valider ce qui est déduit** (`a_confirmer`) : une question par point (AskUserQuestion, 4 au plus par série : « Oui » / « Je corrige ») ; sans outil de question, en texte. Reporte les corrections dans `examen.json` et `examen.md` (outil Edit), puis `./suivi valider` à nouveau. Ce qui n'est pas tranché reste dans `a_confirmer`.
6. **Accorder le projet** :
   - formats de `projet.json` (`examen.epreuves[].formats`) : s'ils diffèrent de ceux de l'analyse, propose la correction (et dis ce qu'elle change : banques de questions de cours, examen blanc…) ;
   - étiquettes à créer : propose-les ; si l'utilisateur accepte, ajoute-les à `domaine/etiquettes.txt`, puis relance le contrôle ;
   - `./suivi attente retirer analyste-examen` si l'étape y était ;
   - `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" claude_md.py`, puis note les décisions prises dans *Décisions de l'utilisateur* de `CLAUDE.md`.
7. **Suite** : `/revision:plan` (le planning se sert des priorités). Si un plan validé existe, propose de le refaire avec ces priorités.

## Aide

**À quoi elle sert** : savoir comment est fait l'examen (parties, barème, types de questions) et quelles notions reviennent, pour réviser d'abord ce qui rapporte le plus.

**Utilisation** : `/revision:analyser` (toutes les annales et consignes), ou `/revision:analyser exam-2526`. À relancer quand tu ajoutes une annale.

**Ce qu'elle écrit** : `journal/analyses/examen.md` (à lire) et `examen.json` (lu par le planning, l'examen blanc et les questions de cours).
**Agents lancés** : analyste-examen (5 à 10 minutes).
**À savoir** : un barème qui n'est pas écrit sur le sujet est déduit et marqué « à confirmer » ; tu peux le corriger.
