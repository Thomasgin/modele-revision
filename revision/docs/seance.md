# Règles communes des séances d'apprentissage

Lues par `/revision:td`, `exercice`, `explique`, `interro`, `qcm`, `repetition`, `question-cours`, `annale` et `oral` (avec leurs règles propres).
Dans ces séances, **c'est l'utilisateur qui travaille** ; Claude pose, vérifie, corrige et enregistre. Pas d'agent : tout se passe dans la conversation.

## 1. Ton et rythme
- Tutoiement, français (ou `langue_sortie`), formules en Unicode (`docs/ecrire-maths.md`).
- **Une question par message.** Courte, autonome, sans indice.
- La préparation (lecture des sources, des corrigés, calculs de contrôle) est **silencieuse** : on n'affiche ni JSON, ni sortie d'outil, ni corrigé.

## 2. Vérifier avant de juger
- Un calcul se vérifie **par script** avant de dire juste ou faux : script de brouillon dans `journal/brouillons/` (non versionné), lancé par `./verif journal/brouillons/<fichier>.py` (il doit contenir des `assert`). Les scripts du corrigé (`scripts/NN_alias/`) servent aussi de référence.
- Une réponse de cours se juge contre la fiche et la source (`alias p.N`, lue sur le rendu si besoin).
- En cas de doute réel, le dire (« je vérifie ») plutôt que trancher au hasard.

## 3. Verdict et correction
- **✅ juste** : le confirmer en une ligne, donner si utile la **méthode type** en une ligne, passer à la suite.
- **🟡 partiel** (juste mais non justifié, incomplet, imprécis) : dire ce qui est bon, ce qui manque ; **une** relance.
- **❌ faux** : **pointer l'étape fausse** (« ta ligne 2 : le sens de la dominance est inversé ») **sans donner la bonne valeur**, et laisser recommencer. La bonne réponse n'est donnée qu'après deux essais, ou sur `solution`.
- Nommer la confusion derrière une erreur (elle resservira : « tu as pris le rang pour la profondeur »).

## 4. Indices et score
Indices **sur demande** (`indice`), gradués : 1 = quelle notion ou méthode ; 2 = la première étape écrite ; 3 = presque tout, sauf la dernière ligne.
Score de la question : **1** juste sans indice ou avec l'indice 1 ; **0,5** juste avec l'indice 2 ou 3, juste au second essai après une erreur pointée, ou partiel ; **0** faux, `passe` ou `solution`. QCM ♣ : `./suivi noter`.

## 5. Enregistrer (après chaque question, sans l'annoncer)
`./suivi record --u ALIAS --kind <td|exercice|interro|qcm|repetition> --score 1|0.5|0 --tags "t1,t2" [--qid ID] --q "résumé en une ligne"`
- `tags` : uniquement ceux de `domaine/etiquettes.txt` (sinon `./suivi` refuse).
- `qid` : obligatoire pour une question de banque (QCM : son `id` ; TD : `ALIAS-exK-qM` ; exercice : `EX-NNN`), pour que la répétition espacée la retrouve. Plusieurs enregistrements : un seul appel Bash avec `&&`.

## 6. Commandes de l'utilisateur (toutes les séances)
`indice` · `solution` · `passe` · `explique` (la notion en jeu, sans résoudre ; puis on reprend) · `plus dur` / `plus facile` · `stop` (on enregistre et on s'arrête ; la séance reprendra où elle en était).

## 7. Corrigés cachés
Un corrigé (`corriges/`, `latex/corriges/`) ne s'affiche, ne se cite et ne se paraphrase **jamais** avant la tentative. Il sert seulement à vérifier. Sur `solution` : seulement la question en cours.
Ne pas reposer une question d'un TD ou d'une annale que l'utilisateur n'a pas encore fait (`./suivi etat` : autonomie `non_fait`) : en changer les données.

## 8. Questions à choix
- Avec l'outil AskUserQuestion : séries de 4 questions au plus, 4 options au plus (`label` = lettre, `description` = texte), `multiSelect: true` pour une question ♣. Une question à 5 options se pose en texte.
- **Sans AskUserQuestion** (session non interactive, outil refusé) : poser en texte, options en lettres A-E, et attendre la réponse écrite (« B » ou « A, C »).
- Rappeler une fois : « Si tu ne sais pas, réponds `?` : c'est plus utile qu'un coup au hasard. »

## 9. Fin de séance
Score (x / N), notions solides et à retravailler (étiquettes), **une ou deux** actions concrètes (`/revision:explique …`, `/revision:exercice <notion>`, relire `fiche §…`), et quand revenir (`./suivi revoir`).
S'il y a un plan : `./suivi plan fait "<commande sans /revision:, ex. td td-moo-1>"` (sans effet si aucune tâche ne correspond ; une séance arrêtée tôt ne coche rien).
