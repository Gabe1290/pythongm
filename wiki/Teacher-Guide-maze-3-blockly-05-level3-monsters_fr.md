# Labyrinthe 3 avec Blockly — Leçon 5 : Les monstres — Guide de l'enseignant·e

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Teacher-Guide-maze-3-blockly-05-level3-monsters_fr.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-05-level3-monsters_fr.odt) · [Projets de référence (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Cinquième leçon de *Labyrinthe 3 avec Blockly* (exemple **Labyrinthe — Niveau 3**). Les élèves doivent avoir fait les leçons 1 à 4. La même leçon avec la liste des événements est la leçon 5 de *Labyrinthe 3, niveau par niveau*.

## Vue d'ensemble

Le niveau 3 ajoute trois objets monstres. `monster_lr` et `monster_ud` partent dans une direction au hasard sur un axe et rebondissent sur les murs avec **Inverser mouvement horizontal** / **Inverser mouvement vertical**. `monster_all` part dans l'une des quatre directions et, devant un mur, suit une **chaîne de décisions** : essayer un quart de tour, vérifier que le passage est libre, s'arrêter si c'est le cas (**Quitter l'événement**) ; sinon essayer l'autre quart de tour ; sinon faire demi-tour. La leçon se termine par une réorganisation du code : les trois blocs de collision identiques du chat avec les monstres n'en font plus qu'un, grâce à un nouvel objet parent.

> **Info:** Lien avec les mathématiques : les directions en degrés (0 droite, 90 haut, 180 gauche, 270 bas) et l'addition d'angles. `direction+90` puis `direction+180` font +270 au total, comme −90 : le deuxième essai est l'autre quart de tour.

## Durée suggérée (50 minutes)

| Moment | Durée | Ce qui se passe |
|---|---|---|
| Observer | 5 min | Partie 1 : classer les six monstres en trois sortes |
| Départ au hasard, rebonds | 10 min | Partie 2, étapes 3 à 6 |
| La chaîne de décisions | 15 min | Partie 2, étape 7, avec le tableau de la partie C, question 1, au tableau |
| Les blocs en triple | 5 min | Partie 2, étape 8 |
| Réorganiser | 15 min | Partie 3, étape 10 |


Pour une séance de 45 minutes, faites l'étape 10 en démonstration.

## Déroulé étape par étape et difficultés fréquentes

**Départ au hasard.** Le **Quand créé** de chaque monstre contient un seul bloc **Déplacer** avec plusieurs cases cochées et, branché sur **à vitesse**, un bloc texte vert `32/6` (≈ 5,33 pixels par étape). Avec plusieurs cases cochées, une direction est choisie au hasard (vérifié : sur une douzaine de lancements, `monster_lr` part à gauche ou à droite, `monster_ud` en haut ou en bas, `monster_all` dans les quatre directions). La vitesse ne divise pas 32, donc les monstres ne sont pas sur la grille ; ils n'en ont pas besoin, puisqu'ils ne s'arrêtent jamais. Pourquoi un bloc texte et pas un bloc nombre ? Un bloc nombre ne peut pas contenir `32/6` ; un texte contient n'importe quelle expression, et le jeu la calcule.

**Les rebonds.** `monster_lr` : **Quand collision avec** `wall_corner` → **Inverser mouvement horizontal** ; `monster_ud` → **Inverser mouvement vertical**. Les portes fermées sont des enfants de `wall_corner`, donc un monstre rebondit sur une porte fermée (mesuré : un `monster_lr` venant de la gauche fait demi-tour avant x 160) et passe au-delà une fois la porte ouverte.

**La chaîne de décisions.** Le bloc de collision de `monster_all` contient, de haut en bas : **Définir direction et vitesse** `direction+90` ; **Vérifier Vide** (`hspeed`, `vspeed`, **Relatif:** coché, `solide`) ; **Quitter l'événement** ; **Définir direction et vitesse** `direction+180` ; **Vérifier Vide** ; **Quitter l'événement** ; **Définir direction et vitesse** `direction-90`. **Vérifier Vide** est un bloc question plat qui contrôle le bloc en dessous, exactement comme la question de la porte à la leçon 4. Vérifié dans le jeu pour un monstre qui va à droite vers un mur : les deux côtés libres → il tourne vers le haut ; le haut bloqué → il tourne vers le bas ; cul-de-sac → il fait demi-tour. Erreur fréquente quand les élèves expérimentent : décocher **Relatif:** fait regarder **Vérifier Vide** un point fixe près du coin en haut à gauche, qui est toujours un mur, donc le monstre fait toujours demi-tour.

**Changer la vitesse (étape 9).** Cliquer sur le texte `32/6` et taper `32/4` (8 pixels par étape ; vérifié dans le moteur avec le bloc modifié ainsi).

**La réorganisation (étape 10).** Le chat a trois blocs de collision (avec `monster_all`, `monster_ud`, `monster_lr`), chacun **Jouer un son**, **Ajouter aux vies** -1, **Redémarrer le niveau**. Dans Blockly, la réorganisation se fait sans copier-coller : créer `obj_monster` (sans sprite, sans événement), en faire le parent des trois monstres, puis sur l'un des trois blocs du chat, changer la liste déroulante pour `obj_monster` et faire glisser les deux autres sur la corbeille (un bloc d'événement part avec tout ce qu'il contient). L'objet doit être créé **avant** de changer la liste déroulante : créer un objet met à jour les listes déroulantes des onglets Blockly ouverts. Toute la réorganisation, avec exactement ces modifications de blocs, a été vérifiée dans le moteur : il reste un seul événement de collision, et chaque sorte de monstre coûte toujours une vie. Demandez : et si on ajoute un quatrième monstre ? (On lui donne le parent, rien d'autre.)

> **Astuce:** **Projets de référence.** Les téléchargements du cours contiennent l'exemple après la réorganisation, et avec `monster_lr` à la vitesse `32/4`, les mêmes que pour *Labyrinthe 3, niveau par niveau*.

## Vocabulaire introduit

| Terme | Ce que ça veut dire ici |
|---|---|
| Au hasard | L'une des directions cochées, choisie par le sort |
| Expression | `32/6`, `direction+90` : calculées par le jeu |
| `direction` | Direction du mouvement en degrés |
| Vérifier Vide | Bloc question : cet endroit est-il libre d'objets solides ? |
| Quitter l'événement | Arrête le reste de l'événement |
| Réorganiser le code | Réécrire le code pour qu'il fasse la même chose, mais mieux |


## Questions de discussion

- Pourquoi `monster_all` a-t-il besoin de **Quitter l'événement** après chaque question ?
- Quel monstre est le plus dangereux, et pourquoi ?
- Le chat pourrait-il utiliser la même chaîne de décisions ? Comment serait le jeu ?
- Après la réorganisation, que faut-il changer pour ajouter une nouvelle sorte de monstre ?

## Différenciation

- **Soutien :** imprimez les sept blocs de `monster_all` découpés en bandes et laissez les élèves les remettre dans l'ordre ; dessinez les trois situations devant un mur avec des flèches.
- **Approfondissement :** le défi *Va plus loin* (un monstre qui tourne d'abord de l'autre côté) ; le défi *Invente* (un monstre effrayé après un bonbon).

## Corrigé de la feuille d'exercices

**Partie A :** 1-C, 2-B, 3-D, 4-A.

**Partie B :** 1. `monster_ud`. 2. `monster_lr`. 3. `monster_all`. 4. `monster_all`. 5. `monster_lr`.

**Partie C :**

1. Haut libre, bas libre : il va **vers le haut** (le premier quart de tour, `direction+90`, est libre, **Quitter l'événement** arrête). Haut bloqué, bas libre : il va **vers le bas** (le deuxième essai). Les deux bloqués : il **repart vers la gauche** (`direction-90` après les deux essais ratés).
2. Les trois mêmes blocs sont écrits trois fois : chaque changement (un autre son, deux vies au lieu d'une) doit être fait trois fois, et un quatrième monstre demanderait un quatrième bloc. Avec `obj_monster` comme parent des trois monstres, un seul **Quand collision avec** `obj_monster` fonctionne pour tous, et pour tout nouvel enfant.
3. Il rebondit : la porte est un enfant de `wall_corner`, donc le **Quand collision avec** `wall_corner` du monstre exécute **Inverser mouvement horizontal**. Une fois la porte ouverte (plus de bonbons), il n'y a plus rien à cet endroit, et le monstre passe.

**Parties D et E :** réalisation et bilan. Partie 3, étape 9 : `32/4` fait 8 pixels par étape.

## Grille d'évaluation : Les monstres

| Niveau | Ce que l'élève sait montrer |
|---|---|
| 4 - Complet | Explique le départ au hasard, les rebonds et la chaîne de décisions avec **Quitter l'événement** ; a terminé la réorganisation et testé les trois monstres |
| 3 - Fonctionnel | Explique les rebonds et la chaîne ; a commencé la réorganisation |
| 2 - En partie | Classe les monstres en sortes et trouve leurs blocs, mais ne sait pas expliquer la chaîne |
| 1 - Commencé | A joué au niveau 3 et ouvert l'onglet Blockly d'un monstre |


## Liste de vérification de fin de séance

- [ ] Dans le projet réorganisé de chaque élève, chaque monstre coûte toujours une vie
- [ ] Chaque élève sait dire ce que fait **Quitter l'événement**
- [ ] Notez qui a besoin de revoir l'idée « une question contrôle le bloc suivant »
