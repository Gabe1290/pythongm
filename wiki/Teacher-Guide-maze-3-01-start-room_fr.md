# Labyrinthe 3 — Leçon 1 : La salle de départ — Guide de l'enseignant·e

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Teacher-Guide-maze-3-01-start-room_fr.pdf) · [ODT](downloads/Teacher-Guide-maze-3-01-start-room_fr.odt) · [Projets de référence (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Première leçon du cours *Labyrinthe 3, niveau par niveau*, construit sur l'exemple fourni **Labyrinthe — Niveau 3** (onglet d'accueil, **Essayer un exemple de jeu**). Les élèves étudient le jeu terminé au lieu de le construire. Prérequis : savoir ouvrir un projet, le lancer avec **F5**, ouvrir un objet et une salle (le tutoriel 1 suffit).

## Vue d'ensemble

Avant de jouer le moindre niveau, un jeu doit être préparé. Cette leçon ne regarde que la salle de départ : un objet **contrôleur** invisible dont l'événement **Création** règle le score, les vies, le titre de la fenêtre et la musique, un événement **Clavier (maintenu) Espace** qui passe au niveau 1, et un écran titre fait de **deux couches d'arrière-plan**, sans aucune action de dessin.

> **Info:** Les élèves ne modifient pas encore le jeu lui-même. Ce qu'il faut retenir, c'est *où* un jeu place ses valeurs de départ, et qu'une image peut faire le travail de nombreuses actions de dessin.

## Durée suggérée (45 minutes)

| Moment | Durée | Ce qui se passe |
|---|---|---|
| Jouer | 5 min | Partie 1 : jouer au niveau 1, remarquer la barre de titre |
| Écran titre | 10 min | Partie 2, étapes 3 à 5 : les deux couches d'arrière-plan |
| Le contrôleur | 15 min | Partie 2, étapes 6 à 10 : objet invisible, Création, Espace, Redémarrer le jeu |
| Modifier | 10 min | Partie 3 : cinq vies, déplacer le titre, cacher les briques |
| Feuille d'exercices | 5 min | Parties A et B en classe, C à la maison |


Pour une séance plus courte, montrez les couches d'arrière-plan au projecteur et laissez les élèves faire seulement les étapes 6 à 11.

## Déroulé étape par étape et difficultés fréquentes

**L'écran titre.** La fenêtre **Couches d'arrière-plan** (**Arrière-plans : > Configurer...** dans les propriétés de la salle) a huit emplacements. Arrière-plan 0 est `background_tiles` (32×32) avec **Tuile H** et **Tuile V** ; Arrière-plan 1 est `background_start` (480×480) en (0, 0). L'image du titre est transparente à environ 82 %, c'est pourquoi on voit les briques entre les lettres. Confusion fréquente : les élèves cherchent le titre dans la liste des objets de la salle ou dans un événement Dessin. Il n'y en a pas.

**Le contrôleur invisible.** `controller_start` n'a pas de sprite et **Visible** est décoché. Les élèves pensent souvent qu'un objet invisible ne fait rien. Dites-le clairement : la visibilité ne concerne que le dessin ; les événements s'exécutent quand même.

**L'événement Création.** Quatre actions, dans cet ordre : *Définir le score* 0, *Définir le titre de la fenêtre* (afficher le score et les vies), *Définir les vies* 3, *Jouer une musique* `sound_background` avec **En boucle**. La barre de titre affiche alors `Score: 0 | Lives: 3`. Demandez pourquoi `controller_main` (présent à chaque niveau) n'a pas d'événement Création : une Création à cet endroit remettrait le score à zéro à chaque nouveau niveau.

**Espace.** L'événement est **Clavier (maintenu)**, qui se déclenche à chaque étape tant que la touche est enfoncée ; *Salle suivante* s'exécute à la première et la salle de départ disparaît, donc maintenir Espace ne pose pas de problème. *Redémarrer le jeu* (utilisé quand il n'y a plus de vies et après le niveau 5) revient à la première salle, donc l'événement Création s'exécute à nouveau : score 0, vies 3, et la musique repart du début.

> **Astuce:** **Projets de référence.** Les téléchargements du cours contiennent une copie de l'exemple par modification, déjà faite, pour les élèves qui se perdent.

## Vocabulaire introduit

| Terme | Ce que ça veut dire ici |
|---|---|
| Contrôleur | Un objet invisible qui exécute des actions pour le jeu |
| Événement Création | S'exécute une fois, quand l'objet apparaît |
| Variable du jeu | Le score et les vies, partagés par tout le jeu |
| Couche d'arrière-plan | Une des huit images d'une salle ; la couche 0 est dessinée d'abord |
| Transparent | Sans couleur ; on voit les couches en dessous |


## Questions de discussion

- Pourquoi mettre les valeurs de départ dans une salle qui n'est montrée qu'une fois par partie ?
- Que pourrait encore montrer un écran titre sans aucun code ? (Les règles, les crédits, une image du héros.)
- Quelle différence entre le titre de la fenêtre et un texte dessiné dans le jeu ?
- Quand voudrait-on qu'un contrôleur soit visible ?

## Différenciation

- **Soutien :** faites travailler les élèves en binômes ; donnez-leur l'image de l'écran titre avec les deux couches annotées.
- **Approfondissement :** une deuxième salle de départ avec les règles (Défis : *Invente*) ; une image de titre personnelle.

## Corrigé de la feuille d'exercices

**Partie A :** 1-C, 2-B, 3-D, 4-A.

**Partie B :** 1. *Définir les vies* dans l'événement Création de `controller_start`. 2. Arrière-plan 0 de `room_start`, avec **Tuile H** et **Tuile V** cochées. 3. L'événement **Clavier (maintenu) Espace** de `controller_start`, avec *Salle suivante*. 4. *Jouer une musique* dans l'événement Création de `controller_start`. 5. *Définir le titre de la fenêtre* dans le même événement Création.

**Partie C :**

1. La visibilité décide seulement si l'objet est dessiné. Un objet invisible est quand même dans la salle, donc ses événements (Création, Clavier) s'exécutent.
2. La salle de départ : *Redémarrer le jeu* revient à la première salle, `room_start`. Son `controller_start` est créé à nouveau, donc l'événement Création remet le score à 0 et les vies à 3.
3. Seulement les briques : elles ne sont pas transparentes et couvrent toute la salle, donc une couche de briques dessinée par-dessus cacherait complètement le titre.

**Parties D et E :** réalisation et bilan. Dans la dernière case de la partie D, la couleur est gris clair, la **Couleur d'arrière-plan :** de la salle (#c0c0c0).

## Grille d'évaluation : La salle de départ

| Niveau | Ce que l'élève sait montrer |
|---|---|
| 4 - Complet | Explique les quatre actions de Création et pourquoi elles sont dans la salle de départ ; trouve les deux couches et explique la transparence ; a fait les trois modifications |
| 3 - Fonctionnel | Trouve l'événement Création et les couches ; a fait deux modifications |
| 2 - En partie | Trouve le contrôleur et ses événements mais ne sait pas dire pourquoi les valeurs y sont réglées |
| 1 - Commencé | A joué et ouvert `room_start` |


## Liste de vérification de fin de séance

- [ ] Chaque élève a une copie enregistrée du projet
- [ ] Chaque élève a changé les vies et vu le résultat
- [ ] Notez qui n'a pas su expliquer l'événement Création, pour la leçon 3
