# Labyrinthe 3 — Leçon 1 : La salle de départ

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-01-start-room_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-01-start-room_fr.odt)

---

## Comment utiliser cette fiche

Ce cours étudie un jeu terminé, **Labyrinthe — Niveau 3**. Ouvre-le depuis l'onglet d'accueil (**Essayer un exemple de jeu**). Tu ne construis rien à partir de zéro : tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Coche chaque case quand c'est fait. Chaque partie se termine par une ligne **Tu dois savoir** : si tu ne peux pas encore le dire avec tes mots, relis la partie ou regarde **Bloqué·e ?**.

## Ce que tu vas apprendre

Comment un jeu se prépare avant le premier niveau : où le score et les vies reçoivent leur valeur de départ, où la musique commence, et comment faire un écran titre sans écrire une seule action de dessin.

![L'écran de départ de Labyrinthe 3](images/handouts/maze_3_01_start_room/start_screen.png)

## Partie 1 : Joue

- [ ] **1.** Appuie sur **F5**. Lis l'écran titre, puis appuie sur **Espace**. Joue au niveau 1 pendant une minute, puis ferme la fenêtre du jeu.
- [ ] **2.** Regarde la **barre de titre** de la fenêtre du jeu pendant que tu joues : elle affiche `Score: 0 | Lives: 3`. Rien dans le jeu ne dessine ce texte ; c'est la fenêtre qui l'affiche pour toi.

## Partie 2 : Explore

### L'écran titre n'est qu'un arrière-plan

- [ ] **3.** Dans l'arborescence des ressources, ouvre **Salles > room_start**. La salle mesure 480×480 et ne contient qu'un seul objet, `controller_start`, dans son coin en haut à gauche.
- [ ] **4.** Dans les propriétés de la salle, à côté de **Arrière-plans :**, clique sur **Configurer...**. La fenêtre **Couches d'arrière-plan** liste huit couches. Regarde **Arrière-plan 0** : elle montre `background_tiles`, une petite brique de 32×32, avec **Tuile H** et **Tuile V** cochées, donc elle se répète sur toute la salle.
- [ ] **5.** Puis **Arrière-plan 1** : `background_start`, pas en mosaïque, en X 0 et Y 0. Ouvre cette image depuis **Arrière-plans** dans l'arborescence : c'est le texte du titre, et tout ce qui entoure les lettres est **transparent**. C'est pour cela qu'on voit les briques de la couche 0 au travers.

Tout l'écran titre, ce sont deux images posées l'une sur l'autre. Aucun objet ne dessine le texte et aucune action ne s'exécute pour l'afficher. Un arrière-plan est la façon la plus simple de mettre du texte fixe ou un décor dans une salle : tu le dessines une fois dans une image et la salle l'affiche.

> **Réussi:** **Tu dois savoir :** la couche 0 est dessinée d'abord, la couche 1 par-dessus ; une partie transparente d'une image laisse voir les couches en dessous.

### Un objet qu'on ne voit jamais

- [ ] **6.** Ouvre l'objet `controller_start`. Il n'a **pas de sprite** et **Visible** n'est pas coché. Personne ne le voit dans le jeu, pourtant il est dans la salle et il fonctionne : ses événements s'exécutent quand même.

Un objet de ce genre s'appelle un **contrôleur**. Son rôle est d'exécuter des actions au bon moment, pas d'être regardé.

### L'événement Création : préparer le jeu

![Les événements de controller_start](images/handouts/maze_3_01_start_room/events_controller_start_fr.png)

- [ ] **7.** Sélectionne l'événement **Création**. Il s'exécute **une seule fois**, quand l'objet apparaît, c'est-à-dire ici au début du jeu. Lis ses quatre actions dans l'ordre :
  1. *Définir le score* à 0 : le jeu commence sans points.
  2. *Définir le titre de la fenêtre* : afficher le score et les vies dans la barre de titre (c'est le texte que tu as vu à l'étape 2).
  3. *Définir les vies* à 3 : tu as trois chats.
  4. *Jouer une musique* `sound_background`, avec **En boucle** coché : la musique démarre et recommence chaque fois qu'elle se termine.
- [ ] **8.** Pourquoi ici ? Le score, les vies et la musique doivent être réglés **une fois par partie**, avant le niveau 1. La salle de départ est visitée une fois au début de chaque partie, son contrôleur est donc le bon endroit. Les niveaux ont leur propre contrôleur, `controller_main` ; il n'a pas d'événement Création, sinon il remettrait ton score à zéro à chaque nouveau niveau.

> **Réussi:** **Tu dois savoir :** l'événement Création s'exécute une fois, quand son objet apparaît ; c'est dans la salle de départ qu'on règle les valeurs de départ du jeu.

### Espace : quitter la salle de départ

- [ ] **9.** Sélectionne l'événement **Clavier (maintenu)**, touche **Espace**. Il a une seule action, *Salle suivante*. Les salles se jouent dans l'ordre de l'arborescence des ressources, donc la salle qui suit `room_start` est `room1`.
- [ ] **10.** Quand tu perds toutes tes vies, ou que tu termines le niveau 5, le jeu utilise *Redémarrer le jeu*. Cela revient à la première salle, `room_start` : son contrôleur est créé à nouveau, le score revient à 0 et les vies à 3.

> **Réussi:** **Tu dois savoir :** *Salle suivante* suit l'ordre des salles ; *Redémarrer le jeu* repart de la première salle, donc l'événement Création s'exécute à nouveau.

## Partie 3 : Modifie

Fais une copie du projet avant de le modifier (**Fichier > Enregistrer le projet sous...**), puis fais chaque modification et teste-la avec **F5**.

- [ ] **11.** Dans l'événement Création, ouvre *Définir les vies* et remplace 3 par **5**. Appuie sur F5 puis sur Espace : le niveau 1 montre cinq chats en bas.
- [ ] **12.** Dans les **Couches d'arrière-plan** de la salle, place **Arrière-plan 1** en X 32 et Y 32. Appuie sur F5 : le titre se déplace, les briques restent.
- [ ] **13.** Décoche **Visible** sur **Arrière-plan 0**. Appuie sur F5 : de quelle couleur est le fond derrière le titre maintenant, et d'où vient-elle ? (Regarde la **Couleur d'arrière-plan :** de la salle.)

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| Le jeu commence au niveau 1, sans le titre | `room_start` n'est pas la première salle dans l'arborescence | Remets `room_start` en haut de **Salles** |
| Espace ne fait rien | La fenêtre du jeu n'a pas le clavier | Clique une fois dans la fenêtre du jeu |
| Pas de musique | Le son de l'ordinateur est coupé, ou le volume de *Jouer une musique* est à 0 | Vérifie le son ; ouvre *Jouer une musique* |
| Changer les vies ne change rien | Tu as modifié *Définir les vies* dans un objet d'un niveau, ou tu n'as pas enregistré | Modifie-le dans l'événement Création de `controller_start` et appuie sur F5 |
| Le titre a disparu | **Visible** a été décoché sur Arrière-plan 1 | Coche-le à nouveau |


## Défis

- **Essaie ça (5 minutes) :** commence le jeu avec un score de 100 et vérifie-le dans la barre de titre.
- **Va plus loin :** dessine ta propre image de titre (un nouvel arrière-plan, surtout transparent) et choisis-la pour Arrière-plan 1.
- **Invente :** ajoute une deuxième salle de départ qui explique les règles du jeu, entre `room_start` et `room1`.

## Vocabulaire

| Terme | Ce que ça veut dire |
|---|---|
| Contrôleur | Un objet invisible qui exécute des actions pour le jeu |
| Événement Création | S'exécute une fois, quand un objet apparaît |
| Variable du jeu | Une valeur partagée par tout le jeu, comme le score et les vies |
| Couche d'arrière-plan | Une des huit images d'une salle, derrière (ou devant) les objets |
| Transparent | Une partie d'image sans couleur, à travers laquelle on voit ce qui est derrière |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Pourquoi `controller_start` n'a-t-il pas besoin de sprite ?
2. Qu'est-ce qui n'irait pas si *Définir le score* à 0 se trouvait dans un objet présent à chaque niveau ?
3. L'écran titre n'a aucune action de dessin. Comment le texte est-il affiché ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

