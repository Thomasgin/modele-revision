# Le module de domaine : comment on vérifie selon la matière

Le dossier `domaine/` du projet dit comment vérifier. Il réunit un ou plusieurs modules :

**Fournis avec le plugin**
- `sources` : chaque affirmation rattachée à une page (matières sans calcul) ; toujours utile en complément ;
- `calcul-sympy` : calculs refaits par script sympy/numpy (maths, physique, probabilités…).

**Créés à la demande**, pour ta matière (`/revision:domaine`) : ils ne sont pas écrits d'avance. Le catalogue (non exhaustif, `./suivi domaine catalogue`) en propose : `code-python` (code exécuté et testé), `sql` (requêtes sur une base SQLite), `optimisation`, `graphes`, `statistiques`, `apprentissage`, `logique`, `quantique`. Une autre matière reçoit un module au nom libre, créé de la même façon. À la création :
1. le squelette est posé dans `domaine/` et les bibliothèques Python installées dans `venv/` (avec ton accord ; seulement des bibliothèques `pip`, sans compilateur, pour marcher aussi sous Windows) ;
2. l'agent `module-maker` écrit, d'après tes cours, la bibliothèque `domaine/lib/NOM.py`, un exemple vérifié `domaine/exemples/NOM_exemple.py`, les conventions de la matière (à valider) et la grille du relecteur ;
3. `./suivi domaine pret NOM` contrôle le tout : l'exemple doit passer avec ses `assert`.

`domaine/` contient aussi `conventions.md` (notations à respecter, validées par toi), `grille.md` (ce que le relecteur contrôle) et `etiquettes.txt` (la liste des notions suivies).
Choisi au démarrage (`/revision:demarrer`), complété en cours de route par `/revision:domaine`.
