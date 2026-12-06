# Labyrinthe 3 avec Blockly — Leçon 4 : Des portes qui s'ouvrent toutes seules

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-blockly-04-level2-doors_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-04-level2-doors_fr.odt)

---

## Comment utiliser cette fiche

Garde **Labyrinthe — Niveau 3** ouvert à côté de cette fiche, avec l'éditeur d'objets sur son onglet **🧩 Blockly**. Tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Coche chaque case quand c'est fait, et vérifie la ligne **Tu dois savoir** à la fin de chaque partie. Si quelque chose ne marche pas, regarde **Bloqué·e ?** avant d'appeler ton enseignant·e.

## Ce que tu vas apprendre

Comment un objet peut surveiller le jeu en permanence et agir quand quelque chose devient vrai : la porte du niveau 2 s'ouvre toute seule quand le dernier bonbon a été mangé. Tu vas rencontrer le bloc **À chaque étape**, une question qui **compte des objets**, et **Début de Bloc** … **Fin de Bloc**, qui gardent plusieurs blocs ensemble.

![Niveau 2 : le drapeau est derrière une porte](images/handouts/maze_3_blockly_04_level2_doors/level2.png)

![Niveau 2 après le dernier bonbon : la porte a disparu](images/handouts/maze_3_blockly_04_level2_doors/level2_open.png)

## Partie 1 : Joue

- [ ] **1.** Appuie sur **F5**, **Espace**, et atteins le niveau 2 (ou appuie sur **N** au niveau 1). Le drapeau est en haut à gauche, derrière une porte rouge. Marche jusqu'à la porte : le chat s'arrête, comme devant un mur.
- [ ] **2.** Mange les 20 bonbons de la boîte à droite. Quand le dernier disparaît, tu entends un son et la porte a disparu. Marche jusqu'au drapeau.

## Partie 2 : Explore

### La porte est un mur

- [ ] **3.** Ouvre `obj_door`. Elle est **solide**, et son **Parent :** est `wall_corner`, comme les murs de la leçon 2. C'est pour cela que le chat s'y arrête : le bloc **Quand collision avec** `wall_corner` du chat fonctionne aussi pour la porte, sans un seul nouveau bloc.

### À chaque étape : surveiller en permanence

![Les blocs de la porte](images/handouts/maze_3_blockly_04_level2_doors/blocks_obj_door__step_fr.png)

- [ ] **4.** Ouvre l'onglet Blockly de la porte. Elle a un seul bloc d'événement : **À chaque étape**. Il s'exécute à chaque étape du jeu, 30 fois par seconde dans ce jeu, tant que la porte existe.
- [ ] **5.** Son premier bloc est une question : **Tester le nombre d'instances**, avec **Objet:** `obj_diamond`, **Nombre:** 0 et **Comparaison:** `égal`. « Reste-t-il exactement 0 bonbon dans la salle ? » Tant qu'il reste un bonbon, la réponse est non.

### Début de Bloc et Fin de Bloc gardent des blocs ensemble

- [ ] **6.** Sous la question viennent **Début de Bloc**, puis **Jouer un son**, **Détruire cette instance**, et **Fin de Bloc**. Comme **Tester l'alignement sur la grille** à la leçon 2, cette question ne contrôle que **le bloc suivant**, juste en dessous. **Début de Bloc** et **Fin de Bloc** font compter les blocs entre eux comme un seul : quand la réponse est oui, le son est joué **et** la porte se détruit.
- [ ] **7.** Donc à chaque étape, la porte demande « plus de bonbons ? ». Pendant presque tout le niveau, la réponse est non et rien ne se passe. À la première étape après que le dernier bonbon a été mangé, la réponse est oui : la porte joue son son et se supprime. **Détruire cette instance** détruit l'objet qui l'exécute : la porte elle-même.

> **Réussi:** **Tu dois savoir :** **À chaque étape** s'exécute à chaque étape ; une question contrôle le bloc suivant, et **Début de Bloc** … **Fin de Bloc** permet à une question d'en contrôler plusieurs.

### Une seule règle pour toutes les portes

- [ ] **8.** Le niveau 3 a quatre portes. Chacune est un `obj_door`, donc chacune exécute le même bloc **À chaque étape** et pose la même question : elles s'ouvrent toutes ensemble quand le dernier bonbon du niveau a disparu. La règle n'est écrite qu'une fois.

## Partie 3 : Modifie

Enregistre d'abord une copie (**Fichier > Enregistrer le projet sous...**). Teste chaque modification avec **F5**.

- [ ] **9.** Fais s'ouvrir la porte quand il reste **10 bonbons ou moins** : dans **Tester le nombre d'instances**, clique sur le **0**, tape **10** et appuie sur **Entrée** ; puis clique sur `égal` et choisis `inférieur ou égal`. Mange 10 des 20 bonbons.
- [ ] **10.** Enlève **Début de Bloc** et **Fin de Bloc**, mais garde les trois blocs entre eux. Ne les fais pas glisser : faire glisser **Début de Bloc** emmènerait tous les blocs en dessous. Fais plutôt un clic droit sur **Début de Bloc** et choisis **Supprimer le bloc** : les blocs en dessous remontent. Fais pareil avec **Fin de Bloc**. Prédis d'abord, puis appuie sur F5 et va au niveau 2. La porte a disparu tout de suite ! Sans la paire, la question ne contrôle que **Jouer un son** ; **Détruire cette instance** s'exécute à chaque étape, dès la toute première. Remets la paire (**Début de Bloc** et **Fin de Bloc** sont dans la catégorie **Contrôle** de la boîte à outils).

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| La porte ne s'ouvre jamais | La question nomme un autre objet, ou **Nombre:** n'est pas 0 | Mets **Objet:** à `obj_diamond`, **Nombre:** à 0, **Comparaison:** à `égal` |
| La porte a disparu avant que tu manges quoi que ce soit | **Début de Bloc** ou **Fin de Bloc** manque | Mets **Début de Bloc** au-dessus de **Jouer un son** et **Fin de Bloc** sous **Détruire cette instance** |
| Le chat traverse la porte fermée | La porte a perdu son parent `wall_corner` | Remets `wall_corner` dans **Parent :** |
| Le son est joué mais la porte reste | **Détruire cette instance** est sous **Fin de Bloc**, ou hors de **À chaque étape** | Mets-le entre **Début de Bloc** et **Fin de Bloc** |
| Faire glisser **Début de Bloc** a emmené tous les blocs en dessous | Blockly déplace un bloc avec tous les blocs qui sont sous lui | Remets-les sous la question ; supprime un seul bloc par un clic droit, **Supprimer le bloc** |


## Défis

- **Essaie ça (5 minutes) :** fais s'ouvrir la porte quand il reste 15 bonbons.
- **Va plus loin :** fais une deuxième sorte de porte qui ne s'ouvre que quand il n'y a plus de monstres (utilise-la au niveau 3).
- **Invente :** une porte qui se referme : quand devrait-elle revenir ?

## Vocabulaire

| Terme | Ce que ça veut dire |
|---|---|
| À chaque étape | Un bloc d'événement qui s'exécute à chaque étape du jeu tant que l'objet existe |
| Instance | Un exemplaire d'un objet dans une salle (le niveau 2 a 20 instances de `obj_diamond`) |
| Tester le nombre d'instances | Un bloc question qui compte les instances d'un objet |
| Début de Bloc … Fin de Bloc | Une paire de blocs autour d'autres blocs qu'une question contrôle ensemble |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Combien de fois la porte pose-t-elle sa question en 10 secondes de jeu ?
2. Pourquoi **Début de Bloc** et **Fin de Bloc** sont-ils nécessaires ?
3. Pourquoi le chat s'arrête-t-il devant la porte, alors que la porte n'a pas de bloc de collision ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

