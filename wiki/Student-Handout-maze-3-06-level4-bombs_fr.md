# Labyrinthe 3 — Leçon 6 : Les plaques et les bombes

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-06-level4-bombs_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-06-level4-bombs_fr.odt)

---

## Comment utiliser cette fiche

Garde **Labyrinthe — Niveau 3** ouvert à côté de cette fiche. Tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Coche chaque case quand c'est fait, et vérifie la ligne **Tu dois savoir** à la fin de chaque partie. Si quelque chose ne marche pas, regarde **Bloqué·e ?** avant d'appeler ton enseignant·e.

## Ce que tu vas apprendre

Comment un objet peut changer **d'autres** objets : marcher sur une plaque transforme toutes les bombes en explosions, et l'explosion efface ce qui l'entoure. Tu découvriras aussi un piège de l'action *Détruire à une position*, et la petite astuce qu'utilise l'explosion pour ne pas se détruire elle-même.

![Le niveau 4](images/handouts/maze_3_06_level4_bombs/level4.png)

![Le niveau 4, juste après avoir marché sur la plaque](images/handouts/maze_3_06_level4_bombs/level4_explosion.png)

## Partie 1 : Joue

- [ ] **1.** Va au niveau 4 (**N** trois fois depuis le niveau 1). Le drapeau est en haut, gardé par des monstres ; deux bombes sont à côté des deux passages, bouchés par des bonbons. Une porte en bas à droite cache une deuxième plaque.
- [ ] **2.** Avance vers la droite depuis le départ : deux cases plus loin, tu marches sur une petite plaque. Les deux bombes explosent en même temps. Quand la fumée a disparu, les quatre bonbons des passages ont disparu aussi, et ton score a augmenté de 20.

## Partie 2 : Explore

### La plaque change les bombes

![Les événements de obj_trigger](images/handouts/maze_3_06_level4_bombs/events_obj_trigger_fr.png)

- [ ] **3.** Ouvre `obj_trigger` (la plaque). **Collision avec obj_person** : *Jouer un son*, *Changer d'instance*, *Détruire une instance*.
- [ ] **4.** Ouvre *Changer d'instance* (double-clic). **S'applique à** vaut **Objet :** `obj_bomb` : l'action agit sur toutes les bombes de la salle, pas sur la plaque. **Changer en** vaut `obj_explosion`, et **Exécuter les événements** est coché. Chaque bombe devient une explosion, au même endroit, et l'événement Création de l'explosion s'exécute.
- [ ] **5.** Ensuite, *Détruire une instance* supprime la plaque elle-même (elle s'applique à la plaque, l'objet qui l'exécute).
- [ ] **6.** Ouvre `obj_bomb` : il n'a aucun événement. Une bombe ne fait rien ; elle attend que quelque chose d'autre la change.

> **Réussi:** **Tu dois savoir :** une action peut **s'appliquer à** d'autres objets ; *Changer d'instance* transforme toutes les instances d'un objet en un autre objet.

### L'explosion

![Les événements de obj_explosion](images/handouts/maze_3_06_level4_bombs/events_obj_explosion_fr.png)

- [ ] **7.** Ouvre `obj_explosion`. Son sprite est une animation de 16 images, de 96×96 pixels. Il est dessiné devant les murs et les bombes.
- [ ] **8.** Son événement **Création** contient trois actions :
  1. *Sauter à une position* −200, −200, **Relatif** : l'explosion saute de 200 pixels vers la gauche et vers le haut.
  2. *Détruire à une position* : objets `non solide`, X `200+16`, Y `200+16`, **Relatif**, **Rayon** 64. Elle détruit toutes les instances non solides à moins de 64 pixels d'un point : 200+16 pixels plus loin que l'endroit où l'explosion se trouve maintenant, donc 16 pixels à droite et en bas de son point de départ, le milieu de la case de la bombe.
  3. *Sauter à une position* 200, 200, **Relatif** : elle revient où elle était.
- [ ] **9.** Pourquoi ces sauts ? *Détruire à une position* détruit **toutes** les instances non solides à portée, et l'explosion est non solide elle aussi. Sans les sauts, elle se détruirait tout de suite et tu ne la verrais jamais. Alors elle s'écarte, tire, et revient.
- [ ] **10.** Les bonbons qu'elle détruit rapportent quand même des points : leur événement **Destruction** ajoute 5 chacun (leçon 3). Ce sont les 20 points.
- [ ] **11.** **Fin de l'animation** s'exécute quand les 16 images ont été montrées (environ une demi-seconde) : *Détruire une instance*. L'explosion se supprime elle-même.

> **Réussi:** **Tu dois savoir :** *Détruire à une position* peut toucher l'objet qui l'exécute ; l'explosion s'écarte pour l'éviter ; **Fin de l'animation** s'exécute quand une animation a été jouée jusqu'au bout.

### La deuxième plaque

- [ ] **12.** Mange les dix bonbons du milieu : la porte s'ouvre (leçon 4), et tu peux atteindre la deuxième plaque. Elle joue son son et disparaît, mais rien n'explose. Pourquoi ? (Il n'y a plus de bombe à changer.)

## Partie 3 : Modifie

Enregistre d'abord une copie (**Fichier > Enregistrer le projet sous...**). Teste chaque changement avec **F5**.

- [ ] **13.** Dans *Détruire à une position* de l'explosion, mets **Rayon** à 32. Marche sur la plaque : un des quatre bonbons des passages reste. Lequel, et pourquoi celui-là ?
- [ ] **14.** Supprime les deux actions *Sauter à une position* et mets X et Y de *Détruire à une position* à 16. Marche sur la plaque : les bonbons disparaissent toujours, mais tu ne vois jamais d'explosion. Remets les actions d'origine.

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| Les bombes restent et le chat disparaît | *Changer d'instance* s'applique à la plaque (**Soi-même**) : la plaque devient l'explosion, juste sous le chat | Règle **S'applique à** sur **Objet :** `obj_bomb` |
| L'explosion apparaît mais n'efface rien | **Exécuter les événements** est décoché, donc l'événement Création de l'explosion ne s'exécute pas | Coche **Exécuter les événements** |
| On ne voit pas d'explosion, mais les bonbons partent | Les sauts ont été supprimés (étape 14) | Remets les deux actions *Sauter à une position* |
| L'explosion ne disparaît jamais | L'événement **Fin de l'animation** manque | Ajoute **Fin de l'animation** avec *Détruire une instance* |


## Défis

- **Essaie (5 minutes) :** fais effacer une zone plus grande à l'explosion. Que détruit-elle d'autre ?
- **Va plus loin :** fais que la plaque change les bombes en bonbons au lieu d'explosions.
- **Invente :** une plaque qui ne fait exploser que la bombe la plus proche d'elle (indice : un objet bombe par côté).

## Vocabulaire

| Mot | Ce que ça veut dire |
|---|---|
| S'applique à | Sur quel objet agit une action : lui-même, l'autre dans une collision, ou toutes les instances d'un objet |
| Changer d'instance | Transforme des instances en un autre objet, au même endroit |
| Non solide | Pas solide : les bonbons, les monstres, le chat, l'explosion elle-même |
| Rayon | La distance autour d'un point, en pixels |
| Fin de l'animation | S'exécute quand un sprite animé a montré toutes ses images |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Pourquoi l'explosion saute-t-elle à 200 pixels avant *Détruire à une position* ?
2. Pourquoi ton score augmente-t-il quand les bombes explosent, alors que le chat ne mange rien ?
3. Pourquoi la deuxième plaque ne fait-elle rien exploser ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

