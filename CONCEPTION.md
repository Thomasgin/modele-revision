# Modèle de révision — document de conception

> Version 1.0 · 2026-12-19 · statut : **V7 (Windows) construite et testée sur le PC Windows** (lanceur Python portable `tools/lancer`, programmes trouvés hors du PATH, scripts `.cmd` en UTF-8, contrôles Windows dans `./doc environnement`, BOM toléré ; 56 tests automatiques sous Windows : 55 passent, 1 est sauté faute de LaTeX ; essai de bout en bout des outils sous Windows ; reste à rejouer le projet d'essai réel avec les skills et les agents, §11) · avant : **V5.1 construite et testée** (oral sans annexe ni références sauf demande, design par défaut ou modèle `.pptx` ; modules de vérification créés à la demande depuis un catalogue ou sous un nom libre : agent `module-maker`, `/revision:domaine`, `./suivi domaine` ; figures dans tous les documents : `lib/figures.py`, `./pdf figures`, figures comptées par `./pdf fidelite` ; 47 tests automatiques ; dans `essais/v1`, les modules `optimisation` et `geometrie-plane` construits et prêts, une fiche (3 figures) et un corrigé (5 figures) relus et compilés en PDF fidèles) ; V6 abandonnée
> Changements depuis la 0.1 : plugin renommé `revision` ; permissions limitées aux originaux (§4.1) ; plages d'`id` rééquilibrées (§4.3) ; Markdown par défaut, PDF à la demande ; diaporama de l'oral intégré ; dépôt versionné avec git ; étapes de construction rendues indépendantes (§11) ; skill d'aide `/revision:aide` (§6.5) ; compatibilité Windows et question du système dans `/revision:demarrer` (§3.4, §9), Windows reporté en V7 ; numérisation des manuscrits passée en dernière version (V8) ; projet d'essai choisi (§12).
> Origine : l'environnement « info Quantique » (`~/ING3/info Quantique`), généralisé à toute matière et tout type d'examen.
> Forme retenue : un **plugin Claude Code** (le moteur) + un **dossier par matière** (les données).

---

## 0. En bref

- **But** : réutiliser pour n'importe quelle matière la méthode qui a servi en informatique quantique : sources lues fidèlement, contenus de révision produits puis vérifiés par un second agent, corrigés cachés, entraînement interactif, répétition espacée.
- **Ce que tu fournis** : tes documents (cours, TD, annales, corrections, consignes, notes manuscrites…), tes objectifs, le format de l'examen et sa date.
- **Ce que le système produit** : des fiches, des corrigés cachés, des banques de QCM, des exercices, des grilles de questions de cours, une préparation d'oral et un planning, tous vérifiés, **en Markdown et en français par défaut**. À ta demande, il en fait des PDF, les rédige dans une autre langue ou prépare le diaporama de l'oral (`.pptx`). Il assure aussi **la numérisation de tes documents manuscrits**.
- **Ce que tu utilises** : des commandes d'entraînement (`/revision:td`, `/revision:qcm`, `/revision:annale`, `/revision:oral`…) qui t'interrogent, vérifient tes réponses, et enregistrent ta progression. En cas de doute : `/revision:aide`, ou `/revision:aide que-faire` pour savoir par où reprendre.

Trois principes, repris tels quels :
1. **Rien ne s'invente** : chaque affirmation est vérifiée par un script ou rattachée à une page de source (`alias p.N`). Sinon, elle est marquée « non vérifié ».
2. **Les rôles sont séparés** : celui qui produit n'est jamais celui qui vérifie, et le vérificateur refait le travail sans regarder celui du producteur.
3. **La tentative passe avant la solution** : un corrigé reste caché tant que tu n'as pas essayé.

---

## 1. Ce qui change par rapport à l'environnement quantique

| Aujourd'hui (quantique) | Dans le modèle |
|---|---|
| Agents, skills et outils copiés dans le dossier du projet | **Plugin `revision`** installé une fois. Les améliorations profitent à toutes les matières. |
| qlib, les conventions des qubits et la grille du relecteur écrits dans les agents | **Module de domaine** propre au projet (`domaine/`), lu par les agents |
| Types de sources figés : `cours`, `td`, `oral` | Types libres et extensibles : `cours`, `td`, `tp`, `annale`, `corrige`, `consignes`, `article`, `notes`, `manuscrit` |
| Un seul format visé : les TD, puis un oral | Formats d'examen configurables : QCM, questions de cours, exercices, problème, dissertation, code, oral, examen blanc |
| PDF lus seulement | PDF, images, photos (JPEG/PNG/HEIC), `.docx`, `.pptx`, **manuscrits numérisés** |
| `settings.proposition.json` inactif | `.claude/settings.json` **réel** écrit au démarrage (originaux en lecture seule, empreinte vérifiée) |
| Tableau des modèles dans CLAUDE.md, recopié à la main, devenu faux | Tableau **généré** depuis les fichiers des agents |
| PDF produits systématiquement | **Markdown par défaut**, PDF à la demande (`/revision:pdf`) |
| PDF produits sans contrôle de fidélité | Contrôle automatique : texte du PDF comparé au `.md` |
| Diaporama de l'oral fait à part | Diaporama `.pptx` généré depuis `oral/diaporama.md` relu (§6.1) |
| Méthode non versionnée | Dépôt `~/modele-revision` versionné avec git |
| Linux seulement (`pdftoppm`, `convert`, scripts shell) | **Windows et Linux** : moteur en Python, bibliothèques à la place des programmes Linux (§3.4) |
| QCM non relus | Mode `qcm` du relecteur |
| Aucun planning | `/revision:plan` : planning à rebours depuis la date de l'examen |

---

## 2. Architecture générale

```
~/modele-revision/                      ← ce dépôt : le plugin + sa place de marché locale
  .claude-plugin/marketplace.json       place de marché locale (un seul plugin : revision)
  revision/                             LE PLUGIN (le moteur), seul dossier installé
    modeles/                            gabarits copiés dans chaque projet (projet.json, settings.json, CLAUDE.md.tmpl)
    domaines/                           modules de domaine prêts à l'emploi (à partir de V1)
  tests/                                tests automatiques du plugin (pytest)
  essais/                               projets d'essai (non versionnés)
  CONCEPTION.md                         ce document
  .git/  .gitignore                     dépôt versionné ; la version du plugin suit les étiquettes git (v0.1.0…)

~/…/<ma-matiere>/                       UN PROJET (les données), créé par /revision:demarrer
  CLAUDE.md  projet.json  domaine/  sources/  depot/  fiches/  corriges/ …
```

**Flux d'ensemble**

```
 tes documents ──► depot/ ──► /revision:numeriser ──► sources/ (+ transcriptions validées)
                                                     │
                    projet.json (objectifs, examen)  │  ./doc
                                  │                  ▼
                                  ▼        ┌──────── PRODUCTION (agents) ──────────┐
                      /revision:demarrer   │ analyste-examen → plan de priorités   │
                      /revision:plan       │ redacteur-fiche → relecteur           │
                                           │ auditeur → correcteur → relecteur     │
                                           │ qcm-maker, exo-maker, cours-maker     │
                                           │ oral-maker → relecteur                │
                                           └──────────────┬────────────────────────┘
                                                          ▼
                    fiches/ corriges/ qcm/ exercices/ questions-cours/ oral/  (.md = vérité)
                    à la demande : latex/…/*.pdf (latexeur + fidélité) · oral/*.pptx
                                                          │
                                           ┌──── APPRENTISSAGE (skills) ────┐
                                           │ td exercice explique interro   │
                                           │ qcm question-cours annale oral │
                                           │ repetition bilan               │
                                           └──────────────┬─────────────────┘
                                                          ▼ ./suivi
                                      journal/etat.json · journal/progression.json
```

---

## 3. Le plugin `revision` (le moteur)

### 3.1 Arborescence

```
revision/
  .claude-plugin/plugin.json        { "name": "revision", "version": "…", "description": "…" }
  agents/                           11 agents (§5)
  skills/                           20 skills construites, 21 prévues (§6), chacune skills/<nom>/SKILL.md
  hooks/hooks.json                  SessionStart : résumé ./suivi etat + J-n avant l'examen + rappel de /revision:aide
  tools/
    doctool.py                      ./doc  : lecture de toutes les sources (§4)
    suivi.py                        ./suivi : état, progression, répétition espacée, QCM, planning
    numerise.py                     pré-traitement des images de manuscrits (§7)
    verif.py                        ./verif : lance les scripts de vérification (V2)
    pdf.py                          ./pdf : compilation, fidélité PDF ↔ .md et .pptx ↔ .md, aperçu (V2, V5)
    diaporama.py                    oral/diaporama.md → .pptx (python-pptx), contrôle, fidélité (via ./pdf)
    oral.py                         questions du jury, temps de parole (via ./suivi)
    domaines.py                     modules de vérification : catalogue, proposition, création à la demande (./suivi domaine, V5.1)
    agents_table.py                 génère le tableau des agents pour CLAUDE.md
    aide.py                         liste des commandes pour /revision:aide, tirée des SKILL.md ; --verifier
    lancer                          (sh, V7) lance un outil avec un vrai Python 3.11+ : python3, py -3 ou python, sans l'alias du Store
  lib/
    figures.py                      aide commune aux scripts de figures (style, enregistrement marqué), importable par ./verif (V5.1)
  domaines/                         modules fournis (calcul-sympy, sources) + catalogue.json des modules créés à la demande (§8)
  latex/
    preambule-revision.tex          préambule commun des PDF (LuaLaTeX, unicode-math)
  docs/
    methode.md                      les règles générales (lues par tous les agents)
    ecrire-maths.md                 conventions Unicode (si le projet a des formules)
    aide/                           un fichier par sujet de /revision:aide (§6.5)
    formats/                        format de chaque produit : fiche, corrigé, qcm.json, exercice, grille…
```

### 3.2 Points techniques (vérifiés sur la doc des plugins installés, 2026-12-18)

- Le manifeste `.claude-plugin/plugin.json` est obligatoire. Les dossiers `agents/`, `skills/` et `hooks/` sont à la racine du plugin.
- Les chemins internes passent par `${CLAUDE_PLUGIN_ROOT}`, utilisable dans les hooks, les skills, les agents et les scripts.
- Le plugin préfixe automatiquement ses skills et agents : `/revision:td`, agent `revision:relecteur`. Cela évite tout conflit avec les skills d'autres projets.
  La skill de répétition espacée s'appelle `repetition` (et non `revision`) pour éviter `/revision:revision`.
- **Installation** (vérifiée en V0), depuis le dossier du projet :
  `claude plugin marketplace add ~/modele-revision --scope project`, puis `claude plugin install revision@modele-revision --scope project`.
  Le plugin n'est ainsi déclaré et activé que dans ce projet (`.claude/settings.json` : `extraKnownMarketplaces`, `enabledPlugins`).
  Avec une place de marché de type dossier, Claude Code lit le plugin **directement** dans `~/modele-revision/revision` (pas de copie) : une modification du dépôt est prise en compte à la session suivante.
- **Seul le dossier `revision/` est installé** : les gabarits (`modeles/`) et les modules de domaine (`domaines/`) sont donc rangés dans le plugin, pas à la racine du dépôt.
- **Les outils restent appelables par `./doc` et `./suivi` dans le projet** : `/revision:demarrer` crée ces deux petits scripts, qui appellent `${CLAUDE_PLUGIN_ROOT}/tools/*.py` avec le `venv` du projet. Les habitudes actuelles ne changent pas.
  **Constaté en V0** : `${CLAUDE_PLUGIN_ROOT}` est remplacé dans le texte des skills, mais **n'est pas défini** dans le shell des commandes Bash. Les scripts d'appel contiennent donc le chemin absolu du plugin, écrit par `tools/installer.py` ; s'il n'existe plus, ils le disent et `/revision:bilan` les réécrit.
- **Permissions (constaté en V0)** : seules les règles `Edit(...)` protègent les fichiers ; elles couvrent tous les outils d'écriture. Les règles `Write(...)` sont ignorées (Claude Code l'affiche au démarrage). Une tentative de modifier un original est bien refusée.
- **Ce qu'un plugin ne fait pas** : il ne fournit pas le `.claude/settings.json` du projet (les permissions). C'est `/revision:demarrer` qui l'écrit.

### 3.3 Où vivent les règles

| Niveau | Fichier | Contenu |
|---|---|---|
| Méthode (toutes matières) | `revision/docs/methode.md` | Les 3 principes, les références `alias p.N`, le travail par lots, les corrigés cachés, le verdict ✅/🟡/❌, la répétition espacée |
| Formats | `revision/docs/formats/*.md` | Plan d'une fiche, d'un corrigé, schéma JSON d'un QCM… |
| Projet | `<projet>/CLAUDE.md` | Objectifs, examen, décisions de l'utilisateur, tableau des sources, conventions de la matière, étiquettes |
| Domaine | `<projet>/domaine/` | Moyen de vérification, grille du relecteur, conventions détaillées (§8) |

Les agents lisent dans cet ordre : `CLAUDE.md` du projet → `methode.md` → le format concerné → `domaine/`. **Une décision du projet l'emporte sur la méthode générale.**

### 3.4 Compatibilité Windows et Linux

Le plugin doit marcher de la même façon sous **Linux** (machine actuelle) et sous **Windows 10/11**.

> **Calendrier** : la conception et la construction se font d'abord entièrement sous Linux (V0 à V5.1). Le portage et les essais sur le PC Windows de l'utilisateur viennent ensuite (V7). La numérisation des manuscrits vient en dernier (V8) et se teste directement sur les deux systèmes. En attendant, les règles ci-dessous (Python seul, `pathlib`, UTF-8, bibliothèques à la place des programmes Linux) sont **appliquées dès V0**, pour que le portage n'oblige pas à réécrire les outils. Le système est demandé par `/revision:demarrer` (§9) et noté dans `projet.json` (`"systeme": "linux" | "windows"`). macOS n'est pas visé ; il suivrait le chemin Linux, sans être testé.

**Principe : tout le moteur en Python, rien qui dépende d'un shell.**
- Les outils (`doctool.py`, `suivi.py`, `numerise.py`, `fidelite.py`, `aide.py`, `diaporama.py`…) sont écrits en Python 3.11 ou plus récent, avec `pathlib` pour tous les chemins. Aucun chemin n'est écrit à la main avec `/` ou `\`.
- **Encodage** : tous les fichiers sont lus et écrits en UTF-8 explicite (`encoding="utf-8"`), et les scripts d'appel fixent `PYTHONUTF8=1`. Sans cela, la console Windows (cp1252) abîme les symboles maths Unicode (`⟨ψ|`, `√`, `⊗`) et les marques `⟦?…⟧`.
- **Noms de fichiers** : les alias restent en ASCII minuscule sans espace (`03_intrication`). Les chemins avec espaces et les chemins longs de Windows sont gérés (tests prévus avec un dossier comme `C:\Users\…\Mes cours\`).
- **Fins de ligne** : les fichiers produits sont écrits en `\n`. Le dépôt `~/modele-revision` a un `.gitattributes` (`* text=auto eol=lf`, PDF et images en `binary`).

**Dépendances : des bibliothèques Python à la place des programmes Linux.** C'est le point qui rend Windows possible sans installation lourde.

| Besoin | Linux aujourd'hui | Dans le modèle (les deux systèmes) |
|---|---|---|
| Texte et rendu PNG des PDF | `pdftotext`, `pdftoppm` | **PyMuPDF** (`pymupdf`), installé dans le `venv` |
| Retouche des photos (orientation, contraste…) | ImageMagick `convert` | **Pillow** |
| Photos HEIC (iPhone) | `convert` | **pillow-heif** |
| Diaporama | — | **python-pptx** |
| `.docx` → Markdown | `pandoc` | **python-docx** ; `pandoc` utilisé s'il est présent |
| `.docx`/`.pptx` → PDF | `libreoffice` | LibreOffice (`soffice.exe` sous Windows) **s'il est installé** ; sinon le texte est extrait directement par python-docx / python-pptx et `/revision:aide` explique comment l'installer |
| PDF à la demande | TeX Live | TeX Live ou **MiKTeX** sous Windows ; facultatif, puisque le PDF n'est fait qu'à la demande |

`convert` n'est plus appelé nulle part : sous Windows, ce nom désigne un outil système qui convertit les disques.

**Scripts d'appel du projet.** `/revision:demarrer` écrit les deux variantes, quel que soit le système, pour qu'un projet copié d'une machine à l'autre reste utilisable :
- `doc` et `suivi` (shell, pour Linux et pour le Bash de Claude Code sous Windows, qui est Git Bash) ;
- `doc.cmd` et `suivi.cmd` (pour PowerShell ou l'invite de commandes).

Chacun trouve le Python du `venv` à sa place selon le système (`venv/bin/python` ou `venv\Scripts\python.exe`) et appelle `${CLAUDE_PLUGIN_ROOT}/tools/*.py`. Les skills et les agents appellent toujours `./doc` et `./suivi`, ce qui marche dans les deux cas.

**Hook `SessionStart`** : le fichier `hooks.json` est le même pour les deux systèmes, donc sa commande ne contient rien de propre à un système. Elle appelle le script d'appel du projet (`./suivi etat --court`), qui sait déjà où est le Python du `venv`. Hors d'un projet de révision, le script n'existe pas et le hook ne fait rien.

**Permissions** : les règles de `.claude/settings.json` utilisent des chemins relatifs avec `/`. Claude Code devrait les appliquer aussi sous Windows ; c'est à vérifier (liste ci-dessous).

**Vérifié en V7 sur le PC Windows** (Windows 10 LTSC 21H2, Python 3.12, Git 2.45) : résultats dans les constats de V7 (§11). Liste d'origine :
- le shell utilisé par le Bash de Claude Code et par les hooks (Git Bash attendu) ;
- la valeur de `${CLAUDE_PLUGIN_ROOT}` (chemin Windows ou chemin Git Bash) ;
- l'application des règles `deny` à des chemins Windows ;
- l'installation du `venv` et des bibliothèques ci-dessus sans compilateur ;
- l'affichage des symboles Unicode dans le terminal.

---

## 4. Le projet (une matière, un examen)

### 4.1 Arborescence créée par `/revision:demarrer`

```
<ma-matiere>/
  CLAUDE.md                 généré depuis modeles/CLAUDE.md.tmpl, puis tenu à jour
  projet.json               configuration (§4.2)
  .claude/settings.json     permissions réelles : originaux en lecture seule (voir ci-dessous)
  doc  suivi                scripts d'appel aux outils du plugin (Linux, Git Bash)
  doc.cmd  suivi.cmd        les mêmes pour PowerShell / invite de commandes Windows (§3.4)
  venv/                     Python du projet (dépendances du domaine)
  depot/                    BOÎTE D'ENTRÉE : tu y déposes n'importe quoi (photos, PDF, docx…)
    originaux/              archive des fichiers traités, jamais modifiés          [lecture seule]
  sources/
    cours/ td/ tp/ annales/ corriges/ consignes/ articles/ notes/   ORIGINAUX     [lecture seule]
    registre.json           le registre (ex-unites.json)                           [écrit par ./doc]
    numerises/              transcriptions des manuscrits (§7) : NN_alias.md + images [transcripteur]
    txt/                    texte extrait, "=== page N ===" par page                [écrit par ./doc]
    pages/                  rendus PNG                                              [écrit par ./doc]
  domaine/                  module de domaine (§8)
  fiches/ corriges/ qcm/ exercices/ questions-cours/ oral/ annales-corrigees/
  scripts/                  vérifications (NN_alias/exK.py, rev_*.py, fiches/, qcm/…)
  latex/                    .tex + .pdf (fiches/, corriges/, numerises/, oral/)
  journal/
    etat.json  progression.json  plan.json  environnement.md  ecriture.md
    audits/ corrections/ revues/ analyses/ transcriptions/
```

**Permissions : seuls les originaux sont protégés.**
- Les règles `deny` (Edit/Write) de `.claude/settings.json` portent sur `sources/<type>/**` et `depot/originaux/**`, **pas** sur tout `sources/` : le registre, `txt/`, `pages/` et `numerises/` doivent rester modifiables par `./doc`, `/revision:ajouter` et le transcripteur.
- Un original entre dans `sources/<type>/` uniquement par `./doc classer` : une **copie** depuis `depot/`, qui refuse d'écraser un fichier existant.
- Les règles `deny` ne couvrent pas les commandes shell. En complément, le registre garde l'**empreinte sha256** de chaque original et de chaque transcription validée. `/revision:bilan` les recontrôle et signale toute modification.

### 4.2 `projet.json` : la configuration

```json
{
  "matiere": "Informatique quantique",
  "niveau": "ING3, option IA",
  "langue_sortie": "fr",
  "examen": {
    "date": "2027-01-20",
    "epreuves": [
      { "type": "ecrit", "duree_min": 120, "documents": "aucun",
        "formats": ["exercices", "questions-cours", "qcm"], "bareme": "voir annales" },
      { "type": "oral", "duree_min": 25, "consignes": "consignes-oral" }
    ]
  },
  "objectifs": [
    "comprendre les notions du cours",
    "réussir seul les exercices de type TD",
    "préparer l'oral"
  ],
  "systeme": "linux",
  "temps_disponible": { "heures_par_semaine": 8 },
  "domaine": "calcul-sympy",
  "formules": true,
  "pdf": false,
  "ordre": ["02", "03", "12", "04", "13"],
  "corriges_caches": true
}
```

- `formats` active les produits et les commandes utiles (table §6.3).
- `systeme` : `linux` ou `windows`, demandé au démarrage (§3.4). Si le projet est copié sur une machine d'un autre système, `/revision:bilan` le détecte et propose de refaire le `venv`.
- `domaine` indique le module de vérification (§8).
- `formules: false` désactive l'écriture maths Unicode et le moteur de calcul.
- `ordre` fixe l'ordre de travail. `/revision:plan` le propose et tu le valides. Avant que `/revision:plan` existe (V4), `/revision:demarrer` le remplit dans l'ordre des chapitres et tu le corriges.
- `pdf: false` par défaut : les produits restent en Markdown. Un PDF se demande au cas par cas avec `/revision:pdf <produit>`, ou pour tout le projet avec `pdf: true` (le latexeur passe alors en fin de chaque chaîne de production).
- `langue_sortie: "fr"` par défaut, quelle que soit la langue des sources. Une autre langue se demande au cas par cas (« cette fiche en anglais ») ou pour tout le projet en changeant ce champ. Les termes techniques gardent leur forme d'origine entre parenthèses à la première occurrence.

### 4.3 Le registre des sources (`sources/registre.json`)

Chaque entrée : `id`, `alias`, `type`, `fichier`, `titre`, `liee_a` (par exemple un TD lié à son chapitre, une annale à son corrigé), `origine` (`fourni` | `numerise`), `image_majoritaire` (oui/non, détecté automatiquement), `sha256` (empreinte de l'original, §4.1).

Plages d'`id` par type, pour un tri lisible :

| Type | Plage | Places |
|---|---|---|
| cours | 01-14 | 14 |
| td / tp | 15-34 | 20 |
| annales | 35-49 | 15 |
| corrigés fournis | 50-69 | 20 (un par TD ou annale) |
| consignes / articles | 70-79 | 10 |
| notes et manuscrits | 80-99 | 20 |

Si une plage est pleine, `./doc` le signale et le projet passe à des `id` à trois chiffres (même découpage × 10). Le passage se fait une fois, pour tout le projet, par `./doc renumeroter`.

Fichiers dérivés toujours nommés `NN_alias` (règle actuelle, inchangée).

---

## 5. Les agents

### 5.1 Liste, rôles et modèles

| Agent | Modèle / effort | Rôle | Écrit seulement dans |
|---|---|---|---|
| `analyste-examen` *(nouveau)* | opus / high | Lit annales, consignes et corrigés fournis. En tire le format, le barème, les types de questions et leur fréquence, et les notions qui reviennent. **Produit les priorités.** | `journal/analyses/` |
| `auditeur` | sonnet / medium | Énoncé → tâches vérifiables, conventions à fixer, ambiguïtés. Aucune solution. | `journal/audits/` |
| `correcteur` | sonnet / **high** | Scripts de vérification d'abord, puis corrigé rédigé (méthode type, pas à pas, piège). Si un corrigé officiel existe, il le **confronte** au sien et signale les désaccords. | `scripts/NN_alias/`, `corriges/`, `journal/corrections/` |
| `relecteur` | **opus** / high | Refait le travail indépendamment. Modes : `corrige`, `fiche`, `exercices`, **`qcm`**, **`questions-cours`**, **`transcription`**. Verdict classé. | `journal/revues/`, `scripts/**/rev_*.py` |
| `redacteur-fiche` | opus / medium | Fiche par chapitre : intuition → formalisme → exemple → piège ; lien avec les exercices ; questions clés. | `fiches/`, `scripts/fiches/` |
| `qcm-maker` | sonnet / medium | Banques de QCM, environ 20 % à plusieurs bonnes réponses (♣) ; vérification des réponses calculables ; validation du schéma. | `qcm/`, `scripts/qcm/` |
| `exo-maker` | sonnet / **high** | Exercices inédits sur le modèle des TD et des annales, indices gradués, solution vérifiée. | `exercices/`, `scripts/exercices/` |
| `cours-maker` *(nouveau)* | sonnet / high | Banque de **questions de cours** avec une **grille d'attendus** par question (points clés, mots-clés, structure, barème), tirée des fiches et des annales. | `questions-cours/` |
| `oral-maker` *(nouveau)* | opus / high | Préparation de l'oral selon les consignes : plan, fil conducteur, questions probables du jury avec réponses, pièges de compréhension. **Diaporama** : `oral/diaporama.md`, une diapositive par section (titre, 3 à 5 points, figure éventuelle, notes de l'orateur), au format de `docs/formats/diaporama.md`. | `oral/` |
| `module-maker` *(V5.1)* | sonnet / high | Construit un module de vérification créé à la demande : bibliothèque d'aide, exemple vérifié (autre voie + cas limite), conventions (à valider) et grille du relecteur, d'après les cours. | `domaine/lib/`, `domaine/exemples/`, sections `module:NOM` |
| `transcripteur` *(nouveau)* | **opus / high** | Transcrit fidèlement des manuscrits (photos, scans) en Markdown, avec les zones de doute marquées (§7). | `sources/numerises/`, `journal/transcriptions/` |
| `latexeur` | **sonnet** / medium | **Seulement si un PDF est demandé.** Réécrit à l'identique un `.md` validé en LaTeX et compile. Le contrôle de fidélité `fidelite.py` est obligatoire. | `latex/` |

**Choix des modèles, en résumé**
- **Opus** quand une erreur se paie cher ou qu'il faut juger : le relecteur (dernier rempart), la lecture d'écriture manuscrite, la pédagogie (fiche, oral), l'analyse d'annales.
- **Sonnet** pour produire à partir d'une consigne claire, avec une vérification derrière.
- **Effort *high*** quand la production n'est relue qu'en partie : le correcteur et l'exo-maker.
- **Pas de Haiku** pour le latexeur : le PDF est ce que l'utilisateur lit.

**Limite connue sur l'indépendance de la relecture**
- Le relecteur (Opus) relit les fiches écrites par Opus : sur ce point, l'indépendance ne vient pas d'un modèle différent.
- Elle est compensée de deux façons :
  - **retour obligatoire à la source** : chaque `alias p.N` est contrôlé sur le rendu de la page ;
  - **calcul refait sans voir les scripts de l'auteur**.
- Piste à essayer sur le premier projet : relecture **croisée** des produits écrits par Opus (fiches, oral, analyse d'annales) par un relecteur Sonnet en effort *high*, en plus ou à la place du relecteur Opus. On compare le nombre et la gravité des erreurs trouvées par chacun avant de trancher.

### 5.2 Règles communes à tous les agents

- Ils lisent `CLAUDE.md`, puis `${CLAUDE_PLUGIN_ROOT}/docs/methode.md`, puis le format concerné, puis `domaine/`.
- Ils n'écrivent que dans leurs dossiers. Ils ne lancent pas d'autres agents. Le fichier d'un agent n'est jamais modifié par un autre en même temps.
- **Réponse finale normalisée** : fichiers produits, vérifications lancées et leur résultat, points incertains.
- Une figure, une formule ou un schéma se lit **sur le rendu PNG**, jamais sur le texte extrait.

### 5.3 Le relecteur, détaillé

- **Pour tous les modes** : il fait son propre recalcul ou sa propre relecture depuis la source, avant de regarder le travail de l'auteur. Ensuite, il lance les vérifications de l'auteur et note chaque résultat non couvert par un `assert`.
- **Grille commune** : exactitude, fidélité à la source, références `alias p.N` justes, lisibilité, aucune réponse donnée trop tôt (indices).
- **Grille propre à la matière** : `domaine/grille.md`. C'est l'ancienne « grille propre à la matière » de l'agent quantique, sortie de l'agent.
- **Modes ajoutés** :
  - **`qcm`** : il répond à chaque question sans voir la réponse attendue, puis compare. Il vérifie que chaque distracteur est faux mais plausible, que les ♣ sont cohérents et que les étiquettes sont justes.
  - **`questions-cours`** : il contrôle que chaque grille d'attendus est fidèle à la fiche et à la source, et que le barème est réaliste.
  - **`transcription`** : il fait une seconde lecture indépendante des zones marquées `⟦?…⟧` et d'un échantillon de passages non marqués, puis compare (§7.4).
- **Verdict** : `APPROUVÉ | À CORRIGER`, points classés `bloquant | important | mineur`, et « erreurs à reporter ailleurs ». Format inchangé.

---

## 6. Les skills (ce que tu utilises)

### 6.1 Mise en place et production (orchestration dans la session principale)

| Skill | Rôle |
|---|---|
| `/revision:demarrer` | Crée le projet : questions sur le système (Windows ou Linux), la matière, l'examen et les objectifs ; arborescence ; `projet.json` ; `CLAUDE.md` ; permissions ; `venv` ; inventaire de `depot/` ; registre ; extraction. Il lance l'`analyste-examen` si des annales sont fournies, puis propose `/revision:plan` (voir §11 pour ce qui se passe tant que ces étapes ne sont pas construites). |
| `/revision:ajouter` | Ajoute des documents en cours de route : `depot/` → classement (`./doc classer`) → registre → extraction. Il passe la main à `/revision:numeriser` pour les manuscrits. |
| `/revision:numeriser` *(nouveau)* | Transcription des manuscrits (§7). |
| `/revision:analyser` | (Re)lance l'`analyste-examen` sur les annales et les consignes. |
| `/revision:plan` | Planning à rebours depuis la date de l'examen. Il s'ajuste aux notions faibles et au temps disponible, et s'écrit dans `journal/plan.json`. |
| `/revision:cours` | redacteur-fiche → relecteur (fiche) → qcm-maker → relecteur (qcm). Inclut cours-maker si `questions-cours` fait partie des formats. |
| `/revision:corriger` | auditeur → correcteur → relecteur (2 tours au plus). Le corrigé est caché. Il marche aussi pour une annale. |
| `/revision:oral-prep` | oral-maker → relecteur (y compris le diaporama) → `diaporama.py` → contrôle `fidelite.py` (`.pptx` ↔ `.md`). Le `.pptx` est produit par défaut, puisque c'est l'outil de l'oral. |
| `/revision:domaine` | catalogue + `./suivi domaine proposer` → choix de l'utilisateur → `./suivi domaine ajouter` (squelette, `pip`) → module-maker → `./suivi domaine pret` → conventions à valider. Aussi depuis `/revision:demarrer`. |
| `/revision:pdf` *(nouveau)* | À la demande : latexeur → compilation → `fidelite.py` sur un ou plusieurs produits **déjà relus** (`/revision:pdf fiches/03_alias.md`, `/revision:pdf corriges`). Si `pdf: true` dans `projet.json`, les skills de production l'appellent d'elles-mêmes en fin de chaîne. |

Toutes les skills de production acceptent une langue (« en anglais ») ; sans précision, elles suivent `langue_sortie` (§4.2).

**Règles d'orchestration** (inchangées) :
- au plus 3 unités en parallèle ;
- une pause proposée entre deux lots (limite d'API de 5 h) ;
- l'orchestrateur ne rédige pas : les retouches repassent par le même agent ;
- il **vérifie lui-même** tout point avancé par le relecteur avant de le transmettre ;
- il reporte les erreurs trouvées dans un document vers les autres documents concernés ;
- il fait un `./suivi set` à chaque étape.

### 6.2 Apprentissage (dans la session principale, avec toi)

| Skill | Rôle | Reprise de |
|---|---|---|
| `/revision:td` | Tu fais un TD ou une annale question par question. La démarche est vérifiée, l'étape fausse pointée, les indices gradués. Corrigé caché. Autonomie suivie. | `/td` |
| `/revision:exercice` | Exercice inédit, solution vérifiée **avant** de te le poser | `/exercice` |
| `/revision:explique` | Une notion, une page, une question, un calcul : intuition → formalisme → exemple → piège → question de contrôle | `/explique` |
| `/revision:interro` | Une colle, une question à la fois, difficulté qui s'adapte | `/interro` |
| `/revision:qcm` | QCM tirés des banques, jamais vus ou ratés d'abord | `/qcm` |
| `/revision:question-cours` *(nouveau)* | Tu rédiges une réponse de cours, notée selon la grille d'attendus : points présents, manquants ou faux, structure. Puis une réponse modèle. | — |
| `/revision:annale` *(nouveau)* | **Examen blanc** en conditions réelles : sujet entier, durée réelle, aucune aide. Correction selon le barème, note sur 20, erreurs envoyées en répétition espacée. | — |
| `/revision:oral` *(nouveau)* | Simulation de jury : tu présentes, il relance, pose des questions pièges, chronomètre. Retour sur le fond (exactitude, compréhension) et sur la forme (structure, temps). | — |
| `/revision:repetition` | Répétition espacée, toutes sources mélangées | `/revision` |
| `/revision:bilan` | Tableau de bord : avancement, scores par chapitre et par notion, J-n, prochaine étape selon le plan | `/bilan` |

### 6.3 Quel format d'examen active quoi

| Format dans `projet.json` | Produits préparés | Skills mises en avant |
|---|---|---|
| `qcm` | banques `qcm/` relues | `qcm`, `repetition` |
| `questions-cours` | fiches + `questions-cours/` (grilles) | `question-cours`, `interro` |
| `exercices` / `probleme` | corrigés cachés + réserve d'exercices | `td`, `exercice` |
| `code` | corrigés vérifiés par tests | `td`, `exercice` |
| `dissertation` | fiches + plans types + grilles | `question-cours` (mode plan), `interro` |
| `oral` | `oral/` (plan, questions du jury, diaporama `.md` + `.pptx`) | `oral`, `interro` |
| annales présentes | analyse + annales corrigées | `annale`, `td` |

### 6.4 Le suivi (`./suivi`), généralisé

- **États par type d'unité**, définis dans `revision/docs/formats/etats.json` :
  - cours : `fiche` ;
  - TD/annale : `correction` et `autonomie` ;
  - manuscrit : `transcription` (`a_faire | brouillon | a_valider | valide`) ;
  - oral : `preparation`.
- **Types d'événements** : `qcm | interro | td | exercice | repetition | question-cours | annale | oral | examen`.
- **Répétition espacée inchangée** : intervalles de 0, 1, 3, 7, 16 et 35 jours selon les réussites consécutives.
- **Nouveau** : `./suivi plan` (lit et met à jour `journal/plan.json`) et `./suivi note-annale ALIAS 13.5/20` (suivi de la note des examens blancs).
- **Les étiquettes de notions sont propres au projet** : listées dans `CLAUDE.md`, proposées au démarrage à partir des cours, et contrôlées par `./suivi valider` (une étiquette inconnue est refusée).

### 6.5 L'aide : `/revision:aide` *(nouveau)*

Elle explique le plugin à l'utilisateur, sans rien produire ni rien modifier : la skill ne fait que lire.

| Appel | Ce qu'elle affiche |
|---|---|
| `/revision:aide` | Vue d'ensemble : le principe en trois lignes (déposer → produire → s'entraîner), les commandes regroupées par usage (mise en place, production, entraînement, suivi), avec une ligne par commande. |
| `/revision:aide <commande>` | Fiche détaillée d'une commande (`/revision:aide td`) : à quoi elle sert, quand l'utiliser, ses arguments et options (langue, PDF…), un exemple de séance, ce qu'elle écrit (fichiers, `./suivi`), les agents qu'elle lance, les erreurs courantes. |
| `/revision:aide <sujet>` | Une notion du modèle : `depot`, `sources`, `numerisation`, `corriges-caches`, `repetition-espacee`, `relecture`, `pdf`, `langue`, `oral`, `domaine`, `projet.json`, `permissions`. |
| `/revision:aide que-faire` | **Conseil adapté au projet** : elle lit `./suivi etat`, `journal/plan.json`, J-n et les étapes en attente, puis propose les 1 à 3 commandes les plus utiles maintenant, avec la raison (« 4 QCM ratés à revoir aujourd'hui → `/revision:repetition` »). |
| `/revision:aide` + question libre | Une question en français (« comment j'ajoute une photo de mes notes ? ») : réponse courte, puis la commande à lancer. |

**Pour qu'elle reste juste** (leçon du tableau des modèles devenu faux, §10) :
- la liste des commandes n'est **pas recopiée** dans l'aide. Elle est générée par `tools/aide.py` à partir des en-têtes (`name`, `description`) de chaque `skills/*/SKILL.md` ;
- le détail de chaque commande vient d'une section `## Aide` obligatoire dans son `SKILL.md`. `aide.py --verifier` échoue si une skill n'en a pas ; ce contrôle fait partie des tests de chaque version ;
- les sujets sont décrits dans `docs/aide/<sujet>.md`, avec un renvoi vers la section du présent document ;
- l'aide tient compte du projet : elle met en avant les commandes activées par les formats de `projet.json` (§6.3) et signale celles qui ne sont pas encore construites (§11).

Hors d'un projet de révision (pas de `projet.json`), elle explique comment en créer un avec `/revision:demarrer`.
Le hook `SessionStart` rappelle son existence en une ligne : « `/revision:aide que-faire` pour savoir par où reprendre ».

---

## 7. Numériser des documents manuscrits (nouveau)

### 7.1 Objectif

Tu envoies des documents écrits à la main : notes de cours, exercices faits, corrections recopiées, fiches personnelles, tableau photographié. Le système en fait une **version numérique fidèle**, en Markdown (la vérité, lisible par les agents) et en PDF propre (à lire). Le document numérisé devient ensuite **une source comme les autres** : il est cité (`alias p.N`), sert aux fiches, aux exercices et à la vérification de tes réponses.

### 7.2 Ce qu'on peut envoyer

- **Formats** : photos JPEG, PNG ou HEIC (iPhone : lues par pillow-heif, sous Linux comme sous Windows), PDF scannés, plusieurs photos pour un même document.
- **Comment** :
  - **les déposer dans `depot/`** (moyen recommandé, puisque le fichier est conservé), puis lancer `/revision:numeriser` ;
  - ou les joindre dans la conversation : la skill demande alors de déposer aussi le fichier dans `depot/`, pour que l'original soit archivé et qu'on puisse y revenir.
- **Nature du document** (demandée si elle n'est pas évidente) : `cours | td | corrige | annale | notes | fiche-perso`, et le chapitre lié.

### 7.3 Pipeline `/revision:numeriser`

```
depot/*.jpg|png|heic|pdf
   │ 1. inventaire : regroupe les photos d'un même document (nom, date EXIF, demande si doute)
   │ 2. pré-traitement (tools/numerise.py : Pillow, pillow-heif)
   │      orientation EXIF, redressement, recadrage, contraste, niveaux de gris,
   │      PDF scanné → pages PNG (PyMuPDF) ; original copié dans depot/originaux/
   ▼
sources/numerises/NN_alias/pages/p1.png …          (images de travail numérotées)
   │ 3. transcripteur (opus/high) : page par page, lecture de l'image
   ▼
sources/numerises/NN_alias.md   (brouillon)        + journal/transcriptions/NN_alias.md
   │ 4. relecteur, mode transcription : seconde lecture indépendante
   │ 5. contrôles automatiques (selon le domaine) : calculs recopiés refaits par script
   │ 6. TOI : validation des doutes (liste courte, chaque doute avec son extrait d'image)
   ▼
NN_alias.md (valide) ──► registre (origine : numerise, sha256)
                     └─► à la demande : /revision:pdf ──► latex/numerises/NN_alias.pdf
```

### 7.4 Règles de transcription

- **Fidélité d'abord.** On transcrit ce qui est écrit, **pas ce qui aurait dû être écrit**. Une erreur de calcul dans ta correction reste dans la transcription, et elle est signalée **à part** (§7.5). Aucune correction silencieuse.
- **Doutes marqués, jamais devinés en silence** :
  - `⟦?mot⟧` : lecture probable mais incertaine ;
  - `⟦?a|b⟧` : deux lectures possibles ;
  - `⟦illisible⟧` : rien de fiable.
  Chaque marque renvoie à la page et à la zone de l'image.
- **Structure retrouvée** : titres, numéros d'exercices, listes, encadrés, flèches de raisonnement. Les ratures sont omises, sauf si elles portent du sens (une correction visible).
- **Maths** : en Unicode selon `docs/ecrire-maths.md` (Dirac, matrices dessinées, une étape par ligne), comme les autres documents.
- **Figures et schémas** :
  - redessinés en ASCII quand c'est possible (circuits, arbres, tableaux) ;
  - sinon décrits en une ligne, et l'image découpée est conservée et insérée dans le PDF.
- **Abréviations personnelles** : développées seulement si elles figurent dans `journal/ecriture.md` (§7.6), sinon laissées telles quelles et marquées.
- **Références** : chaque page de la transcription porte `=== page N ===` et renvoie à `sources/numerises/NN_alias/pages/pN.png`. Ainsi `alias p.N` marche comme pour un PDF.

### 7.5 Vérifications

1. **Seconde lecture** (relecteur, mode transcription) :
   - il lit l'image **sans regarder** la transcription sur les zones `⟦?…⟧` et sur environ 20 % de passages tirés au hasard, puis compare ;
   - un désaccord ouvre un doute supplémentaire, soumis à ta validation.
2. **Contrôle par le calcul** (si le domaine calcule) : chaque résultat chiffré transcrit est refait par script.
   - S'il est faux, ce n'est **pas** corrigé : la ligne passe dans la section « Remarques de vérification » en fin de document (« p.2, ex 3 : 1/√3 écrit, le calcul donne 1/√2 : erreur de recopie ou de calcul ? »).
   - Ce contrôle sert aussi à trancher un doute de lecture : si l'une des deux lectures donne le bon résultat, elle est **proposée**, jamais imposée.
3. **Ta validation** :
   - la skill te présente la liste des doutes restants, chacun avec l'extrait d'image et la ou les lectures proposées ;
   - tu tranches ; tant que des doutes restent ouverts, la transcription est `a_valider` et n'alimente pas les autres agents ;
   - si tu n'es pas disponible, tu peux valider « tel quel » : les doutes restent marqués dans le texte.
4. **Fidélité du PDF** (s'il est demandé) : `fidelite.py`, comme pour les autres documents.

### 7.6 Apprendre ton écriture : `journal/ecriture.md`

- Chaque doute que tu tranches peut enrichir ce fichier :
  - tes abréviations (`qqs` = quel que soit, `ssi`, `cad`…) ;
  - tes symboles personnels ;
  - les lettres que tu formes de façon ambiguë (« mon ⟨ ressemble à un ( ») ;
  - tes conventions (« je note les vecteurs avec une flèche »).
- Le transcripteur le lit avant chaque transcription. Il y a donc de moins en moins de doutes au fil du temps.
- Ce fichier est **propre au projet** et peut être copié d'un projet à l'autre (`/revision:demarrer` le propose).

### 7.7 Documents tapés (hors manuscrits)

- `.docx` / `.pptx` → PDF par LibreOffice (`soffice --headless --convert-to pdf`) s'il est installé, puis le circuit PDF habituel. Sinon, le texte est extrait par python-docx / python-pptx (sans rendu des pages : les figures sont alors signalées comme non lues). `pandoc` sert pour `.docx` → Markdown s'il est présent.
- Photo d'un document **imprimé** (polycopié, tableau projeté) : même pipeline que les manuscrits. Le transcripteur l'indique et la seconde lecture se fait sur un échantillon réduit.

### 7.8 Limites, à dire franchement

- La lecture de l'écriture repose sur la vision du modèle. Elle est bonne sur une écriture soignée, moins sur une photo floue, penchée ou mal éclairée. **Le pré-traitement aide, mais une bonne photo vaut mieux** : à plat, lumière uniforme, une page par photo.
- Aucun OCR classique n'est prévu : `tesseract` n'est pas installé et lit mal l'écriture manuscrite. On ne l'ajoute que si un besoin précis apparaît (documents imprimés en grand nombre).
- Une transcription validée par toi fait foi. Une transcription « tel quel » garde ses doutes marqués, et tout agent qui s'en sert doit les respecter (pas de calcul fondé sur une valeur `⟦?…⟧` sans le dire).

---

## 8. Les modules de domaine (comment on vérifie selon la matière)

Un module est un dossier `domaine/`, copié dans le projet depuis `~/modele-revision/domaines/<nom>/` puis adapté :

```
domaine/
  domaine.json        { "nom": "...", "verification": "script|tests|source", "dependances": ["sympy", …] }
  lib/                bibliothèque de vérification (ex. qlib.py) — absente si verification = source
  conventions.md      conventions de la matière (notations, ordres, unités) — vérifiées sur les sources
  grille.md           grille propre à la matière pour le relecteur
  etiquettes.txt      liste des étiquettes (tags) de notions
  exemples/           un exercice type vérifié, pour montrer aux agents comment faire
```

**Modules fournis** (dans le plugin, `revision/domaines/<nom>/`) :

| Module | Vérification | Pour |
|---|---|---|
| `calcul-sympy` ✅ | scripts sympy/numpy, `assert` avec égalité robuste | maths, physique, signal, probabilités, finance |
| `sources` ✅ | **chaque affirmation rattachée à une page** ; le relecteur contrôle sur le rendu | droit, gestion, histoire, biologie, langues, culture générale |

**Modules créés à la demande** (V5.1). Les autres modules ne sont pas écrits d'avance. Un **catalogue non exhaustif** (`revision/domaines/catalogue.json`) les énumère : nom, matières et mots-clés, façon de vérifier, bibliothèques `pip`. `/revision:demarrer` (ou `/revision:domaine` en cours de projet) propose le ou les modules qui vont avec la matière, d'après les sources. Une fois le choix confirmé, le module est **créé dans le projet** (`domaine/`) : squelette commun, dépendances installées dans le `venv/` du projet, puis bibliothèque d'aide, conventions, grille du relecteur et exemple vérifié, écrits pour cette matière. Le module est validé quand son exemple passe `./verif`. Une matière absente du catalogue reçoit un module au nom libre, créé de la même façon.

| Au catalogue (exemples) | Vérification | Pour |
|---|---|---|
| `quantique` | simulation numpy d'états et de circuits (vecteurs d'état, portes, mesures), conventions d'ordre des qubits | informatique quantique |
| `code-python` | exécution et `pytest` ; complexité mesurée quand l'énoncé en parle | algorithmique, programmation, structures de données |
| `sql` | requêtes exécutées sur une base SQLite d'exemple, résultat comparé | bases de données |
| `optimisation` | `scipy.optimize`, PuLP ; métaheuristiques à graine fixée, sur plusieurs graines | recherche opérationnelle, optimisation, métaheuristiques |
| `graphes` | `networkx` : déroulé à la main refait étape par étape | théorie des graphes, réseaux |
| `statistiques` | `scipy.stats`, `statsmodels`, contrôle par simulation Monte-Carlo | statistiques, économétrie |
| `apprentissage` | `numpy`, `pandas`, `scikit-learn` : calcul à la main comparé à la bibliothèque | apprentissage automatique, science des données |
| `logique` | `sympy.logic`, `z3-solver`, automates | logique, langages formels, automates |

Seulement des bibliothèques Python installables par `pip`, sans compilateur ni serveur, pour fonctionner aussi sous Windows (V7) ; un autre langage (C, Java…) demanderait un compilateur installé et ne vient que sur demande.

- Un projet peut combiner plusieurs modules (par exemple `calcul-sympy` + `sources`).
- `/revision:demarrer` propose le module à partir des sources et tu le confirmes.
- **Conventions** : au démarrage, l'`auditeur` repère les conventions apparentes dans les cours (notation, ordre, unités) et les inscrit dans `conventions.md`, **marquées « à valider »**. Tu les valides. Ce sont elles qui ont évité les pièges sur l'ordre des qubits et sur la CNOT.

### Figures dans les documents (capacité commune, V5.1)

Fiches, corrigés, exercices, examens blancs et oral peuvent contenir des figures (courbes, graphes, arbres, schémas, circuits), **seulement quand elles aident à comprendre**, jamais pour décorer.
- **Produites par script, jamais à la main** : `scripts/figures/` (ou `scripts/oral/`), PNG dans le dossier `figures/` du document (`fiches/figures/`, `corriges/figures/`…), intégrées par `![légende](figures/x.png)`. Les données viennent des calculs vérifiés (asserts) ; une figure reprise d'un cours cite sa page (`alias p.N`) et est redessinée par script, pas copiée.
- **Outils `pip` seulement** (Windows compris) : matplotlib (courbes, histogrammes, nuages, fronts), networkx + matplotlib (graphes, arbres, déroulés pas à pas), schemdraw (schémas électriques, schémas-blocs). Mermaid et Graphviz, qui demandent un programme hors de Python, sont écartés. Un module de matière ajoute ses tracés (circuits pour `quantique`, graphes pour `graphes`…). Une aide commune (`revision/tools/figures.py` : style, taille, police, enregistrement) donne le même rendu partout.
- **Contrôles** : `./verif scripts/figures` ; le relecteur compare chaque figure à son script et à la source ; le latexeur l'intègre (`\includegraphics`) ; `./pdf fidelite` contrôle que chaque image du `.md` est dans le PDF ; une figure sans légende ou sans script est refusée.

---

## 9. `/revision:demarrer`, pas à pas

1. **Questions** (une série courte, par AskUserQuestion) :
   - **le système d'exploitation : Windows ou Linux**. La réponse détectée (`platform.system()`) est proposée en premier ; tu la confirmes. Elle est notée dans `projet.json` (`systeme`) et décide des étapes 2 et suivantes (§3.4) ;
   - la matière, le niveau ;
   - la date de l'examen ;
   - les épreuves (type, durée, documents autorisés, formats) ;
   - tes objectifs, dans l'ordre ;
   - le temps disponible.

   Pas de question sur le PDF ni sur la langue : Markdown et français par défaut (§4.2), modifiables à tout moment.
2. **Arborescence**, `projet.json`, `.claude/settings.json` (lecture seule sur les originaux `sources/<type>/` et `depot/originaux/`, §4.1), scripts d'appel `doc`/`suivi` **et** `doc.cmd`/`suivi.cmd`, `venv` + dépendances du domaine (notées dans `journal/environnement.md`).
   **Contrôle de l'environnement** (`./doc environnement`), selon le système :
   - Python 3.11 ou plus récent présent (sous Windows : `py -3` ou `python`, en écartant le faux `python` du Microsoft Store) ;
   - bibliothèques du `venv` installées (PyMuPDF, Pillow, pillow-heif, python-pptx, python-docx + celles du domaine) ;
   - programmes facultatifs détectés : LaTeX (TeX Live / MiKTeX), LibreOffice, pandoc, git. Un programme absent ne bloque pas : la fonction qui en dépend est désactivée et `/revision:aide` donne la commande d'installation pour ce système (`apt` sous Linux, `winget` sous Windows) ;
   - sous Windows, vérification que Git Bash est disponible (nécessaire à Claude Code).
3. **Inventaire de `depot/`** :
   - classement par type (demandé en cas de doute), par `./doc classer` ;
   - registre, avec l'empreinte sha256 de chaque original ;
   - extraction du texte ;
   - détection des documents surtout en images ;
   - manuscrits envoyés vers `/revision:numeriser` (à partir de V8 ; avant, ils restent dans `depot/` et sont signalés).
4. **Contrôle de complétude** : toutes les sources sont extraites et rendues, chaque TD a son chapitre, chaque corrigé fourni a son énoncé, aucune annale n'est sans date.
5. **Module de domaine** proposé et confirmé ; conventions repérées, à valider.
6. **`analyste-examen`** si des annales ou des consignes sont fournies : format, barème, fréquence des notions. (À partir de V4 ; avant, l'étape est sautée et signalée.)
7. **`CLAUDE.md`** généré : objectifs, examen, décisions, tableau des sources, conventions, étiquettes, tableau des agents (généré).
8. **`/revision:plan`** : ordre de travail et planning, que tu valides. (À partir de V4 ; avant, `ordre` est rempli dans l'ordre des chapitres et tu le corriges.) Puis la première étape (en général `/revision:cours` sur le premier chapitre).

---

## 10. Leçons de la session quantique, intégrées

| Constat | Ce que fait le modèle |
|---|---|
| Permissions dans un fichier `proposition` ignoré | `settings.json` réel écrit au démarrage |
| Tableau des modèles faux dans CLAUDE.md | Tableau généré par `agents_table.py` ; liste de l'aide générée par `aide.py` |
| PDF jamais relus | `fidelite.py` obligatoire après chaque compilation (PDF et `.pptx`) |
| Sources censées être protégées, mais rien ne le garantissait | `deny` sur les originaux + empreintes sha256 contrôlées par `/revision:bilan` |
| QCM sans relecture | Mode `qcm` du relecteur |
| Latexeur sur Haiku | Sonnet |
| Extractions manquantes (td4-6), réserve d'exercices vide | Contrôle de complétude au démarrage et dans `/revision:bilan` |
| Formules abîmées dans le texte extrait | Règle générale : figures, formules et schémas toujours lus sur le rendu PNG |
| Conventions piégeuses (ordre des qubits, base des matrices d'oracle) | `domaine/conventions.md` validé par l'utilisateur au démarrage |
| Limite d'API de 5 h | Travail par lots et pause proposée, dans `methode.md` |
| Arborescence de CLAUDE.md décalée (`presentation/`, `oral.md`) | `/revision:bilan` signale les dossiers absents du registre ou de CLAUDE.md |

---


## 11. Construction : étapes proposées

| Étape | Contenu | Critère de fin |
|---|---|---|
| V0 ✅ | `git init` du dépôt, `.gitignore` ; squelette du plugin et de la place de marché ; `doctool.py` (dont `classer`, empreintes sha256) et `suivi.py` généralisés ; `methode.md` ; gabarits ; `/revision:aide` et `aide.py` (l'aide grandit ensuite avec chaque version) | Plugin installé dans un projet de test, `./doc` et `./suivi` fonctionnent (outils en Python avec PyMuPDF et Pillow, sans programme Linux appelé), `/revision:aide` liste les commandes existantes et `aide.py --verifier` passe, premier commit étiqueté `v0.1.0` |
| V1 ✅ | `/revision:demarrer`, `/revision:ajouter`, registre, permissions (§4.1), contrôle de complétude, modules `calcul-sympy` et `sources` | Un projet créé de bout en bout à partir d'un `depot/` ; un `Write` sur un original est refusé |
| V2 ✅ | Agents de production + `/revision:cours`, `/revision:corriger` ; latexeur + `fidelite.py` + `/revision:pdf` | Une fiche et un corrigé produits et relus en Markdown ; l'un des deux compilé en PDF à la demande, fidélité contrôlée |
| V3 ✅ | Skills d'apprentissage reprises (`td`, `exercice`, `explique`, `interro`, `qcm`, `repetition`, `bilan`) | Une séance de chaque, enregistrée par `./suivi` |
| V4 ✅ | Examen : `analyste-examen`, `/revision:analyser`, `/revision:annale`, `cours-maker`, `/revision:question-cours`, `/revision:plan` | Un examen blanc corrigé selon le barème |
| V5 ✅ | Oral : `oral-maker`, `diaporama.py` + fidélité `.pptx`, `/revision:oral-prep`, `/revision:oral` | Un diaporama généré et contrôlé, une simulation de jury complète |
| V5.1 ✅ | Suite de V5 : **oral** sans annexe ni diapositive de références sauf demande, design par défaut ou modèle `.pptx` de l'utilisateur ; **modules de vérification à la demande** : catalogue non exhaustif (`domaines/catalogue.json`), création d'un module dans le projet (squelette, dépendances `pip` dans le `venv`, bibliothèque, conventions, grille, exemple vérifié), proposée par `/revision:demarrer` d'après la matière et par `/revision:domaine` en cours de projet, seuls `calcul-sympy` et `sources` restant fournis ; **figures dans tous les documents** (§8, scripts `pip`, contrôle de fidélité des images) | Dans `essais/v1`, le module `optimisation` proposé d'après les sources, créé, et son exemple passe `./verif` ; un module hors catalogue créé de même ; une fiche et un corrigé avec figures, relus et compilés en PDF fidèle ; tests automatiques (oral, création des modules, figures) |
| ~~V6~~ | ~~Essai sur une copie du projet quantique~~ : abandonné, il n'ajoutait rien au plugin (`quantique` est au catalogue comme les autres) | — |
| V7 ✅ | **Windows** : transfert du plugin sur le PC Windows, scripts `doc.cmd`/`suivi.cmd`, contrôle `./doc environnement` pour Windows, points à vérifier du §3.4 | Le projet d'essai rejoué sous Windows de bout en bout (démarrage, production, une séance d'entraînement) avec les mêmes résultats que sous Linux |
| V8 | **Numérisation des manuscrits** (dernière version) : `numerise.py`, `transcripteur`, mode transcription, `/revision:numeriser`, `ecriture.md` | Trois pages manuscrites réelles transcrites et validées, sous Linux puis sous Windows |

**Étapes pas encore construites.** Certaines skills des premières versions appellent des étapes prévues plus tard (`/revision:demarrer` appelle l'`analyste-examen` et `/revision:plan`, prévus en V4 ; `/revision:ajouter` passe la main à `/revision:numeriser`, prévu en V8). Règle : une skill qui rencontre une étape absente **la saute, le dit, et laisse une trace** dans `journal/etat.json` (`en_attente`). `/revision:bilan` liste ces étapes en attente et propose de les lancer dès qu'elles existent. Ainsi chaque version se teste seule, sans bouchon à écrire.

Chaque étape se teste sur un **petit projet d'essai** (une matière courte, quelques pages) avant de passer à la suivante, sous Linux. Windows est traité à part, en V7 ; la numérisation, construite en dernier (V8), est testée sous les deux systèmes.

**Pourquoi la numérisation en dernier** : c'est la partie la plus incertaine (lecture de l'écriture par le modèle) et la seule qui demande des documents que le projet d'essai n'a pas encore. Le reste du modèle n'en dépend pas : tant qu'elle n'existe pas, les manuscrits déposés restent dans `depot/` et sont signalés (règle des étapes pas encore construites, ci-dessus).
Le projet `~/ING3/info Quantique` **n'est pas modifié** : il a servi de modèle à la généralisation. L'essai de comparaison prévu en V6 est abandonné : il n'ajoutait rien au plugin.
**Constats de V1** (intégrés au code) :
- **Avant `/revision:demarrer`** : `python3 ~/modele-revision/nouveau_projet.py DOSSIER --depuis DOCUMENTS` crée le dossier, copie les documents dans `depot/` (sous-dossiers conservés : `cours/`, `td/`… aident à proposer le type) et active le plugin pour ce seul dossier. On ouvre ensuite Claude dans DOSSIER.
- **Permissions** : l'installateur **fusionne** les règles `Edit(...)` du modèle dans `.claude/settings.json` (créé par l'activation du plugin) sans toucher au reste. Une règle `Edit(...)` refusée bloque aussi l'outil `Write` sur le même chemin (vérifié en V1), d'où le critère de fin tenu sans règle `Write(...)`.
- **`./doc completude`** : non classé, présent dans `sources/` mais absent du registre, texte non extrait, TD/TP sans cours lié, corrigé sans énoncé, annale sans date ; code 1 tant qu'il reste un problème. Les corrections se font par `./doc maj ALIAS --liee-a … --date … --titre …`.
- **Documents de bureau** (`.docx`, `.pptx`, `.odt`…) : convertis en PDF par LibreOffice dans `sources/convertis/` (texte + rendu des pages) ; sans LibreOffice, repli texte seul par python-docx / python-pptx.
- **Modules de domaine** : `installer.py . --domaine sources,calcul-sympy` copie chaque module dans `domaine/` (une section par module dans `conventions.md` et `grille.md`, `lib/` et `exemples/` sans écraser) et installe ses dépendances dans le venv.
- **CLAUDE.md** : `claude_md.py` régénère les parties entre `<!-- auto:… -->` (titre, objectifs, examen, sources, agents) et conserve tout le reste, dont *Décisions de l'utilisateur*.
- **Session non interactive** : sans question possible, `/revision:demarrer` prend les propositions par défaut et les note « à confirmer » dans CLAUDE.md.
- `./doc renumeroter` (passage à trois chiffres) n'est pas construit : aucune plage n'est près d'être pleine ; à faire quand le besoin apparaît.

**Constats de V2** (intégrés au code) :
- **Six agents** dans `revision/agents/` : `auditeur` (avec un mode `conventions`, lancé une fois par `/revision:cours`, qui lève l'étape en attente laissée par V1), `correcteur`, `relecteur`, `redacteur-fiche` (nom générique de l'ancien `redacteur-cours`), `qcm-maker`, `latexeur`. Leurs consignes de format ne sont pas recopiées : elles sont dans `docs/formats/` (`fiche.md`, `corrige.md`, `audit.md`, `revue.md`, `qcm.md`) et `docs/ecrire-maths.md`. Un agent qui ne voit pas `${CLAUDE_PLUGIN_ROOT}` remplacé trouve le plugin par la ligne `PLUGIN=` de `./doc`.
- **`./verif`** lance les scripts de vérification avec le Python du venv, depuis la racine, `domaine/lib/` et `scripts/` importables (même commande sous Linux et Windows, à la place de `./venv/bin/python`). Il refuse un script **sans assert** et sépare les scripts du relecteur (`rev_*.py`, `--rev`).
- **`./pdf`** remplace `latex/compile.sh` et le `fidelite.py` prévu : `compiler` (LuaLaTeX par latexmk, préambule commun `revision/latex/preambule-revision.tex` trouvé par `TEXINPUTS`, `unicode-math` pour garder l'Unicode des `.md`), `fidelite` (titres dans l'ordre, références `alias p.N`, mots ≥ 97 %, nombres), `apercu` (PNG dans `journal/apercus/`), `etat` (PDF périmés). Le contrôle `.pptx` ↔ `.md` s'y est ajouté en V5 (`./pdf diaporama`, `./pdf fidelite … .pptx`).
- Le latexeur passe de Haiku à **Sonnet** (§5.1) ; le relecteur passe à **Opus** (il était Sonnet dans le projet quantique).
- Le suivi d'un cours a un second champ, `qcm` (`absent | brouillon | valide`).
- `/revision:cours` note `questions-cours` en attente (V4) quand ce format est à l'examen.
- **Conventions au démarrage** (ajouté après V2) : `/revision:demarrer` lance l'auditeur en mode `conventions` et les fait valider (les plus lourdes de conséquences d'abord) ; `/revision:cours` ne le fait plus que pour un projet plus ancien. Ce qui n'est pas tranché reste en attente (`valider-conventions`) et revient au premier `/revision:cours` ou `/revision:corriger` qui en dépend.

**Constats de V3** (intégrés au code) :
- **Règles communes** des séances dans `docs/seance.md` (une question par message, vérification par script dans `journal/brouillons/` avant tout verdict, ✅/🟡/❌ en pointant l'étape fausse sans donner la valeur, barème des indices, enregistrement silencieux, corrigés cachés, questions à choix avec ou sans AskUserQuestion) : chaque skill ne garde que ce qui lui est propre.
- Barème : juste au second essai après une erreur pointée = 0,5 (règle appliquée spontanément pendant l'essai, puis écrite).
- **`./suivi historique --u ALIAS [--kind]`** : reprise d'un TD ou d'une réserve d'exercices là où l'utilisateur s'est arrêté (`stop`).
- **`exo-maker`** et `docs/formats/exercice.md` : réserve `exercices/NN_alias.md` (identifiants `EX-NNN` continus, indices gradués en `<details>`), vérifiée par `scripts/exercices/NN_alias.py` avant d'être posée.
- `/revision:repetition` repose les mêmes questions de banque (QCM, TD, exercices, par leur `qid`) et reformule les questions ouvertes ; les deux QCM ratés en séance ont été réussis en répétition et repoussés au lendemain.
- `/revision:bilan` répare aussi `CLAUDE.md` (blocs automatiques) après une mise à jour du plugin : un projet créé avant V3 n'aurait sinon jamais vu `exo-maker`.
- Essai non interactif à plusieurs tours : `claude -p … --output-format json`, puis `claude -p --resume SESSION "réponse"` pour chaque réponse de l'étudiant.

**Constats de V4** (intégrés au code) :
- **Analyse** : `journal/analyses/examen.md` (pour l'utilisateur) et `examen.json` (parties, points, notions, part de chaque chapitre, priorités, `a_confirmer`), contrôlé par `./suivi valider`. Sur `exam-2526`, aucun barème n'est écrit : 1 point par question et grille j / p / f = 1 / 0,5 / 0, déduits et à confirmer. `/revision:demarrer` lance l'analyste en arrière-plan dès la fin du classement.
- **Planning** : `./suivi plan proposer` calcule le plan à rebours (le temps de l'utilisateur, pas celui des agents) : par chapitre dans `ordre`, fiche → corrigé caché → TD guidé → TD seul → questions de cours / QCM → interro, une séance de plus pour un chapitre lourd, 30 min de répétition par semaine, corrigés des annales en tête, examens blancs à la fin ; `/revision:plan` l'ajuste (notions faibles → `/revision:exercice`) et le fait valider. Les skills cochent leur séance (`./suivi plan fait`) ; la prochaine tâche s'affiche en début de session. Un chapitre presque absent de l'examen garde sa fiche (défaut trouvé à l'essai : il disparaissait du plan).
- **Examen blanc** : pendant l'épreuve, seulement « Noté », copie recopiée au fil de l'eau dans `journal/examens/`. La note n'est **jamais calculée de tête** : la notation est écrite en JSON et `./suivi copie` contrôle (points ≤ max, total = barème), calcule la note /20 et les sous-totaux, enregistre chaque question (`kind annale`, ratée → répétition espacée) et refuse un second enregistrement. `blanc` compose un sujet inédit au format de l'analyse à partir des banques.
- **Questions de cours** : banque `questions-cours/NN_alias.json` (attendus pondérés avec `alias p.N`, somme des poids = barème, réponse modèle), écrite par `cours-maker` dans `/revision:cours` en même temps que le QCM, relue en mode `questions-cours`. Note → score de répétition : ≥ 80 % = 1, ≥ 40 % = 0,5.
- Le test des skills contrôle que toute commande `./suivi` citée par une skill existe (liste lue dans `suivi.py`).

**Constats de V5** (intégrés au code) :
- **Le `.md` fait foi** : `oral/diaporama.md` (en-tête, `## N. Titre`, ligne `<!-- duree=… -->`, 1 à 6 points, une figure par script, notes obligatoires) ; `./pdf diaporama controler` puis `construire` (python-pptx, 16:9, notes de l'orateur dans le `.pptx`) ; `./pdf fidelite` compare diapositive par diapositive et signale un `.pptx` plus ancien que le `.md`. Le `.pptx` n'est jamais retouché à la main. Défaut trouvé à l'aperçu : titre et sous-titre de la diapositive de titre superposés (seules deux cotes fixées) → les quatre cotes sont posées.
- **Temps** : le contrôle alerte quand les notes d'une diapositive dépassent 150 mots/min de sa durée (débit posé 130) ; à l'essai, la première revue avait dû recompter à la main (diapos 1-2 à 165 et 150 mots/min). `./suivi oral temps` estime la présentation réelle : à la répétition, 11:24 pour 10:00 alors que les notes tenaient en 9:00 (l'oral s'allonge, il faut répéter au chronomètre).
- **Relecture** : mode `oral` du relecteur (chiffres refaits par script, références sur le rendu). Erreur bloquante trouvée à l'essai : « 95,2 % » présenté comme un plafond alors que c'est un repère (20 points réguliers) ; corrigée, puis approuvée en revue 2. Chaque chiffre dit à l'oral a désormais son assert à l'arrondi annoncé.
- **Jury** : banque `oral/questions.json` (15 à 30 questions typées, attendus pondérés, relances), tirée par `./suivi tirer --banque oral` ; une ou deux questions tirées de la présentation ; notation par attendus (≥ 80 % = 1, ≥ 40 % = 0,5) et présentation notée sur les critères des consignes, enregistrée en `kind oral`.
- **Planning** : une épreuve a sa propre date (`avant`) ; l'oral du 2027-01-18 passe avant l'écrit du 2027-01-20 (défaut trouvé : le plan ne connaissait que la date de l'examen). `oral-prep` en tête, questions et deux répétitions à la fin, pas d'examen blanc écrit pour un examen seulement oral ; `plan fait` cherche d'abord l'action exacte (sinon `/revision:oral` cochait `oral-prep`).
- Essais lancés depuis la session principale par des sous-agents (auteur, relecteur, étudiant) quand les sessions `claude -p` ne sont pas disponibles.

**Constats de V5.1** (intégrés au code) :
- **Proposition des modules** : `./suivi domaine proposer` compte les mots-clés du catalogue dans `sources/txt/`. À l'essai, des sous-chaînes (« arc » dans « marche », « select » partout) et des mots trop généraux (« fonction », « porte ») faussaient le classement : on compte désormais des **mots entiers**, et ces mots sont retirés du catalogue. Résultat sur `essais/v1` : `optimisation` (177) loin devant, `graphes` et `quantique` écartés. Ce n'est qu'un indice : l'utilisateur choisit.
- **Création** : `./suivi domaine ajouter` installe les dépendances dans le `venv` du projet (scipy, pulp ; shapely pour le module libre). Le `module-maker` d'`optimisation` a cru PuLP absent parce qu'il avait essayé le `python3` du système : l'agent doit maintenant passer par `./verif` ou par `venv/bin/python`.
- **Modules construits** : `optimisation` (dominance, fronts, crowding, hypervolume 2D, comparaison sur graines, référence exacte linéaire ; 18 contrôles) et `geometrie-plane`, nom libre d'après le cours usecase-archi (polygone, `sol2rect`, `est_valide`, objectif ; 17 contrôles ; piège trouvé : `contains` de shapely accepte un bord commun). Les conventions hors cours sont écrites comme **choix par défaut à valider**.
- **Figures** : 3 dans la fiche, 5 dans le corrigé. La première revue des figures du corrigé a conclu **À CORRIGER** : légende qui généralisait à tort, deux tracés demandés par l'énoncé sans figure, escalier du front du mauvais côté, axe inversé contre le texte. Elle a été approuvée au second tour, avec une mention « à regarder après avoir cherché » sur une figure placée avant les questions qu'elle résout.
- **Chaîne PDF** : figures insérées en flottants (y compris dans une puce) ; `./pdf fidelite` compte les images (3/3, 5/5). Défauts d'outils trouvés et corrigés : le titre « x₁² + x₂² » était faussement déclaré absent (indice et exposant empilés extraits « x21 ») ; `./pdf compiler` donne la ligne de chaque débordement ; `./pdf apercu` accepte une liste de pages (`4,8-9`).

**Constats de V7** (intégrés au code ; essais sur le PC Windows, dépôt cloné depuis GitHub dans `C:\dev\modele-revision`) :
- **Transfert** : par le dépôt GitHub (§12, question 3 tranchée). Premier clone dans un dossier profond : « Filename too long » alors que les chemins longs de Windows sont activés, car git ne suit pas ce réglage (`core.longpaths`). Le dépôt est donc gardé dans un dossier court ; `./doc environnement` signale `core.longpaths` absent.
- **Shell** : le Bash de Claude Code est bien **Git Bash** (MINGW64, `uname -s` = `MINGW64_NT-…`) ; `/revision:demarrer` détecte le système par `uname -s`. Le hook `SessionStart` marche tel quel sous Git Bash, avec `CLAUDE_PROJECT_DIR` en chemin Windows (accents et espaces compris) ; hors projet il ne dit rien.
- **`python3` n'existe pas sous Windows** (seulement `python` et `py`, et parfois l'alias du Microsoft Store) : les skills appelaient `python3 "${CLAUDE_PLUGIN_ROOT}/tools/…"`. Nouveau **lanceur `tools/lancer`** (sh) : `$REVISION_PYTHON`, puis `python3`, `py -3`, `python`, en écartant l'alias du Store (dossier `WindowsApps`) et tout Python < 3.11. Les skills appellent `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" OUTIL.py …` ; un test refuse `python3` en dur. Il marche avec le chemin du plugin écrit `C:\…\revision` ou `/c/…/revision`.
- **`${CLAUDE_PLUGIN_ROOT}`** : pas vérifié faute de commande `claude` dans le PATH du PC (Claude Code y tourne dans l'application de bureau) ; le lanceur accepte les deux formes de chemin, ce qui couvre les deux valeurs possibles. À confirmer au premier `/revision:demarrer` réel.
- **Programmes hors du PATH** : LibreOffice était installé (`C:\Program Files\LibreOffice\program`) mais introuvable. `commun.programme()` cherche dans le PATH puis, sous Windows, dans les dossiers d'installation habituels (LibreOffice, MiKTeX, TeX Live, pandoc, Git). Le test `.docx` → PDF, toujours sauté avant, passe maintenant sous Windows.
- **LibreOffice** écrit ses messages en cp1252 : `./doc classer` d'un `.docx` faisait planter le fil de lecture (conversion réussie quand même). Sorties des sous-processus lues en UTF-8 avec remplacement ; profil LibreOffice temporaire pour convertir même quand LibreOffice est ouvert.
- **LaTeX** : `./pdf compiler` trouve LuaLaTeX hors du PATH ; le `latexmk` de MiKTeX demande un Perl à part, donc sans Perl LuaLaTeX est lancé directement (trois passes au plus). **Pas essayé** : ni MiKTeX ni TeX Live sur le PC.
- **Scripts `.cmd`** : la console passe en UTF-8 (`chcp 65001`) **avant** de lire le chemin du plugin et du projet (qui peuvent contenir des accents), puis revient à sa page de codes (850 vérifié) ; messages clairs si le plugin ou le `venv` manque ; code de sortie transmis. PowerShell résout `.\doc` vers `doc.cmd` : la même commande `.\doc …` marche dans PowerShell et dans cmd.exe. Le dossier courant n'est pas cherché quand `NoDefaultCurrentDirectoryInExePath` est posé (cas de l'environnement de Claude Code) : toujours écrire `.\doc`, jamais `doc`.
- **BOM** : PowerShell 5 (`Set-Content -Encoding utf8`) et le Bloc-notes ajoutent un BOM, qui casse `json.loads`. `lire_texte` lit en `utf-8-sig` ; les fichiers produits restent sans BOM.
- **Venv** : PyMuPDF, Pillow, python-pptx, python-docx, matplotlib, networkx, schemdraw, sympy, puis numpy, scipy et pulp du module `optimisation` installés sans compilateur (roues binaires). Installation complète : environ 2 min. Un projet copié depuis Linux (`venv/bin` sans `venv/Scripts`) voit son `venv` recréé et `systeme` mis à jour par l'installateur (relancé par `/revision:bilan`).
- **Unicode** : affiché correctement dans Git Bash, PowerShell et cmd.exe (par les `.cmd`) ; `./doc environnement` affiche l'encodage de sortie.
- **Permissions `deny`** sur des chemins Windows : pas vérifiables sans ouvrir Claude Code dans un projet de révision ; à confirmer au premier essai réel (tenter un `Edit` sur `sources/cours/…`).
- **Essai de bout en bout des outils** (projet `C:\dev\essai v7\Optim métaheuristique`, espace et accent) : `nouveau_projet.py`, installation avec `sources,calcul-sympy`, `./doc environnement`, classement (PDF et `.docx` par LibreOffice), extraction, rendu PNG, complétude, empreintes, `./suivi domaine proposer/ajouter optimisation`, `./verif`, figure par script, `./pdf diaporama controler/construire`, fidélité `.pptx`, aperçu PNG par LibreOffice, séance enregistrée (`record`, `historique`, `revoir`, `etat`), dans Git Bash, PowerShell et cmd.exe : mêmes résultats que sous Linux.
- **Reste pour clore V7** (détail et marche à suivre dans `V7-NON-TESTE.md`) : rejouer le projet d'essai réel (les PDF d'*Optimisation Métaheuristique* ne sont pas dans le dépôt) avec Claude Code : `/revision:demarrer`, une production relue (`/revision:cours`), une séance (`/revision:td` ou `/revision:qcm`) ; confirmer `${CLAUDE_PLUGIN_ROOT}` et les règles `deny` ; installer MiKTeX pour essayer `/revision:pdf`.

Le dépôt est versionné avec git : un commit par étape, une étiquette par version (`v0.1.0` pour V0…), la version de `plugin.json` alignée sur l'étiquette.

---

## 12. Décisions et questions ouvertes

**Décisions prises (2026-12-19)**

| Question | Décision |
|---|---|
| Nom du plugin | `revision` : commandes `/revision:td`, agents `revision:relecteur`… La répétition espacée devient `/revision:repetition`. |
| PDF par défaut | Non : Markdown par défaut, PDF à la demande (`/revision:pdf`, ou `pdf: true` pour tout le projet). |
| Langue des documents produits | Français par défaut ; une autre langue à la demande, par produit ou pour tout le projet (`langue_sortie`). |
| Diaporama de l'oral | Intégré au modèle : `oral/diaporama.md` relu, puis `.pptx` par `diaporama.py`, avec contrôle de fidélité. |
| Versionner `~/modele-revision` | Oui, avec git (V0). |
| Compatibilité Windows | Oui, mais **après** la construction sous Linux : étape V7, sur le PC Windows de l'utilisateur (§3.4, §11). |
| Projet d'essai | **Optimisation Métaheuristique** (ING3-IA), documents déposés dans `~/modele-revision/sources/` le 2026-12-19 (détail ci-dessous). |

**Le projet d'essai : Optimisation Métaheuristique**

| Type | Fichier | Pages |
|---|---|---|
| cours | `1-Optimisation stochastique - Use Case archis.pdf` | 10 |
| cours | `1.1-Optimisation stochastique multi-agents - Recalls.pdf` | 21 |
| cours | `2-Optimisation stochastique multi-agents - ABCDE.pdf` | 25 |
| cours | `3-Optimisation multi-objectifs - Introduction.pdf` | 35 |
| cours | `4-Optimisation multi-objectifs - MOEA.pdf` | 32 |
| td | `TD-MOO-1.pdf` | 3 |
| td | `TD-MOO-2.pdf` | 1 |
| annale | `IA-optim-exam2526.pdf` (examen 2025-2026) | 11 |

Ce que l'annale montre déjà (lecture rapide de la page 1, à confirmer par l'`analyste-examen`) : **1 h 30, sans document**, une partie **QCM** (avec des questions ♣ à plusieurs bonnes réponses, sujet au format AMC) et une partie **« questions de réflexion »** à réponse rédigée. Les formats `qcm` et `questions-cours` sont donc concernés en premier ; le domaine sera probablement `sources` + `code-python` (algorithmes à faire tourner : PSO, évolution différentielle, NSGA-II…), à confirmer au démarrage.

Remarques pour la construction :
- le dossier est aujourd'hui à la racine du dépôt du plugin. En V1, `/revision:demarrer` créera le vrai projet ailleurs (par exemple `~/ING3/optimisation-metaheuristique/`) et ces fichiers passeront par son `depot/` ; le dossier `sources/` du dépôt sera alors exclu de git (`.gitignore`) ou retiré, avec ton accord ;
- les noms de fichiers contiennent des espaces et des points : ils servent de test pour la génération des alias ASCII (`01_use-case-archis`…) ;
- il n'y a **aucun manuscrit** pour l'instant : il en faudra 2 ou 3 pages pour V8 ;
- il n'y a **aucun corrigé fourni** : la confrontation correcteur ↔ corrigé officiel (§5.1) ne sera pas testée sur ce projet ;
- la **date de l'examen** reste à donner (une date fictive suffit pour tester `/revision:plan`).

**Reste ouvert**

1. **Projet d'essai** : il manque 2 ou 3 pages manuscrites (pour V8) et la date de l'examen.
2. **Relecture croisée Opus/Sonnet** (§5.1) : à trancher après le premier projet.
3. ~~*(avant V7)*~~ **Tranché en V7** : dépôt GitHub cloné sur le PC. **Transfert du plugin vers le PC Windows** : la place de marché locale est sur la machine Linux. Pour l'installer sur le PC Windows, il faut un dépôt distant privé (GitHub ou GitLab, puis `git clone` sur le PC) ou une copie manuelle (clé USB, archive). Le dépôt distant est recommandé, puisque chaque version doit y être réessayée.
4. **En partie tranché en V7** : Claude Code tourne sur le PC (application de bureau, sans `claude` dans le PATH) ; la suite `tests/` y passe (55 réussis, 1 sauté faute de LaTeX). **Déroulement des essais sous Windows** : Claude Code est-il installé sur le PC Windows ? Si oui, les essais s'y font avec une suite `tests/` (pytest) et une liste de contrôle à suivre ; le compte rendu (`./doc environnement --rapport`) est rapporté ici pour corriger.
