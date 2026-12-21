# Utiliser le plugin sous Windows

Le plugin marche de la même façon sous Windows 10/11 et sous Linux (vérifié en V7).

- **Ce qu'il faut** : Python 3.11 ou plus récent (`winget install Python.Python.3.12`) et Git pour Windows (`winget install Git.Git`), qui fournit Git Bash, le shell de Claude Code. Le reste (PyMuPDF, Pillow, python-pptx…) s'installe tout seul dans le `venv` du projet, sans compilateur.
- **Les commandes** : dans Claude Code, `./doc …`, `./suivi …`, `./verif …`, `./pdf …` comme sous Linux. Dans PowerShell ou l'invite de commandes, `.\doc …` (les scripts `doc.cmd`, `suivi.cmd`… sont écrits au démarrage) ; les accents et les symboles maths s'affichent correctement.
- **Python du Microsoft Store** : si `python` ouvre le Store, désactive l'alias (Paramètres > Applications > Alias d'exécution d'application). Le plugin passe par `py -3` et par le `venv`, il n'en dépend pas.
- **Chemins** : les espaces et les accents sont acceptés (`C:\Users\…\Mes cours\`). Les chemins de plus de 260 caractères ne le sont pas si les chemins longs de Windows ne sont pas activés : garde le projet dans un dossier court (par exemple `C:\cours\optimisation`). `./doc environnement` dit s'ils sont activés.
- **Programmes facultatifs** : LibreOffice, MiKTeX (ou TeX Live) et pandoc sont trouvés même s'ils ne sont pas dans le PATH (dossiers d'installation habituels). Pour les installer : `winget install TheDocumentFoundation.LibreOffice`, `winget install MiKTeX.MiKTeX`, `winget install JohnMacFarlane.Pandoc`. Avec MiKTeX, les paquets manquants s'installent à la première compilation (accepte la fenêtre de MiKTeX, ou règle « installer sans demander » dans la console MiKTeX).
- **Un projet copié d'un système à l'autre** : les scripts d'appel existent pour les deux, mais le `venv` ne se copie pas. Lance `/revision:bilan`, qui le refait (`./doc environnement` signale le changement de système).
- **Contrôle** : `./doc environnement --rapport` écrit le compte rendu dans `journal/environnement.md`.
