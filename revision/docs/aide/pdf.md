# PDF : à la demande

Par défaut, tout est produit en Markdown (`.md`), la version de référence.

- `/revision:pdf fiches/03_moea.md` en fait un PDF, après relecture ; `/revision:pdf perimes` refait ceux dont le `.md` a changé.
- Pour avoir des PDF systématiquement : `"pdf": true` dans `projet.json`.
- Chaque PDF est comparé automatiquement au `.md` (contrôle de fidélité).
- Il faut LaTeX installé (`./doc environnement` le vérifie).
- Sous Windows : MiKTeX (`winget install MiKTeX.MiKTeX`) ou TeX Live. LaTeX est trouvé même hors du PATH ; sans Perl, `latexmk` de MiKTeX ne marche pas et `./pdf compiler` lance LuaLaTeX directement (même résultat). Voir `/revision:aide windows`.
