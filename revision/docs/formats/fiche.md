# Format : fiche de cours (`fiches/NN_alias.md`)

Le support central de révision d'un chapitre. Il sert à **comprendre**, puis à **réussir les exercices seul**.
Écrite par `redacteur-fiche`, relue par `relecteur` (mode `fiche`). Longueur : 150 à 450 lignes selon le chapitre.

```markdown
# NN — Titre du chapitre
> Source : `alias` (p.1-N) · TD liés : `td-x` · Prérequis : fiches `NN_autre` · Lecture : ~N min

## 1. En bref
5 lignes : le problème traité, l'idée centrale, ce qu'on sait faire après.

## 2. Objectifs — je dois savoir…
5 à 8 puces commençant par un verbe : expliquer…, définir…, calculer…, comparer…, appliquer….

## 3. Notions
### 3.1 <Notion>
- **Intuition** : l'image mentale, en une ou deux phrases ; une analogie, et où elle s'arrête.
- **Définition** : celle du cours, avec ses symboles définis (`alias p.N`).
- **Exemple** : un petit exemple concret (calculé et vérifié par script s'il y a un calcul).
- **Piège** : la confusion classique sur cette notion (si elle existe).

## 4. Méthodes
Une sous-section par savoir-faire du chapitre (algorithme à dérouler, calcul type, démarche) :
recette numérotée → exemple **entièrement déroulé**, une étape par ligne → « Vérifié : `scripts/fiches/NN_alias.py` ».
Chapitre sans calcul : « Démarches et comparaisons » (tableaux comparatifs, critères de choix, schémas).

**Figures** (facultatives, 0 à 3 en général) : là où une forme, une position ou une évolution se voit mieux qu'elle ne se lit (front de Pareto, courbe, graphe, déroulé, schéma), selon `docs/formats/figures.md` : script `scripts/figures/NN_alias_*.py`, PNG dans `fiches/figures/`, `![légende](figures/…png)`.

## 5. Lien avec les TD et l'examen
| Question (TD, annale) | Méthode (§4.x) | Notion |
Sans les résultats : l'utilisateur fera les TD seul.

## 6. Pièges et confusions fréquentes
## 7. À retenir
8 à 12 puces denses, révisables en 2 minutes.

## 8. Questions clés
10 à 16 questions (définition, compréhension, calcul court, comparaison), réponses repliables :
<details><summary>Q1. …</summary>

Réponse en 2 à 5 lignes (`alias p.N`).
</details>

## 9. Glossaire
| Terme | Autre langue | Définition courte |
```

Règles :
- Chaque définition, résultat ou affirmation du cours porte sa référence `alias p.N` ; ce qui vient d'ailleurs est marqué « hors cours » ; ce qui n'est pas vérifié est marqué « non vérifié ».
- Expliquer ce que les diapositives ne disent pas (le pourquoi, les liens, les limites) plutôt que les paraphraser.
- Renvoyer aux fiches déjà écrites (« voir fiche 03 §3.2 ») au lieu de répéter.
- Formules : `docs/ecrire-maths.md`.
