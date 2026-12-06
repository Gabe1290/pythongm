# Labyrinthe 3 — Leçon 4 : Des portes qui s'ouvrent toutes seules

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-04-level2-doors_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-04-level2-doors_fr.odt)

---

## Comment utiliser cette fiche

Garde **Labyrinthe — Niveau 3** ouvert à côté de cette fiche. Tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Coche chaque case quand c'est fait, et vérifie la ligne **Tu dois savoir** à la fin de chaque partie. Si quelque chose ne marche pas, regarde **Bloqué·e ?** avant d'appeler ton enseignant·e.

## Ce que tu vas apprendre

Comment un objet peut surveiller le jeu en permanence et agir quand quelque chose devient vrai : la porte du niveau 2 s'ouvre toute seule quand le dernier bonbon a été mangé. Tu vas rencontrer l'événement **Étape**, une question qui **compte des objets**, et un **bloc** qui garde plusieurs actions ensemble.

![Niveau 2 : le drapeau est derrière une porte](images/handouts/maze_3_04_level2_doors/level2.png)

![Niveau 2 après le dernier bonbon : la porte a disparu](images/handouts/maze_3_04_level2_doors/level2_open.png)

## Partie 1 : Joue

- [ ] **1.** Appuie sur **F5**, **Espace**, et atteins le niveau 2 (ou appuie sur **N** au niveau 1). Le drapeau est en haut à gauche, derrière une porte rouge. Marche jusqu'à la porte : le chat s'arrête, comme devant un mur.
- [ ] **2.** Mange les 20 bonbons de la boîte à droite. Quand le dernier disparaît, tu entends un son et la porte a disparu. Marche jusqu'au drapeau.

## Partie 2 : Explore

### La porte est un mur

- [ ] **3.** Ouvre `obj_door`. Il est **solide**, et son **Parent :** est `wall_corner`, comme les murs de la leçon 2. C'est pour cela que le chat s'y arrête : l'événement **Collision avec wall_corner** du chat fonctionne aussi pour la porte, sans un seul nouvel événement.

### L'événement Étape : surveiller en permanence

![Les événements de obj_door](images/handouts/maze_3_04_level2_doors/events_obj_door_fr.png)

- [ ] **4.** La porte a un seul événement : **Étape**. Un événement Étape s'exécute à chaque étape du jeu, 30 fois par seconde dans ce jeu, tant que la porte existe.
- [ ] **5.** Sa première action est une question : *Tester le nombre d'instances*, avec **Objet** `obj_diamond`, **Nombre** 0 et **Comparaison** `égal`. « Reste-t-il exactement 0 bonbon dans la salle ? » Tant qu'il reste un bonbon, la réponse est non.

### Un bloc garde les actions ensemble

- [ ] **6.** Après la question viennent *Début de bloc*, puis *Jouer un son*, *Détruire une instance*, et *Fin de bloc*. Une question ne contrôle que **l'action suivante**. *Début de bloc* et *Fin de bloc* font compter comme une seule les actions entre eux : quand la réponse est oui, le son est joué **et** la porte se détruit.
- [ ] **7.** Donc à chaque étape, la porte demande « plus aucun bonbon ? ». Pendant presque tout le niveau, la réponse est non et rien ne se passe. À la première étape après que le dernier bonbon a été mangé, la réponse est oui : la porte joue son son et se supprime. *Détruire une instance* sans autre réglage détruit l'objet qui l'exécute : la porte elle-même.

> **Réussi:** **Tu dois savoir :** un événement Étape s'exécute à chaque étape ; une question contrôle l'action suivante, et un bloc permet à une question d'en contrôler plusieurs.

### Une seule règle pour toutes les portes

- [ ] **8.** Le niveau 3 a quatre portes. Chacune est un `obj_door`, donc chacune exécute le même événement Étape et pose la même question : elles s'ouvrent toutes ensemble quand le dernier bonbon du niveau a disparu. La règle est écrite une seule fois.

## Partie 3 : Modifie

Enregistre d'abord une copie (**Fichier > Enregistrer le projet sous...**). Teste chaque modification avec **F5**.

- [ ] **9.** Fais s'ouvrir la porte quand il reste **10 bonbons ou moins** : dans *Tester le nombre d'instances*, mets **Nombre** à 10 et **Comparaison** à `inférieur ou égal`. Mange 10 des 20 bonbons.
- [ ] **10.** Supprime *Début de bloc* et *Fin de bloc* (garde les trois actions du milieu). Prédis d'abord, puis appuie sur F5 et va au niveau 2. La porte a disparu tout de suite ! Sans le bloc, la question ne contrôle que *Jouer un son* ; *Détruire une instance* s'exécute à chaque étape, la toute première comprise. Remets le bloc.

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| La porte ne s'ouvre jamais | La question nomme un autre objet, ou **Nombre** n'est pas 0 | Mets **Objet** à `obj_diamond`, **Nombre** 0, **Comparaison** `égal` |
| La porte a disparu avant que tu manges quoi que ce soit | *Début de bloc* ou *Fin de bloc* manque | Remets le bloc autour de *Jouer un son* et *Détruire une instance* |
| Le chat traverse la porte fermée | La porte a perdu son parent `wall_corner` | Remets `wall_corner` dans **Parent :** |
| Le son est joué mais la porte reste | *Détruire une instance* est en dehors du bloc | Place-la entre *Début de bloc* et *Fin de bloc* |


## Défis

- **Essaie ça (5 minutes) :** fais s'ouvrir la porte quand il reste 15 bonbons.
- **Va plus loin :** fais une deuxième sorte de porte qui ne s'ouvre que quand il n'y a plus de monstres (utilise-la au niveau 3).
- **Invente :** une porte qui se referme : quand devrait-elle revenir ?

## Vocabulaire

| Terme | Ce que ça veut dire |
|---|---|
| Événement Étape | S'exécute à chaque étape du jeu tant que l'objet existe |
| Instance | Un exemplaire d'un objet dans une salle (le niveau 2 a 20 instances de `obj_diamond`) |
| Tester le nombre d'instances | Une question qui compte les instances d'un objet |
| Bloc | *Début de bloc* … *Fin de bloc* : des actions qu'une question contrôle ensemble |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Combien de fois la porte pose-t-elle sa question en 10 secondes de jeu ?
2. Pourquoi le bloc est-il nécessaire ?
3. Pourquoi le chat s'arrête-t-il devant la porte, alors que la porte n'a pas d'événement de collision ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

