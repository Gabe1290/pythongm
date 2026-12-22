# Labyrinthe 3, niveau par niveau

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

---

Un cours construit sur l'exemple fourni **Labyrinthe — Niveau 3** (onglet d'accueil, **Essayer un exemple de jeu**) : un chat ramasse des bonbons et rejoint le drapeau à travers cinq niveaux de plus en plus difficiles. Les élèves ne reconstruisent pas le jeu. Ils ouvrent le projet terminé, étudient les objets et les événements que chaque niveau introduit, répondent à des questions, puis modifient ou complètent quelque chose et testent le résultat.

## Déroulement du cours

1. Ouvrir l'exemple et jouer d'abord le niveau de la leçon.
2. Avec la fiche élève, trouver chaque nouvel objet et lire ses événements et ses actions dans l'éditeur d'objets.
3. Répondre à la feuille d'exercices ; les réponses sont dans le guide de l'enseignant et le corrigé.
4. Faire la modification proposée par la leçon et la tester avec **F5**.

## Leçons

| Leçon | Niveau | Nouvelles notions |
|---|---|---|
| 1 | Salle de départ | événement Création, variables du jeu (score, vies), musique en boucle, arrière-plans comme écran titre |
| 2 | Niveau 1, première partie | événements clavier, déplacement sur une grille, murs, objets parents (héritage) |
| 3 | Niveau 1, deuxième partie | événement Destruction et score, Si…Alors…Sinon, l'objet contrôleur, dessiner le score et les vies |
| 4 | Niveau 2 | portes : événement Étape, compter des instances, un objet qui se détruit lui-même |
| 5 | Niveau 3 | monstres : directions au hasard, demi-tour, essayer plusieurs directions à la suite |
| 6 | Niveau 4 | déclencheurs et bombes : changer d'autres objets, explosions, profondeur |
| 7 | Niveau 5 | pousser des rochers dans des trous : `other`, positions relatives, deux objets qui se détruisent |


## Pour l'enseignant·e

Sept séances de 45 à 50 minutes, dans l'ordre : chaque leçon reprend des notions des précédentes (les parents de la leçon 2, « une question contrôle l'action suivante » de la leçon 4). Chaque leçon a une fiche élève, une feuille d'exercices, un corrigé et un guide de l'enseignant·e avec une durée suggérée, les erreurs fréquentes et une grille d'évaluation à quatre niveaux. Chaque page peut être téléchargée en fichier ODT modifiable.

Les élèves modifient l'exemple à chaque leçon ; chaque fiche leur demande donc d'enregistrer d'abord une copie (**Fichier > Enregistrer le projet sous...**). Tous les comportements décrits dans les fiches, y compris les tableaux « Bloqué·e ? », ont été vérifiés en faisant tourner le jeu.

**Projets de référence :** [maze_3_course_reference_projects.zip](downloads/solutions/maze_3_course_reference_projects.zip) contient chaque modification déjà faite, pour les élèves qui se perdent. Chaque dossier ne contient que les fichiers qui diffèrent de l'exemple ; le fichier LISEZMOI du zip explique comment les utiliser.

| Leçon | Ce que l'élève montre au niveau le plus haut de la grille |
|---|---|
| 1 | Explique ce que prépare l'événement Création et comment les deux couches d'arrière-plan font le titre |
| 2 | Explique le déplacement sur la grille avec Tester l'alignement sur la grille, et pourquoi les murs arrêtent le chat grâce à leur parent |
| 3 | Explique pourquoi un bonbon rapporte des points dans son événement Destruction, les deux branches de la question du drapeau, et ce que dessine le contrôleur |
| 4 | Explique l'événement Étape de la porte et pourquoi le bloc compte |
| 5 | Explique la chaîne de décisions des monstres et réunit trois événements de collision en un seul grâce à un parent |
| 6 | Explique S'applique à, Exécuter les événements, et pourquoi l'explosion s'écarte |
| 7 | Explique `other` dans deux événements, et l'événement du chat qui remplace celui de son parent |


Bon à savoir avant de commencer :

- Le niveau 5 a un deuxième drapeau deux cases après le départ, qui termine tout de suite la partie. La leçon 7 prévient les élèves et fait de sa suppression la première modification.
- Les objets ont une profondeur (leçon 6 : l'explosion est dessinée devant les murs). L'éditeur d'objet la montre dans son champ **Profondeur**, à côté de Parent ; une profondeur plus basse est dessinée devant.

## Leçons publiées

| Leçon | Fiche élève | Feuille d'exercices | Corrigé | Guide de l'enseignant |
|---|---|---|---|---|
| Labyrinthe 3 — Leçon 1 : La salle de départ | [Fiche élève](Student-Handout-maze-3-01-start-room_fr) | [Feuille d'exercices](Worksheet-maze-3-01-start-room_fr) | [Corrigé](Answer-Key-maze-3-01-start-room_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-01-start-room_fr) |
| Labyrinthe 3 — Leçon 2 : Se déplacer sur une grille, murs et parents | [Fiche élève](Student-Handout-maze-3-02-level1-grid-walls_fr) | [Feuille d'exercices](Worksheet-maze-3-02-level1-grid-walls_fr) | [Corrigé](Answer-Key-maze-3-02-level1-grid-walls_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-02-level1-grid-walls_fr) |
| Labyrinthe 3 — Leçon 3 : Score, arrivée et contrôleur du jeu | [Fiche élève](Student-Handout-maze-3-03-level1-score-goal_fr) | [Feuille d'exercices](Worksheet-maze-3-03-level1-score-goal_fr) | [Corrigé](Answer-Key-maze-3-03-level1-score-goal_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-03-level1-score-goal_fr) |
| Labyrinthe 3 — Leçon 4 : Des portes qui s'ouvrent toutes seules | [Fiche élève](Student-Handout-maze-3-04-level2-doors_fr) | [Feuille d'exercices](Worksheet-maze-3-04-level2-doors_fr) | [Corrigé](Answer-Key-maze-3-04-level2-doors_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-04-level2-doors_fr) |
| Labyrinthe 3 — Leçon 5 : Les monstres | [Fiche élève](Student-Handout-maze-3-05-level3-monsters_fr) | [Feuille d'exercices](Worksheet-maze-3-05-level3-monsters_fr) | [Corrigé](Answer-Key-maze-3-05-level3-monsters_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-05-level3-monsters_fr) |
| Labyrinthe 3 — Leçon 6 : Les plaques et les bombes | [Fiche élève](Student-Handout-maze-3-06-level4-bombs_fr) | [Feuille d'exercices](Worksheet-maze-3-06-level4-bombs_fr) | [Corrigé](Answer-Key-maze-3-06-level4-bombs_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-06-level4-bombs_fr) |
| Labyrinthe 3 — Leçon 7 : Pousser des rochers dans des trous | [Fiche élève](Student-Handout-maze-3-07-level5-blocks_fr) | [Feuille d'exercices](Worksheet-maze-3-07-level5-blocks_fr) | [Corrigé](Answer-Key-maze-3-07-level5-blocks_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-07-level5-blocks_fr) |
