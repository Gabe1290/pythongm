# Labyrinthe 3 — Leçon 5 : Les monstres — Guide de l'enseignant·e

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Teacher-Guide-maze-3-05-level3-monsters_fr.pdf) · [ODT](downloads/Teacher-Guide-maze-3-05-level3-monsters_fr.odt) · [Projets de référence (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Cinquième leçon de *Labyrinthe 3, niveau par niveau* (exemple **Labyrinthe — Niveau 3**). Les élèves doivent avoir fait les leçons 2 (parents) et 4 (une question contrôle l'action suivante).

## Vue d'ensemble

Le niveau 3 ajoute trois objets monstres. `monster_lr` et `monster_ud` partent dans une direction au hasard sur un axe et rebondissent sur les murs avec *Inverser horizontalement* / *Inverser verticalement*. `monster_all` part dans l'une des quatre directions et, contre un mur, suit une **chaîne de décisions** : essayer un quart de tour, vérifier que le passage est libre, s'arrêter si c'est le cas (*Quitter l'événement*) ; sinon essayer l'autre quart de tour ; sinon faire demi-tour. La leçon se termine par une réorganisation du code : les trois événements de collision identiques du chat avec les monstres deviennent un seul, grâce à un nouvel objet parent.

> **Info:** Lien avec les mathématiques : les directions en degrés (0 droite, 90 haut, 180 gauche, 270 bas) et l'addition d'angles. `direction+90` puis `direction+180` font +270 au total, comme −90 : le deuxième essai est l'autre quart de tour.

## Durée suggérée (50 minutes)

| Moment | Durée | Ce qui se passe |
|---|---|---|
| Observer | 5 min | Partie 1 : classer les six monstres en trois sortes |
| Départ au hasard, demi-tour | 10 min | Partie 2, étapes 3 à 6 |
| La chaîne de décisions | 15 min | Partie 2, étape 7, avec le tableau de la partie C, question 1, au tableau |
| Les événements en double | 5 min | Partie 2, étape 8 |
| Réorganiser | 15 min | Partie 3, étape 10 |


Pour une séance de 45 minutes, faites l'étape 10 en démonstration.

## Déroulé étape par étape et difficultés fréquentes

**Départ au hasard.** L'événement **Création** de chaque monstre est un seul *Commencer à bouger (direction)* avec plusieurs directions cochées et la vitesse `32/6` (≈ 5,33 pixels par étape) ; avec plusieurs directions cochées, l'une est choisie au hasard (vérifié : sur une douzaine de parties, `monster_lr` part à gauche ou à droite, `monster_ud` en haut ou en bas, `monster_all` dans les quatre directions). La vitesse ne divise pas 32, donc les monstres ne sont pas sur la grille ; ils n'en ont pas besoin, puisqu'ils ne s'arrêtent jamais.

**Demi-tour.** `monster_lr` : **Collision avec wall_corner** → *Inverser horizontalement* ; `monster_ud` → *Inverser verticalement*. Les portes fermées sont des enfants de `wall_corner`, donc un monstre rebondit sur une porte fermée (mesuré : un `monster_lr` venant de la gauche fait demi-tour avant x 160) et continue au-delà une fois la porte ouverte.

**La chaîne de décisions.** L'événement de collision de `monster_all` : *Définir direction et vitesse* `direction+90` ; *Vérifier si vide* (`hspeed`, `vspeed`, **Relatif**, `solide`) ; *Quitter l'événement* ; *Définir direction et vitesse* `direction+180` ; *Vérifier si vide* ; *Quitter l'événement* ; *Définir direction et vitesse* `direction-90`. *Vérifier si vide* est une question qui contrôle l'action suivante, exactement comme la question de la porte à la leçon 4. Vérifié dans le jeu pour un monstre qui va à droite contre un mur : les deux côtés libres → il tourne vers le haut ; le haut bloqué → il tourne vers le bas ; impasse → il fait demi-tour. Erreur fréquente quand les élèves expérimentent : décocher **Relatif** fait regarder *Vérifier si vide* à un point fixe près du coin en haut à gauche, qui est toujours un mur, donc le monstre fait toujours demi-tour.

**La réorganisation.** Le chat a trois événements de collision (avec `monster_all`, `monster_ud`, `monster_lr`), chacun *Jouer un son*, *Définir les vies* −1 **Relatif**, *Redémarrer la salle*. Avec un nouvel objet `obj_monster` (sans sprite, sans événement) comme parent des trois monstres, une seule **Collision avec obj_monster** remplace les trois (vérifié : chaque sorte coûte toujours une vie). Utilisez le copier-coller de la liste des événements pour déplacer les actions. Demandez : et si on ajoute un quatrième monstre ? (On lui donne le parent, rien d'autre.)

> **Astuce:** **Projets de référence.** Les téléchargements du cours contiennent l'exemple après la réorganisation, et avec `monster_lr` à la vitesse `32/4`.

## Vocabulaire introduit

| Terme | Ce que ça veut dire ici |
|---|---|
| Au hasard | Une des directions cochées, choisie par le sort |
| Expression | `32/6`, `direction+90` : calculés par le jeu |
| `direction` | Direction du mouvement en degrés |
| Vérifier si vide | Question : cet endroit est-il libre d'objets solides ? |
| Quitter l'événement | Arrête le reste de l'événement |
| Réorganisation (refactoring) | Réécrire du code pour qu'il fasse la même chose, en mieux |


## Questions de discussion

- Pourquoi `monster_all` a-t-il besoin de *Quitter l'événement* après chaque question ?
- Quel monstre est le plus dangereux, et pourquoi ?
- Le chat pourrait-il utiliser la même chaîne de décisions ? Comment serait-ce à jouer ?
- Après la réorganisation, que faut-il changer pour ajouter une nouvelle sorte de monstre ?

## Différenciation

- **Soutien :** donnez les sept actions sur des cartes et laissez les élèves les remettre dans l'ordre ; dessinez les trois situations de mur avec des flèches.
- **Approfondissement :** le défi *Va plus loin* (un monstre qui tourne d'abord de l'autre côté) ; le défi *Invente* (un monstre effrayé après un bonbon).

## Corrigé de la feuille d'exercices

**Partie A :** 1-C, 2-B, 3-D, 4-A.

**Partie B :** 1. `monster_ud`. 2. `monster_lr`. 3. `monster_all`. 4. `monster_all`. 5. `monster_lr`.

**Partie C :**

1. Haut libre, bas libre : il part **vers le haut** (le premier quart de tour, `direction+90`, est libre, *Quitter l'événement* arrête). Haut bloqué, bas libre : il part **vers le bas** (le deuxième essai). Les deux bloqués : il repart **vers la gauche** (`direction-90` après les deux essais ratés).
2. Les trois mêmes actions sont écrites trois fois : tout changement (un autre son, deux vies au lieu d'une) doit être fait trois fois, et un quatrième monstre demanderait un quatrième événement. Avec `obj_monster` comme parent des trois monstres, une seule **Collision avec obj_monster** fonctionne pour tous, et pour tout nouvel enfant.
3. Il rebondit : la porte est un enfant de `wall_corner`, donc la **Collision avec wall_corner** du monstre exécute *Inverser horizontalement*. Une fois la porte ouverte (plus de bonbons), il n'y a plus rien à cet endroit, et le monstre passe.

**Parties D et E :** réalisation et bilan. Partie 3, étape 9 : `32/4` font 8 pixels par étape.

## Grille d'évaluation : Les monstres

| Niveau | Ce que l'élève sait montrer |
|---|---|
| 4 - Complet | Explique le départ au hasard, le demi-tour et la chaîne de décisions avec *Quitter l'événement* ; a terminé la réorganisation et testé les trois monstres |
| 3 - Fonctionnel | Explique le demi-tour et la chaîne ; a commencé la réorganisation |
| 2 - En partie | Classe les monstres et trouve leurs événements, mais ne sait pas expliquer la chaîne |
| 1 - Commencé | A joué au niveau 3 et ouvert un monstre |


## Liste de vérification de fin de séance

- [ ] Le projet réorganisé de chaque élève coûte toujours une vie pour chaque monstre
- [ ] Chaque élève sait dire ce que fait *Quitter l'événement*
- [ ] Notez qui a besoin de revoir l'idée « une question contrôle l'action suivante »
