# Labyrinthe 3 avec Blockly — Leçon 5 : Les monstres — Feuille d'exercices

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Worksheet-maze-3-blockly-05-level3-monsters_fr.pdf) · [ODT](downloads/Worksheet-maze-3-blockly-05-level3-monsters_fr.odt)

**Pour les enseignant·e·s :** [Corrigé](Answer-Key-maze-3-blockly-05-level3-monsters_fr)

---

Nom : ______________________________   Date : ______________

Fais cette feuille avec Labyrinthe — Niveau 3 ouvert devant toi, dans l'onglet Blockly.

## Partie A : Les mots

Relie chaque mot à ce qu'il veut dire. Écris la lettre à côté du numéro.

1. Au hasard ____
2. Expression ____
3. Vérifier Vide ____
4. Quitter l'événement ____

- **A.** Arrête les blocs restants de l'événement
- **B.** Un calcul que fait le jeu, comme `32/6`
- **C.** Choisi par le sort
- **D.** Un bloc question : un endroit est-il libre d'objets ?

## Partie B : Quel monstre ?

Écris `monster_lr`, `monster_ud` ou `monster_all`.

1. Part vers le haut ou vers le bas : ______________________
2. Utilise **Inverser mouvement horizontal** devant les murs : ______________________
3. Peut partir dans quatre directions : ______________________
4. Utilise **Quitter l'événement** : ______________________
5. Ne se déplace que sur une ligne horizontale : ______________________

## Partie C : Réfléchis

1. Complète le tableau pour un `monster_all` qui va **à droite** et touche un mur.

| Haut | Bas | Où il va |
|---|---|---|
| libre | libre | |
| bloqué | libre | |
| bloqué | bloqué | |


2. Le chat a trois blocs de collision identiques avec les monstres. Quel est le problème, et comment un objet parent le résout-il ?

<br>

<br>

<br>


3. Un `monster_lr` touche une porte fermée. Que se passe-t-il, et pourquoi ? Que se passe-t-il au même endroit une fois la porte ouverte ?

<br>

<br>

<br>


## Partie D : Essaie

- [ ] J'ai regardé les six monstres et je les ai classés en trois sortes
- [ ] Je sais lire les sept blocs de `monster_all` et dire ce que fait chacun
- [ ] J'ai changé la vitesse d'un monstre dans son bloc texte
- [ ] J'ai remplacé les trois blocs de collision du chat avec les monstres par un seul, grâce à `obj_monster`

## Partie E : Bilan

1. Un jeu que je connais où des ennemis « essaient des directions à la suite » : ______________________________________
2. Ce qui a été le plus difficile à comprendre dans `monster_all` : ______________________________________
3. Une question que je me pose encore : ______________________________________
