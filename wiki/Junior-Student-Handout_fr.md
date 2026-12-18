# PyGameMaker Junior : crée ton propre jeu

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Junior-Student-Handout_fr.pdf) · [ODT](downloads/Junior-Student-Handout_fr.odt)

---

Garde cette feuille à côté de toi. Fais chaque partie, puis coche la case.
Bloqué ? Demande à un copain, puis à ton enseignant.

## Partie 1 : commence un projet

Au démarrage, tu vois ça :

![La fenêtre de PyGameMaker au démarrage, avec le bouton Nouveau projet](images/junior/ide_welcome.png)

- [ ] Clique **Nouveau projet**.
- [ ] Donne un nom à ton projet, par exemple `MonJeu`.
- [ ] Clique **OK**.

## Partie 2 : tes outils

Regarde en haut de la fenêtre :

![La barre d'outils](images/junior/toolbar.png)

- **Nouveau** : commencer un jeu
- **Ouvrir** : reprendre un jeu
- **Enregistrer** : sauver ton jeu. Fais-le souvent !
- **Triangle vert** : jouer (ou touche **F5**)
- **Coche verte** : partager ton jeu

À gauche, tu as tes **ressources** : sprites, objets, salles.

- Un **sprite** est une image.
- Un **objet** fait des choses dans ton jeu.
- Un **room** est une salle (un niveau).

## Partie 3 : dessiner un sprite

- [ ] Clique **Ressources > Créer un sprite**.
- [ ] Donne-lui un nom, par exemple `spr_heros`.
- [ ] Choisis une couleur et dessine avec le crayon.
- [ ] Clique **Enregistrer**.

![L'éditeur de sprite, avec un dessin orange rond](images/junior/sprite_editor.png)

> TIP : commence les noms de sprites par `spr_`.

## Partie 4 : faire bouger un objet dans les 4 directions

- [ ] Clique **Ressources > Créer un objet**, nomme-le `obj_heros`.
- [ ] Dans **Sprite**, choisis ton sprite.
- [ ] Ajoute 4 blocs **Clavier** (Flèche gauche, droite, haut, bas), chacun
      avec **définir vitesse horizontale et vitesse verticale à** : gauche -4,
      droite 4, haut -4, bas 4.
- [ ] Ajoute **Clavier: Aucune touche** puis **arrêter le mouvement**, pour
      que ton héros s'arrête quand tu ne touches rien.

![Cinq blocs dans l'objet : un pour chaque flèche du clavier, plus un pour s'arrêter](images/junior/objet_blockly.png)

> TIP : clic droit sur un bloc pour le dupliquer ou le supprimer. Duplique
> le bloc **Flèche gauche** trois fois, puis change juste la touche et le
> nombre dans chaque copie !

## Partie 5 : construire une salle et jouer

Une salle est l'écran où se passe ton jeu. Un nouveau projet n'a pas encore de salle : crée-en une !

- [ ] Fais un clic droit sur **Rooms** dans la liste à gauche et choisis **Créer une nouvelle salle**. Appelle-la `room_main`.
- [ ] Double-clique sur **room_main** dans la liste **Rooms**.
- [ ] Clique sur ton objet dans la liste, puis clique dans la salle pour le
      placer.

![La salle avec le héros placé dedans](images/junior/salle_editeur.png)

- [ ] Appuie sur le **triangle vert** (ou **F5**) pour jouer.

> TIP : une nouvelle salle fait 640 sur 480 pixels : la taille de la fenêtre de ton jeu.

> DONE : tu vois ton sprite dans le jeu et tu peux le faire bouger.

## Partie 6 : partager ton jeu

- [ ] Clique **Fichier > Exporter en HTML5**.
- [ ] Choisis un dossier.
- [ ] Clique **Oui** pour l'ouvrir dans ton navigateur.

Tu obtiens un fichier `.html`. Envoie-le à un ami : il peut y jouer !

## Partie 7 : BONUS — ramasse des fruits !

Ton jeu marche déjà. Si tu as encore du temps, ajoute des points !

- [ ] Crée un sprite `spr_fruit` (un petit rond rouge ou jaune).
- [ ] Crée un objet `obj_fruit` avec ce sprite.
- [ ] Ouvre **obj_heros**, ajoute l'événement **Quand collision avec
      obj_fruit**.
- [ ] Mets-y 2 blocs : **Ajouter au score 10** et **Détruire autre
      instance**.
- [ ] Ajoute l'événement **Quand dessiner**, avec le bloc **Afficher score
      à x: 10 y: 10**.

![Les blocs bonus : collision avec le fruit (score + destruction), et afficher le score](images/junior/objet_blockly_bonus.png)

- [ ] Retourne dans **room_main** et place 2 ou 3 `obj_fruit` dans la salle.

![La salle avec le héros et trois fruits placés dedans](images/junior/salle_fruits.png)

- [ ] Appuie sur **F5** : ramasse les fruits pour gagner des points !

> DONE : ton score augmente et le fruit disparaît quand tu le touches.

## Tu es bloqué ?

| Ce qui se passe | Essaie ceci |
|---|---|
| Mon objet ne bouge pas | Un bloc est-il sous **Clavier** ? L'objet est-il dans la salle ? |
| Mon héros ne s'arrête jamais | Ajoute **Clavier: Aucune touche** + **arrêter le mouvement** |
| Je ne vois pas mon sprite | As-tu choisi le sprite dans la case **Sprite** ? |
| J'ai supprimé un truc par erreur | **Outils > Restaurer les ressources supprimées** |
| Le jeu affiche une fenêtre grise | Attends un peu, puis réessaie |
| Mon score n'augmente pas | L'événement collision est-il sur **obj_heros**, avec le bon objet choisi ? |

## Mots à connaître

- **Sprite** : une image
- **Objet** : une chose qui fait des actions
- **Room** : une salle (un niveau)
- **Bloc** : un morceau de ton programme
- **Collision** : quand deux objets se touchent
- **Score** : tes points

## Défis

- **Essaie :** change la couleur ou le nombre de points de ton fruit.
- **Va plus loin :** ajoute un deuxième type de fruit qui vaut plus de points.

## Réfléchis

1. À quoi sert le bloc **Clavier** ?
2. Quelle est la différence entre un sprite et un objet ?
