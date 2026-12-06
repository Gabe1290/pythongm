# Labyrinthe 3 avec Blockly — Leçon 1 : La salle de départ

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-blockly-01-start-room_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-01-start-room_fr.odt)

---

## Comment utiliser cette fiche

Ce cours étudie un jeu terminé, **Labyrinthe — Niveau 3**. Ouvre-le depuis l'onglet d'accueil (**Essayer un exemple de jeu**). Tu ne construis rien à partir de zéro : tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Tu lis et tu modifies les objets avec des **blocs**, dans l'onglet **Blockly** de l'éditeur d'objets. Coche chaque case quand c'est fait. Chaque partie se termine par une ligne **Tu dois savoir** : si tu ne peux pas encore le dire avec tes mots, relis la partie ou regarde **Bloqué·e ?**.

## Ce que tu vas apprendre

Comment lire les blocs d'un objet, et comment un jeu se prépare avant le premier niveau : où le score et les vies reçoivent leur valeur de départ, où la musique commence, et comment faire un écran titre sans un seul bloc de dessin.

![L'écran de départ de Labyrinthe 3](images/handouts/maze_3_blockly_01_start_room/start_screen.png)

## Partie 1 : Joue

- [ ] **1.** Appuie sur **F5**. Lis l'écran titre, puis appuie sur **Espace**. Joue au niveau 1 pendant une minute, puis ferme la fenêtre du jeu.
- [ ] **2.** Regarde la **barre de titre** de la fenêtre du jeu pendant que tu joues : elle affiche `Score: 0 | Lives: 3`. Rien dans le jeu ne dessine ce texte ; c'est la fenêtre qui l'affiche pour toi.

## Partie 2 : Explore

### L'écran titre n'est qu'un arrière-plan

- [ ] **3.** Dans l'arborescence des ressources, ouvre **Salles > room_start**. La salle mesure 480×480 et ne contient qu'un seul objet, `controller_start`, dans son coin en haut à gauche.
- [ ] **4.** Dans les propriétés de la salle, à côté de **Arrière-plans :**, clique sur **Configurer...**. La fenêtre **Couches d'arrière-plan** liste huit couches. Regarde **Arrière-plan 0** : elle montre `background_tiles`, une petite brique de 32×32, avec **Tuile H** et **Tuile V** cochées, donc elle se répète sur toute la salle.
- [ ] **5.** Puis **Arrière-plan 1** : `background_start`, pas en mosaïque, en X 0 et Y 0. Ouvre cette image depuis **Arrière-plans** dans l'arborescence : c'est le texte du titre, et tout ce qui entoure les lettres est **transparent**. C'est pour cela qu'on voit les briques de la couche 0 au travers.

Tout l'écran titre, ce sont deux images posées l'une sur l'autre. Aucun objet ne dessine le texte et aucun bloc ne s'exécute pour l'afficher. Un arrière-plan est la façon la plus simple de mettre du texte fixe ou un décor dans une salle : tu le dessines une fois dans une image et la salle l'affiche.

> **Réussi:** **Tu dois savoir :** la couche 0 est dessinée d'abord, la couche 1 par-dessus ; une partie transparente d'une image laisse voir les couches en dessous.

### Un objet qu'on ne voit jamais

- [ ] **6.** Ouvre l'objet `controller_start`. Il n'a **pas de sprite** et **Visible** n'est pas coché. Personne ne le voit dans le jeu, pourtant il est dans la salle et il fonctionne : ses événements s'exécutent quand même.

Un objet de ce genre s'appelle un **contrôleur**. Son rôle est d'exécuter des actions au bon moment, pas d'être regardé.

### L'onglet Blockly

- [ ] **7.** Au milieu de l'éditeur d'objets, clique sur l'onglet **🧩 Blockly** (entouré en rouge ci-dessous). À gauche se trouve la **boîte à outils** : Événements, Mouvement, Apparence, Son, Contrôle… chaque catégorie contient des blocs que tu pourrais ajouter. À droite, les blocs de l'objet lui-même.

![L'éditeur d'objets avec l'onglet Blockly ouvert](images/handouts/maze_3_blockly_01_start_room/editor_blockly_fr.png)

Chaque bloc jaune avec une « bouche », comme **Quand créé**, est un **bloc d'événement** : il dit *quand* quelque chose se passe. Les blocs placés dans sa bouche sont les **actions** : ils s'exécutent l'un après l'autre, de haut en bas, chaque fois que l'événement se produit. L'onglet **📋 Liste des événements** montre exactement les mêmes événements et les mêmes actions sous forme de liste ; une modification faite dans un onglet se voit dans l'autre.

> **Réussi:** **Tu dois savoir :** un bloc d'événement dit quand ; les blocs à l'intérieur disent quoi faire, de haut en bas.

### Quand créé : préparer le jeu

![Les blocs de Quand créé](images/handouts/maze_3_blockly_01_start_room/blocks_controller_start__create_fr.png)

- [ ] **8.** Regarde le bloc **Quand créé**. Il s'exécute **une seule fois**, quand l'objet apparaît, c'est-à-dire ici au début du jeu. Lis ses quatre blocs dans l'ordre :
  1. **Définir score à** 0 : le jeu commence sans points.
  2. **Définir le Titre de Fenêtre**, avec **Afficher le score:** et **Afficher les vies:** cochés : afficher le score et les vies dans la barre de titre (c'est le texte que tu as vu à l'étape 2).
  3. **Définir vies à** 3 : tu as trois chats.
  4. **Jouer une musique** `sound_background`, avec **En boucle:** coché : la musique démarre et recommence chaque fois qu'elle se termine.
- [ ] **9.** Pourquoi ici ? Le score, les vies et la musique doivent être réglés **une fois par partie**, avant le niveau 1. La salle de départ est visitée une fois au début de chaque partie, son contrôleur est donc le bon endroit. Les niveaux ont leur propre contrôleur, `controller_main` ; il n'a pas de bloc **Quand créé**, sinon il remettrait ton score à zéro à chaque nouveau niveau.

> **Réussi:** **Tu dois savoir :** **Quand créé** s'exécute une fois, quand son objet apparaît ; c'est dans la salle de départ qu'on règle les valeurs de départ du jeu.

### Espace : quitter la salle de départ

![Les blocs de la touche Espace](images/handouts/maze_3_blockly_01_start_room/blocks_controller_start__keyboard__space_fr.png)

- [ ] **10.** Regarde le bloc **Clavier: Espace (maintenue)**. Il contient un seul bloc, **Aller au niveau suivant**. Les salles se jouent dans l'ordre de l'arborescence des ressources, donc la salle qui suit `room_start` est `room1`.
- [ ] **11.** Quand tu perds toutes tes vies, ou que tu termines le niveau 5, le jeu utilise un bloc **Redémarrer le Jeu** (tu le verras à la leçon 3). Cela revient à la première salle, `room_start` : son contrôleur est créé à nouveau, donc **Quand créé** s'exécute à nouveau, le score revient à 0 et les vies à 3.

> **Réussi:** **Tu dois savoir :** **Aller au niveau suivant** suit l'ordre des salles ; **Redémarrer le Jeu** repart de la première salle, donc **Quand créé** s'exécute à nouveau.

## Partie 3 : Modifie

Fais une copie du projet avant de le modifier (**Fichier > Enregistrer le projet sous...**), puis fais chaque modification et teste-la avec **F5**.

- [ ] **12.** Dans le bloc **Définir vies à**, clique sur le nombre **3**, tape **5** et appuie sur **Entrée**. Appuie sur F5 puis sur Espace : le niveau 1 montre cinq chats en bas. Regarde l'onglet **📋 Liste des événements** : l'événement Création donne maintenant 5 vies, lui aussi.
- [ ] **13.** Dans les **Couches d'arrière-plan** de la salle, place **Arrière-plan 1** en X 32 et Y 32. Appuie sur F5 : le titre se déplace, les briques restent.
- [ ] **14.** Décoche **Visible** sur **Arrière-plan 0**. Appuie sur F5 : de quelle couleur est le fond derrière le titre maintenant, et d'où vient-elle ? (Regarde la **Couleur d'arrière-plan :** de la salle.)

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| Le jeu commence au niveau 1, sans le titre | `room_start` n'est pas la première salle dans l'arborescence | Remets `room_start` en haut de **Salles** |
| Espace ne fait rien | La fenêtre du jeu n'a pas le clavier | Clique une fois dans la fenêtre du jeu |
| Pas de musique | Le son de l'ordinateur est coupé, ou le volume de **Jouer une musique** est à 0 | Vérifie le son ; regarde **Volume:** dans **Jouer une musique** |
| Tu as tapé 5, mais le jeu a toujours 3 vies | **Définir vies à** a été sorti de **Quand créé** : un bloc posé hors d'un bloc d'événement n'appartient à aucun événement et ne s'exécute jamais | Remets-le dans **Quand créé**, sous **Définir le Titre de Fenêtre** |
| Changer les vies ne change rien | Tu as modifié **Définir vies à** dans un autre objet | Modifie-le dans `controller_start`, dans **Quand créé** |
| L'onglet Blockly est vide | La page est encore en train de se charger | Attends quelques secondes, ou clique sur un autre onglet puis reviens |
| Le titre a disparu | **Visible** a été décoché sur Arrière-plan 1 | Coche-le à nouveau |


## Défis

- **Essaie ça (5 minutes) :** commence le jeu avec un score de 100 et vérifie-le dans la barre de titre.
- **Va plus loin :** dessine ta propre image de titre (un nouvel arrière-plan, surtout transparent) et choisis-la pour Arrière-plan 1.
- **Invente :** ajoute une deuxième salle de départ qui explique les règles du jeu, entre `room_start` et `room1`.

## Vocabulaire

| Terme | Ce que ça veut dire |
|---|---|
| Contrôleur | Un objet invisible qui exécute des actions pour le jeu |
| Bloc d'événement | Un bloc avec une bouche qui dit quand ses blocs s'exécutent, comme **Quand créé** |
| Boîte à outils | La liste des catégories de blocs, à gauche de l'onglet Blockly |
| Variable du jeu | Une valeur partagée par tout le jeu, comme le score et les vies |
| Couche d'arrière-plan | Une des huit images d'une salle, derrière (ou devant) les objets |
| Transparent | Une partie d'image sans couleur, à travers laquelle on voit ce qui est derrière |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Pourquoi `controller_start` n'a-t-il pas besoin de sprite ?
2. Qu'est-ce qui n'irait pas si **Définir score à** 0 se trouvait dans **Quand créé** d'un objet présent à chaque niveau ?
3. Un bloc est posé tout seul sur l'espace de travail, hors de tout bloc d'événement. Quand s'exécute-t-il ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

