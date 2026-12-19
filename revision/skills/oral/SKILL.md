---
name: oral
description: Simulation de jury pour l'oral — l'utilisateur présente diapositive par diapositive (chronométré, transcription gardée), puis le jury pose ses questions (banque oral/questions.json et questions tirées de la présentation), relance, et rend un retour sur le fond (exactitude, compréhension) et la forme (structure, temps par diapositive), critère par critère des consignes. Mode questions seules. À utiliser quand l'utilisateur veut répéter son oral, s'entraîner aux questions du jury ou chronométrer sa présentation.
argument-hint: "[complet|questions|diapo=N] [n=5] [sans-chrono]"
---

# /revision:oral

Paramètres : `$ARGUMENTS` — `complet` (défaut : présentation puis questions), `questions` (questions du jury seules, sans support), `diapo=N` (une diapositive, pour la retravailler) ; `n=` nombre de questions (défaut : 1 par 2 min de questions prévues, 5 au plus en mode complet) ; `sans-chrono`. Réponds en français, en tutoyant l'utilisateur.
Règles de séance : `${CLAUDE_PLUGIN_ROOT}/docs/seance.md` (enregistrement, étiquettes, vérification), **sauf** §3 : un jury ne corrige pas pendant l'épreuve. Formats : `${CLAUDE_PLUGIN_ROOT}/docs/formats/oral.md`, `diaporama.md`.

## 1. Préparer (silencieux)
- Il faut `oral/diaporama.md` et `oral/questions.json` (sinon propose `/revision:oral-prep` et arrête). Lis `oral/preparation.md` (critères des consignes, plan, pièges), le diaporama (points **et notes**), l'épreuve dans `projet.json` (durée de la présentation, des questions).
- Copie de séance : `journal/oraux/AAAA-MM-JJ_HHMM.md` (Write), en-tête : mode, début (`date +%H:%M`), durée prévue. Tout ce que dit l'utilisateur y est recopié **tel quel** (Edit, à la suite).
- Mode `questions` : passe au §3.

## 2. Présentation (modes `complet` et `diapo=N`)
- Annonce : durée, heure de fin prévue, consigne : « Présente comme devant le jury, diapositive par diapositive : commence chaque bloc par « Diapo N », écris (ou dicte) ce que tu dirais, phrases complètes. Plusieurs diapositives par message si tu veux. `fin` quand tu as terminé. » Donne le titre de la diapositive 1.
- À chaque message : recopie sous `### Diapo N` dans la copie, puis réponds seulement « Noté (diapo N). Diapo suivante : *titre*. ⏱ il reste ~M min » (`date +%H:%M`). **Aucun commentaire sur le fond**, aucune aide (sauf `stop` ou `pause`).
- À `fin` (ou temps écoulé, signalé une fois) : `./suivi oral temps journal/oraux/FICHIER.md` → temps de parole estimé par diapositive (mots / 130 par min) ; note aussi le temps réel écoulé. Les deux vont dans la copie.
- Pendant que l'utilisateur parlait, tu as noté (pour toi) : erreurs de fond (vérifiées contre la préparation, la fiche ou la source, `./verif` pour un calcul), imprécisions, notions survolées, notes de l'orateur oubliées. Elles nourrissent les questions et le retour.

## 3. Questions du jury
- Tirage : `./suivi tirer --banque oral --n N` (inédites et ratées d'abord ; mode complet : privilégie `piege`, `limites`, `chiffre`, et les diapositives où la présentation était faible). En mode complet, **1 ou 2 questions sont tirées de la présentation elle-même** (une imprécision entendue : « Tu as dit que … : pourquoi ? »), avec des attendus que tu fixes **avant** la réponse, depuis la préparation ou la source.
- Une question à la fois, courte, comme un jury. Réponse partielle ou floue : **une** relance (`relances` de la question, ou la tienne). Pas de correction ni de « juste / faux » pendant cette phase : « Merci. » puis question suivante. Le temps des questions est suivi (`date +%H:%M`).
- Note **pour toi** chaque réponse sur ses attendus (présent / partiel = moitié / absent) ; juste seulement après relance → 0,5 au plus. Recopie questions et réponses dans la copie.

## 4. Retour (à la fin, d'un bloc)
1. **Questions** : pour chacune, note en % des attendus, ce qui manquait, et la réponse modèle (courte).
2. **Fond** : chaque erreur entendue dans la présentation, avec la version juste et sa source (`alias p.N`) ; ce qui montrait une vraie compréhension ; ce qui sonnait récité.
3. **Forme** : structure (le plan a-t-il été suivi, le fil conducteur tenu ?), temps par diapositive (sortie de `./suivi oral temps` : trop long, trop court, non présentée), transitions, figures commentées ou non.
4. **Critères des consignes** (`oral/preparation.md` §1) : un par ligne, ✅ / 🟡 / ❌ et une phrase.
5. **Trois choses à travailler** d'ici la prochaine répétition, chacune avec une action (`/revision:explique …`, retoucher telle diapositive par `/revision:oral-prep`, `/revision:oral diapo=N`, `/revision:oral questions`).
Le retour est ajouté à la copie.

## 5. Enregistrer et finir
- Chaque question : `./suivi record --u CONSIGNES --kind oral --qid ID --score S --tags "…" --q "résumé"` (S = 1 si ≥ 80 % des attendus, 0,5 si ≥ 40 %, 0 sinon ; question tirée de la présentation : `--qid oral-libre-AAAAMMJJ-k`). Présentation (modes complet et diapo) : `--qid oral-presentation` (ou `oral-diapo-N`), S = 1 si aucun critère ❌ ni erreur de fond, 0,5 si une ou deux, 0 sinon, avec les étiquettes des erreurs. Un seul appel Bash avec `&&`.
- `./suivi plan fait "/revision:oral questions"` (mode questions) ou `./suivi plan fait "/revision:oral"` (mode complet).
- seance.md §9 (bilan en deux lignes et suite proposée).

## Aide

**À quoi elle sert** : répéter ton oral devant un jury simulé : tu présentes, il chronomètre, te pose des questions (dont des pièges), relance, puis te dit ce qui allait et ce qui n'allait pas, sur le fond et sur la forme.

**Utilisation** : `/revision:oral` (répétition complète), `/revision:oral questions` (questions du jury seules, `n=8` pour en avoir plus), `/revision:oral diapo=5` (une diapositive), `sans-chrono`.
Pendant la présentation : commence chaque bloc par « Diapo N », puis `fin`. Aussi : `pause`, `stop`.

**Ce qu'elle écrit** : la copie de séance `journal/oraux/` (ta présentation telle quelle, les questions, le retour) et tes notes (`./suivi`).
**Temps** : estimé à 130 mots par minute à partir de ton texte ; à l'oral réel on parle souvent plus lentement, garde une marge.
**Il faut d'abord** `/revision:oral-prep` (diaporama et questions du jury).
