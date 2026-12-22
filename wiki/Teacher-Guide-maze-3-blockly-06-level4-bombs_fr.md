# Labyrinthe 3 avec Blockly — Leçon 6 : Les plaques et les bombes — Guide de l'enseignant·e

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Teacher-Guide-maze-3-blockly-06-level4-bombs_fr.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-06-level4-bombs_fr.odt) · [Projets de référence (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Sixième leçon de *Labyrinthe 3 avec Blockly* (exemple **Labyrinthe — Niveau 3**). Les élèves doivent avoir fait les leçons 3 (le **Quand détruit** d'un bonbon donne des points) et 4 (les portes). La même leçon avec la liste des événements est la leçon 6 de *Labyrinthe 3, niveau par niveau*.

## Vue d'ensemble

Le niveau 4 ajoute trois objets. `obj_trigger` (une plaque) exécute, dans **Quand collision avec** `obj_person`, **Jouer un son**, **Changer d'instance** (en `obj_explosion`, **Exécuter les événements:** coché) et **Détruire cette instance**. `obj_bomb` n'a aucun bloc. `obj_explosion` s'écarte de 200 pixels avec **Sauter à x:**, exécute **Détruire à une position** (`non solide`, rayon 64) en visant le milieu de la case de la bombe, revient, et se supprime dans **Autre événement : Fin de l'animation**. Les deux idées de la leçon : une action peut **s'appliquer à** d'autres objets, et un bloc qui touche « tout ce qui est à portée » peut toucher l'objet qui l'exécute.

> WARNING: **S'applique à n'est pas montré sur les blocs.** Le bloc **Changer d'instance** agit sur **Objet :** `obj_bomb`, mais le bloc Blockly n'a pas de champ pour cela : il ne peut ni montrer ni changer **S'applique à**. Il le garde : modifier un autre champ du bloc, ou enregistrer, le laisse inchangé (vérifié par un aller-retour dans la vraie page Blockly). Les élèves le voient dans l'onglet **📋 Liste des événements** (étape 4). Un bloc **Changer d'instance** pris neuf dans la boîte à outils s'applique à l'objet qui l'exécute, la plaque.

> **Info:** Lien avec les mathématiques : le rayon est une distance, `√(dx² + dy²)`. Elle est mesurée jusqu'à la position de chaque instance, son coin en haut à gauche, pas son milieu ; c'est pourquoi la petite explosion de l'étape 13 n'est pas symétrique.

## Durée suggérée (45 minutes)

| Moment | Durée | Ce qui se passe |
|---|---|---|
| Jouer | 5 min | Partie 1 |
| La plaque et S'applique à | 10 min | Partie 2, étapes 3 à 6 |
| L'explosion | 15 min | Partie 2, étapes 7 à 11, avec la partie C, question 1, au tableau |
| La deuxième plaque | 5 min | Partie 2, étape 12 |
| Modifier | 10 min | Partie 3, étapes 13 et 14 |


## Déroulé étape par étape et difficultés fréquentes

**La plaque.** Au niveau 4, le chat part de (32, 416) et la plaque proche est deux cases à droite, en (96, 416) ; les bombes sont en (64, 64) et (384, 64), chacune à côté d'un passage bouché par deux bonbons. **Changer d'instance** appliqué à **Objet :** `obj_bomb` change **toutes** les bombes de la salle d'un coup. Avec **Exécuter les événements:** coché, le **Quand créé** de la nouvelle explosion s'exécute ; c'est lui qui fait les dégâts. Vérifié dans le jeu : les deux bombes deviennent des explosions à la même étape, les quatre bonbons des passages disparaissent, le score monte de 20, et il reste une plaque.

**L'explosion.** Son **Quand créé** contient **Sauter à x:** -200 **y:** -200 **relatif** ; **Détruire à une position** **Objet:** `non solide`, **X:** `200+16`, **Y:** `200+16`, **Relatif:** coché, **Rayon:** 64 ; **Sauter à x:** 200 **y:** 200 **relatif**. Le point visé est le milieu de la case de la bombe. **Détruire à une position** avec `non solide` détruit toutes les instances non solides à portée, l'explosion comprise ; se tenir à 200 pixels pendant le tir la met hors de portée. L'animation a 16 images ; l'explosion reste à l'écran 16 étapes (environ une demi-seconde à la vitesse de salle 30), puis **Autre événement : Fin de l'animation** exécute **Détruire cette instance**.

**La profondeur.** La bombe a la profondeur 10 et l'explosion −10 (une profondeur plus basse est dessinée devant). Les élèves la voient dans le champ **Profondeur** de l'éditeur d'objet, à côté de Parent. S'ils demandent pourquoi l'explosion recouvre les murs (profondeur 0), ouvrez `obj_explosion` ensemble : avec une profondeur de 20, l'explosion est dessinée derrière les murs.

**La deuxième plaque.** Elle est derrière la porte en bas à droite (leçon 4 : la porte s'ouvre quand les dix bonbons du milieu sont mangés). Elle exécute les mêmes blocs, mais il ne reste alors plus de bombe, donc **Changer d'instance** n'a rien à changer. Vérifié : la plaque disparaît et rien n'explose.

**Modifier (étapes 13 et 14).** Étape 13 : cliquer sur le **64** après **Rayon:** et taper 32. Étape 14 : clic droit sur chaque bloc **Sauter à x:**, puis **Supprimer le bloc** (faire glisser le premier emmènerait les blocs qui sont sous lui), puis mettre **X:** et **Y:** de **Détruire à une position** à `16`. Les deux modifications, faites exactement ainsi dans la vraie page Blockly, ont été vérifiées dans le moteur : avec le rayon 32, le bonbon du passage tout à gauche reste ; sans les sauts, les bonbons disparaissent toujours mais l'explosion n'apparaît jamais, pas même une image.

**Erreurs fréquentes** (toutes vérifiées dans le jeu) :
- Un bloc **Changer d'instance** pris dans la boîte à outils (pour remplacer un bloc supprimé) s'applique à la plaque elle-même : la plaque devient une explosion, juste sous le chat, et l'explosion fait disparaître le chat ; les bombes restent. Corrigez-le dans la **📋 Liste des événements** : double-cliquez sur *Changer d'instance* et réglez **S'applique à** sur **Objet :** `obj_bomb`.
- **Exécuter les événements:** décoché : les explosions apparaissent mais leur **Quand créé** ne s'exécute jamais, donc rien n'est effacé (la **Fin de l'animation** les supprime quand même).
- **Autre événement : Fin de l'animation** supprimé : les explosions restent à l'écran pour toujours.

> **Astuce:** **Projets de référence.** Les téléchargements du cours contiennent l'exemple avec **Rayon** 32, et sans les sauts, comme pour *Labyrinthe 3, niveau par niveau*.

## Vocabulaire introduit

| Terme | Ce que ça veut dire ici |
|---|---|
| S'applique à | Sur quel objet agit une action : Soi-même, Autre, ou toutes les instances d'un Objet (réglé dans la liste des événements, pas sur le bloc) |
| Changer d'instance | Transforme des instances en un autre objet, au même endroit |
| Exécuter les événements | Sur Changer d'instance : exécute le **Quand créé** du nouvel objet |
| Non solide | Toute instance dont l'objet n'est pas Solide |
| Rayon | Distance en pixels autour du point visé |
| Fin de l'animation | Événement exécuté quand l'animation du sprite atteint sa dernière image |


## Questions de discussion

- Pourquoi la bombe n'a-t-elle besoin d'aucun bloc ?
- Qu'est-ce qu'une plaque pourrait changer d'autre ? (Des portes en sol, des monstres en bonbons…)
- S'écarter est-il le seul moyen d'empêcher l'explosion de se détruire ? (Un filtre sur un seul objet : `obj_diamond`.) Pourquoi l'auteur a-t-il peut-être choisi `non solide` ?
- Que se passerait-il si un monstre se trouvait à côté d'une bombe au moment de l'explosion ?
- Pourquoi les blocs laissent-ils peut-être **S'applique à** de côté ? Est-ce un problème ?

## Différenciation

- **Soutien :** jouez la scène : un·e élève est la plaque, deux sont des bombes ; la plaque dit « toutes les bombes : devenez des explosions ». Puis dessinez le cercle de l'explosion sur du papier quadrillé.
- **Approfondissement :** le défi *Va plus loin* (des bombes changées en bonbons : changer la liste **Changer en:**) ; le défi *Invente* (deux objets bombes, une plaque par côté).

## Corrigé de la feuille d'exercices

**Partie A :** 1-C, 2-D, 3-A, 4-B.

**Partie B :** 1. `obj_bomb`. 2. `obj_trigger`. 3. `obj_explosion`. 4. `obj_explosion`. 5. `obj_trigger`.

**Partie C :**

1. 1 : **Sauter à x:** -200 **y:** -200 **relatif** : s'écarter de 200 pixels vers la gauche et vers le haut. 2 : **Détruire à une position** `non solide`, `200+16`, `200+16`, **Relatif:** coché, rayon 64 : détruire toutes les instances non solides près du milieu de la case de la bombe. 3 : **Sauter à x:** 200 **y:** 200 **relatif** : revenir.
2. L'explosion est non solide elle aussi, donc elle se détruirait tout de suite et on ne la verrait jamais. Elle s'écarte de 200 pixels, tire sur un point situé à 200+16 pixels de là (de nouveau sur la case de la bombe), et revient.
3. Dans l'onglet **📋 Liste des événements**, en double-cliquant sur *Changer d'instance* : **S'applique à** vaut **Objet :** `obj_bomb`.
4. La première plaque a déjà changé les deux bombes en explosions, qui se sont supprimées. **Changer d'instance** s'applique à toutes les `obj_bomb`, et il n'en reste aucune.

**Parties D et E :** réalisation et bilan. Partie 3, étape 13 : le bonbon tout à gauche, en (32, 96), reste. La distance est mesurée jusqu'au coin en haut à gauche de chaque bonbon : celui-là est à environ 51 pixels du point visé (80, 80) ; les trois autres sont à environ 23 pixels du leur.

## Grille d'évaluation : Les plaques et les bombes

| Niveau | Ce que l'élève sait montrer |
|---|---|
| 4 - Complet | Explique S'applique à, Exécuter les événements et pourquoi l'explosion s'écarte ; a fait les deux modifications et explique quel bonbon reste |
| 3 - Fonctionnel | Explique S'applique à et les sauts ; a fait une modification |
| 2 - En partie | Trouve les trois objets et leurs blocs, mais ne sait pas expliquer les sauts |
| 1 - Commencé | A joué au niveau 4 et ouvert la plaque |


## Liste de vérification de fin de séance

- [ ] La copie de chaque élève a retrouvé l'explosion d'origine (les deux sauts)
- [ ] Chaque élève sait dire ce que veut dire **S'applique à**, et où le voir
- [ ] Notez qui a besoin de revoir l'idée « une action peut toucher son propre objet »
