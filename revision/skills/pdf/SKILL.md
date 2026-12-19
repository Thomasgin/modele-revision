---
name: pdf
description: Fait, à la demande, la version PDF d'un document déjà relu (fiche ou corrigé) — latexeur (réécriture LaTeX à l'identique) → compilation → contrôle de fidélité PDF ↔ Markdown. À utiliser quand l'utilisateur demande un PDF, une version imprimable ou une version LaTeX.
argument-hint: "<fichier.md|fiches|corriges|perimes> [en anglais…]"
---

# /revision:pdf

Cibles : `$ARGUMENTS`. Tu orchestres ; le `revision:latexeur` écrit le LaTeX. Réponds en français, en tutoyant l'utilisateur.
Le `.md` est la **référence** : le PDF n'en est qu'une copie mise en page.

## 0. Préparation
- `./doc environnement` : sans `latexmk` (TeX Live, ou MiKTeX sous Windows), explique comment l'installer (`/revision:aide pdf`) et arrête-toi.
- Cibles : un fichier (`fiches/04_moo-intro.md`), un dossier (`fiches`, `corriges` : tous ses `.md`), ou `perimes` (ceux dont le PDF est absent ou plus ancien que le `.md` : `./pdf etat`).
- **Seulement des documents relus** : fiche `valide` (`./suivi etat`) ; corrigé avec correction `corrige`. Sinon, dis-le et propose de finir la relecture d'abord (`/revision:cours` ou `/revision:corriger`), sans bloquer si l'utilisateur insiste (le PDF portera alors « brouillon » dans son titre).
- Au plus 3 documents en parallèle.

## 1. Réécriture et compilation — `revision:latexeur`
Consigne : « Réécris à l'identique <chemin.md> en LaTeX (latex/<dossier>/NN_alias.tex), compile avec ./pdf compiler, contrôle avec ./pdf fidelite, regarde l'aperçu. » Ajoute la langue si elle diffère de `langue_sortie`.

## 2. Contrôles toi-même
- `./pdf fidelite <chemin.md> latex/<dossier>/NN_alias.pdf` → `FIDÉLITÉ : OK`. Sinon, renvoie le rapport au latexeur (une passe), puis recontrôle.
- `./pdf apercu latex/<dossier>/NN_alias.pdf 1-2` et lis les PNG : rien de cassé (formules, tableaux, encadrés).
- Une **erreur de contenu** signalée par le latexeur se corrige dans le `.md`, par l'agent auteur (redacteur-fiche, correcteur) avec une nouvelle relecture si elle est importante, puis on refait le PDF.
- **Corrigé** : ne cite pas son contenu ; ne l'ouvre pas pour l'utilisateur.

## 3. Compte rendu
Chemin de chaque PDF et nombre de pages, résultat de la fidélité, avertissements. Si `pdf` n'est pas `true` dans `projet.json` et que l'utilisateur veut un PDF à chaque fois, propose de l'activer (« pdf »: true) : les skills de production l'appelleront alors d'elles-mêmes.

## Aide

**À quoi elle sert** : obtenir une version PDF, bien mise en page (formules en vraie notation), d'une fiche ou d'un corrigé déjà relu.

**Utilisation** : `/revision:pdf fiches/04_moo-intro.md`, `/revision:pdf fiches` (toutes les fiches), `/revision:pdf perimes` (les PDF à refaire après une modification), `/revision:pdf fiches/04_moo-intro.md en anglais`.

**Ce qu'elle fait** : le latexeur réécrit le document en LaTeX sans rien changer au contenu, compile, puis un contrôle automatique vérifie que le PDF contient bien les mêmes titres, références, mots et nombres que le `.md`.
**Ce qu'elle écrit** : `latex/fiches/`, `latex/corriges/` (`.tex` et `.pdf`), `journal/apercus/` (aperçus, non versionnés).
**Agents lancés** : latexeur.
**Prérequis** : TeX Live (Linux) ou MiKTeX (Windows). Le Markdown reste la référence : pour changer le contenu, on modifie le `.md`, puis on refait le PDF.
**Erreurs courantes** : « FIDÉLITÉ : À CORRIGER » → le latexeur a oublié ou modifié un passage, il recommence ; « latexmk introuvable » → installer LaTeX.
