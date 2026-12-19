# Les sources et les références `alias p.N`

Chaque document classé reçoit un numéro (`id`) et un nom court (`alias`), visibles avec `./doc list`.

- Plages de numéros : cours 01-14, TD/TP 15-34, annales 35-49, corrigés fournis 50-69, consignes/articles 70-79, notes et manuscrits 80-99.
- Toute affirmation des documents produits renvoie à une page : `moea p.12`.
- `./doc view ALIAS -p 12` affiche le texte de la page ; `./doc page ALIAS 12` en fait une image, pour lire figures et formules.
- `./doc grep "Pareto" -i` cherche dans toutes les sources.

Voir CONCEPTION.md §4.3.
