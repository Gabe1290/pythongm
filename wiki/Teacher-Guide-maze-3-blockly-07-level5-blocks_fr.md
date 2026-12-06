# Labyrinthe 3 avec Blockly — Leçon 7 : Pousser des rochers dans des trous — Guide de l'enseignant·e

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Teacher-Guide-maze-3-blockly-07-level5-blocks_fr.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-07-level5-blocks_fr.odt) · [Projets de référence (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Septième et dernière leçon de *Labyrinthe 3 avec Blockly* (exemple **Labyrinthe — Niveau 3**). Les élèves doivent avoir fait les leçons 2 (parents, **Aligner à la grille taille**, alignement) et 4 (un bloc question contrôle le bloc ou le groupe qui est sous lui). La même leçon avec la liste des événements est la leçon 7 de *Labyrinthe 3, niveau par niveau*.

## Vue d'ensemble

Le niveau 5 ajoute deux objets, tous deux enfants de `wall_corner` et tous deux **Solides**. `obj_block` (un rocher) a un seul bloc d'événement, **Quand collision avec** `obj_person`, qui contient dix blocs : **Vérifier Vide** une case plus loin dans la direction du chat (**X:** `8*other.hspeed`, **Y:** `8*other.vspeed`, **Relatif:** coché, **Objets:** `tous`) ; si c'est vide, un groupe (**Début de Bloc** … **Fin de Bloc**) avec **Jouer un son** et **Sauter à x:** à cet endroit ; **Sinon** un groupe avec **Si collision** **Contre:** `obj_hole` à cet endroit et **Sauter à x:**. `obj_hole` a **Quand collision avec** `obj_block` : **Jouer un son**, **Détruire autre instance** (le rocher), **Détruire cette instance** (lui-même). Le chat a un **Quand collision avec** `obj_block` qui ne contient qu'un **Commentaire** et **Aligner à la grille taille** 32. Les idées de la leçon : `other`, des positions calculées à partir d'une vitesse, Vérifier Vide avec Sinon, Si collision, deux objets qui se détruisent l'un l'autre, et l'événement d'un enfant qui remplace celui du parent.

> **Info:** Lien avec les mathématiques : `8*other.hspeed` avec une vitesse de 4, −4 ou 0 donne 32, −32 ou 0, une distance avec signe d'une case. La partie B de la feuille est un petit tableau de produits, et montre qu'une seule formule couvre quatre cas.

## Durée suggérée (50 minutes)

| Moment | Durée | Ce qui se passe |
|---|---|---|
| Jouer | 8 min | Partie 1 : boucher les trois trous |
| Pousser un rocher | 15 min | Partie 2, étapes 3 à 6, avec la partie B de la feuille au tableau |
| Boucher un trou | 5 min | Partie 2, étapes 7 et 8 |
| L'événement qui ne fait rien | 7 min | Partie 2, étape 9, puis partie 3, étape 10 |
| Modifier | 15 min | Partie 3, étapes 11 et 12 |


## Déroulé étape par étape et difficultés fréquentes

**Le niveau.** Le chat part en bas à gauche. **Il y a un deuxième drapeau deux cases à sa droite**, en (96, 416), et le toucher termine tout de suite la partie (message de félicitations et tableau des meilleurs scores, comme à la leçon 3). Il est dans l'exemple tel quel ; prévenez les élèves avant qu'ils jouent, et utilisez l'étape 11 (le supprimer) comme première modification. Le vrai but est le drapeau en haut à droite, derrière trois trous. Il y a quatre rochers : trois près du haut et un de réserve en bas, qui ne sert pas. Vérifié : sans les monstres, une solution de 90 déplacements bouche les trois trous avec les trois rochers du haut et atteint le drapeau du haut.

**Lire les blocs du rocher.** Les X et Y de **Vérifier Vide** sont tapés directement sur le bloc ; ceux de **Si collision** et des deux **Sauter à x:** sont des blocs de texte verts branchés (leçon 5 : un bloc de texte contient n'importe quelle expression, le jeu la calcule). **Vérifier Vide** est un bloc question plat : comme la question de la porte à la leçon 4, il contrôle le bloc qui est sous lui, ici tout le groupe **Début de Bloc** … **Fin de Bloc** ; **Sinon** commence le groupe exécuté quand la réponse est non.

**Pousser.** Le chat avance de 4 pixels par étape, donc `8*other.hspeed` vaut exactement une case de 32 pixels. Vérifié dans le jeu : dès que le chat touche un rocher, le rocher saute d'une case et le chat continue jusqu'à la ligne de grille suivante ; un rocher contre un mur ou contre un autre rocher ne bouge pas, et le chat s'arrête sur la grille ; un rocher poussé vers un trou se pose dessus, et les deux disparaissent aussitôt. **Vérifier Vide** avec `tous` compte tous les objets, trous compris ; c'est pourquoi un trou a besoin du groupe **Sinon**.

**Deux sens de `other`.** Dans l'événement du rocher, `other` est le chat ; dans celui du trou, c'est le rocher (**Détruire autre instance** le détruit). Les élèves croient souvent que `other` désigne un objet fixe. Demandez, pour chaque événement : « qui est l'autre, ici ? »

**L'événement qui ne fait rien.** Un rocher est un enfant de `wall_corner`, et le **Quand collision avec** `wall_corner` du chat l'arrête et l'aligne sur la grille. Comme le chat a un événement pour `obj_block` lui-même, c'est celui-là qui s'exécute (vérifié : avec les deux présents, pousser n'arrête jamais le chat). Vérifié : sans lui, le rocher avance encore une fois, mais le chat s'arrête à x 164, quatre pixels après la ligne de grille, et plus aucune flèche ne le fait bouger : ses événements clavier commencent par **Tester l'alignement sur la grille** (leçon 2). La collision du chat avec un trou passe par `wall_corner` (pas d'événement pour `obj_hole`), donc le chat s'arrête devant un trou.

**Modifier (étapes 10 à 12).** Étape 10 : tout le bloc d'événement part à la corbeille avec ce qu'il contient ; cette modification, faite exactement ainsi dans la vraie page Blockly, a été vérifiée dans le moteur (le chat se bloque après une poussée). Pour le remettre : un **Quand collision avec** pris dans **Événements**, réglé sur `obj_block`, avec dedans un **Aligner à la grille taille** pris dans **Mouvement** : un **Aligner à la grille taille** neuf contient déjà 32 (lu dans la vraie boîte à outils). Le **Commentaire** ne fait rien pendant le jeu, on peut s'en passer. L'étape 11 se fait dans la salle. Étape 12 : les huit modifications `8*` (deux champs sur **Vérifier Vide**, six blocs de texte), faites dans la vraie page et vérifiées dans le moteur : les rochers sautent de deux cases, même par-dessus un autre rocher. Le défi *Va plus loin* (`0` aux quatre endroits **Y**, le champ **Y:** de **Vérifier Vide** et trois blocs de texte) a été vérifié de la même façon : poussé vers le haut, le rocher reste ; poussé vers la droite, il avance.

**Erreurs fréquentes** (toutes vérifiées dans le jeu) :
- L'événement rocher du chat supprimé : le chat se bloque après une poussée.
- Les blocs après **Sinon** manquent : les rochers ne vont jamais dans les trous.
- **Si collision** manque après **Sinon**, donc le deuxième **Sauter à x:** s'exécute toujours : un rocher poussé contre le mur extérieur entre dedans.
- Étape 12 (`16*` aux huit endroits X/Y) : les rochers sautent de deux cases, même par-dessus un autre rocher, parce que **Vérifier Vide** ne regarde que la case d'arrivée.
- Faire glisser **Vérifier Vide** pour le regarder de plus près : les blocs qui sont sous lui suivent. Remettez-les sous le bloc d'événement ; on change une valeur en cliquant, pas en faisant glisser.

> **Astuce:** **Projets de référence.** Les téléchargements du cours contiennent l'exemple sans le drapeau proche, et le rocher qu'on ne pousse qu'à gauche et à droite, comme pour *Labyrinthe 3, niveau par niveau*.

## Vocabulaire introduit

| Terme | Ce que ça veut dire ici |
|---|---|
| `other` | Dans un événement de collision, l'autre objet de cette collision |
| `other.hspeed` / `other.vspeed` | La vitesse de l'autre objet, en pixels par étape, avec son signe |
| Vérifier Vide | Question : cet endroit est-il libre d'objets (ici, de tous les objets) ? |
| Sinon | Les blocs exécutés quand la réponse à la question est non |
| Si collision | Question : cet objet toucherait-il l'objet donné à cet endroit ? |
| Remplacement | Un événement pour un objet enfant s'exécute à la place de celui pour son parent |


## Questions de discussion

- Pourquoi le rocher utilise-t-il la vitesse du chat et pas la sienne ?
- Pourquoi le trou est-il solide ? Que se passerait-il s'il ne l'était pas ?
- L'événement rocher du chat « ne fait rien ». Est-il vraiment inutile ?
- Comment feriez-vous un rocher qui glisse jusqu'à toucher quelque chose ?

## Différenciation

- **Soutien :** jouez d'abord sur papier quadrillé : dessinez le haut du niveau, découpez trois rochers, et résolvez-le à la main avant l'ordinateur.
- **Approfondissement :** le défi *Invente*, un niveau où l'ordre des poussées compte ; ou des rochers qu'on peut tirer.

## Corrigé de la feuille d'exercices

**Partie A :** 1-C, 2-D, 3-A, 4-B.

**Partie B :** à droite : 4, 32, 0. À gauche : −4, −32, 0. En haut : 0, 0, −32. En bas : 0, 0, 32.

**Partie C :**

1. Une case vide : **avance**. Un mur : **reste**. Un autre rocher : **reste**. Un trou : **bouche le trou** (le rocher et le trou disparaissent tous les deux).
2. Le rocher. Dans le **Quand collision avec** `obj_block` du trou, l'autre objet est le rocher ; dans le **Quand collision avec** `obj_person` du rocher, c'est le chat. `other` désigne toujours l'autre objet de la collision dont l'événement s'exécute.
3. Le chat exécuterait à la place son **Quand collision avec** `wall_corner`, parce qu'un rocher est un enfant de `wall_corner` : il s'arrête après sa première poussée, hors de la grille, et ne peut plus bouger. Un événement pour l'enfant lui-même remplace celui du parent.

**Parties D et E :** réalisation et bilan. Défi *Essaie* : quatre rochers pour trois trous ; le rocher du bas ne sert pas.

## Grille d'évaluation : Les rochers et les trous

| Niveau | Ce que l'élève sait montrer |
|---|---|
| 4 - Complet | Explique `other` dans les deux événements, la formule `8*other.hspeed`, Vérifier Vide avec Sinon et Si collision, et l'événement de remplacement du chat ; a fait les étapes 10 à 12 |
| 3 - Fonctionnel | Explique `other` et la poussée ; a fait deux modifications |
| 2 - En partie | A résolu le niveau et trouvé les blocs d'événement, mais ne sait pas expliquer `other` |
| 1 - Commencé | A joué au niveau 5 et ouvert le rocher |


## Liste de vérification de fin de séance

- [ ] La copie de chaque élève a retrouvé l'événement rocher du chat et les valeurs `8*`
- [ ] Chaque élève sait dire ce que veut dire `other` dans un événement de collision
- [ ] Notez qui a besoin de revoir l'idée des événements du parent et de l'enfant
