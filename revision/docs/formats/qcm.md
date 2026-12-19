# Format : banque de QCM (`qcm/NN_alias.json`)

Écrite par `qcm-maker`, validée par `./suivi valider qcm/NN_alias.json`, relue par `relecteur` (mode `qcm`).

```json
{"unite": "moea", "questions": [
  {"id": "moea-001", "type": "concept", "difficulte": 2, "tags": ["dominance-pareto"], "ref": "moea p.4",
   "question": "Une solution a domine b (minimisation) si…",
   "options": ["…", "…", "…", "…"], "reponse": 1,
   "explication": "Pourquoi la bonne réponse est juste, et pourquoi le distracteur le plus tentant est faux (2 à 4 lignes)."},
  {"id": "moea-002", "type": "piege", "difficulte": 2, "tags": ["crowding-distance"], "ref": "fiche §3.4",
   "multi": true, "question": "♣ Parmi ces affirmations sur la distance de crowding, lesquelles sont vraies ?",
   "options": ["…", "…", "…", "…"], "reponse": [0, 2], "explication": "…"}
]}
```

- `type` : `concept`, `definition`, `methode`, `calcul`, `application`, `notation`, `piege` (ou la liste `types_qcm` du domaine).
- `difficulte` 1, 2 ou 3 (≈ 30 / 45 / 25 %). `tags` : uniquement ceux de `domaine/etiquettes.txt`. `ref` : `alias p.N` ou `fiche §x.y`.
- **♣ ≈ 20 %** : `"multi": true`, `reponse` = liste d'indices, jamais toutes les options, énoncé préfixé par ♣. Si l'examen en contient (annale), viser la même proportion qu'à l'examen.
- 4 options de préférence (3 à 5), 160 caractères au plus chacune ; distracteurs tirés de confusions réelles ; jamais « toutes les réponses » ni « aucune ».
- Position des bonnes réponses répartie ; pas de doublon de fond.
- Toute question `calcul` (et tout doute) est vérifiée par `scripts/qcm/NN_alias.py`, un bloc + `assert` par question (`# moea-001`).
- Ne pas reprendre les résultats d'un TD que l'utilisateur n'a pas encore fait (`./suivi etat`).
