# V7 (Windows) : ce qui n'a pas été testé

Essais faits le 2026-12-19 sur le PC Windows (Windows 10 Enterprise LTSC 2021, Python 3.12.3, Git 2.45.1, LibreOffice installé, sans LaTeX), branche `v7-windows`.
Ce qui a été vérifié est dans `CONCEPTION.md` (§11, *Constats de V7*). Ce fichier liste **ce qui reste à vérifier** pour clore V7, et comment le faire.

## 1. Le projet d'essai réel, avec Claude Code

**Pas fait.** Les PDF d'*Optimisation Métaheuristique* ne sont pas dans le dépôt (`/sources/` est exclu de git) ; l'essai de bout en bout a porté sur un petit projet fabriqué (deux PDF et un `.docx`), outil par outil, sans les skills ni les agents.

Le critère de fin de V7 (§11) demande, sous Windows et avec les mêmes résultats que sous Linux :
- [ ] `nouveau_projet.py` avec les vrais documents, puis `/revision:demarrer` dans Claude Code (questions, installation, classement, conventions, analyse de l'examen, plan) ;
- [ ] une production relue : `/revision:cours` sur un chapitre (fiche + QCM + questions de cours, relecteur) ;
- [ ] une séance d'entraînement : `/revision:td` ou `/revision:qcm`, enregistrée par `./suivi`.

## 2. Les skills et les agents eux-mêmes

**Pas testés sous Windows.** Les tests ne contrôlent que leur texte (aucun `python3` en dur, outils cités existants).
- [ ] une skill qui appelle `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" …` (par exemple `/revision:aide`) marche réellement ;
- [ ] les agents (sous-agents) trouvent le plugin et lancent `./doc`, `./verif`, `./suivi` depuis Git Bash ;
- [ ] le `module-maker` utilise bien le Python du venv (`venv\Scripts\python.exe` ou `./verif`), pas le Python du système.

## 3. Points du §3.4 non vérifiés

- [ ] **Valeur de `${CLAUDE_PLUGIN_ROOT}`** (chemin Windows `C:\…` ou chemin Git Bash `/c/…`). Le lanceur accepte les deux formes (testé à la main), mais la valeur réelle n'a pas été observée : la commande `claude` n'est pas dans le PATH du PC, le plugin n'a donc pas été installé dans Claude Code. *Comment* : dans un projet, demander à Claude d'afficher le chemin utilisé par `/revision:aide`.
- [ ] **Installation du plugin par `claude plugin marketplace add` / `claude plugin install`** (`nouveau_projet.py` sans `--sans-plugin`). Non lancée, faute de `claude` dans le PATH ; `nouveau_projet.py` utilise maintenant le chemin complet renvoyé par `shutil.which` (utile si `claude` est un `.cmd`), sans essai réel.
- [ ] **Règles `deny` sur des chemins Windows** : *comment* : dans un projet démarré, demander à Claude de modifier un fichier de `sources/cours/` ; la modification doit être refusée.
- [ ] **Hook `SessionStart` lancé par Claude Code** : la commande a été simulée sous Git Bash avec `CLAUDE_PROJECT_DIR` en chemin Windows (elle marche, et un test la couvre) ; son lancement par Claude Code à l'ouverture d'une session ne l'a pas été.

## 4. PDF (LaTeX)

**Pas testé** : ni MiKTeX ni TeX Live sur le PC (le test `test_pdf_compiler_et_fidelite` est sauté).
- [ ] `./pdf compiler` avec MiKTeX **sans Perl** (nouveau chemin : LuaLaTeX lancé directement, trois passes au plus, nettoyage des fichiers auxiliaires à la main) ;
- [ ] `./pdf compiler` avec MiKTeX **et** Perl (via `latexmk`) ;
- [ ] installation automatique des paquets manquants par MiKTeX à la première compilation (fenêtre de MiKTeX ou réglage « sans demander ») ;
- [ ] `/revision:pdf` de bout en bout (latexeur, fidélité PDF ↔ `.md`, figures comptées).

*Comment* : `winget install MiKTeX.MiKTeX`, puis `python -m pytest tests -q` (le test LaTeX ne doit plus être sauté) et `/revision:pdf` sur une fiche relue.

## 5. Autres limites connues

- [ ] **Recherche des programmes hors du PATH** : vérifiée pour LibreOffice et Git (réellement installés) ; les dossiers de MiKTeX, TeX Live et pandoc ne sont couverts que par un test simulé.
- [ ] **Perl de Git** (`C:\Program Files\Git\usr\bin\perl.exe`) est trouvé quand on est dans Git Bash : le `latexmk` de MiKTeX pourrait alors être choisi avec ce Perl, sans garantie qu'il marche.
- [ ] **`venv` recréé pour un projet copié depuis Linux** : la mise à jour de `systeme` est testée, la recréation du `venv` (`venv --clear`) ne l'est pas (elle réinstalle toutes les bibliothèques).
- [ ] **Python de version < 3.11 ou absent** : le refus du lanceur n'a été essayé qu'avec un PATH vide, pas avec un vieux Python réel ni avec l'alias du Microsoft Store (absent de ce PC).
- [ ] **Chemins longs non activés** : le PC les a activés ; le message de `./doc environnement` dans l'autre cas n'a pas été vu.
- [ ] **Windows 11** : seul Windows 10 a été essayé.
- [ ] **Photos HEIC** (`pillow-heif`) : non installé ni essayé ; prévu avec la numérisation (V8).
- [ ] **Symboles `⟨ ⟩` dans les figures matplotlib** : rendus `( )` dans la légende essayée ; à comparer avec Linux (probablement la police, pas Windows).

## Pour clore V7

Cocher les cases ci-dessus, reporter les constats dans `CONCEPTION.md` (§11), puis fusionner `v7-windows` dans `main` et étiqueter `v0.7.0`.
