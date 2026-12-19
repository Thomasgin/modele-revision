# L'oral

- `/revision:oral-prep` prépare l'oral selon les consignes : le sujet (proposé et choisi avec toi), un document de travail `oral/preparation.md` (critères du jury, fil conducteur, concepts à maîtriser avec leurs pages, plan minuté, exemple vérifié, pièges, sources), les questions probables du jury avec leurs réponses (`oral/questions.json`) et un diaporama.
- **Le diaporama** s'écrit en Markdown (`oral/diaporama.md` : une diapositive par titre, 3 à 5 points, notes de l'orateur, durée), il est relu, puis **généré** en PowerPoint (`oral/diaporama.pptx`) et contrôlé : mêmes titres, points, notes et figures, dans l'ordre (`./pdf fidelite`). Pour le changer, on change le `.md` et on régénère (`/revision:oral-prep diaporama`) ; on ne retouche jamais le `.pptx`.
- `/revision:oral` simule le jury : tu présentes diapositive par diapositive (« Diapo N », puis `fin`), il chronomètre sans commenter, pose ses questions (dont une ou deux tirées de ce que tu as dit), relance une fois, puis te fait un retour sur le fond, la forme, le temps par diapositive et chaque critère des consignes. `/revision:oral questions` : les questions seules.
- Le temps de parole est **estimé** à 130 mots par minute à partir de ton texte (`./suivi oral temps`) : à l'oral réel, garde une marge.
- Tes réponses aux questions du jury entrent dans la répétition espacée, comme les autres.
