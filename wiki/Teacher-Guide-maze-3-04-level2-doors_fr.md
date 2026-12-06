# Labyrinthe 3 — Leçon 4 : Des portes qui s'ouvrent toutes seules — Guide de l'enseignant·e

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Teacher-Guide-maze-3-04-level2-doors_fr.pdf) · [ODT](downloads/Teacher-Guide-maze-3-04-level2-doors_fr.odt) · [Projets de référence (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Quatrième leçon de *Labyrinthe 3, niveau par niveau* (exemple **Labyrinthe — Niveau 3**). Les élèves doivent avoir fait les leçons 2 (parents) et 3 (questions avec Alors/Sinon).

## Vue d'ensemble

Le niveau 2 ajoute un seul objet, `obj_door`, et il porte trois idées : l'événement **Étape** (du code qui s'exécute à chaque étape, ici 30 fois par seconde), une question qui **compte des instances** (*Tester le nombre d'instances* : reste-t-il 0 `obj_diamond` ?), et un **bloc** (*Début de bloc* … *Fin de bloc*) pour qu'une seule question contrôle deux actions. La porte est aussi une troisième utilisation de l'héritage : enfant de `wall_corner`, elle arrête le chat sans événement propre.

> **Info:** C'est une autre forme de question que celle de la leçon 3. Là, la question du drapeau a des branches Alors/Sinon imbriquées. Ici, dans le style classique de GameMaker, la question contrôle l'action suivante, et le bloc fait de « l'action suivante » un groupe. Les deux apparaissent dans la liste des événements ; cela vaut la peine de les comparer au tableau.

## Durée suggérée (45 minutes)

| Moment | Durée | Ce qui se passe |
|---|---|---|
| Jouer | 5 min | Partie 1 : la porte bloque, puis disparaît après le 20e bonbon |
| La porte est un mur | 5 min | Partie 2, étape 3 : parent `wall_corner` |
| Étape et la question | 15 min | Partie 2, étapes 4 à 8 |
| Modifier | 15 min | Partie 3 : 10 bonbons restants ; enlever le bloc |
| Feuille d'exercices | 5 min | Parties A et B en classe |


## Déroulé étape par étape et difficultés fréquentes

**La porte est un mur.** `obj_door` est solide, avec le parent `wall_corner` : placé sous la porte en (32, 96) et dirigé vers le haut, le chat s'arrête sous la porte et ne peut pas atteindre le drapeau en (32, 32).

**Étape et la question.** Le seul événement est **Étape** : *Tester le nombre d'instances* avec Objet `obj_diamond`, Nombre 0, Comparaison `égal` ; puis *Début de bloc*, *Jouer un son*, *Détruire une instance*, *Fin de bloc*. Le niveau 2 a 20 bonbons. La porte reste tant qu'il reste un bonbon et disparaît à l'étape qui suit le dernier bonbon mangé. Le niveau 3 a quatre portes ; elles s'ouvrent toutes ensemble, puisque chacune pose la même question.

**Idée reçue fréquente :** les élèves pensent que la porte « remarque » le dernier bonbon. Dites clairement que la porte pose la même question 30 fois par seconde et que c'est la réponse qui change ; rien n'est envoyé à la porte.

**Le bloc.** Enlever *Début de bloc* et *Fin de bloc* (partie 3, étape 10) est le moment le plus instructif de la leçon : la question ne contrôle alors que *Jouer un son*, et *Détruire une instance* s'exécute sans condition dès la première étape, si bien que la porte a disparu avant que le joueur bouge. Demandez aux élèves de prédire avant de tester.

**Changer la condition.** Nombre 10 avec Comparaison `inférieur ou égal` ouvre la porte quand il reste 10 bonbons (vérifié : encore fermée avec 11, ouverte avec 10).

> **Astuce:** **Projets de référence.** Les téléchargements du cours contiennent l'exemple avec la porte qui s'ouvre à 10 bonbons, et avec le bloc enlevé.

## Vocabulaire introduit

| Terme | Ce que ça veut dire ici |
|---|---|
| Événement Étape | S'exécute à chaque étape tant que l'objet existe |
| Instance | Un exemplaire d'un objet dans une salle |
| Tester le nombre d'instances | Question qui compte les instances d'un objet |
| Bloc | *Début de bloc* … *Fin de bloc* : un groupe contrôlé par une seule question |


## Questions de discussion

- Est-ce du gaspillage de poser la même question 30 fois par seconde ? Quelle serait l'autre solution ?
- Pourquoi la règle est-elle écrite dans la porte et pas dans le bonbon ?
- Quelles autres règles d'un jeu pourraient être « surveiller jusqu'à ce que ce soit vrai » ? (Gagner quand tous les ennemis ont disparu ; un chronomètre.)
- Pourquoi les quatre portes du niveau 3 s'ouvrent-elles au même moment ?

## Différenciation

- **Soutien :** écrivez les cinq actions au tableau avec des crochets autour du bloc ; jouez la scène (un élève est la porte et demande « reste-t-il des bonbons ? » pendant que d'autres « mangent » des bonbons en papier).
- **Approfondissement :** le défi *Va plus loin* (une porte qui attend les monstres, avec *Tester le nombre d'instances* sur un objet monstre).

## Corrigé de la feuille d'exercices

**Partie A :** 1-D, 2-C, 3-A, 4-B.

**Partie B :** 1. « Reste-t-il exactement 0 bonbon dans la salle ? » 2. *Jouer un son* et *Détruire une instance* (les actions du bloc). 3. La porte elle-même (l'objet qui exécute l'action). 4. `wall_corner` : la porte est son enfant, donc l'événement **Collision avec wall_corner** du chat l'arrête devant la porte.

**Partie C :**

1. 40 s × 30 = environ 1200 fois.
2. Le bloc a été enlevé (*Début de bloc* et *Fin de bloc*). La question ne contrôle alors que *Jouer un son*, donc *Détruire une instance* s'exécute à chaque étape, dès la première.
3. Non : chaque porte est une instance du même `obj_door`, donc chacune exécute le même événement Étape et s'ouvre quand le dernier bonbon a disparu.

**Parties D et E :** réalisation et bilan.

## Grille d'évaluation : Les portes

| Niveau | Ce que l'élève sait montrer |
|---|---|
| 4 - Complet | Explique l'événement Étape, la question et le bloc, et pourquoi la porte arrête le chat ; a fait les deux modifications et prédit le résultat de la suppression du bloc |
| 3 - Fonctionnel | Explique la question et le bloc ; a fait une modification |
| 2 - En partie | Trouve l'événement Étape mais ne sait pas dire pourquoi le bloc est nécessaire |
| 1 - Commencé | A joué au niveau 2 et ouvert `obj_door` |


## Liste de vérification de fin de séance

- [ ] Chaque élève a remis le bloc et la condition de la porte à 0 `égal`
- [ ] Chaque élève sait dire à quelle fréquence s'exécute un événement Étape
- [ ] Notez qui confond encore « l'action suivante » et « le bloc »
