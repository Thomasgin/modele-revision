# Format : préparation de l'oral (`oral/`)

Produits par l'agent `oral-maker` (`/revision:oral-prep`), relus par le `relecteur` en mode `oral`. Trois fichiers :

| Fichier | Pour quoi | Contrôle |
|---|---|---|
| `oral/preparation.md` | le document de travail : consignes, sujet, concepts, plan minuté, pièges, sources, décisions | relecteur |
| `oral/questions.json` | les questions probables du jury, chacune avec ses attendus et une réponse modèle | `./suivi valider oral/questions.json` |
| `oral/diaporama.md` | le support, au format de `diaporama.md` ; le `.pptx` en est généré | `./pdf diaporama controler` |

Les calculs et les figures sont faits par des scripts de `scripts/oral/` (vérifiés, relançables).

## `oral/preparation.md`

```markdown
# Oral : <sujet>

> Consignes : `consignes-oral` (N p.). Format : 15 min + 10 min de questions, seul / à deux. Date : …

## 1. Les consignes en bref
Tableau des critères du jury (cité depuis les consignes, `alias p.N`) et ce qu'ils veulent dire pour cet oral.
Plan imposé ou suggéré. Points de vigilance. Ce que les consignes ne disent pas (→ §8 Décisions).

## 2. Le sujet en une phrase, et le fil conducteur
L'idée à faire passer, l'exemple suivi du début à la fin.

## 3. Les concepts à maîtriser
| # | Concept | Ce qu'il faut comprendre | Dans le cours (`alias p.N`, fiche) | Hors cours (à construire) |

## 4. Plan minuté
| Partie | Diap. | Durée | Orateur | Contenu | Critère |
Total, marge. Pour un oral à plusieurs : répartition et transitions.

## 5. L'exemple fil rouge (vérifié)
Chaque chiffre vient d'un script de `scripts/oral/` (nommé).

## 6. Pièges et limites à dire soi-même
Ce que le jury attend qu'on reconnaisse (performances théoriques ≠ observées, hypothèses, limites).

## 7. Sources
Cours (`alias p.N`), articles fournis (`alias p.N`), références extérieures **vérifiées** (auteurs, titre, revue, année) ; rien d'inventé.

## 8. Décisions
| Question | Options | Statut (décidé / à confirmer) |
```

## `oral/questions.json`

```json
{
  "oral": "consignes-oral",
  "questions": [
    {
      "id": "oral-q01",
      "type": "comprehension",
      "difficulte": 2,
      "tags": ["front-pareto"],
      "diapositive": 5,
      "question": "Pourquoi NSGA-II a-t-il besoin de la distance de crowding ?",
      "attendus": [
        {"point": "départager les solutions d'un même front", "poids": 1, "ref": "moea p.12"},
        {"point": "maintenir la diversité le long du front", "poids": 1, "ref": "moea p.12"}
      ],
      "reponse": "Réponse modèle, telle qu'on la dirait à l'oral, en 30 s à 1 min.",
      "relances": ["Et si on la supprimait, que verrait-on sur le front obtenu ?"]
    }
  ]
}
```

- `oral` : alias de la source des consignes (type `consignes`).
- `type` ∈ `comprehension` (le pourquoi d'une étape), `piege` (confusion classique), `approfondissement` (au-delà des diapositives), `limites` (performances, hypothèses, ce qui ne marche pas), `chiffre` (d'où vient tel nombre), `ouverture` (applications, liens avec d'autres domaines).
- `difficulte` ∈ 1..3 ; `tags` : étiquettes de `domaine/etiquettes.txt` ; `diapositive` : numéro de la diapositive concernée, ou `null`.
- `attendus` : 2 à 6 points, chacun `{point, poids > 0, ref}` ; `ref` = `alias p.N`, une référence de §7 de `preparation.md`, ou `script scripts/oral/x.py`.
- `reponse` : la réponse modèle, à l'oral, qui contient tous les attendus ; `relances` : 1 à 3 relances que le jury ferait.
- 15 à 30 questions ; tous les types présents ; au moins une question par partie du plan.

**Note d'une réponse** (comme pour les questions de cours) : somme des poids des attendus présents (moitié si partiel) / somme des poids. Score de répétition : ≥ 80 % → 1, ≥ 40 % → 0,5, sinon 0 ; juste seulement après une relance → 0,5 au plus.
