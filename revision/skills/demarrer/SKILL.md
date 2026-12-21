---
name: demarrer
description: Crée un projet de révision dans le dossier courant. Demande le système, la matière, l'examen et les objectifs ; installe l'environnement et les permissions ; classe les documents déposés dans depot/ ; contrôle que les sources sont complètes ; choisit le module de vérification ; écrit projet.json et CLAUDE.md. À utiliser au tout début d'un nouveau projet de révision.
argument-hint: "[réponses connues, facultatif : « examen le 2027-01-15, QCM 1h30 »…]"
---

# /revision:demarrer

Tu crées le projet de révision **dans le dossier courant**. Tu orchestres : tu poses les questions, tu lances les outils, tu ne rédiges aucun contenu de cours.
Règles générales : lis `${CLAUDE_PLUGIN_ROOT}/docs/methode.md` avant de commencer.
Réponds en français, en tutoyant l'utilisateur. Annonce chaque étape en une ligne avant de la faire.

Arguments reçus : `$ARGUMENTS`. S'ils donnent déjà des réponses (date, format d'examen, système…), utilise-les sans reposer la question.
Si tu ne peux pas poser de question (aucun outil AskUserQuestion, session non interactive), prends la proposition par défaut de chaque question, note-la comme « à confirmer » dans la section *Décisions de l'utilisateur* de CLAUDE.md, et continue.

## 0. Vérifications préalables

- Si `projet.json` existe déjà **et** que `sources/registre.json` contient des sources : ce projet est déjà démarré. Propose `/revision:ajouter` (nouveaux documents) ou `/revision:aide que-faire`, et arrête-toi sauf si l'utilisateur demande explicitement de reprendre le démarrage.
- Si `depot/` n'existe pas ou est vide : explique qu'il faut y déposer les documents (cours, TD, annales, corrigés, consignes…) et propose de continuer quand même (projet vide) ou d'attendre.

## 1. Système d'exploitation, puis installation

1. Détecte le système : `uname -s` (`Linux` → linux ; `MINGW…` ou `MSYS…` → windows : sous Windows, le Bash de Claude Code est Git Bash).
2. **Question** (AskUserQuestion) : « Quel système utilises-tu pour ce projet ? » — options `Linux` et `Windows`, la valeur détectée en premier avec « (détecté) ». Windows : pris en charge depuis V7 ; dis que les commandes s'écrivent `./doc …` ici et `.\doc …` dans PowerShell (scripts `.cmd`).
3. Lance l'installation (crée l'arborescence, `projet.json`, les permissions qui protègent les originaux, `./doc`, `./suivi`, le `venv` avec ses bibliothèques ; une à deux minutes) :
   `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" installer.py . --systeme <linux|windows>`
4. Contrôle : `./doc environnement --rapport`. Une bibliothèque requise manquante bloque : affiche l'erreur et arrête-toi. Un programme facultatif absent (LaTeX, LibreOffice…) ne bloque pas : dis simplement ce qui sera indisponible.

## 2. Classement des documents de `depot/`

1. `./doc inventaire` donne les fichiers à classer et un type proposé.
2. Pour chaque fichier, prépare : **type**, **alias** court et parlant (minuscules, tirets, ≤ 20 caractères, ex. `moea`, `td-moo-1`, `exam-2526`), **titre** (lis `./doc toc` après classement si besoin) et, pour un TD/TP, le **cours lié** ; pour un corrigé, l'**énoncé lié** ; pour une annale, sa **date** (année universitaire).
   Pour deviner le type ou le titre d'un fichier ambigu, tu peux le lire avant classement avec l'outil Read (PDF).
3. Montre ce tableau à l'utilisateur et fais-le **confirmer ou corriger** (une seule question : « Ce classement te convient-il ? » avec « Oui » / « Je corrige »).
4. Classe dans l'ordre : cours d'abord (dans l'ordre des chapitres), puis TD/TP, annales, corrigés, le reste :
   `./doc classer "depot/<fichier>" --type <type> --alias <alias> --titre "<titre>" [--liee-a <alias>] [--date <AAAA-AAAA>]`
   Les liens vers une source pas encore classée se posent ensuite avec `./doc maj <alias> --liee-a <alias>`.
5. **Manuscrits et photos** (type `manuscrit`) : la numérisation arrive en V8. Laisse-les dans `depot/` et note : `./suivi attente ajouter numerisation "N fichier(s) manuscrit(s) dans depot/ (V8)"`.
6. Sources signalées « surtout des images » : rends leurs pages (`./doc page <alias> tout`).

## 3. Questions sur la matière et l'examen

Avant de demander, **regarde les sources** pour proposer des réponses : titre des cours, première page de chaque annale (`./doc view <alias> -p 1` : durée, documents autorisés, types de questions), consignes.
Puis pose, en une ou deux séries courtes (AskUserQuestion, au plus 4 questions par série, ta proposition en premier) :
- la **matière** et le **niveau** ;
- la **date de l'examen** (une date approximative ou fictive est acceptée ; « je ne sais pas » aussi) ;
- les **épreuves** : type (écrit, oral…), durée, documents autorisés, **formats** parmi `qcm`, `questions-cours`, `exercices`, `probleme`, `dissertation`, `code`, `oral` (choix multiple) ;
- les **objectifs**, dans l'ordre (propose : comprendre le cours, réussir les exercices type TD, réussir l'annale…) ;
- le **temps disponible** par semaine.
Ne pose **pas** de question sur le PDF ni sur la langue : Markdown et français par défaut (`pdf: false`, `langue_sortie: "fr"`), modifiables plus tard.

Une épreuve orale s'écrit `{"type": "oral", "duree_min": 15, "questions_min": 10, "formats": ["oral"], "consignes": "<alias des consignes>", "orateurs": 1}`.
Écris les réponses dans `projet.json` (outil Edit) : `matiere`, `niveau`, `examen.epreuves`, `objectifs`, `temps_disponible.heures_par_semaine`. La date : `./suivi examen AAAA-MM-JJ`.

## 4. Complétude des sources

`./doc completude`. Chaque problème bloquant se corrige (classer, `./doc maj … --liee-a`, `--date`) ; en cas de doute (à quel cours se rattache ce TD ?), demande à l'utilisateur. Relance jusqu'à « Sources complètes ». Montre les avertissements restants.

## 5. Module de vérification (domaine)

1. Propose le ou les modules selon les sources et les formats d'examen :
   - `calcul-sympy` (fourni) : il y a des calculs à refaire (maths, physique, optimisation, probabilités…) ;
   - `sources` (fourni) : contenu surtout de cours, de définitions, de raisonnements rédigés ; **toujours utile** en complément ;
   - un module **créé à la demande** quand la matière a ses propres outils (code, SQL, graphes, statistiques, apprentissage, logique, quantique, optimisation… ou un nom libre) : `./suivi domaine proposer` donne des indices tirés des sources, `./suivi domaine catalogue` le catalogue (non exhaustif). Il se crée après l'installation (point 2bis).
2. Après confirmation : `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" installer.py . --domaine <m1,m2>` (installe aussi les dépendances).
2bis. Module créé à la demande retenu : suis `/revision:domaine NOM` §2 à §3 (création, puis agent `revision:module-maker` lancé **en arrière-plan** pendant les étiquettes et les conventions ; ses conventions rejoignent la validation du point 4).
3. **Étiquettes de notions** : à partir des plans des cours (`./doc toc <alias>`), propose 10 à 30 étiquettes courtes (minuscules, tirets : `dominance-pareto`, `crowding-distance`, `nsga-ii`…), chacune rattachée à une notion du cours. Fais valider la liste (« Valider » / « Je modifie »), puis écris-la dans `domaine/etiquettes.txt`, une par ligne, en gardant la ligne de commentaire du haut.
4. **Conventions** (avant toute fiche ou corrigé, pour qu'ils partent de conventions validées) :
   - lance l'agent `revision:auditeur` : « Mode conventions : complète domaine/conventions.md à partir des cours du projet. » (5 à 10 minutes ; annonce-le) ;
   - présente à l'utilisateur les conventions ajoutées, **les plus lourdes de conséquences d'abord** (sens de l'optimisation, définitions qui varient selon les auteurs, notations ambiguës), chacune avec sa source `alias p.N`, et ce que l'auditeur propose ;
   - fais-les valider (AskUserQuestion, au plus 4 par série : « Valider » / « Corriger ») ; passe chaque convention validée en **validée** dans `domaine/conventions.md`, corrige les autres selon la réponse, en gardant la source ;
   - ce que l'utilisateur ne peut pas trancher maintenant (ou session non interactive) reste « à valider », et : `./suivi attente ajouter valider-conventions "N convention(s) à valider dans domaine/conventions.md"`.

## 6. Analyse de l'examen et planning

- S'il y a des annales ou des consignes : suis `/revision:analyser` (agent `revision:analyste-examen`, 5 à 10 min). Lance-le **en arrière-plan dès la fin du classement** (§2), pendant les questions sur l'examen et le domaine, et présente son résultat ici. Il confirme ou corrige les formats d'examen donnés à l'étape 3.
- Ordre de travail : propose l'ordre des cours par `id`, en signalant les chapitres les plus présents à l'examen (`chapitres` de l'analyse) ; fais-le valider et écris-le (`ordre` dans `projet.json`, liste d'alias).
- **Oral** (une épreuve orale) : ne prépare rien ici. Le plan place `/revision:oral-prep` tôt ; dis-le, et que la préparation commence par le choix du sujet. Consignes absentes : `./suivi attente ajouter oral "consignes de l'oral à déposer, puis /revision:oral-prep"`.
- **Planning** : suis `/revision:plan` (proposition, ajustement, validation). Session non interactive : laisse le plan proposé non validé, et `./suivi attente ajouter valider-plan "plan proposé dans journal/plan.json, à valider avec /revision:plan"`.

## 7. CLAUDE.md et fin

1. Écris le CLAUDE.md du projet : `sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" claude_md.py`. Puis complète à la main la section **Décisions de l'utilisateur** (outil Edit) avec ce qui a été décidé pendant le démarrage (classements corrigés, réponses « à confirmer », choix du domaine).
2. Contrôles finaux : `./doc empreintes` et `./suivi etat`.
3. Résume en quelques lignes : sources classées (par type), examen (date, J-n, formats), domaine, étapes en attente.
4. Prochaine étape : `/revision:cours` sur le premier chapitre de l'ordre de travail. Si cette commande n'est pas encore construite (`sh "${CLAUDE_PLUGIN_ROOT}/tools/lancer" aide.py liste`), dis-le et propose `/revision:aide que-faire`.

## Aide

**À quoi elle sert** : créer un projet de révision complet à partir des documents déposés dans `depot/`.

**Avant de la lancer** : le dossier du projet doit exister, contenir tes documents dans `depot/`, et le plugin doit y être activé. Le plus simple :
`python3 ~/modele-revision/nouveau_projet.py ~/ING3/ma-matiere --depuis ~/mes-documents` (sous Windows, dans PowerShell : `py -3 C:\dev\modele-revision\nouveau_projet.py C:\cours\ma-matiere --depuis C:\Users\moi\Documents\cours`), puis ouvrir Claude dans ce dossier.

**Déroulement** (20 à 30 minutes, quelques questions) :
1. système (Windows ou Linux) puis installation automatique ;
2. classement de tes documents (tu confirmes le tableau proposé) ;
3. questions sur la matière, la date et le format de l'examen, tes objectifs, ton temps ;
4. contrôle de complétude des sources ;
5. choix du module de vérification et des étiquettes de notions ; repérage des conventions du cours (sens de l'optimisation, notations…), que tu valides ;
6. analyse des annales (format, barème, notions qui reviennent) et planning jusqu'à l'examen, que tu valides ;
7. écriture de `projet.json` et `CLAUDE.md`.

**Ce qu'elle écrit** : toute l'arborescence du projet, `projet.json`, `CLAUDE.md`, `.claude/settings.json` (protection des originaux), `./doc`, `./suivi`, `venv/`, `sources/` (originaux classés, registre, textes extraits), `domaine/`, `journal/`.
**Agents lancés** : auditeur (repérage des conventions), analyste-examen (s'il y a des annales ou des consignes).
**Erreurs courantes** :
- « projet déjà démarré » : utiliser `/revision:ajouter` pour de nouveaux documents ;
- photos de notes manuscrites : elles restent dans `depot/` jusqu'à la numérisation (V8) ;
- `.docx`/`.pptx` sans LibreOffice : texte seul, sans rendu des pages.
