# PDF : à la demande

Par défaut, tout est produit en Markdown (`.md`), la version de référence.

- `/revision:pdf fiches/03_moea.md` en fait un PDF, après relecture ; `/revision:pdf perimes` refait ceux dont le `.md` a changé.
- Pour avoir des PDF systématiquement : `"pdf": true` dans `projet.json`.
- Chaque PDF est comparé automatiquement au `.md` (contrôle de fidélité).
- Il faut LaTeX installé (`./doc environnement` le vérifie).
