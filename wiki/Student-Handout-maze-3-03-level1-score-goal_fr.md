# Labyrinthe 3 — Leçon 3 : Score, arrivée et contrôleur du jeu

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Student-Handout-maze-3-03-level1-score-goal_fr.pdf) · [ODT](downloads/Student-Handout-maze-3-03-level1-score-goal_fr.odt)

---

## Comment utiliser cette fiche

Garde **Labyrinthe — Niveau 3** ouvert à côté de cette fiche. Tu joues, tu regardes à l'intérieur, tu modifies quelque chose et tu testes. Coche chaque case quand c'est fait, et vérifie la ligne **Tu dois savoir** à la fin de chaque partie. Si quelque chose ne marche pas, regarde **Bloqué·e ?** avant d'appeler ton enseignant·e.

## Ce que tu vas apprendre

Comment le jeu compte les points, ce qui se passe quand tu atteins le drapeau, et comment un seul objet invisible dessine le score et les vies en bas de chaque niveau. Tu vas aussi rencontrer la question la plus fréquente en programmation : **Si… Alors… Sinon**.

![Le niveau 1, avec le score et les vies en bas](images/handouts/maze_3_03_level1_score_goal/level1_hud.png)

## Partie 1 : Joue

- [ ] **1.** Appuie sur **F5**, puis sur **Espace**. Mange un bonbon : le score en bas augmente de 5. Mange les quatre bonbons du niveau 1, puis atteins le drapeau rouge en haut à gauche : tu passes au niveau 2.
- [ ] **2.** Regarde la bande du bas : `Score:`, puis `Lives:` et trois petits chats. Le niveau mesure 480×512 pixels : un labyrinthe de 480×480 et une bande de 32 pixels en dessous.

## Partie 2 : Explore

### Un bonbon rapporte des points quand il est détruit

![Les événements de obj_diamond](images/handouts/maze_3_03_level1_score_goal/events_obj_diamond_fr.png)

- [ ] **3.** Ouvre `obj_diamond` (le bonbon). **Collision avec obj_person** contient une seule action : *Détruire une instance*. Le bonbon se supprime lui-même quand le chat le touche.
- [ ] **4.** L'événement **Destruction** s'exécute quand le bonbon est détruit : *Définir le score* 5 avec **Relatif** coché, et *Jouer un son*. **Relatif** veut dire *ajouter* 5 au score au lieu de *mettre* le score à 5.

Pourquoi le score est-il dans **Destruction** et pas dans la collision ? Parce que l'événement Destruction s'exécute quelle que soit la cause. Au niveau 4, l'explosion d'une bombe détruit des bonbons sans que le chat les touche, et ils rapportent quand même des points (leçon 6).

> **Réussi:** **Tu dois savoir :** l'événement Destruction s'exécute quand un objet est détruit, quelle qu'en soit la raison ; **Relatif** ajoute à une valeur au lieu de la remplacer.

### Le drapeau : Si… Alors… Sinon

![Les événements de obj_goal](images/handouts/maze_3_03_level1_score_goal/events_obj_goal_fr.png)

- [ ] **5.** Ouvre `obj_goal`. **Collision avec obj_person** joue d'abord un son, puis pose une question : *Si salle suivante existe*.
- [ ] **6.** Sous la question, la branche **Alors** contient *Salle suivante* : exécutée quand la réponse est oui, aux niveaux 1 à 4.
- [ ] **7.** La branche **Sinon** contient quatre actions, exécutées quand la réponse est non, c'est-à-dire au niveau 5, la dernière salle : *Afficher un message* (`CONGRATULATIONS#You finished all levels!!!`, où `#` passe à la ligne ; en français, le jeu affiche sa traduction), *Définir le score* 100 **Relatif**, *Afficher le tableau des scores*, et *Redémarrer le jeu*.

Sans la question, *Salle suivante* au dernier niveau n'aurait nulle part où aller. La question choisit entre deux suites possibles, et une seule des deux est prise.

> **Réussi:** **Tu dois savoir :** une question avec **Alors** et **Sinon** exécute l'une ou l'autre branche, jamais les deux.

### Le contrôleur de chaque niveau

![Les événements de controller_main](images/handouts/maze_3_03_level1_score_goal/events_controller_main_fr.png)

- [ ] **8.** Ouvre `controller_main`. Il n'a pas de sprite mais **Visible** est coché : l'événement **Dessin** d'un objet ne s'exécute que s'il est visible. Compare-le avec `controller_start` de la leçon 1 : celui-là prépare le jeu une fois, celui-ci est présent à chaque niveau.
- [ ] **9.** Sélectionne l'événement **Dessin**. Il s'exécute à chaque étape et dessine, dans l'ordre : *Définir la police de dessin* `score_font` ; *Définir la couleur de dessin* blanc ; *Dessiner le score* en x 8, y 488 avec la légende `Score: ` ; *Dessiner du texte* `Lives:` en x 128 ; *Dessiner les vies* en x 180, y 482 avec `sprite_person` à l'**échelle 0.7** : un petit chat par vie.
- [ ] **10.** **Plus de vies** s'exécute quand les vies tombent à 0 : *Afficher le tableau des scores*, puis *Redémarrer le jeu*.
- [ ] **11.** Trois touches aident à tester le jeu : **R** (maintenue) coûte une vie et recommence le niveau (*Jouer un son*, *Définir les vies* −1 **Relatif**, *Redémarrer la salle*) ; **N** et **P** (**Appui sur une touche**) vont au niveau suivant et au niveau précédent, chacune derrière la question *Si salle suivante existe* ou *Si salle précédente existe*.
- [ ] **12.** Appuie sur **P** au niveau 1 : tu reviens à l'écran titre, mais ton score est toujours là. `room_start` est une salle **persistante** : quand tu y reviens, elle n'est pas reconstruite, donc son événement Création ne s'exécute pas à nouveau.

> **Réussi:** **Tu dois savoir :** l'événement Dessin dessine à chaque étape, et seulement pour un objet visible ; **Plus de vies** s'exécute quand les vies arrivent à 0.

## Partie 3 : Modifie

Enregistre d'abord une copie (**Fichier > Enregistrer le projet sous...**). Teste chaque modification avec **F5**.

- [ ] **13.** Fais rapporter **10** points à chaque bonbon (le *Définir le score* de l'événement Destruction de `obj_diamond`). Mange deux bonbons : 20.
- [ ] **14.** Dans `controller_main`, événement **Appui sur une touche** N : supprime *Si salle suivante existe* et ajoute un simple *Salle suivante* à la place. Utilise N pour atteindre le niveau 5, puis appuie encore sur N. Rien ne se passe, mais un message en bas de la fenêtre explique pourquoi : `Salle suivante : « room5 » est la dernière salle…`. Remets la question.
- [ ] **15.** Dans l'événement Dessin, mets l'échelle de *Dessiner les vies* à 1 et *Définir la couleur de dessin* en jaune. Appuie sur F5.

## Bloqué·e ?

| Ce qui ne va pas | Cause la plus probable | Que faire |
|---|---|---|
| Le score n'augmente pas | Le *Définir le score* de l'événement Destruction a perdu sa coche **Relatif**, il remet donc 5 à chaque fois | Coche **Relatif** |
| Pas de score ni de vies en bas | `controller_main` n'est pas visible, ou pas dans la salle | Coche **Visible** ; vérifie la salle |
| Le drapeau ne fait rien au niveau 5 | La branche **Sinon** est vide | Remets les quatre actions sous **Sinon** |
| P te ramène à l'écran titre | Au niveau 1, la salle précédente est `room_start` | C'est normal ; appuie sur Espace pour continuer, ton score est conservé |
| N ne fait rien au niveau 5 | C'est normal : il n'y a pas de salle suivante | Lis le message, ou atteins le drapeau |


## Défis

- **Essaie ça (5 minutes) :** donne 1000 points pour avoir fini le jeu au lieu de 100.
- **Va plus loin :** dessine le numéro du niveau à côté du score avec *Dessiner du texte*.
- **Invente :** ajoute un bonbon qui vaut 50 points et qui a une autre apparence (un nouvel objet avec son propre sprite et son propre événement Destruction).

## Vocabulaire

| Terme | Ce que ça veut dire |
|---|---|
| Événement Destruction | S'exécute quand un objet est détruit, quelle que soit la cause |
| Relatif | Ajoute à la valeur actuelle au lieu de la remplacer |
| Si… Alors… Sinon | Une question à deux branches ; une seule des deux s'exécute |
| Événement Dessin | S'exécute à chaque étape pour dessiner ; seulement pour les objets visibles |
| Salle persistante | Une salle qui garde ses objets quand on la quitte et qu'on y revient |


## Vérifie-toi

Écris tes réponses dans les notes ci-dessous.

1. Une bombe détruit un bonbon au niveau 4. Ton score augmente-t-il ? Quel événement en est la cause ?
2. Dans quels niveaux la branche **Sinon** du drapeau est-elle utilisée, et pourquoi ?
3. Que verrais-tu en bas de l'écran si `controller_main` n'était pas visible ?

## Mes notes

<br>

<br>

<br>

<br>

<br>

<br>

