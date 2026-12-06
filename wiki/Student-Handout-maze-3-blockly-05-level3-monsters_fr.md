# Labyrinthe 3 avec Blockly — Leçon 5 : Les monstres

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-blockly-05-level3-monsters_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-05-level3-monsters_fr.odt)

---

## Comment utiliser cette fiche

Garde **Labyrinthe — Niveau 3** ouvert à côté de cette fiche, avec l'éditeur d'objets sur son onglet **🧩 Blockly**. Tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Coche chaque case quand c'est fait, et vérifie la ligne **Tu dois savoir** à la fin de chaque partie. Si quelque chose ne marche pas, regarde **Bloqué·e ?** avant d'appeler ton enseignant·e.

## Ce que tu vas apprendre

Comment trois sortes de monstres se déplacent tout seuls : un départ au hasard, des rebonds sur les murs, et un monstre qui **essaie plusieurs directions à la suite** jusqu'à en trouver une libre. Tu verras aussi que le chat a trois blocs de collision identiques, et tu les remplaceras par un seul, grâce à un objet parent.

![Niveau 3](images/handouts/maze_3_blockly_05_level3_monsters/level3.png)

## Partie 1 : Joue

- [ ] **1.** Va au niveau 3 (**N** deux fois depuis le niveau 1). Le drapeau est au milieu, derrière quatre portes ; les bonbons sont dans les coins. Regarde les monstres pendant une minute sans bouger.
- [ ] **2.** Deux monstres ne vont qu'à gauche et à droite, deux ne vont qu'en haut et en bas, et deux vont partout. Touches-en un : tu perds une vie et le niveau recommence.

## Partie 2 : Explore

### Un départ au hasard

![Les blocs de Quand créé (monster_lr)](images/handouts/maze_3_blockly_05_level3_monsters/blocks_monster_lr__create_fr.png)

- [ ] **3.** Ouvre `monster_lr` et son onglet Blockly. **Quand créé** contient un seul bloc : **Déplacer**, avec **deux** cases cochées, gauche et droite, **à vitesse** `32/6`. Quand plusieurs cases sont cochées, le jeu en choisit une au hasard. `monster_ud` a haut et bas cochés ; `monster_all` a les quatre.
- [ ] **4.** La vitesse n'est pas un nombre mais un bloc **texte** vert qui contient `32/6` : une **expression**. Le jeu la calcule, environ 5,33 pixels par étape. Les monstres n'ont pas besoin de rester sur la grille comme le chat, parce qu'ils ne s'arrêtent jamais et ne tournent que devant les murs.

### Les rebonds

![Les blocs de Quand collision avec wall_corner (monster_lr)](images/handouts/maze_3_blockly_05_level3_monsters/blocks_monster_lr__collision_with_wall_corner_fr.png)

- [ ] **5.** **Quand collision avec** `wall_corner` de `monster_lr` contient **Inverser mouvement horizontal**. La vitesse horizontale change de signe, donc le monstre repart d'où il vient. `monster_ud` fait pareil avec **Inverser mouvement vertical**.
- [ ] **6.** Les portes sont des enfants de `wall_corner` (leçon 4) : les monstres rebondissent aussi sur les portes fermées.

### Essayer des directions à la suite

![Les blocs de Quand collision avec wall_corner (monster_all)](images/handouts/maze_3_blockly_05_level3_monsters/blocks_monster_all__collision_with_wall_corner_fr.png)

- [ ] **7.** Ouvre `monster_all`. Son **Quand collision avec** `wall_corner` contient sept blocs. Lis-les de haut en bas en gardant ceci en tête : `direction` est la direction dans laquelle le monstre se déplace, en degrés (0 = droite, 90 = haut, 180 = gauche, 270 = bas).
  1. **Définir direction et vitesse**, **Direction:** `direction+90` : un quart de tour. En allant à droite, cela veut dire vers le haut.
  2. **Vérifier Vide**, **X:** `hspeed`, **Y:** `vspeed`, **Relatif:** coché, **Objets:** `solide` : un **bloc question** (comme **Tester l'alignement sur la grille**) : « l'endroit que j'atteindrai à ma prochaine étape est-il libre de tout objet solide ? »
  3. **Quitter l'événement** : exécuté seulement si la réponse est oui. Il arrête l'événement ici ; le virage est gardé.
  4. **Définir direction et vitesse** à `direction+180` : un demi-tour à partir de la nouvelle direction, ce qui donne l'autre quart de tour par rapport à la direction d'arrivée (en allant à droite : vers le bas).
  5. et 6. La même question, et **Quitter l'événement** si c'est libre.
  7. **Définir direction et vitesse** à `direction-90` : les deux côtés étaient bloqués, donc un quart de tour dans l'autre sens : le monstre fait demi-tour.

Le monstre essaie donc « tourner d'un côté », puis « tourner de l'autre côté », puis « revenir en arrière » : le premier essai qui marche l'emporte. C'est **Quitter l'événement** qui permet que « le premier l'emporte ».

> **Réussi:** **Tu dois savoir :** une question comme **Vérifier Vide** contrôle le bloc en dessous ; **Quitter l'événement** arrête l'événement, donc les blocs suivants sont sautés.

### Trois fois la même règle

![Les blocs de Quand collision avec monster_all (chat)](images/handouts/maze_3_blockly_05_level3_monsters/blocks_obj_person__collision_with_monster_all_fr.png)

- [ ] **8.** Ouvre `obj_person`. Il a **Quand collision avec** `monster_all`, **Quand collision avec** `monster_ud` et **Quand collision avec** `monster_lr`, chacun avec les trois mêmes blocs : **Jouer un son** `sound_dead`, **Ajouter aux vies** -1, **Redémarrer le niveau**. Trois copies de la même règle !

## Partie 3 : Modifie

Enregistre d'abord une copie (**Fichier > Enregistrer le projet sous...**). Teste chaque modification avec **F5**.

- [ ] **9.** Rends `monster_lr` plus rapide : dans son **Quand créé**, clique sur `32/6`, tape `32/4` et appuie sur **Entrée**. Quelle vitesse cela fait-il, en pixels par étape ?
- [ ] **10.** **Un seul parent pour les monstres.**
  1. Crée un nouvel objet `obj_monster`, sans sprite et sans événement.
  2. Mets `obj_monster` dans le **Parent :** de `monster_lr`, `monster_ud` et `monster_all`.
  3. Dans l'onglet Blockly de `obj_person`, sur **Quand collision avec** `monster_all`, clique sur `monster_all` et choisis `obj_monster`.
  4. Fais glisser **Quand collision avec** `monster_ud` sur la corbeille : le bloc d'événement part avec tous les blocs qu'il contient. Fais pareil avec **Quand collision avec** `monster_lr`.
  5. Joue au niveau 3 et touche chaque sorte de monstre : chacune coûte toujours une vie.

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| Un monstre ne bouge jamais | Son bloc **Déplacer** n'a aucune case cochée | Coche les directions dans **Déplacer** |
| `monster_all` fait toujours demi-tour | **Vérifier Vide** regarde au mauvais endroit : **Relatif:** est décoché | Coche **Relatif:** (et garde `hspeed`, `vspeed`, `solide`) |
| `monster_all` tourne bizarrement | Un **Quitter l'événement** a été déplacé ou supprimé | Remets **Quitter l'événement** juste sous chaque **Vérifier Vide** |
| `obj_monster` n'est pas dans la liste déroulante | Il n'a pas encore été créé, ou pas enregistré | Crée d'abord `obj_monster`, puis choisis-le |
| Toucher un monstre ne fait rien après l'étape 10 | La liste déroulante nomme encore un monstre, ou un monstre a perdu son parent | Vérifie que le bloc indique `obj_monster`, et le **Parent :** de chaque monstre |


## Défis

- **Essaie ça (5 minutes) :** donne la vitesse 2 à `monster_ud`. Le niveau est-il plus facile ?
- **Va plus loin :** fais une quatrième sorte de monstre qui essaie toujours de tourner de *l'autre* côté d'abord (commence par `direction-90`).
- **Invente :** un monstre qui devient inoffensif (et change de sprite) pendant 5 secondes après que tu as mangé un bonbon.

## Vocabulaire

| Terme | Ce que ça veut dire |
|---|---|
| Au hasard | Choisi par le sort : chaque départ peut être différent |
| Expression | Un calcul que fait le jeu, comme `32/6` ou `direction+90` |
| `direction` | La direction du mouvement, en degrés : 0 droite, 90 haut, 180 gauche, 270 bas |
| Vérifier Vide | Un bloc question : un endroit est-il libre d'objets (solides) ? |
| Quitter l'événement | Arrête les blocs restants de l'événement |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Pourquoi les monstres n'ont-ils pas besoin de **Tester l'alignement sur la grille** comme le chat ?
2. Un `monster_all` qui va à droite touche un mur. Le haut est bloqué, le bas est libre. Où va-t-il, et quels blocs s'exécutent ?
3. Que gagnes-tu à donner un seul parent aux trois monstres ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

