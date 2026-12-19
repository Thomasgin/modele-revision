# Format : revue (`journal/revues/NN_alias.md`)

Écrite par `relecteur`. Une section par passage, ajoutée à la suite (jamais d'écrasement des revues précédentes) :

```markdown
## Revue n — mode <fiche|corrige|qcm|exercices> — <date> — <fichier relu>

Méthode : ce qui a été refait indépendamment (scripts `rev_*.py`, pages lues sur le rendu).

VERDICT: APPROUVÉ | À CORRIGER
- [bloquant|important|mineur] <emplacement : Ex n · Qm | §x.y | id de question> — problème — correction suggérée (concrète) — vérifié par : <scripts/…/rev_….py | alias p.N (rendu)>
- …
Erreurs à reporter ailleurs : (fichier, emplacement) ou « aucune »
Non vérifié : ce que la relecture n'a pas pu contrôler (🟡), ou « rien »
Points forts : 1 à 3 puces
```

- **bloquant** : faux (résultat, définition, référence qui ne dit pas cela, bonne réponse de QCM fausse).
- **important** : trompeur, incomplet, ambigu, référence absente sur un point de cours, résultat sans assert.
- **mineur** : style, présentation.
- `APPROUVÉ` s'il ne reste ni bloquant ni important. Un travail juste mérite un APPROUVÉ : ne pas inventer de problèmes.
