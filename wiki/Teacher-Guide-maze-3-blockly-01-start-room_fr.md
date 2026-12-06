# Labyrinthe 3 avec Blockly — Leçon 1 : La salle de départ — Guide de l'enseignant·e

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Teacher-Guide-maze-3-blockly-01-start-room_fr.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-01-start-room_fr.odt) · [Projets de référence (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Première leçon du cours *Labyrinthe 3 avec Blockly*, construit sur l'exemple fourni **Labyrinthe — Niveau 3** (onglet d'accueil, **Essayer un exemple de jeu**). Les élèves étudient le jeu terminé au lieu de le construire, en lisant et en modifiant ses objets sous forme de blocs dans l'onglet **Blockly** de l'éditeur d'objets. Prérequis : savoir ouvrir un projet, le lancer avec **F5**, ouvrir un objet et une salle (le tutoriel 1 suffit). La même leçon, avec la liste des événements au lieu des blocs, est la leçon 1 de *Labyrinthe 3, niveau par niveau*.

## Vue d'ensemble

Avant de jouer le moindre niveau, un jeu doit être préparé. Cette leçon ne regarde que la salle de départ : un objet **contrôleur** invisible dont le bloc **Quand créé** règle le score, les vies, le titre de la fenêtre et la musique, un bloc **Clavier: Espace (maintenue)** qui passe au niveau 1, et un écran titre fait de **deux couches d'arrière-plan**, sans aucun bloc de dessin. C'est aussi le premier regard des élèves sur l'onglet Blockly : la boîte à outils, les blocs d'événement, et les blocs qu'ils contiennent, exécutés de haut en bas.

> **Info:** Les élèves ne modifient pas encore le jeu lui-même. Ce qu'il faut retenir, c'est comment lire les blocs d'un objet, *où* un jeu place ses valeurs de départ, et qu'une image peut faire le travail de nombreux blocs de dessin.

## Durée suggérée (45 minutes)

| Moment | Durée | Ce qui se passe |
|---|---|---|
| Jouer | 5 min | Partie 1 : jouer au niveau 1, remarquer la barre de titre |
| Écran titre | 10 min | Partie 2, étapes 3 à 5 : les deux couches d'arrière-plan |
| L'onglet Blockly | 5 min | Partie 2, étape 7 : boîte à outils, blocs d'événement, la liste des événements montre la même chose |
| Le contrôleur | 10 min | Partie 2, étapes 6 et 8 à 11 : objet invisible, Quand créé, Espace, Redémarrer le Jeu |
| Modifier | 10 min | Partie 3 : cinq vies dans un bloc, déplacer le titre, cacher les briques |
| Feuille d'exercices | 5 min | Parties A et B en classe, C à la maison |


Pour une séance plus courte, montrez les couches d'arrière-plan au projecteur et laissez les élèves faire seulement les étapes 6 à 12.

## Déroulé étape par étape et difficultés fréquentes

**L'écran titre.** La fenêtre **Couches d'arrière-plan** (**Arrière-plans : > Configurer...** dans les propriétés de la salle) a huit emplacements. Arrière-plan 0 est `background_tiles` (32×32) avec **Tuile H** et **Tuile V** ; Arrière-plan 1 est `background_start` (480×480) en (0, 0). L'image du titre est transparente à environ 82 %, c'est pourquoi on voit les briques entre les lettres. Confusion fréquente : les élèves cherchent le titre dans la liste des objets de la salle ou dans un bloc de dessin. Il n'y en a pas.

**L'onglet Blockly.** L'éditeur s'ouvre sur l'onglet **📋 Liste des événements** ; les élèves cliquent sur **🧩 Blockly** au milieu de l'éditeur (la capture de la fiche l'entoure). La page met quelques secondes à se charger la première fois. Les deux onglets montrent les mêmes événements : une valeur changée dans un bloc apparaît dans la liste des événements un instant plus tard, et inversement. La boîte à outils ne sert que pour ajouter des blocs, ce que ce cours demande rarement.

**Le contrôleur invisible.** `controller_start` n'a pas de sprite et **Visible** est décoché. Les élèves pensent souvent qu'un objet invisible ne fait rien. Dites-le clairement : la visibilité ne concerne que le dessin ; les blocs d'événement s'exécutent quand même.

**Quand créé.** Quatre blocs, dans cet ordre : **Définir score à** 0, **Définir le Titre de Fenêtre** (**Afficher le score:** et **Afficher les vies:** cochés), **Définir vies à** 3, **Jouer une musique** `sound_background` avec **En boucle:** coché. La barre de titre affiche alors `Score: 0 | Lives: 3`. Demandez pourquoi `controller_main` (présent à chaque niveau) n'a pas de bloc **Quand créé** : un tel bloc remettrait le score à zéro à chaque nouveau niveau.

**Espace.** Le bloc est **Clavier: Espace (maintenue)**, qui se déclenche à chaque étape tant que la touche est enfoncée ; **Aller au niveau suivant** s'exécute à la première et la salle de départ disparaît, donc maintenir Espace ne pose pas de problème. **Redémarrer le Jeu** (utilisé quand il n'y a plus de vies et après le niveau 5, dans `controller_main`) revient à la première salle, donc **Quand créé** s'exécute à nouveau : score 0, vies 3, et la musique repart du début.

**Changer un nombre.** Cliquer sur le nombre dans le bloc, taper, appuyer sur **Entrée**. L'erreur classique : un élève fait glisser tout le bloc **Définir vies à** au lieu de cliquer sur son nombre, et le lâche à côté de **Quand créé**. Un bloc hors de tout bloc d'événement n'appartient à aucun événement : le jeu garde ses 3 vies par défaut (vérifié dans le moteur). Le remettre dans la bouche, sous **Définir le Titre de Fenêtre**, règle le problème.

> **Astuce:** **Projets de référence.** Les téléchargements du cours contiennent une copie de l'exemple par modification, déjà faite, pour les élèves qui se perdent. Ce sont les mêmes que pour *Labyrinthe 3, niveau par niveau* : une modification faite avec des blocs est enregistrée exactement comme une modification faite dans la liste des événements.

## Vocabulaire introduit

| Terme | Ce que ça veut dire ici |
|---|---|
| Contrôleur | Un objet invisible qui exécute des actions pour le jeu |
| Bloc d'événement | Un bloc avec une bouche, comme **Quand créé** : quand ses blocs s'exécutent |
| Boîte à outils | Les catégories de blocs, à gauche de l'onglet Blockly |
| Variable du jeu | Le score et les vies, partagés par tout le jeu |
| Couche d'arrière-plan | Une des huit images d'une salle ; la couche 0 est dessinée d'abord |
| Transparent | Sans couleur ; on voit les couches en dessous |


## Questions de discussion

- Pourquoi mettre les valeurs de départ dans une salle qui n'est montrée qu'une fois par partie ?
- Que pourrait encore montrer un écran titre sans aucun bloc ? (Les règles, les crédits, une image du héros.)
- Quelle différence entre le titre de la fenêtre et un texte dessiné dans le jeu ?
- La liste des événements et l'onglet Blockly montrent la même chose. Quand l'un est-il plus facile à lire que l'autre ?

## Différenciation

- **Soutien :** faites travailler les élèves en binômes ; donnez-leur l'image imprimée des blocs de **Quand créé** et laissez-les entourer chaque nombre qu'ils pourraient changer.
- **Approfondissement :** une deuxième salle de départ avec les règles (Défis : *Invente*) ; une image de titre personnelle.

## Corrigé de la feuille d'exercices

**Partie A :** 1-C, 2-B, 3-E, 4-D, 5-A.

**Partie B :** 1. **Définir vies à** 3, dans **Quand créé** de `controller_start`. 2. Arrière-plan 0 de `room_start`, avec **Tuile H** et **Tuile V** cochées. 3. **Aller au niveau suivant**, dans **Clavier: Espace (maintenue)** de `controller_start`. 4. **Jouer une musique**, dans **Quand créé** de `controller_start`. 5. **Définir le Titre de Fenêtre**, dans le même **Quand créé**.

**Partie C :**

1. La visibilité décide seulement si l'objet est dessiné. Un objet invisible est quand même dans la salle, donc ses blocs d'événement (**Quand créé**, **Clavier**) s'exécutent.
2. La salle de départ : **Redémarrer le Jeu** revient à la première salle, `room_start`. Son `controller_start` est créé à nouveau, donc **Quand créé** remet le score à 0 et les vies à 3.
3. Non : les deux blocs règlent deux valeurs différentes et rien ne se passe entre les deux ; le jeu n'est dessiné qu'une fois **Quand créé** terminé. L'ordre compte quand un bloc utilise ce qu'un autre a fait.

**Parties D et E :** réalisation et bilan. Dans la dernière case de la partie D, la couleur est gris clair, la **Couleur d'arrière-plan :** de la salle (#c0c0c0).

## Grille d'évaluation : La salle de départ

| Niveau | Ce que l'élève sait montrer |
|---|---|
| 4 - Complet | Explique les quatre blocs de **Quand créé** et pourquoi ils sont dans la salle de départ ; trouve les deux couches et explique la transparence ; a fait les trois modifications |
| 3 - Fonctionnel | Trouve **Quand créé** dans l'onglet Blockly et les couches ; a fait deux modifications |
| 2 - En partie | Ouvre l'onglet Blockly et trouve les blocs du contrôleur mais ne sait pas dire pourquoi les valeurs y sont réglées |
| 1 - Commencé | A joué et ouvert `room_start` |


## Liste de vérification de fin de séance

- [ ] Chaque élève a une copie enregistrée du projet
- [ ] Chaque élève a changé les vies dans un bloc et vu le résultat
- [ ] Notez qui n'a pas su expliquer **Quand créé**, pour la leçon 3
