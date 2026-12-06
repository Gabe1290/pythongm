# Labyrinthe 3 — Leçon 7 : Pousser des rochers dans des trous — Feuille d'exercices

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Worksheet-maze-3-07-level5-blocks_fr.pdf) · [ODT](downloads/Worksheet-maze-3-07-level5-blocks_fr.odt)

**Pour les enseignant·e·s :** [Corrigé](Answer-Key-maze-3-07-level5-blocks_fr)

---

Nom : ______________________________   Date : ______________

Fais cette feuille avec Labyrinthe — Niveau 3 ouvert devant toi.

## Partie A : Les mots

Relie chaque mot à ce qu'il veut dire. Écris la lettre à côté du numéro.

1. `other` ____
2. Vérifier si vide ____
3. Sinon ____
4. Si collision ____

- **A.** Commence les actions à exécuter quand la réponse est non
- **B.** Question : cet objet serait-il touché à cet endroit ?
- **C.** L'autre objet d'une collision
- **D.** Question : cet endroit est-il libre d'objets ?

## Partie B : Que vaut `other.hspeed` ?

Le chat avance à la vitesse 4. Complète les valeurs pour chaque direction.

| Le chat va | `other.hspeed` | `8*other.hspeed` | `8*other.vspeed` |
|---|---|---|---|
| à droite | | | |
| à gauche | | | |
| en haut | | | |
| en bas | | | |


## Partie C : Réfléchis

1. Le chat pousse un rocher vers chacune de ces choses. Écris ce qui arrive au rocher : **avance**, **reste** ou **bouche le trou**.

| Derrière le rocher | Ce qui arrive |
|---|---|
| une case vide | |
| un mur | |
| un autre rocher | |
| un trou | |


2. Dans l'événement du trou, *Détruire une instance* s'applique à **Autre**. Quel objet est détruit, et pourquoi est-ce un autre objet que `other` dans l'événement du rocher ?

<br>

<br>

<br>


3. Le chat a un événement **Collision avec obj_block** qui ne contient qu'un commentaire et *Aligner sur la grille*. Que se passerait-il sans lui, et pourquoi ?

<br>

<br>

<br>


## Partie D : Essaie

- [ ] J'ai bouché les trois trous et atteint le drapeau du haut
- [ ] Je sais lire les dix actions du rocher et dire ce que fait chacune
- [ ] J'ai supprimé l'événement rocher du chat, je l'ai vu se bloquer, et j'ai remis l'événement
- [ ] J'ai essayé `16*` et vu un rocher sauter par-dessus un autre

## Partie E : Bilan

1. Un jeu que je connais où l'on pousse des choses pour résoudre une énigme : ______________________________________
2. Ce qui a été le plus difficile à comprendre avec `other` : ______________________________________
3. Une question que je me pose encore : ______________________________________
