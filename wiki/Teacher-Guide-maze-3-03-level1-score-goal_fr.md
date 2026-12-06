# Labyrinthe 3 — Leçon 3 : Score, arrivée et contrôleur du jeu — Guide de l'enseignant·e

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Teacher-Guide-maze-3-03-level1-score-goal_fr.pdf) · [ODT](downloads/Teacher-Guide-maze-3-03-level1-score-goal_fr.odt) · [Projets de référence (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Troisième leçon de *Labyrinthe 3, niveau par niveau* (exemple **Labyrinthe — Niveau 3**). Les élèves doivent avoir fait les leçons 1 et 2.

## Vue d'ensemble

Niveau 1, deuxième moitié : tout ce qui n'est pas le déplacement. Le bonbon (`obj_diamond`) rapporte des points dans son événement **Destruction**, pas dans sa collision ; le drapeau (`obj_goal`) utilise **Si… Alors… Sinon** pour choisir entre le niveau suivant et la fin du jeu ; et `controller_main`, présent à chaque niveau, dessine le score et les vies dans son événement **Dessin**, réagit à **Plus de vies**, et propose trois touches de test (R, N, P).

> **Info:** L'idée clé est de *choisir où placer le code* : le score dans Destruction (pour que toute façon d'enlever un bonbon compte), les valeurs de départ dans la salle de départ (leçon 1), l'affichage dans un contrôleur placé à chaque niveau.

## Durée suggérée (50 minutes)

| Moment | Durée | Ce qui se passe |
|---|---|---|
| Jouer | 5 min | Partie 1 : manger les quatre bonbons, atteindre le drapeau |
| Bonbons | 10 min | Partie 2, étapes 3 et 4 : événement Destruction, **Relatif** |
| Le drapeau | 10 min | Partie 2, étapes 5 à 7 : Si… Alors… Sinon |
| Le contrôleur | 15 min | Partie 2, étapes 8 à 12 : Dessin, Plus de vies, R, N, P, la salle de départ persistante |
| Modifier | 10 min | Partie 3 |


Pour une séance de 45 minutes, sautez l'étape 15 (les couleurs) et donnez la feuille d'exercices à la maison.

## Déroulé étape par étape et difficultés fréquentes

**Les bonbons.** **Collision avec obj_person** : *Détruire une instance*. **Destruction** : *Définir le score* 5 **Relatif**, *Jouer un son*. Demandez aux élèves de prédire ce que les bombes du niveau 4 font au score avant de le voir : l'explosion détruit quatre bonbons et le score augmente de 20, parce que le score est dans Destruction. Si **Relatif** est décoché, le score est mis à 5 à chaque bonbon et semble bloqué.

**Le drapeau.** *Jouer un son*, puis *Si salle suivante existe* avec une branche **Alors** (*Salle suivante*) et une branche **Sinon** (*Afficher un message*, *Définir le score* 100 **Relatif**, *Afficher le tableau des scores*, *Redémarrer le jeu*). Aux niveaux 1 à 4, c'est la branche Alors ; au niveau 5, la branche Sinon. Le message est écrit en anglais avec `#` comme retour à la ligne et possède une traduction française, que le jeu affiche quand l'IDE est en français. Le jeu recommence dans la salle de départ avec un score de 0.

**Le contrôleur.** `controller_main` n'a pas de sprite mais il est **Visible** : l'événement Dessin d'un objet invisible ne s'exécute pas, et la bande du bas resterait vide (à montrer). Dessin : *Définir la police de dessin* `score_font`, *Définir la couleur de dessin* blanc, *Dessiner le score* en (8, 488) avec la légende `Score: `, *Dessiner du texte* `Lives:` en (128, 488), *Dessiner les vies* en (180, 482) avec `sprite_person` à l'échelle 0.7. **Plus de vies** : *Afficher le tableau des scores*, *Redémarrer le jeu*.

**Les touches de test.** **R** (maintenue) : *Jouer un son*, *Définir les vies* −1 **Relatif**, *Redémarrer la salle*. La maintenir ne coûte qu'une vie, car le redémarrage efface la touche. Sur la dernière vie, *Redémarrer le jeu* (de Plus de vies) l'emporte sur *Redémarrer la salle* : le jeu revient à l'écran titre. **N** et **P** sont des événements **Appui sur une touche**, chacun protégé par *Si salle suivante existe* / *Si salle précédente existe*. P au niveau 1 revient à `room_start`, qui est une salle **persistante** : elle n'est pas reconstruite, donc son événement Création ne remet pas le score à zéro. La partie 3, étape 14, enlève la question sur N ; au niveau 5, le jeu affiche alors un message en bas de la fenêtre (« Salle suivante : … est la dernière salle… Vérifie d'abord avec Si salle suivante existe ») au lieu de ne rien faire en silence.

> **Astuce:** **Projets de référence.** Les téléchargements du cours contiennent l'exemple avec chaque modification faite (bonbons à 10 points, N sans la question).

## Vocabulaire introduit

| Terme | Ce que ça veut dire ici |
|---|---|
| Événement Destruction | S'exécute quand l'objet est détruit, par n'importe quoi |
| Relatif | Ajoute à la valeur ; décoché, il la remplace |
| Si… Alors… Sinon | Question à deux branches ; exactement une s'exécute |
| Événement Dessin | Dessine à chaque étape ; seulement pour un objet visible |
| Plus de vies | Événement qui s'exécute quand les vies arrivent à 0 |
| Salle persistante | Une salle retrouvée telle qu'on l'a laissée |


## Questions de discussion

- Pourquoi mettre le score dans l'événement Destruction du bonbon plutôt que dans la collision du chat ?
- Quelles autres décisions d'un jeu pourraient être un Si… Alors… Sinon ? (Une porte qui ne s'ouvre qu'avec une clé ; une vie bonus à 1000 points.)
- Pourquoi l'affichage est-il dessiné par un contrôleur séparé et pas par le chat ?
- Que devrait faire une touche de test comme N quand il n'y a pas de niveau suivant ? Le « rien » silencieux suffisait-il ?

## Différenciation

- **Soutien :** donnez les trois images d'événements de la fiche et demandez aux élèves d'entourer l'événement qui s'exécute dans chaque situation de la partie B.
- **Approfondissement :** le défi *Invente* (un bonbon à 50 points) ; un affichage du niveau avec *Dessiner du texte*.

## Corrigé de la feuille d'exercices

**Partie A :** 1-C, 2-D, 3-B, 4-A.

**Partie B :** 1. `obj_diamond`, événement **Destruction** (*Définir le score* 5 **Relatif**). 2. `obj_goal`, **Collision avec obj_person**, branche **Alors** (*Salle suivante*). 3. `controller_main`, événement **Dessin** (*Dessiner les vies*). 4. `controller_main`, **Plus de vies**. 5. `obj_goal`, **Collision avec obj_person**, branche **Sinon** (*Afficher un message*), au niveau 5 seulement.

**Partie C :**

1. Les bonbons détruits par l'explosion des bombes au niveau 4 : le chat ne les touche jamais, donc un score placé dans la collision ne serait pas donné (les quatre bonbons enlevés par l'explosion ne rapporteraient rien au lieu de 20).
2. Au niveau 2 avec 40 points : P va au niveau précédent ; le niveau 2 n'est pas persistant, il est donc reconstruit avec tous ses bonbons, mais le score appartient à tout le jeu et reste à 40. Espace ne fait rien dans un niveau (seul le contrôleur de la salle de départ y réagit).
3. Au niveau 5, il n'y a pas de salle suivante. Un simple *Salle suivante* ne ferait rien (le jeu affiche maintenant un message qui le dit) ; avec la question, la branche Sinon termine correctement le jeu avec le message, le bonus et le tableau des scores.

**Parties D et E :** réalisation et bilan.

## Grille d'évaluation : Score, arrivée et contrôleur

| Niveau | Ce que l'élève sait montrer |
|---|---|
| 4 - Complet | Explique pourquoi le score est dans Destruction, les deux branches du drapeau, l'événement Dessin et sa condition de visibilité ; a fait les trois modifications |
| 3 - Fonctionnel | Trouve tous les événements et explique le Si… Alors… Sinon ; a fait deux modifications |
| 2 - En partie | Trouve les événements mais confond Alors et Sinon, ou Destruction et Collision |
| 1 - Commencé | A joué au niveau 1 et ouvert les objets |


## Liste de vérification de fin de séance

- [ ] Chaque élève a remis la question sur N
- [ ] Chaque élève sait dire quelle branche du drapeau s'exécute au niveau 5
- [ ] Notez qui confond les deux contrôleurs (salle de départ et niveaux)
