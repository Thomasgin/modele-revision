---
name: annale
description: Examen blanc en conditions réelles — le sujet entier d'une annale (ou un sujet inédit composé au format de l'examen), la durée réelle, aucune aide ; puis correction question par question selon le barème, note sur 20 contrôlée par ./suivi copie, erreurs envoyées en répétition espacée. À utiliser quand l'utilisateur veut faire une annale, un examen blanc ou se tester dans les conditions de l'examen.
argument-hint: "<alias d'annale|blanc> [sans-chrono] [partie=…]"
---

# /revision:annale

Paramètres : `$ARGUMENTS` — une annale (alias ou id) ou `blanc` (sujet inédit) ; `sans-chrono` ; `partie=<nom>` pour une seule partie. Réponds en français, en tutoyant l'utilisateur.
Règles de séance : lis `${CLAUDE_PLUGIN_ROOT}/docs/seance.md` (§2 vérifier, §7 corrigés cachés). Pendant l'épreuve, **aucune aide** : ni indice, ni verdict, ni explication.

## 0. Préparer (silencieux, sauf ce qui manque)
- **Barème** : `journal/analyses/examen.json` (parties, points, règle des ♣). Absent → propose `/revision:analyser` (5 à 10 min) ; sinon barème simple, dit à l'utilisateur avant l'épreuve : 1 point par QCM, le reste des 20 points réparti selon l'espace de réponse.
- **Annale** : le corrigé caché `corriges/NN_alias.md` doit exister (`./suivi etat` : correction `corrige`). Sinon, deux choix (AskUserQuestion ou texte) :
  1. « Préparer le corrigé d'abord » (recommandé) : `/revision:corriger ALIAS` (environ 20 min), puis l'épreuve ;
  2. « Commencer maintenant » : lance en arrière-plan `revision:auditeur` puis `revision:correcteur` sur l'annale (pas de relecture) pendant que l'utilisateur compose ; la correction attend leur fin et le dit (« corrigé non relu »).
  Si l'utilisateur a déjà fait cette annale en `/revision:td` (`./suivi etat` : autonomie ≠ `non_fait`), préviens : la note surestimera son niveau ; propose `blanc`.
- **Sujet `blanc`** : compose-le au format de l'analyse (mêmes parties, même nombre de questions, même proportion de ♣), en répartissant les questions selon `chapitres` et `priorites` :
  - QCM : `./suivi tirer --u <chapitres> --n K` (inédites et ratées d'abord) ;
  - questions rédigées : `./suivi tirer --banque cours --u <chapitres> --n K` ; banque absente pour un chapitre → `revision:cours-maker` d'abord, ou questions écrites par toi avec leur grille (attendus `alias p.N`), dans `journal/examens/` ;
  - exercices : réserve `exercices/` (solution vérifiée), sinon `revision:exo-maker`.
  Écris le sujet dans `journal/examens/blanc_AAAA-MM-JJ.md` et la clé (ids, bonnes lettres, grilles) dans `journal/examens/blanc_AAAA-MM-JJ_cle.json`. Ne réutilise pas une question d'annale que l'utilisateur n'a pas encore faite.

## 1. Lancer l'épreuve
- Consignes en 3 lignes : durée, documents interdits, barème par partie, « réponds dans l'ordre que tu veux ; écris `rendre` quand tu as fini ».
- Heure de début : `date +%H:%M` ; annonce l'heure de fin. Crée la copie `journal/examens/NN_alias_AAAA-MM-JJ.md` (ou `blanc_…`) avec l'en-tête (sujet, début, durée).
- **Sujet entier, en un message**, fidèle à l'original (lu sur le rendu des pages, `./doc page ALIAS tout`) : numérotation, options des QCM en lettres A-E dans l'ordre du sujet, ♣ visibles. Figures : donne le chemin du rendu (`sources/pages/NN_alias_pN.png`) à ouvrir, et recopie les données lisibles en tableau. Question « tracer sur la figure » : l'utilisateur répond par écrit (ensembles de points, coordonnées).
- QCM : réponses en lettres (`1 B, 2 AC, 3 ?`). Questions rédigées : texte libre, une question par bloc (`Q7 : …`).

## 2. Pendant l'épreuve
- Chaque message de l'utilisateur : recopie ses réponses **telles quelles** dans la copie (outil Edit, à la suite), réponds seulement « Noté (Qx, Qy). Il reste N min. » (`date +%H:%M`). Aucun commentaire sur le fond.
- `pause` / `reprendre` : chronomètre suspendu (noté dans la copie). Temps écoulé : dis-le une fois ; les réponses suivantes sont notées « hors temps » (corrigées, mais signalées).
- `rendre` (ou temps écoulé et l'utilisateur confirme) → correction.

## 3. Correction
Source de vérité : le corrigé caché (annale) ou la clé (blanc) ; un calcul non couvert se vérifie par script (`journal/brouillons/`, `./verif`).
- **QCM** : `./suivi noter ID COCHEES BONNES` par question, puis × les points de la question ; règle des ♣ de l'analyse (si elle diffère de celle de `./suivi noter`, applique-la et dis-le).
- **Questions rédigées** : points attendus du corrigé (ou grille de la banque) ; présent = son poids, partiel = moitié, absent = 0 ; grille j / p / f de l'annale = 1 / 0,5 / 0 de la valeur de la question. Sois le correcteur exigeant mais juste : pas de point pour une idée vague, pas de pénalité pour une formulation différente mais exacte.
- Écris la notation dans `journal/examens/<même nom>.json` :
  `{"sujet": "exam-2526"|"blanc", "date": "AAAA-MM-JJ", "duree_min": 90, "temps_min": 84, "total": 20, "questions": [{"id": "exam-2526-q1", "partie": "QCM", "u": "<alias : l'annale, ou le chapitre de la question pour un blanc>", "max": 1, "points": 0.5, "tags": ["…"], "q": "résumé en une ligne", "commentaire": "…"}]}`
  (`id` : `ALIAS-qN` pour une annale, l'id de banque pour un blanc, pour que la répétition espacée retrouve la question).
- `./suivi copie journal/examens/<nom>.json --controle` → corrige les erreurs signalées ; puis `./suivi copie journal/examens/<nom>.json` (note /20, enregistrement des questions, note de l'examen blanc). **Ne calcule pas la note de tête** : c'est celle de `./suivi copie`.
- Complète la copie `.md` : pour chaque question, points / max, ce qui manquait, la réponse attendue en bref (`alias p.N`).

## 4. Restituer (40 lignes au plus)
1. **Note /20** et détail par partie (sortie de `./suivi copie`), temps utilisé.
2. **Question par question** : ✅ / 🟡 / ❌, points ; pour ce qui est perdu : l'erreur et la bonne réponse en 1 à 3 lignes.
3. **Ce qui coûte le plus de points** : 2 ou 3 causes (notion, méthode, rédaction trop courte, temps).
4. **À faire** : 1 à 3 actions (`/revision:question-cours <chapitre>`, `/revision:exercice <notion>`, `/revision:repetition` demain), et `./suivi plan fait "annale ALIAS"`.
Propose ensuite d'afficher le corrigé complet (`corriges/NN_alias.md`).

## Aide

**À quoi elle sert** : passer un examen blanc dans les conditions réelles (sujet entier, durée réelle, sans aide), puis avoir une correction au barème et une note sur 20.

**Utilisation** : `/revision:annale exam-2526` (une annale), `/revision:annale blanc` (un sujet inédit au format de ton examen, tiré de tes banques), `/revision:annale exam-2526 partie=QCM` (une partie seulement), `sans-chrono` pour ne pas être minuté.
Pendant l'épreuve : réponds comme tu veux (`1 B, 2 AC` pour les QCM, `Q7 : …` pour les questions rédigées), `pause`, `reprendre`, `rendre` quand tu as fini. Aucune aide n'est donnée avant `rendre`.

**Ce qu'elle écrit** : ta copie et sa correction dans `journal/examens/`, ta note (`./suivi etat` : examens blancs), chaque question dans ta progression (les ratées reviennent en répétition espacée).
**Agents lancés** : aucun si le corrigé de l'annale est prêt ; sinon `/revision:corriger` d'abord (environ 20 min), ou auditeur + correcteur en arrière-plan pendant que tu composes.
