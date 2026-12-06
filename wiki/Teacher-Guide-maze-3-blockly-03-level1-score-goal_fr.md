# Labyrinthe 3 avec Blockly — Leçon 3 : Score, arrivée et contrôleur du jeu — Guide de l'enseignant·e

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Teacher-Guide-maze-3-blockly-03-level1-score-goal_fr.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-03-level1-score-goal_fr.odt) · [Projets de référence (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Troisième leçon de *Labyrinthe 3 avec Blockly* (exemple **Labyrinthe — Niveau 3**). Les élèves doivent avoir fait les leçons 1 et 2. La même leçon avec la liste des événements est la leçon 3 de *Labyrinthe 3, niveau par niveau*.

## Vue d'ensemble

Niveau 1, seconde moitié : tout ce qui n'est pas le déplacement. Le bonbon (`obj_diamond`) rapporte des points dans son bloc **Quand détruit**, pas dans sa collision ; le drapeau (`obj_goal`) utilise **Si niveau suivant existe**, un bloc à bouches **alors** et **sinon**, pour choisir entre le niveau suivant et la fin du jeu ; et `controller_main`, présent à chaque niveau, dessine le score et les vies dans **Quand dessiner**, réagit à **Plus de vies**, et offre trois touches de test (R, N, P).

> **Info:** L'idée clé est de *choisir où placer le code* : le score dans **Quand détruit** (pour que toutes les façons de faire disparaître un bonbon comptent), les valeurs de départ dans la salle de départ (leçon 1), l'affichage dans un contrôleur placé dans chaque niveau.

## Durée suggérée (50 minutes)

| Moment | Durée | Ce qui se passe |
|---|---|---|
| Jouer | 5 min | Partie 1 : manger les quatre bonbons, atteindre le drapeau |
| Les bonbons | 10 min | Partie 2, étapes 3 et 4 : **Quand détruit**, **Ajouter au score** |
| Le drapeau | 10 min | Partie 2, étapes 5 à 7 : Si… alors… sinon |
| Le contrôleur | 15 min | Partie 2, étapes 8 à 12 : Quand dessiner, Plus de vies, R, N, P, la salle de départ persistante |
| Modifier | 10 min | Partie 3 |


Pour une séance de 45 minutes, sautez l'étape 15 (la couleur) et donnez la feuille d'exercices à la maison.

## Déroulé étape par étape et difficultés fréquentes

**Les bonbons.** **Quand collision avec** `obj_person` : **Détruire cette instance**. **Quand détruit** : **Ajouter au score** 5, **Jouer un son** `sound_diamond`. Là où la liste des événements montre *Définir le score* avec **Relatif** coché, Blockly montre **Ajouter au score** ; **Définir score à** est la même action avec **Relatif** décoché. Demandez aux élèves de prédire ce que les bombes du niveau 4 font au score avant de le voir : l'explosion détruit quatre bonbons et le score augmente de 20, parce que le score est dans **Quand détruit**. Avec **Définir score à** à la place, le score serait remis à 5 à chaque bonbon et semblerait bloqué.

**Le drapeau.** **Jouer un son**, puis **Si niveau suivant existe** avec une bouche **alors** (**Aller au niveau suivant**) et une bouche **sinon** (**Afficher message**, **Ajouter au score** 100, **Afficher le tableau des scores**, **Redémarrer le Jeu**). Aux niveaux 1 à 4, c'est la bouche alors ; au niveau 5, la bouche sinon. Ici, contrairement à **Tester l'alignement sur la grille** de la leçon 2, la question contient ce qu'elle contrôle, ce que beaucoup d'élèves trouvent plus facile à lire. Le message est écrit en anglais avec `#` comme retour à la ligne et possède une traduction française, que le jeu affiche quand l'IDE est en français. Le jeu recommence dans la salle de départ avec un score de 0.

**Le contrôleur.** `controller_main` n'a pas de sprite mais il est **Visible** : le **Quand dessiner** d'un objet invisible ne s'exécute pas, et la bande du bas resterait vide (à montrer). **Quand dessiner** : **Définir la police de dessin** `score_font`, **Définir la couleur de dessin** `#ffffff`, **Afficher score à x:** 8 **y:** 488 (le libellé `Score: `, non montré sur le bloc), **Dessiner texte** `Lives:` en (128, 488), **Afficher vies à x:** 180 **y:** 482. Le bloc des vies dessine `sprite_person` à l'échelle 0,7 ; le bloc n'a pas de champ pour ces réglages, mais Blockly les garde (vérifié : l'objet enregistré depuis Blockly les a toujours). La modification « échelle 1 » du premier cours n'est donc pas possible ici ; l'étape 15 change seulement la couleur. **Autre événement : Plus de vies** : **Afficher le tableau des scores**, **Redémarrer le Jeu**.

**Les touches de test.** **Clavier: R (maintenue)** : **Jouer un son**, **Ajouter aux vies** -1, **Redémarrer le niveau**. La maintenir ne coûte qu'une vie, car le redémarrage efface la touche. Sur la dernière vie, **Redémarrer le Jeu** (de Plus de vies) l'emporte sur **Redémarrer le niveau** : le jeu revient au titre. **Touche pressée: N** et **Touche pressée: P** s'exécutent une fois par appui, chacune contenant **Si niveau suivant existe** / **Si niveau précédent existe** (avec **Aller au niveau suivant** / **Aller au niveau précédent**). P au niveau 1 revient à `room_start`, qui est une salle **persistante** : elle n'est pas reconstruite, donc son **Quand créé** ne remet pas le score à zéro.

**Enlever la question de N (étape 14).** Le piège habituel : Blockly déplace un bloc *avec tous les blocs qui sont sous lui*, et un bloc en forme de C avec tout ce que contiennent ses bouches. L'ordre de la fiche l'évite : sortir le bloc Si (son contenu vient avec), mettre **Aller au niveau suivant** dans **Touche pressée: N**, et laisser le bloc Si vide seul sur l'espace de travail. Un bloc isolé n'appartient à aucun événement, donc le jeu voit N avec **Aller au niveau suivant** seul (vérifié dans le moteur avec les blocs modifiés). Au niveau 5, le jeu affiche alors un message en bas de la fenêtre (« Salle suivante : … est la dernière salle… ») au lieu de ne rien faire en silence. Remettre la question, c'est faire les mêmes gestes à l'envers.

**Changer la couleur (étape 15).** Le champ de couleur est du texte : cliquer sur `#ffffff`, taper `#ffff00`, **Entrée**. Vérifié dans le moteur : le score et `Lives:` sont dessinés en jaune.

> **Astuce:** **Projets de référence.** Les téléchargements du cours contiennent l'exemple avec chaque modification faite (bonbons à 10, N sans la question), les mêmes que pour *Labyrinthe 3, niveau par niveau*.

## Vocabulaire introduit

| Terme | Ce que ça veut dire ici |
|---|---|
| Quand détruit | S'exécute quand l'objet est détruit, par n'importe quoi |
| Ajouter à / Définir à | **Ajouter au score** ajoute à la valeur ; **Définir score à** la remplace |
| Si… alors… sinon | Bloc question à deux bouches ; une seule s'exécute |
| Quand dessiner | Dessine à chaque étape ; seulement pour un objet visible |
| Plus de vies | Événement qui s'exécute quand les vies arrivent à 0 |
| Salle persistante | Une salle retrouvée telle qu'on l'a laissée |


## Questions de discussion

- Pourquoi mettre le score dans le **Quand détruit** du bonbon plutôt que dans le bloc de collision du chat ?
- Quelles autres décisions d'un jeu pourraient être un Si… alors… sinon ? (Une porte qui ne s'ouvre qu'avec une clé ; une vie bonus à 1000 points.)
- Pourquoi l'affichage est-il dessiné par un contrôleur à part et pas par le chat ?
- **Tester l'alignement sur la grille** contrôle le bloc en dessous ; **Si niveau suivant existe** contient ses blocs dans ses bouches. Lequel est le plus facile à lire, et pourquoi ?

## Différenciation

- **Soutien :** donnez les images de blocs de la fiche et demandez aux élèves d'entourer le bloc qui s'exécute dans chaque situation de la partie B.
- **Approfondissement :** le défi *Invente* (un bonbon à 50 points) ; un affichage du niveau avec **Dessiner texte**.

## Corrigé de la feuille d'exercices

**Partie A :** 1-C, 2-D, 3-B, 4-A.

**Partie B :** 1. `obj_diamond`, **Quand détruit** (**Ajouter au score** 5). 2. `obj_goal`, **Quand collision avec** `obj_person`, la bouche **alors** (**Aller au niveau suivant**). 3. `controller_main`, **Quand dessiner** (**Afficher vies à x:**). 4. `controller_main`, **Autre événement : Plus de vies**. 5. `obj_goal`, **Quand collision avec** `obj_person`, la bouche **sinon** (**Afficher message**), au niveau 5 seulement.

**Partie C :**

1. Les bonbons détruits par l'explosion d'une bombe au niveau 4 : le chat ne les touche jamais, donc un score placé dans la collision ne serait pas donné (les quatre bonbons que l'explosion supprime ne rapporteraient rien au lieu de 20).
2. Au niveau 2 avec 40 points : P va au niveau précédent ; le niveau 2 n'est pas persistant, il est donc reconstruit avec tous ses bonbons, mais le score appartient à tout le jeu et reste à 40. Espace ne fait rien dans un niveau (seul le contrôleur de la salle de départ y réagit).
3. Au niveau 5, il n'y a pas de salle suivante. Un simple **Aller au niveau suivant** ne ferait rien (le jeu affiche maintenant un message qui le dit) ; avec la question, la bouche sinon termine proprement le jeu avec le message, le bonus et le tableau des scores.

**Parties D et E :** réalisation et bilan.

## Grille d'évaluation : Score, arrivée et contrôleur

| Niveau | Ce que l'élève sait montrer |
|---|---|
| 4 - Complet | Explique pourquoi le score est dans **Quand détruit**, les deux bouches du drapeau, **Quand dessiner** et sa condition de visibilité ; a fait les trois modifications |
| 3 - Fonctionnel | Trouve tous les blocs et explique le Si… alors… sinon ; a fait deux modifications |
| 2 - En partie | Trouve les blocs mais confond alors et sinon, ou **Quand détruit** et la collision |
| 1 - Commencé | A joué au niveau 1 et ouvert l'onglet Blockly des objets |


## Liste de vérification de fin de séance

- [ ] Chaque élève a remis la question sur N
- [ ] Chaque élève sait dire quelle bouche du drapeau s'exécute au niveau 5
- [ ] Notez qui confond les deux contrôleurs (salle de départ et niveaux)
