# Labyrinthe 3 avec Blockly — Leçon 7 : Pousser des rochers dans des trous

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-blockly-07-level5-blocks_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-07-level5-blocks_fr.odt)

---

## Comment utiliser cette fiche

Garde **Labyrinthe — Niveau 3** ouvert à côté de cette fiche, avec l'éditeur d'objets sur son onglet **🧩 Blockly**. Tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Coche chaque case quand c'est fait, et vérifie la ligne **Tu dois savoir** à la fin de chaque partie. Si quelque chose ne marche pas, regarde **Bloqué·e ?** avant d'appeler ton enseignant·e.

## Ce que tu vas apprendre

Comment le chat pousse des rochers, et comment un rocher bouche un trou. Tu vas rencontrer le mot `other`, qui veut dire « l'autre objet de cette collision », et voir comment un seul bloc peut marcher dans les quatre directions. Tu découvriras aussi pourquoi le chat a besoin d'un bloc d'événement qui semble ne rien faire.

![Le niveau 5](images/handouts/maze_3_blockly_07_level5_blocks/level5.png)

## Partie 1 : Joue

- [ ] **1.** Va au niveau 5 (**N** quatre fois depuis le niveau 1). Attention : il y a un drapeau deux cases à droite du départ, et le toucher termine tout de suite la partie. Le vrai but est le drapeau en haut à droite, derrière trois trous (les carrés verts).
- [ ] **2.** Avance contre un rocher : il glisse d'une case et le chat continue d'avancer. Pousse un rocher contre un mur ou contre un autre rocher : rien ne bouge. Pousse un rocher dans un trou : les deux disparaissent, et le chemin raccourcit un peu. Bouche les trois trous et atteins le drapeau du haut.

## Partie 2 : Explore

### Pousser un rocher

![Les blocs du rocher](images/handouts/maze_3_blockly_07_level5_blocks/blocks_obj_block__collision_with_obj_person_fr.png)

- [ ] **3.** Ouvre `obj_block` (le rocher). Son **Parent** est `wall_corner` et il est **Solide**. Son onglet Blockly a un seul bloc d'événement, **Quand collision avec** `obj_person`, avec dix blocs dedans.
- [ ] **4.** Dans un événement de collision, `other` est l'autre objet de la collision ; ici, le chat. `other.hspeed` est la vitesse horizontale du chat : 4 quand il va à droite, −4 à gauche, 0 en haut ou en bas. Donc `8*other.hspeed` vaut 32, −32 ou 0 : une case dans la direction où va le chat. `8*other.vspeed` fait la même chose en haut et en bas. Un seul bloc marche pour les quatre directions.
- [ ] **5.** Le premier bloc est la question **Vérifier Vide** : **X:** `8*other.hspeed`, **Y:** `8*other.vspeed`, **Relatif:** coché, **Objets:** `tous`. La case derrière le rocher est-elle libre de tout objet ? Comme la question de la porte à la leçon 4, elle contrôle le bloc qui est sous elle : ici tout un groupe, de **Début de Bloc** à **Fin de Bloc**. Si oui, ce groupe s'exécute : **Jouer un son**, puis **Sauter à x:** avec les deux mêmes blocs de texte verts, **relatif** coché : le rocher avance d'une case.
- [ ] **6.** Sinon, ce sont les blocs après **Sinon** qui s'exécutent. **Si collision**, **Contre:** `obj_hole`, au même endroit : cette case est-elle un trou ? Si oui, **Sauter à x:** pose le rocher sur le trou. Un mur, un autre rocher ou un drapeau arrêtent le rocher ; un trou, non.

> **Réussi:** **Tu dois savoir :** `other` est l'autre objet d'une collision ; avec `other.hspeed`, un seul bloc marche dans toutes les directions ; **Vérifier Vide** et **Sinon** choisissent entre deux groupes de blocs.

### Boucher un trou

![Les blocs du trou](images/handouts/maze_3_blockly_07_level5_blocks/blocks_obj_hole__collision_with_obj_block_fr.png)

- [ ] **7.** Ouvre `obj_hole`. Il est **Solide**, et son **Parent** est lui aussi `wall_corner` : le chat s'arrête devant un trou comme devant un mur.
- [ ] **8.** **Quand collision avec** `obj_block` : **Jouer un son**, **Détruire autre instance**, puis **Détruire cette instance**. Ici, `other` est le rocher : le trou détruit le rocher, puis lui-même. Le même mot désigne un objet différent dans chaque événement : toujours l'autre de cette collision.

### L'événement qui ne fait rien

![Le bloc du chat pour les rochers](images/handouts/maze_3_blockly_07_level5_blocks/blocks_obj_person__collision_with_obj_block_fr.png)

- [ ] **9.** Ouvre `obj_person`. Son **Quand collision avec** `obj_block` contient un **Commentaire** (`Do nothing, but notify it`) et **Aligner à la grille taille** 32. À quoi sert-il ? Un rocher est un enfant de `wall_corner`, et le **Quand collision avec** `wall_corner` du chat l'arrête. Quand un objet a un événement pour l'enfant lui-même, cet événement s'exécute **à la place** de celui du parent. Grâce à cet événement, le chat ne s'arrête pas quand il pousse un rocher.

> **Réussi:** **Tu dois savoir :** un événement pour un objet enfant remplace l'événement pour son parent ; un événement peut exister juste pour empêcher celui du parent.

## Partie 3 : Modifie

Enregistre d'abord une copie (**Fichier > Enregistrer le projet sous...**). Teste chaque changement avec **F5**.

- [ ] **10.** Dans `obj_person`, fais glisser le bloc d'événement **Quand collision avec** `obj_block` dans la corbeille (les blocs qu'il contient partent avec lui). Pousse un rocher : il avance, mais le chat s'arrête quelques pixels après la ligne et ne peut plus bouger. Il n'est plus sur la grille, donc ses événements clavier ne font plus rien (leçon 2). Remets l'événement : fais glisser **Quand collision avec** depuis la catégorie **Événements** et choisis `obj_block`, puis fais glisser **Aligner à la grille taille** depuis **Mouvement** dedans (il indique déjà 32). Le **Commentaire** ne fait rien ; tu peux t'en passer.
- [ ] **11.** Ouvre `room5`, clique sur le drapeau près du départ et appuie sur **Suppr**. Maintenant, la seule sortie est de boucher les trois trous.
- [ ] **12.** Dans `obj_block`, remplace chaque `8*` par `16*`, à huit endroits : **X:** et **Y:** de **Vérifier Vide** (clique sur le texte du bloc), et les six blocs de texte verts de **Si collision** et des deux **Sauter à x:** (clique sur chaque texte et tape). Des deux rochers côte à côte, pousse celui de gauche vers la droite : il saute de deux cases, par-dessus l'autre rocher. Pourquoi ? (**Vérifier Vide** ne regarde que la case où le rocher atterrit.) Remets les `8*`.

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| La partie se termine dès le départ | Tu as touché le drapeau près du départ | Monte plutôt, ou supprime ce drapeau (étape 11) |
| Le chat s'arrête après une poussée et ne peut plus bouger | Le **Quand collision avec** `obj_block` du chat manque | Remets-le avec **Aligner à la grille taille** 32 (étape 10) |
| Les rochers ne vont jamais dans les trous | Les blocs après **Sinon** manquent | Ajoute **Sinon**, puis **Début de Bloc**, **Si collision** `obj_hole`, **Sauter à x:** et **Fin de Bloc** (tous dans **Contrôle**, sauf **Sauter à x:** dans **Mouvement**) |
| Un rocher entre dans un mur | **Si collision** manque après **Sinon**, donc le rocher saute toujours | Remets **Si collision** au-dessus du deuxième **Sauter à x:** |
| Faire glisser **Vérifier Vide** a emmené tous les autres blocs | Blockly déplace un bloc avec tous les blocs qui sont sous lui | Remets-les ; change une valeur en cliquant dessus, sans faire glisser |


## Défis

- **Essaie (5 minutes) :** compte les rochers et les trous. Y a-t-il un rocher dont tu n'as pas besoin ?
- **Va plus loin :** fais un rocher qu'on ne peut pousser qu'à gauche et à droite (indice : tape `0` à la place de `8*other.vspeed`, aux quatre endroits **Y**).
- **Invente :** un niveau à toi avec des rochers et des trous, où l'ordre des poussées compte.

## Vocabulaire

| Mot | Ce que ça veut dire |
|---|---|
| `other` | Dans un événement de collision : l'autre objet de la collision |
| `other.hspeed` | La vitesse horizontale de l'autre objet |
| Vérifier Vide | Question : cet endroit est-il libre d'objets ? |
| Sinon | Commence les blocs à exécuter quand la réponse est non |
| Si collision | Question : y aurait-il une collision avec cet objet à cet endroit ? |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Que veut dire `other` dans l'événement du rocher, et dans celui du trou ?
2. Pourquoi le rocher utilise-t-il `8*other.hspeed` et pas simplement 32 ?
3. Pourquoi un rocher peut-il aller sur un trou mais pas sur un mur ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

