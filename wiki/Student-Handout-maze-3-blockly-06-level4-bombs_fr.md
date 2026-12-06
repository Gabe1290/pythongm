# Labyrinthe 3 avec Blockly — Leçon 6 : Les plaques et les bombes

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-blockly-06-level4-bombs_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-06-level4-bombs_fr.odt)

---

## Comment utiliser cette fiche

Garde **Labyrinthe — Niveau 3** ouvert à côté de cette fiche, avec l'éditeur d'objets sur son onglet **🧩 Blockly**. Tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Coche chaque case quand c'est fait, et vérifie la ligne **Tu dois savoir** à la fin de chaque partie. Si quelque chose ne marche pas, regarde **Bloqué·e ?** avant d'appeler ton enseignant·e.

## Ce que tu vas apprendre

Comment un objet peut changer **d'autres** objets : marcher sur une plaque transforme chaque bombe en explosion, et l'explosion nettoie ce qui l'entoure. Tu découvriras aussi un piège du bloc **Détruire à une position**, la petite astuce que l'explosion utilise pour ne pas se détruire elle-même, et un réglage que les blocs ne montrent pas.

![Niveau 4](images/handouts/maze_3_blockly_06_level4_bombs/level4.png)

![Niveau 4, juste après avoir marché sur la plaque](images/handouts/maze_3_blockly_06_level4_bombs/level4_explosion.png)

## Partie 1 : Joue

- [ ] **1.** Va au niveau 4 (**N** trois fois depuis le niveau 1). Le drapeau est en haut, gardé par des monstres ; deux bombes sont posées à côté des deux passages, bloqués par des bonbons. Une porte en bas à droite cache une deuxième plaque.
- [ ] **2.** Marche vers la droite depuis le départ : deux cases plus loin, tu marches sur une petite plaque. Les deux bombes explosent en même temps. Quand la fumée est partie, les quatre bonbons des passages ont disparu, et ton score a augmenté de 20.

## Partie 2 : Explore

### La plaque change les bombes

![Les blocs de la plaque](images/handouts/maze_3_blockly_06_level4_bombs/blocks_obj_trigger__collision_with_obj_person_fr.png)

- [ ] **3.** Ouvre `obj_trigger` (la plaque) et son onglet Blockly. **Quand collision avec** `obj_person` contient **Jouer un son**, **Changer d'instance**, **Détruire cette instance**.
- [ ] **4.** **Changer d'instance** montre **Changer en:** `obj_explosion` et **Exécuter les événements:** coché. Mais **quels** objets change-t-il ? Le bloc ne le dit pas ! Clique sur l'onglet **📋 Liste des événements**, sélectionne l'événement de collision et double-clique sur *Changer d'instance* : **S'applique à** vaut **Objet :** `obj_bomb`. Le bloc agit sur toutes les bombes de la salle, pas sur la plaque. Les blocs ne peuvent ni montrer ni changer **S'applique à**, mais ils le gardent. Ferme la fenêtre et reviens à l'onglet **🧩 Blockly**.
- [ ] **5.** Chaque bombe devient donc une explosion, au même endroit, et, comme **Exécuter les événements:** est coché, le **Quand créé** de l'explosion s'exécute. Ensuite **Détruire cette instance** supprime la plaque elle-même (l'objet qui l'exécute).
- [ ] **6.** Ouvre `obj_bomb` : son onglet Blockly est vide. Une bombe ne fait rien ; elle attend que quelque chose d'autre la change.

> **Réussi:** **Tu dois savoir :** une action peut **s'appliquer à** d'autres objets (regarde dans la liste des événements pour le voir) ; **Changer d'instance** transforme toutes les instances d'un objet en un autre objet.

### L'explosion

![Les blocs de Quand créé (explosion)](images/handouts/maze_3_blockly_06_level4_bombs/blocks_obj_explosion__create_fr.png)

- [ ] **7.** Ouvre `obj_explosion`. Son sprite est une animation de 16 images, de 96×96 pixels. Il est dessiné devant les murs et les bombes.
- [ ] **8.** Son **Quand créé** contient trois blocs :
  1. **Sauter à x:** -200 **y:** -200, **relatif** coché : l'explosion saute de 200 pixels vers la gauche et vers le haut.
  2. **Détruire à une position** : **Objet:** `non solide`, **X:** `200+16`, **Y:** `200+16`, **Relatif:** coché, **Rayon:** 64. Il détruit toutes les instances non solides à moins de 64 pixels d'un point : à 200+16 pixels de l'endroit où l'explosion se trouve maintenant, donc 16 pixels à droite et en bas de l'endroit d'où elle vient, le milieu de la case de la bombe.
  3. **Sauter à x:** 200 **y:** 200, **relatif** : retour à sa place.
- [ ] **9.** Pourquoi les sauts ? **Détruire à une position** détruit **toutes** les instances non solides à portée, et l'explosion n'est pas solide non plus. Sans les sauts, elle se détruirait tout de suite et tu ne la verrais jamais. Alors elle s'écarte, tire, et revient.
- [ ] **10.** Les bonbons qu'elle détruit rapportent quand même des points : leur **Quand détruit** ajoute 5 chacun (leçon 3). Ce sont les 20 points.

![Les blocs de Fin de l'animation](images/handouts/maze_3_blockly_06_level4_bombs/blocks_obj_explosion__animation_end_fr.png)

- [ ] **11.** **Autre événement : Fin de l'animation** s'exécute quand les 16 images ont été montrées (environ une demi-seconde) : **Détruire cette instance**. L'explosion se supprime elle-même.

> **Réussi:** **Tu dois savoir :** **Détruire à une position** peut toucher l'objet qui l'exécute ; l'explosion s'écarte pour l'éviter ; **Fin de l'animation** s'exécute quand une animation est allée jusqu'au bout.

### La deuxième plaque

- [ ] **12.** Mange les dix bonbons du milieu : la porte s'ouvre (leçon 4), et tu peux atteindre la deuxième plaque. Elle joue son son et disparaît, mais rien n'explose. Pourquoi ? (Il n'y a plus de bombes à changer.)

## Partie 3 : Modifie

Enregistre d'abord une copie (**Fichier > Enregistrer le projet sous...**). Teste chaque modification avec **F5**.

- [ ] **13.** Dans **Détruire à une position** de l'explosion, clique sur le **64** après **Rayon:**, tape **32** et appuie sur **Entrée**. Marche sur la plaque : un des quatre bonbons des passages survit. Lequel, et pourquoi celui-là ?
- [ ] **14.** Enlève les deux blocs **Sauter à x:** : fais un clic droit sur chacun et choisis **Supprimer le bloc**. Puis dans **Détruire à une position**, mets **X:** à `16` et **Y:** à `16`. Marche sur la plaque : les bonbons disparaissent toujours, mais tu ne vois jamais d'explosion. Remets les blocs d'origine.

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| Les bombes restent et le chat disparaît | Un nouveau bloc **Changer d'instance** a été ajouté : un nouveau bloc s'applique à la plaque elle-même, donc la plaque devient l'explosion, juste sous le chat | Dans la **📋 Liste des événements**, double-clique sur *Changer d'instance* et règle **S'applique à** sur **Objet :** `obj_bomb` |
| L'explosion apparaît mais n'efface rien | **Exécuter les événements:** est décoché, donc le **Quand créé** de l'explosion ne s'exécute pas | Coche **Exécuter les événements:** |
| On ne voit pas d'explosion, mais les bonbons partent | Les sauts ont été supprimés (étape 14) | Remets les deux blocs **Sauter à x:** |
| L'explosion ne disparaît jamais | **Autre événement : Fin de l'animation** manque | Ajoute-le avec **Détruire cette instance** dedans |
| Faire glisser le premier **Sauter à x:** a emmené les autres blocs | Blockly déplace un bloc avec tous les blocs qui sont sous lui | Remets-les ; supprime un seul bloc par un clic droit, **Supprimer le bloc** |


## Défis

- **Essaie ça (5 minutes) :** fais effacer une zone plus grande à l'explosion. Que détruit-elle d'autre ?
- **Va plus loin :** fais que la plaque change les bombes en bonbons au lieu d'explosions.
- **Invente :** une plaque qui ne fait exploser que la bombe la plus proche d'elle (indice : un objet bombe par côté).

## Vocabulaire

| Terme | Ce que ça veut dire |
|---|---|
| S'applique à | Sur quel objet agit une action : lui-même, l'autre dans une collision, ou toutes les instances d'un objet (visible dans la liste des événements) |
| Changer d'instance | Transforme des instances en un autre objet, au même endroit |
| Non solide | Pas solide : les bonbons, les monstres, le chat, l'explosion elle-même |
| Rayon | La distance autour d'un point, en pixels |
| Fin de l'animation | S'exécute quand un sprite animé a montré toutes ses images |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Pourquoi l'explosion saute-t-elle à 200 pixels avant **Détruire à une position** ?
2. Pourquoi ton score augmente-t-il quand les bombes explosent, alors que le chat ne mange rien ?
3. Pourquoi la deuxième plaque ne fait-elle rien exploser ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

