# Méthode générale (toutes matières)

Lue par tous les agents et toutes les skills du plugin `revision`, après le `CLAUDE.md` du projet.
**Une décision notée dans le `CLAUDE.md` du projet l'emporte sur ce document.**
Ordre de lecture : `CLAUDE.md` du projet → ce fichier → le format concerné (`docs/formats/`) → `domaine/`.

## 1. Les trois principes

1. **Rien ne s'invente.** Chaque affirmation est soit vérifiée par un script (`assert`), soit rattachée à une page de source (`alias p.N`). Sinon elle est marquée **« non vérifié »**, en clair, à l'endroit où elle apparaît.
2. **Les rôles sont séparés.** Celui qui produit ne vérifie pas son propre travail. Le relecteur refait le travail depuis la source **avant** de regarder celui de l'auteur.
3. **La tentative passe avant la solution.** Un corrigé reste caché tant que l'utilisateur n'a pas essayé ; les indices sont gradués, du plus léger au plus explicite.

## 2. Les sources

- Le registre `sources/registre.json` est la seule liste des sources (`./doc list`). Une source absente du registre n'existe pas pour les agents.
- **Référence** : `alias p.N` (par exemple `moea p.12`). Une plage : `moea p.12-14`.
- **Lecture** : `./doc view ALIAS -p N` pour le texte, `./doc grep MOTIF` pour chercher, `./doc toc ALIAS` pour le plan.
- **Figures, formules, schémas, tableaux** : toujours lus sur le rendu de la page (`./doc page ALIAS N`, puis ouvrir le PNG). Le texte extrait les abîme. Une source marquée « surtout des images » se lit entièrement sur les rendus.
- **Les originaux ne se modifient jamais** (`sources/<type>/`, `depot/originaux/`). Un document entre dans les sources uniquement par `./doc classer`.
- Une transcription de manuscrit encore « tel quel » garde ses marques `⟦?…⟧` : aucun calcul ni aucune affirmation ne s'appuie sur une valeur douteuse sans le dire.

## 3. Écrire

- **Langue** : celle de `langue_sortie` dans `projet.json` (français par défaut), sauf demande explicite pour un document. Un terme technique d'une autre langue garde sa forme d'origine entre parenthèses à sa première occurrence : « front de Pareto (*Pareto front*) ».
- **Format** : Markdown. C'est la version de référence ; un PDF n'en est qu'une copie, faite à la demande (`/revision:pdf`).
- Les fichiers dérivés d'une source sont nommés `NN_alias` (`fiches/03_moea.md`, `corriges/20_td-moo-1.md`).
- Formules : en Unicode, selon `docs/ecrire-maths.md` (jamais de LaTeX dans un `.md`).
- **Figures** : seulement quand elles aident à comprendre ; produites par script (`scripts/figures/`, `figures.enregistrer`), jamais à la main, données vérifiées, légende complète ; une figure fausse est une erreur bloquante (`docs/formats/figures.md`).
- Scripts de vérification : lancés par `./verif` (Python du venv, `domaine/lib/` importable), jamais par un `python` du système.

## 4. Vérifier

- Tout résultat calculable est recalculé par un script dans `scripts/` (selon le module `domaine/`). Le script se termine par des `assert` ; un résultat affiché sans `assert` ne compte pas comme vérifié.
- Le relecteur note chaque point avec un statut :
  - ✅ vérifié (script ou source citée et contrôlée sur le rendu) ;
  - 🟡 plausible mais non vérifié (le dire dans le document) ;
  - ❌ faux (bloque la validation).
- Verdict du relecteur : `APPROUVÉ | À CORRIGER`, points classés `bloquant | important | mineur`, plus une liste « erreurs à reporter ailleurs ».

## 5. Travailler par lots

- Au plus **3 unités en parallèle**.
- Entre deux lots, proposer une pause (limite d'utilisation de l'API sur 5 h).
- L'orchestrateur (la session principale) ne rédige pas : une retouche repasse par l'agent qui a produit le document.
- L'orchestrateur **vérifie lui-même** tout point avancé par le relecteur avant de le transmettre.
- Une erreur trouvée dans un document est cherchée et reportée dans les autres documents concernés.
- Chaque étape terminée est notée : `./suivi set ALIAS CHAMP VALEUR`.
- Une étape pas encore construite est sautée, signalée, et notée : `./suivi attente ajouter ETAPE "raison"`.

## 6. Corrigés cachés

- Un corrigé (`corriges/`, `annales-corrigees/`) ne s'affiche jamais en entier avant une tentative de l'utilisateur.
- Ordre d'aide : relancer la question → indice léger → indice ciblé → étape corrigée → corrigé complet.
- L'autonomie est notée honnêtement : `seul` uniquement si l'utilisateur a refait l'exercice sans aide.

## 7. Répétition espacée

- Chaque réponse de l'utilisateur est enregistrée (`./suivi record`), avec des étiquettes de notions tirées de `domaine/etiquettes.txt`.
- Un élément raté revient après 0, 1, 3, 7, 16 puis 35 jours selon le nombre de réussites consécutives (`./suivi revoir`).
- Score : 1 juste, 0,5 partiel sans faute (QCM ♣), 0 sinon.

## 8. Réponse finale d'un agent

Toujours dans cet ordre :
1. **Fichiers produits** (chemins).
2. **Vérifications lancées** et leur résultat (commande → OK / échec).
3. **Points incertains** (ce qui reste 🟡, ce qui demande une décision de l'utilisateur).
