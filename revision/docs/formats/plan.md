# Format : planning de révision (`journal/plan.json`)

Proposé par `./suivi plan proposer` (calcul à rebours depuis la date de l'examen), ajusté et validé avec l'utilisateur par `/revision:plan`, coché au fil des séances (`./suivi plan fait`).

```json
{"cree": "2026-12-19", "examen": "2027-01-20", "heures_semaine": 6, "valide": false,
 "semaines": [
   {"debut": "2026-12-21", "heures": 6, "taches": [
     {"id": "T01", "action": "/revision:cours moo-intro", "heures": 1.0, "pourquoi": "chapitre prioritaire (35 % de l'examen)", "fait": false},
     {"id": "T02", "action": "/revision:td td-moo-1", "heures": 1.5, "pourquoi": "TD lié", "fait": false}]}],
 "alertes": ["temps insuffisant : 3 tâches ne tiennent pas avant l'examen"]}
```
- Une semaine commence le lundi (la première au jour de création). `heures` : temps de l'utilisateur, pas le temps de calcul des agents.
- `action` : une commande du plugin, exactement comme on la tape. `./suivi plan fait "td td-moo-1"` coche la première tâche non faite dont l'action est exactement ce texte, sinon la première qui le contient.
- `avant` (facultatif) : date de l'épreuve dont dépend la tâche, quand elle n'est pas la date de l'examen (une épreuve orale le 18, l'écrit le 20) ; la tâche est placée dans une semaine qui commence avant cette date. `derniere_epreuve` : la date de la dernière épreuve, où s'arrête le plan.
- Oral (épreuve `type: "oral"`) : `/revision:oral-prep` en tête (tant que la préparation des consignes n'est pas `pret`), puis `/revision:oral questions` et deux `/revision:oral` complets à la fin, avant la date de l'oral.
- Ajustements de l'utilisateur : modifier le fichier (outil Edit) puis `./suivi plan valider`, qui le contrôle.
