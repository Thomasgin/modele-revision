# Format : banque de questions de cours (`questions-cours/NN_alias.json`)

Écrite par `cours-maker`, validée par `./suivi valider questions-cours/NN_alias.json`, relue par `relecteur` (mode `questions-cours`). Sert `/revision:question-cours`, `/revision:interro` et l'examen blanc (`/revision:annale blanc`).

```json
{"unite": "moea", "questions": [
  {"id": "moea-c01", "type": "explication", "difficulte": 2, "tags": ["crowding-distance"], "ref": "moea p.14",
   "annale": "exam-2526 q13",
   "question": "Comment se calcule la crowding distance ? Que représente-t-elle ?",
   "longueur": "6 à 10 lignes", "bareme": 4,
   "attendus": [
     {"point": "Calculée dans un même front, objectif par objectif, après tri des solutions selon cet objectif", "poids": 1, "mots_cles": ["même front", "tri"], "ref": "moea p.14"},
     {"point": "Pour une solution : somme, sur les objectifs, de l'écart normalisé entre ses deux voisines", "poids": 1.5, "mots_cles": ["voisines", "normalisé", "somme"], "ref": "moea p.14"},
     {"point": "Les extrêmes reçoivent une distance infinie (toujours conservées)", "poids": 0.5, "mots_cles": ["infini", "extrêmes"], "ref": "moea p.14"},
     {"point": "Représente la densité autour de la solution : grande distance = zone peu peuplée, préférée pour la diversité", "poids": 1, "mots_cles": ["densité", "diversité"], "ref": "moea p.15"}],
   "structure": "définition du calcul → cas des extrêmes → interprétation → usage dans NSGA-II",
   "erreurs": ["calculer la distance sur toute la population au lieu d'un front", "oublier la normalisation"],
   "modele": "Réponse modèle complète, à la longueur attendue."}
]}
```

- `type` : `definition`, `explication` (comment / pourquoi), `comparaison`, `methode` (décrire un algorithme ou une démarche), `exemple`, `plan` (dissertation : plan attendu).
- `difficulte` 1 à 3 ; `tags` : étiquettes de `domaine/etiquettes.txt` ; `ref` et chaque `attendus[].ref` : `alias p.N`.
- `bareme` = somme des `poids` des attendus (contrôlé) ; 3 à 7 attendus par question, chacun **vérifiable** (présent ou non dans une copie).
- `annale` (facultatif) : la question d'annale dont elle est tirée ou proche. Toute question de cours posée dans une annale a son entrée (reformulée si besoin).
- `modele` : la réponse qu'un correcteur exigeant noterait au maximum, à la longueur de `longueur`, formules en Unicode.
- Notation (`/revision:question-cours`) : chaque attendu présent = son poids, partiel = moitié, absent ou faux = 0 ; une affirmation fausse ajoutée retire au plus 0,5 point.
