# Labyrinthe 3 — Leçon 5 : Les monstres

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-05-level3-monsters_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-05-level3-monsters_fr.odt)

---

## Comment utiliser cette fiche

Garde **Labyrinthe — Niveau 3** ouvert à côté de cette fiche. Tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Coche chaque case quand c'est fait, et vérifie la ligne **Tu dois savoir** à la fin de chaque partie. Si quelque chose ne marche pas, regarde **Bloqué·e ?** avant d'appeler ton enseignant·e.

## Ce que tu vas apprendre

Comment trois sortes de monstres se déplacent tout seuls : un départ au hasard, un demi-tour contre les murs, et un monstre qui **essaie plusieurs directions à la suite** jusqu'à en trouver une libre. Tu verras aussi que le chat a trois événements de collision identiques, et tu les remplaceras par un seul, grâce à un objet parent.

![Le niveau 3](images/handouts/maze_3_05_level3_monsters/level3.png)

## Partie 1 : Joue

- [ ] **1.** Va au niveau 3 (**N** deux fois depuis le niveau 1). Le drapeau est au milieu, derrière quatre portes ; les bonbons sont dans les coins. Observe les monstres pendant une minute sans bouger.
- [ ] **2.** Deux monstres vont seulement à gauche et à droite, deux seulement en haut et en bas, et deux partout. Touches-en un : tu perds une vie et le niveau recommence.

## Partie 2 : Explore

### Un départ au hasard

- [ ] **3.** Ouvre `monster_lr`. Son événement **Création** contient une action : *Commencer à bouger (direction)* avec deux directions cochées, gauche et droite, et la vitesse `32/6`. Quand plusieurs directions sont cochées, le jeu en choisit une au hasard. `monster_ud` a haut et bas ; `monster_all` a les quatre.
- [ ] **4.** La vitesse `32/6` est une **expression** : le jeu la calcule, environ 5,33 pixels par étape. Les monstres n'ont pas besoin de rester sur la grille comme le chat, parce qu'ils ne s'arrêtent jamais et ne tournent que contre les murs.

### Faire demi-tour

![Les événements de monster_lr](images/handouts/maze_3_05_level3_monsters/events_monster_lr_fr.png)

- [ ] **5.** **Collision avec wall_corner** de `monster_lr` : *Inverser horizontalement*. La vitesse horizontale change de signe, donc le monstre repart d'où il vient. `monster_ud` fait la même chose avec *Inverser verticalement*.
- [ ] **6.** Les portes sont des enfants de `wall_corner` (leçon 4) : les monstres rebondissent aussi sur les portes fermées.

### Essayer des directions à la suite

![Les événements de monster_all](images/handouts/maze_3_05_level3_monsters/events_monster_all_fr.png)

- [ ] **7.** Ouvre `monster_all`. Sa **Collision avec wall_corner** contient sept actions. Lis-les en gardant ceci en tête : `direction` est la direction dans laquelle le monstre se déplace, en degrés (0 = droite, 90 = haut, 180 = gauche, 270 = bas).
  1. *Définir direction et vitesse* à `direction+90` : un quart de tour. En allant à droite, cela veut dire vers le haut.
  2. *Vérifier si vide* en X `hspeed`, Y `vspeed`, **Relatif**, objets `solide` : une **question** : « l'endroit que j'atteindrai à ma prochaine étape est-il libre de tout objet solide ? »
  3. *Quitter l'événement* : exécuté seulement si la réponse est oui. Il arrête l'événement ici ; le virage est gardé.
  4. *Définir direction et vitesse* à `direction+180` : un demi-tour à partir de la nouvelle direction, ce qui donne l'autre quart de tour par rapport à la direction d'arrivée (en allant à droite : vers le bas).
  5. et 6. La même question, et *Quitter l'événement* si c'est libre.
  7. *Définir direction et vitesse* à `direction-90` : les deux côtés étaient bloqués, donc un quart de tour dans l'autre sens : le monstre fait demi-tour.

Le monstre essaie donc « tourner d'un côté », puis « tourner de l'autre côté », puis « revenir en arrière » : le premier essai qui marche l'emporte. C'est **Quitter l'événement** qui permet que « le premier l'emporte ».

> **Réussi:** **Tu dois savoir :** une question comme *Vérifier si vide* contrôle l'action suivante ; *Quitter l'événement* arrête l'événement, donc les essais suivants sont sautés.

### Trois fois le même événement

- [ ] **8.** Ouvre `obj_person`. Il a **Collision avec monster_all**, **Collision avec monster_ud** et **Collision avec monster_lr**, chacun avec les trois mêmes actions : *Jouer un son*, *Définir les vies* −1 **Relatif**, *Redémarrer la salle*. Trois copies de la même règle !

## Partie 3 : Modifie

Enregistre d'abord une copie (**Fichier > Enregistrer le projet sous...**). Teste chaque modification avec **F5**.

- [ ] **9.** Rends `monster_lr` plus rapide : mets sa vitesse à `32/4`. Combien cela fait-il, en pixels par étape ?
- [ ] **10.** **Un seul parent pour les monstres.** Crée un nouvel objet `obj_monster`, sans sprite et sans événement. Mets `obj_monster` dans le **Parent :** de `monster_lr`, `monster_ud` et `monster_all`. Dans `obj_person`, supprime les trois événements de collision avec les monstres et ajoute une seule **Collision avec obj_monster** avec les trois mêmes actions (tu peux les copier et les coller avant de supprimer). Joue au niveau 3 et touche chaque sorte de monstre : chacune coûte toujours une vie.

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| Un monstre ne bouge jamais | Son événement **Création** n'a aucune direction cochée | Coche les directions dans *Commencer à bouger (direction)* |
| `monster_all` fait toujours demi-tour | *Vérifier si vide* regarde au mauvais endroit : **Relatif** est décoché | Coche **Relatif** (et garde `hspeed`, `vspeed`, `solide`) |
| `monster_all` prend des virages bizarres | Un *Quitter l'événement* a été déplacé ou supprimé | Remets *Quitter l'événement* juste après chaque *Vérifier si vide* |
| Toucher un monstre ne fait rien après l'étape 10 | `obj_person` n'a pas de **Collision avec obj_monster**, ou un monstre a perdu son parent | Vérifie les deux |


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
| Vérifier si vide | Une question : un endroit est-il libre d'objets (solides) ? |
| Quitter l'événement | Arrête les actions restantes de l'événement |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Pourquoi les monstres n'ont-ils pas besoin de *Tester l'alignement sur la grille* comme le chat ?
2. Un `monster_all` qui va à droite touche un mur. Le haut est bloqué, le bas est libre. De quel côté part-il, et quelles actions s'exécutent ?
3. Que gagnes-tu à donner un seul parent aux trois monstres ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

