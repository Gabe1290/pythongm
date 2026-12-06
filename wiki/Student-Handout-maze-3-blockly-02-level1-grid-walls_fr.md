# Labyrinthe 3 avec Blockly — Leçon 2 : Se déplacer sur une grille, murs et parents

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-blockly-02-level1-grid-walls_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-02-level1-grid-walls_fr.odt)

---

## Comment utiliser cette fiche

Garde **Labyrinthe — Niveau 3** ouvert à côté de cette fiche, avec l'éditeur d'objets sur son onglet **🧩 Blockly**. Tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Coche chaque case quand c'est fait, et vérifie la ligne **Tu dois savoir** à la fin de chaque partie. Si quelque chose ne marche pas, regarde **Bloqué·e ?** avant d'appeler ton enseignant·e.

## Ce que tu vas apprendre

Comment le chat se déplace : pourquoi il s'arrête toujours pile dans un couloir, pourquoi il ne tourne qu'aux bons endroits, et comment **un seul** bloc de collision l'arrête devant trois sortes de murs différentes. Cette dernière astuce s'appelle un **objet parent**.

![Le niveau 1](images/handouts/maze_3_blockly_02_level1_grid_walls/level1.png)

## Partie 1 : Joue

- [ ] **1.** Appuie sur **F5**, puis sur **Espace**. Au niveau 1, appuie une seule fois, très brièvement, sur la flèche **Droite**. Le chat avance d'exactement une case et s'arrête.
- [ ] **2.** Promène-toi. Essaie de t'arrêter entre deux cases, ou de tourner au milieu d'un couloir. Impossible : le chat finit toujours sur une case, et ne tourne que là où un couloir tourne vraiment.

## Partie 2 : Explore

### Le niveau est une grille de cases de 32 pixels

Chaque mur, chaque bonbon et le chat lui-même mesurent 32×32 pixels, et sont placés sur une grille de cases de 32 pixels. Le chat commence en x 32, y 416 : la deuxième case du couloir du bas.

### Un même modèle pour les quatre flèches

![Les blocs de la flèche droite](images/handouts/maze_3_blockly_02_level1_grid_walls/blocks_obj_person__keyboard__right_fr.png)

- [ ] **3.** Ouvre `obj_person` et son onglet **Blockly**. Trouve le bloc d'événement **Clavier: Flèche droite (maintenue)**. Il contient deux blocs :
  1. **Tester l'alignement sur la grille**, avec 32 et 32. C'est un **bloc question** (il commence par un ❓) : « le chat est-il exactement sur une case ? » Si la réponse est oui, le bloc en dessous s'exécute. Si c'est non, le bloc en dessous est sauté.
  2. **Déplacer**, avec la case à côté de la flèche **→** cochée, **à vitesse** 4 : commencer à avancer vers la droite, de 4 pixels par étape.
- [ ] **4.** Trouve **Clavier: Flèche gauche (maintenue)**, **Clavier: Flèche haut (maintenue)** et **Clavier: Flèche bas (maintenue)** : les deux mêmes blocs, avec une autre case cochée dans **Déplacer**.

Un bloc de touche **maintenue** s'exécute à chaque étape tant que la touche est enfoncée. Donc pendant que tu maintiens Droite, le chat pose la question à chaque étape ; il ne peut démarrer ou changer de direction qu'aux étapes où il est pile sur une case. La vitesse est de 4 pixels par étape, donc traverser une case prend 32 ÷ 4 = 8 étapes.

![Les blocs de Clavier: Aucune touche](images/handouts/maze_3_blockly_02_level1_grid_walls/blocks_obj_person__keyboard__nokey_fr.png)

- [ ] **5.** Trouve maintenant **Clavier: Aucune touche** : il s'exécute à chaque étape quand aucune touche n'est enfoncée. Même question, puis **Déplacer** avec la case **du milieu** cochée. La case du milieu veut dire **arrêt** (la vitesse à côté ne compte plus alors). Quand tu lâches la touche, le chat continue jusqu'à la case suivante, puis s'y arrête. C'est pour cela qu'il ne s'arrête jamais entre deux cases.

> **Réussi:** **Tu dois savoir :** **Tester l'alignement sur la grille** est une question qui décide si le bloc en dessous s'exécute ; le chat ne démarre, ne tourne et ne s'arrête que lorsqu'il est exactement sur une case.

### Tourner au bon endroit

- [ ] **6.** Dans le jeu, maintiens **Droite**, puis appuie sur **Haut** quand le chat est entre deux cases. Il continue vers la droite jusqu'à la case suivante, et ne tourne vers le haut qu'à ce moment (si le passage est ouvert). Dans le couloir du bas, la première ouverture vers le haut est en x 160.

### Les murs arrêtent le chat

![Les blocs de Quand collision avec wall_corner](images/handouts/maze_3_blockly_02_level1_grid_walls/blocks_obj_person__collision_with_wall_corner_fr.png)

- [ ] **7.** Trouve **Quand collision avec** `wall_corner`. Deux blocs : **Déplacer** avec la case du milieu cochée (arrêt), puis **Aligner à la grille taille** 32. Le chat s'arrête et il est remis exactement sur sa case.
- [ ] **8.** Cherche un bloc **Quand collision avec** pour `wall_horizontal` ou `wall_vertical`. Il n'y en a pas ! Pourtant le chat s'arrête devant le mur horizontal au-dessus de sa case de départ. Pourquoi ?

### Les objets parents

- [ ] **9.** Ouvre `wall_horizontal`. Sa case **Parent :** (au-dessus des onglets, pas dans les blocs) indique `wall_corner`. Ouvre `wall_vertical` : même parent. Chacun d'eux est **solide** et son onglet Blockly est vide : il n'a aucun événement.

Un objet **enfant** se comporte comme son **parent** : quand le chat entre en collision avec un `wall_horizontal`, le jeu le compte aussi comme une collision avec `wall_corner`, son parent. Ainsi, le seul bloc écrit pour `wall_corner` fonctionne pour les trois sortes de murs. On écrit la règle une fois, et chaque enfant la suit. Plus tard dans le cours, tu rencontreras d'autres enfants de `wall_corner` : les portes (niveau 2), les blocs et les trous (niveau 5).

> **Réussi:** **Tu dois savoir :** un événement écrit pour un parent fonctionne aussi pour ses enfants ; les trois sortes de murs partagent un seul bloc **Quand collision avec** grâce à leur parent `wall_corner`.

## Partie 3 : Modifie

Enregistre d'abord une copie (**Fichier > Enregistrer le projet sous...**). Teste chaque modification avec **F5**.

- [ ] **10.** Dans **Clavier: Flèche droite (maintenue)**, clique sur le **4** après **à vitesse**, tape **8** et appuie sur **Entrée**. Appuie brièvement sur Droite : le chat s'arrête toujours sur la case suivante, deux fois plus vite.
- [ ] **11.** Essaie maintenant **5**. Appuie une fois sur Droite : le chat glisse sur **cinq** cases avant de s'arrêter ! À la vitesse 5, il n'est pile sur une case que tous les 160 pixels, le premier nombre multiple à la fois de 5 et de 32. Remets la vitesse à 4.
- [ ] **12.** Ouvre `wall_horizontal`, vide sa case **Parent :** et enregistre. Au début du niveau 1, maintiens **Haut** : le chat traverse le mur au-dessus de lui. Remets le parent.

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| Le chat ne bouge pas du tout | La fenêtre du jeu n'a pas le clavier | Clique une fois dans la fenêtre du jeu |
| Le chat s'arrête entre deux cases | Une vitesse qui ne divise pas 32 (5, 6, 7...) | Utilise 1, 2, 4, 8, 16 ou 32 |
| Le chat traverse un mur | L'objet de ce mur n'a pas de parent, ou ce n'est pas `wall_corner` | Mets `wall_corner` dans **Parent :** |
| Le chat ne tourne plus | Un nombre de **Tester l'alignement sur la grille** n'est plus 32 | Remets 32 et 32 |
| Changer la vitesse ne change qu'une direction | Chaque flèche a son propre bloc **Déplacer** | Change les quatre (et pas **Clavier: Aucune touche**) |
| Tu as changé la vitesse dans **Clavier: Aucune touche** et rien ne change | Son **Déplacer** a la case du milieu cochée : arrêt, quelle que soit la vitesse | Change la vitesse dans les blocs des flèches |


## Défis

- **Essaie ça (5 minutes) :** fais avancer le chat à la vitesse 16 dans toutes les directions. Le jeu est-il encore jouable ?
- **Va plus loin :** crée un nouvel objet mur avec son propre sprite, donne-lui le parent `wall_corner`, et places-en quelques-uns au niveau 1. Le chat doit s'y arrêter sans aucun nouveau bloc.
- **Invente :** que se passerait-il si `obj_diamond` avait `wall_corner` comme parent ? Prédis, puis teste.

## Vocabulaire

| Terme | Ce que ça veut dire |
|---|---|
| Grille | Les cases de 32 pixels sur lesquelles sont placés les murs, les bonbons et le chat |
| Touche maintenue | Un bloc **Clavier: … (maintenue)** : s'exécute à chaque étape tant que la touche est enfoncée |
| Bloc question | Un bloc qui décide si le bloc en dessous s'exécute (il commence par un ❓) |
| Solide | Un objet que les autres objets ne peuvent pas traverser quand ils le touchent |
| Parent / enfant | Un objet enfant se comporte comme son parent, événements compris |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Pourquoi **Tester l'alignement sur la grille** se trouve-t-il dans chaque bloc de flèche ?
2. Le chat avance à la vitesse 4. Combien d'étapes faut-il pour traverser une case ?
3. Pourquoi `wall_vertical` n'a-t-il pas besoin de son propre bloc **Quand collision avec** ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

