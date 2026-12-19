# Le dépôt : où mettre tes documents

`depot/` est la boîte d'entrée du projet. Tu y déposes n'importe quoi : PDF de cours, TD, annales, corrigés, consignes, photos de notes.

- `./doc inventaire` liste ce qui attend d'être classé, avec un type proposé.
- `./doc classer FICHIER --type cours` copie l'original dans `sources/cours/`, l'archive dans `depot/originaux/` et l'inscrit au registre.
- Rien n'est jamais supprimé : l'original reste dans `depot/originaux/`.
- Les photos de manuscrits restent dans `depot/` jusqu'à la numérisation (prévue en V8).

Commande : `/revision:ajouter` (prévue en V1) fait tout cela pour toi.
