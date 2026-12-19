# Les originaux sont protégés

- Les documents de `sources/<type>/` et de `depot/originaux/` ne peuvent pas être modifiés par Claude (règles `deny` de `.claude/settings.json`).
- Ces règles ne couvrent pas les commandes shell : le registre garde donc une empreinte (sha256) de chaque original.
- `./doc empreintes` vérifie qu'aucun original n'a changé ; `/revision:bilan` le fait aussi.
