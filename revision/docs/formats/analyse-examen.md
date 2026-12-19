# Format : analyse de l'examen (`journal/analyses/examen.md` + `examen.json`)

Écrite par `analyste-examen` à partir des annales, des consignes et des corrigés fournis ; lancée par `/revision:analyser` (et par `/revision:demarrer`). Le `.json` est contrôlé par `./suivi valider journal/analyses/examen.json` et lu par `./suivi plan`, `/revision:annale` et `/revision:question-cours`.

## `examen.md` (pour l'utilisateur, 60 à 120 lignes)
```markdown
# Analyse de l'examen — <matière>
> Sources : `exam-2526 p.1-11`, consignes … · Date : AAAA-MM-JJ

## Format
Durée, documents, parties (nombre de questions, type de réponse attendu), ce que la page de garde impose (« Les questions ♣ peuvent… » cité court).

## Barème
Connu (cité avec `alias p.N`) ou **déduit** (marqué « à confirmer » : sur quoi repose la déduction).

## Types de questions
Par partie : définitions, « comment… / pourquoi… », calcul, tracé sur figure, comparaison… avec 1 exemple court chacun (`alias p.N`).

## Notions qui reviennent
Tableau : étiquette · nombre de questions · questions (`exam-2526 q5, q13`) · chapitres du cours.

## Priorités
5 à 10 lignes, de la plus rentable à la moins : quoi travailler, sous quelle forme (QCM, réponse rédigée, calcul), et pourquoi.

## À confirmer
Ce que les documents ne disent pas (barème, durée par partie, calculatrice…).
```

## `examen.json`
```json
{"sources": ["exam-2526"], "duree_min": 90, "documents": "aucun", "total": 20, "bareme_connu": false,
 "parties": [
   {"nom": "QCM", "format": "qcm", "questions": 5, "points": 5, "ref": "exam-2526 p.1-2",
    "bareme": "1 point par question ; ♣ : 1 si exact, 0,5 si partiel sans réponse fausse, 0 sinon"},
   {"nom": "Questions de réflexion", "format": "questions-cours", "questions": 13, "points": 15, "ref": "exam-2526 p.3-11",
    "bareme": "j / p / f : 1 / 0,5 / 0 de la valeur de la question"}],
 "notions": {"crowding-distance": {"poids": 2, "questions": ["exam-2526 q5", "exam-2526 q13"], "chapitres": ["moea"]}},
 "chapitres": {"moea": 0.45, "moo-intro": 0.35},
 "priorites": ["crowding-distance", "dominance-pareto"],
 "a_confirmer": ["barème : déduit de la grille j/p/f, aucun total écrit sur le sujet"]}
```
- `parties[].format` : un format de `projet.json` (`qcm`, `questions-cours`, `exercices`, `probleme`, `dissertation`, `code`, `oral`).
- La somme des `points` des parties vaut `total`.
- `notions` : étiquettes de `domaine/etiquettes.txt` seulement ; `poids` = nombre de questions qui la mobilisent (toutes annales confondues).
- `chapitres` : part de l'examen par cours (alias), somme ≈ 1.
- `priorites` : étiquettes, de la plus rentable à la moins.
