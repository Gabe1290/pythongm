# Labyrinthe 3 — Leçon 2 : Se déplacer sur une grille, murs et parents — Guide de l'enseignant·e

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Teacher-Guide-maze-3-02-level1-grid-walls_fr.pdf) · [ODT](downloads/Teacher-Guide-maze-3-02-level1-grid-walls_fr.odt) · [Projets de référence (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Deuxième leçon de *Labyrinthe 3, niveau par niveau* (exemple **Labyrinthe — Niveau 3**). Les élèves doivent avoir fait la leçon 1 (ils savent trouver les événements d'un objet et les réglages d'une salle).

## Vue d'ensemble

Niveau 1, première moitié : comment le chat se déplace et ce qui l'arrête. Trois idées : les **touches maintenues** (l'événement **Clavier (maintenu)** s'exécute à chaque étape), une **action question** (*Tester l'alignement sur la grille* ne laisse s'exécuter l'action suivante que si le chat est exactement sur une case de 32 pixels), et les **objets parents** (un seul événement de collision avec `wall_corner` arrête aussi le chat devant ses deux enfants `wall_horizontal` et `wall_vertical`).

> **Info:** Bon lien avec les mathématiques : à la vitesse 4, une case de 32 pixels se traverse en 8 étapes ; toute vitesse qui divise 32 garde le chat sur la grille, toute autre vitesse lui fait manquer des cases (à la vitesse 5, il ne retombe sur une case que tous les 160 pixels, le plus petit multiple commun de 5 et de 32).

## Durée suggérée (45 minutes)

| Moment | Durée | Ce qui se passe |
|---|---|---|
| Jouer et prédire | 5 min | Partie 1 : un appui = une case ; demander pourquoi |
| Les flèches | 15 min | Partie 2, étapes 3 à 6 : touche maintenue, action question, **<Aucune touche>**, tourner |
| Murs et parents | 10 min | Partie 2, étapes 7 à 9 |
| Modifier | 10 min | Partie 3 : vitesses 8 et 5, enlever un parent |
| Feuille d'exercices | 5 min | Parties A et B en classe, C à la maison |


## Déroulé étape par étape et difficultés fréquentes

**Les flèches.** Chacun des quatre événements **Clavier (maintenu)** des flèches contient les deux mêmes actions : *Tester l'alignement sur la grille* (32, 32) et *Commencer à bouger (direction)* à la vitesse 4. Les élèves qui lisent la liste des événements de haut en bas ne voient souvent pas que la première action est une question ; montrez l'icône ❓. Dans le jeu, un appui sur Droite fait passer le chat de x 32 à x 64, puis il s'arrête, à raison de 4 pixels par étape.

**Lâcher la touche.** **<Aucune touche>** pose la même question, puis arrête le chat. Comme la réponse est non entre deux cases, le chat termine la case avant de s'arrêter. C'est pour cela qu'il ne s'arrête jamais à mi-chemin.

**Tourner.** Maintenez Droite et appuyez sur Haut entre deux cases : le chat continue vers la droite jusqu'à la case suivante, puis tourne vers le haut. Dans le couloir du bas du niveau 1, la première ouverture vers le haut est en x 160 (mesuré : Haut pressé en x 144, virage en x 160).

**Les murs.** `obj_person` a un seul événement de collision, avec `wall_corner` : *Commencer à bouger (direction)* **arrêt**, puis *Aligner sur la grille* 32. Il n'y a pas d'événement pour `wall_horizontal` ni `wall_vertical` ; ils ont `wall_corner` comme parent, et une collision avec un enfant compte comme une collision avec son parent. Enlever le parent de `wall_horizontal` permet au chat de traverser le mur au-dessus de sa case de départ (partie 3, étape 12) : une démonstration frappante.

**Pour la suite.** `obj_door` (leçon 4), `obj_block` et `obj_hole` (leçon 7) sont aussi des enfants de `wall_corner`, c'est pourquoi le chat s'arrête aussi devant eux.

> **Astuce:** **Projets de référence.** Les téléchargements du cours contiennent l'exemple avec chaque modification déjà faite (vitesse 8, vitesse 5, parent enlevé).

## Vocabulaire introduit

| Terme | Ce que ça veut dire ici |
|---|---|
| Grille | Des cases de 32 pixels ; tout dans le labyrinthe mesure 32×32 |
| Touche maintenue | **Clavier (maintenu)** : s'exécute à chaque étape tant que la touche est enfoncée |
| Action question | N'exécute l'action suivante que si la réponse est oui |
| Solide | Coché sur chaque objet mur |
| Parent / enfant | Un objet enfant se comporte comme son parent, événements compris |


## Questions de discussion

- Pourquoi le chat a-t-il aussi besoin de la question dans **<Aucune touche>**, et pas seulement dans les flèches ?
- Quels autres objets d'un jeu pourraient partager un parent ? (Tous les ennemis, tous les objets à ramasser.)
- Quelles vitesses gardent le chat sur la grille ? Comment le savoir sans essayer ?
- Que pourrait-il se passer si un concepteur de niveaux plaçait un mur à 8 pixels de la grille ?

## Différenciation

- **Soutien :** laissez d'abord les élèves explorer au projecteur ; donnez l'image des événements de la fiche avec le ❓ entouré.
- **Approfondissement :** le défi *Va plus loin* (une nouvelle sorte de mur, enfant de `wall_corner`) ; le défi *Invente*, dont la réponse est ci-dessous.

## Corrigé de la feuille d'exercices

**Partie A :** 1-D, 2-C, 3-A, 4-B.

**Partie B :** 1. `obj_person`, **Clavier (maintenu) Flèche gauche**. 2. `obj_person`, **<Aucune touche>**. 3. `obj_person`, **Collision avec wall_corner** (le parent du mur horizontal). 4. *Aligner sur la grille* dans ce même événement de collision.

**Partie C :**

1. 32 ÷ 16 = 2 étapes. Oui : 16 divise 32, donc le chat est exactement sur une case toutes les 2 étapes et la question des flèches et de **<Aucune touche>** peut y être vraie.
2. À la vitesse 5, le chat n'est exactement sur une case que lorsque la distance parcourue est un multiple à la fois de 5 et de 32 : le premier est 160 pixels, cinq cases. *Tester l'alignement sur la grille* dans **<Aucune touche>** est faux jusque-là, donc le chat ne peut pas s'arrêter avant.
3. Que `wall_stone` a `wall_corner` comme parent (ou un événement de collision propre dans `obj_person`), et qu'il est placé sur la grille. Cocher **Solide** ne suffit pas sans événement de collision.

**Parties D et E :** réalisation et bilan.

**Réponse du défi (*Invente*) :** avec `wall_corner` comme parent, un bonbon disparaît toujours et rapporte toujours des points (il n'est pas solide, et son propre événement de collision le détruit), mais l'événement de mur du chat s'exécute maintenant aussi à chaque bonbon, donc le chat s'arrête une étape à cet endroit avant que la touche maintenue le fasse repartir.

## Grille d'évaluation : Se déplacer sur une grille

| Niveau | Ce que l'élève sait montrer |
|---|---|
| 4 - Complet | Explique l'action question et pourquoi le chat ne s'arrête jamais entre deux cases ; explique le lien de parenté avec les événements absents ; a fait les trois modifications et sait prédire l'effet d'une vitesse |
| 3 - Fonctionnel | Trouve les événements des flèches et l'événement de mur ; a fait deux modifications |
| 2 - En partie | Trouve les événements mais ne sait pas dire pourquoi il n'y en a pas pour `wall_horizontal` |
| 1 - Commencé | A joué au niveau 1 et ouvert `obj_person` |


## Liste de vérification de fin de séance

- [ ] Chaque élève a remis la vitesse et le parent
- [ ] Chaque élève sait dire quel événement de quel objet arrête le chat devant les murs
- [ ] Notez qui a besoin de revoir l'idée de parent, avant la leçon 4
