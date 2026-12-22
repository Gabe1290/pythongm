# Labyrinthe 3 avec Blockly

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

---

Un cours construit sur l'exemple fourni **Labyrinthe — Niveau 3** (onglet d'accueil, **Essayer un exemple de jeu**), lu et modifié dans l'onglet **🧩 Blockly** de l'éditeur d'objets : un chat ramasse des bonbons et rejoint le drapeau à travers cinq niveaux de plus en plus difficiles. Les événements et les actions y apparaissent sous forme de blocs de couleur, et chaque fiche montre les blocs dont elle parle. Il reprend les sept leçons de [Labyrinthe 3, niveau par niveau](Course-maze-3_fr), qui utilise la liste des événements ; l'enseignant·e choisit l'un des deux.

Les élèves ne reconstruisent pas le jeu. Ils ouvrent le projet terminé, étudient les blocs que chaque niveau introduit, répondent à des questions, puis modifient quelque chose dans les blocs et testent le résultat.

## Déroulement du cours

1. Ouvrir l'exemple et jouer d'abord le niveau de la leçon.
2. Avec la fiche élève, trouver chaque nouvel objet, ouvrir son onglet **🧩 Blockly** et lire ses blocs : un bloc d'événement (**Quand créé**, **Quand collision avec**…) avec, dedans, les blocs qu'il exécute.
3. Répondre à la feuille d'exercices ; les réponses sont dans le guide de l'enseignant·e et le corrigé.
4. Faire la modification proposée par la leçon dans les blocs (cliquer sur une valeur et taper, changer une liste déroulante, faire glisser un bloc dedans ou dehors) et la tester avec **F5**.

## Leçons

| Leçon | Niveau | Nouvelles notions |
|---|---|---|
| 1 | Salle de départ | l'onglet Blockly et sa boîte à outils, **Quand créé**, variables du jeu (score, vies), musique en boucle, arrière-plans comme écran titre |
| 2 | Niveau 1, première partie | événements clavier, déplacement sur une grille, murs, objets parents (héritage) |
| 3 | Niveau 1, deuxième partie | **Quand détruit** et score, un bloc **Si… alors… sinon** à deux bouches, l'objet contrôleur, dessiner le score et les vies |
| 4 | Niveau 2 | portes : **À chaque étape**, compter des instances, **Début de Bloc** et **Fin de Bloc**, un objet qui se détruit lui-même |
| 5 | Niveau 3 | monstres : directions au hasard, demi-tour, essayer plusieurs directions à la suite, un seul bloc de collision pour trois monstres grâce à un parent |
| 6 | Niveau 4 | déclencheurs et bombes : changer d'autres objets, explosions, **Fin de l'animation** |
| 7 | Niveau 5 | pousser des rochers dans des trous : `other`, positions relatives, deux objets qui se détruisent |


## Pour l'enseignant·e

Sept séances de 45 à 50 minutes, dans l'ordre : chaque leçon reprend des notions des précédentes (les parents de la leçon 2, « un bloc question contrôle le bloc qui est sous lui » de la leçon 4, les blocs de texte qui contiennent une expression de la leçon 5). Chaque leçon a une fiche élève, une feuille d'exercices, un corrigé et un guide de l'enseignant·e avec une durée suggérée, les erreurs fréquentes et une grille d'évaluation à quatre niveaux. Chaque page peut être téléchargée en fichier ODT modifiable.

Les noms des blocs dans les fiches sont ceux que montre l'onglet Blockly, en anglais et en français ; un test les lit dans la vraie page. L'exemple apporte son propre jeu de blocs : tous les blocs du cours sont donc dans la boîte à outils, quelle que soit l'édition de l'IDE (vérifié dans l'édition par défaut de l'IDE). Les élèves modifient l'exemple à chaque leçon ; chaque fiche leur demande donc d'enregistrer d'abord une copie (**Fichier > Enregistrer le projet sous...**). Tous les comportements décrits dans les fiches ont été vérifiés en faisant tourner le jeu, et chaque modification de blocs demandée a été faite dans la vraie page Blockly, puis exécutée.

**Projets de référence :** [maze_3_course_reference_projects.zip](downloads/solutions/maze_3_course_reference_projects.zip) contient chaque modification déjà faite, pour les élèves qui se perdent. C'est le même zip que pour *Labyrinthe 3, niveau par niveau* : un projet modifié dans les blocs et le même projet modifié dans la liste des événements sont le même jeu. Chaque dossier ne contient que les fichiers qui diffèrent de l'exemple ; le fichier LISEZMOI du zip explique comment les utiliser.

| Leçon | Ce que l'élève montre au niveau le plus haut de la grille |
|---|---|
| 1 | Trouve l'onglet Blockly et la boîte à outils, explique ce que prépare **Quand créé** et comment les deux couches d'arrière-plan font le titre |
| 2 | Explique le déplacement sur la grille avec **Tester l'alignement sur la grille**, et pourquoi les murs arrêtent le chat grâce à leur parent |
| 3 | Explique pourquoi un bonbon rapporte des points dans **Quand détruit**, les deux branches de la question du drapeau, et ce que dessine le contrôleur |
| 4 | Explique le **À chaque étape** de la porte et pourquoi **Début de Bloc** et **Fin de Bloc** comptent |
| 5 | Explique la chaîne de décisions des monstres et remplace trois blocs de collision par un seul grâce à un parent |
| 6 | Explique S'applique à, **Exécuter les événements**, et pourquoi l'explosion s'écarte |
| 7 | Explique `other` dans deux événements, et l'événement du chat qui remplace celui de son parent |


Bon à savoir avant de commencer :

- Blockly déplace un bloc avec tous les blocs qui sont sous lui. Plusieurs leçons montrent comment enlever un seul bloc (clic droit, **Supprimer le bloc**) et comment changer une valeur sans faire glisser (cliquer dessus et taper).
- Certains réglages d'une action n'ont pas de champ sur son bloc. Celui que le cours rencontre est **S'applique à** (leçon 6 : le **Changer d'instance** de la plaque agit sur toutes les bombes) ; le bloc le garde, et les élèves le voient dans l'onglet **📋 Liste des événements**.
- Le niveau 5 a un deuxième drapeau deux cases après le départ, qui termine tout de suite la partie. La leçon 7 prévient les élèves et en fait la première modification.
- Les objets ont une profondeur (leçon 6 : l'explosion est dessinée devant les murs). L'éditeur d'objet la montre dans son champ **Profondeur**, à côté de Parent ; une profondeur plus basse est dessinée devant.

## Leçons publiées

| Leçon | Fiche élève | Feuille d'exercices | Corrigé | Guide de l'enseignant |
|---|---|---|---|---|
| Labyrinthe 3 avec Blockly — Leçon 1 : La salle de départ | [Fiche élève](Student-Handout-maze-3-blockly-01-start-room_fr) | [Feuille d'exercices](Worksheet-maze-3-blockly-01-start-room_fr) | [Corrigé](Answer-Key-maze-3-blockly-01-start-room_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-blockly-01-start-room_fr) |
| Labyrinthe 3 avec Blockly — Leçon 2 : Se déplacer sur une grille, murs et parents | [Fiche élève](Student-Handout-maze-3-blockly-02-level1-grid-walls_fr) | [Feuille d'exercices](Worksheet-maze-3-blockly-02-level1-grid-walls_fr) | [Corrigé](Answer-Key-maze-3-blockly-02-level1-grid-walls_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-blockly-02-level1-grid-walls_fr) |
| Labyrinthe 3 avec Blockly — Leçon 3 : Score, arrivée et contrôleur du jeu | [Fiche élève](Student-Handout-maze-3-blockly-03-level1-score-goal_fr) | [Feuille d'exercices](Worksheet-maze-3-blockly-03-level1-score-goal_fr) | [Corrigé](Answer-Key-maze-3-blockly-03-level1-score-goal_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-blockly-03-level1-score-goal_fr) |
| Labyrinthe 3 avec Blockly — Leçon 4 : Des portes qui s'ouvrent toutes seules | [Fiche élève](Student-Handout-maze-3-blockly-04-level2-doors_fr) | [Feuille d'exercices](Worksheet-maze-3-blockly-04-level2-doors_fr) | [Corrigé](Answer-Key-maze-3-blockly-04-level2-doors_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-blockly-04-level2-doors_fr) |
| Labyrinthe 3 avec Blockly — Leçon 5 : Les monstres | [Fiche élève](Student-Handout-maze-3-blockly-05-level3-monsters_fr) | [Feuille d'exercices](Worksheet-maze-3-blockly-05-level3-monsters_fr) | [Corrigé](Answer-Key-maze-3-blockly-05-level3-monsters_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-blockly-05-level3-monsters_fr) |
| Labyrinthe 3 avec Blockly — Leçon 6 : Les plaques et les bombes | [Fiche élève](Student-Handout-maze-3-blockly-06-level4-bombs_fr) | [Feuille d'exercices](Worksheet-maze-3-blockly-06-level4-bombs_fr) | [Corrigé](Answer-Key-maze-3-blockly-06-level4-bombs_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-blockly-06-level4-bombs_fr) |
| Labyrinthe 3 avec Blockly — Leçon 7 : Pousser des rochers dans des trous | [Fiche élève](Student-Handout-maze-3-blockly-07-level5-blocks_fr) | [Feuille d'exercices](Worksheet-maze-3-blockly-07-level5-blocks_fr) | [Corrigé](Answer-Key-maze-3-blockly-07-level5-blocks_fr) | [Guide de l'enseignant](Teacher-Guide-maze-3-blockly-07-level5-blocks_fr) |
