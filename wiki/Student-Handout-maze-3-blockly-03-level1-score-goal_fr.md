# Labyrinthe 3 avec Blockly — Leçon 3 : Score, arrivée et contrôleur du jeu

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-blockly-03-level1-score-goal_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-03-level1-score-goal_fr.odt)

---

## Comment utiliser cette fiche

Garde **Labyrinthe — Niveau 3** ouvert à côté de cette fiche, avec l'éditeur d'objets sur son onglet **🧩 Blockly**. Tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Coche chaque case quand c'est fait, et vérifie la ligne **Tu dois savoir** à la fin de chaque partie. Si quelque chose ne marche pas, regarde **Bloqué·e ?** avant d'appeler ton enseignant·e.

## Ce que tu vas apprendre

Comment le jeu compte les points, ce qui se passe quand tu atteins le drapeau, et comment un objet invisible dessine le score et les vies en bas de chaque niveau. Tu vas aussi rencontrer la question la plus courante en programmation : **Si… alors… sinon**, un bloc à deux bouches.

![Le niveau 1, avec le score et les vies en bas](images/handouts/maze_3_blockly_03_level1_score_goal/level1_hud.png)

## Partie 1 : Joue

- [ ] **1.** Appuie sur **F5**, puis sur **Espace**. Mange un bonbon : le score en bas augmente de 5. Mange les quatre bonbons du niveau 1, puis atteins le drapeau rouge en haut à gauche : tu passes au niveau 2.
- [ ] **2.** Regarde la bande du bas : `Score:`, puis `Lives:` et trois petits chats. Le niveau mesure 480×512 pixels : un labyrinthe de 480×480 et une bande de 32 pixels en dessous.

## Partie 2 : Explore

### Un bonbon rapporte des points quand il est détruit

![Les blocs de Quand collision avec obj_person (bonbon)](images/handouts/maze_3_blockly_03_level1_score_goal/blocks_obj_diamond__collision_with_obj_person_fr.png)

- [ ] **3.** Ouvre `obj_diamond` (le bonbon) et son onglet Blockly. **Quand collision avec** `obj_person` contient un seul bloc : **Détruire cette instance**. Le bonbon se supprime lui-même quand le chat le touche.

![Les blocs de Quand détruit](images/handouts/maze_3_blockly_03_level1_score_goal/blocks_obj_diamond__destroy_fr.png)

- [ ] **4.** **Quand détruit** s'exécute quand le bonbon est détruit : **Ajouter au score** 5, et **Jouer un son** `sound_diamond`. **Ajouter au score** ajoute 5 au score ; un bloc **Définir score à** (leçon 1) remplacerait le score par 5.

Pourquoi le score est-il dans **Quand détruit** et pas dans la collision ? Parce que **Quand détruit** s'exécute quelle que soit la façon dont le bonbon disparaît. Au niveau 4, l'explosion d'une bombe détruit des bonbons sans que le chat les touche, et ils rapportent quand même des points (leçon 6).

> **Réussi:** **Tu dois savoir :** **Quand détruit** s'exécute quand un objet est détruit, quelle que soit la cause ; **Ajouter au score** ajoute au score, **Définir score à** le remplace.

### Le drapeau : Si… alors… sinon

![Les blocs du drapeau](images/handouts/maze_3_blockly_03_level1_score_goal/blocks_obj_goal__collision_with_obj_person_fr.png)

- [ ] **5.** Ouvre `obj_goal`. **Quand collision avec** `obj_person` joue d'abord un son, puis pose une question : **Si niveau suivant existe**. Ce bloc a deux bouches, **alors** et **sinon**.
- [ ] **6.** La bouche **alors** contient **Aller au niveau suivant** : exécuté quand la réponse est oui, aux niveaux 1 à 4.
- [ ] **7.** La bouche **sinon** contient quatre blocs, exécutés quand la réponse est non, c'est-à-dire au niveau 5, la dernière salle : **Afficher message** (`CONGRATULATIONS#You finished all levels!!!`, où `#` commence une nouvelle ligne), **Ajouter au score** 100, **Afficher le tableau des scores**, et **Redémarrer le Jeu**.

Sans la question, **Aller au niveau suivant** au dernier niveau n'aurait nulle part où aller. La question choisit entre deux suites possibles, et une seule des deux est prise. Contrairement à **Tester l'alignement sur la grille** (leçon 2), cette question garde ses blocs dans ses bouches : on voit d'un coup d'œil ce qu'elle contrôle.

> **Réussi:** **Tu dois savoir :** un bloc **Si… alors… sinon** exécute les blocs d'une bouche ou de l'autre, jamais des deux.

### Le contrôleur de chaque niveau

![Les blocs de Quand dessiner](images/handouts/maze_3_blockly_03_level1_score_goal/blocks_controller_main__draw_fr.png)

- [ ] **8.** Ouvre `controller_main`. Il n'a pas de sprite mais **Visible** est coché : le bloc **Quand dessiner** d'un objet ne s'exécute que s'il est visible. Range-le dans ta tête à côté de `controller_start` de la leçon 1 : celui-là prépare le jeu une fois, celui-ci est dans chaque niveau.
- [ ] **9.** Regarde **Quand dessiner**. Il s'exécute à chaque étape et dessine, dans cet ordre : **Définir la police de dessin** `score_font` ; **Définir la couleur de dessin** `#ffffff` (blanc) ; **Afficher score à x:** 8 **y:** 488 ; **Dessiner texte** `Lives:` en x 128 ; **Afficher vies à x:** 180 **y:** 482 : un petit chat par vie. (Le bloc ne le montre pas, mais les chats sont `sprite_person` dessiné à 70 % de sa taille ; Blockly garde ce réglage.)

![Les blocs de Plus de vies](images/handouts/maze_3_blockly_03_level1_score_goal/blocks_controller_main__no_more_lives_fr.png)

- [ ] **10.** **Autre événement : Plus de vies** s'exécute quand les vies tombent à 0 : **Afficher le tableau des scores**, puis **Redémarrer le Jeu**.
- [ ] **11.** Trois touches t'aident à tester le jeu. **Clavier: R (maintenue)** coûte une vie et redémarre le niveau (**Jouer un son**, **Ajouter aux vies** -1, **Redémarrer le niveau**). **Touche pressée: N** et **Touche pressée: P** passent au niveau suivant et au niveau précédent, chacune à l'intérieur de la question **Si niveau suivant existe** ou **Si niveau précédent existe** (avec **Aller au niveau précédent** pour P). Un bloc **Touche pressée** s'exécute une fois quand la touche s'enfonce, pas à chaque étape.
- [ ] **12.** Appuie sur **P** au niveau 1 : tu reviens à l'écran titre, mais ton score est toujours là. `room_start` est une salle **persistante** : quand tu y reviens, elle n'est pas reconstruite, donc son bloc **Quand créé** ne s'exécute pas à nouveau.

> **Réussi:** **Tu dois savoir :** **Quand dessiner** dessine à chaque étape, et seulement pour un objet visible ; **Plus de vies** s'exécute quand les vies arrivent à 0.

## Partie 3 : Modifie

Enregistre d'abord une copie (**Fichier > Enregistrer le projet sous...**). Teste chaque modification avec **F5**.

- [ ] **13.** Fais valoir chaque bonbon **10** points : dans **Quand détruit** de `obj_diamond`, clique sur le **5** de **Ajouter au score**, tape **10**, appuie sur **Entrée**. Mange deux bonbons : 20.
- [ ] **14.** Dans `controller_main`, enlève la question de **Touche pressée: N** :
  1. Fais glisser **Si niveau suivant existe** hors de **Touche pressée: N**, sur une partie vide de l'espace de travail. **Aller au niveau suivant** vient avec, dans sa bouche **alors**.
  2. Fais glisser **Aller au niveau suivant** hors de la bouche **alors** et lâche-le dans **Touche pressée: N**.
  3. Laisse le **Si niveau suivant existe** vide où il est : un bloc hors de tout bloc d'événement ne fait rien (leçon 1).
  4. Utilise N pour atteindre le niveau 5, puis appuie encore sur N. Rien ne se passe, mais un message en bas de la fenêtre explique pourquoi : `Salle suivante : « room5 » est la dernière salle…`. Remets la question : **Aller au niveau suivant** dans la bouche **alors**, puis **Si niveau suivant existe** dans **Touche pressée: N**.
- [ ] **15.** Dans **Quand dessiner**, clique sur `#ffffff` dans **Définir la couleur de dessin**, tape `#ffff00` (jaune) et appuie sur **Entrée**. Appuie sur F5 : le score et le mot `Lives:` sont jaunes.

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| Le score n'augmente pas | **Ajouter au score** a été remplacé par **Définir score à**, qui remet le score à 5 à chaque fois | Utilise **Ajouter au score** |
| Pas de score ni de vies en bas | `controller_main` n'est pas visible, ou pas dans la salle | Coche **Visible** ; vérifie la salle |
| Le drapeau ne fait rien au niveau 5 | La bouche **sinon** est vide | Remets les quatre blocs dans **sinon** |
| Un bloc qu'on fait glisser emmène aussi les blocs en dessous | Blockly déplace un bloc avec tous les blocs qui sont sous lui | Fais d'abord glisser le bloc le plus bas, ou remets les autres ensuite |
| P te ramène à l'écran titre | Au niveau 1, la salle précédente est `room_start` | C'est normal ; appuie sur Espace pour continuer, ton score est conservé |
| N ne fait rien au niveau 5 | C'est normal : il n'y a pas de salle suivante | Lis le message, ou atteins le drapeau |


## Défis

- **Essaie ça (5 minutes) :** donne 1000 points pour la fin du jeu au lieu de 100.
- **Va plus loin :** dessine le numéro du niveau à côté du score avec un bloc **Dessiner texte**.
- **Invente :** ajoute un bonbon qui vaut 50 points et qui a un autre aspect (un nouvel objet avec son propre sprite et son propre bloc **Quand détruit**).

## Vocabulaire

| Terme | Ce que ça veut dire |
|---|---|
| Quand détruit | S'exécute quand un objet est détruit, quelle que soit la cause |
| Ajouter à / Définir à | **Ajouter au score** ajoute à la valeur actuelle ; **Définir score à** la remplace |
| Si… alors… sinon | Un bloc question à deux bouches ; une seule des deux s'exécute |
| Quand dessiner | S'exécute à chaque étape pour dessiner ; seulement pour les objets visibles |
| Salle persistante | Une salle qui garde ses objets quand on la quitte et qu'on y revient |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Une bombe détruit un bonbon au niveau 4. Ton score augmente-t-il ? Quel bloc fait ça ?
2. À quels niveaux la bouche **sinon** du drapeau est-elle utilisée, et pourquoi ?
3. Que verrais-tu en bas de l'écran si `controller_main` n'était pas visible ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

