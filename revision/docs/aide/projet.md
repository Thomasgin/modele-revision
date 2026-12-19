# projet.json : la configuration du projet

Champs principaux :

- `matiere`, `niveau`, `systeme` (`linux` ou `windows`) ;
- `examen` : `date` et `epreuves` (type, durée, documents autorisés, formats : qcm, questions-cours, exercices…) ;
- `objectifs`, `temps_disponible` ;
- `domaine` (voir le sujet `domaine`), `formules` ;
- `pdf` (false par défaut), `langue_sortie` (`fr` par défaut) ;
- `ordre` : ordre de travail des chapitres.

`./suivi examen 2027-01-20` fixe la date de l'examen.
