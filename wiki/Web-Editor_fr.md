# Éditeur web

*[Accueil](Home_fr) | [Démarrage](Demarrage_fr) | [Exportation](Exportation_fr)*

---

L’**éditeur web de PyGameMaker** est un PyGameMaker simplifié qui fonctionne entièrement dans un navigateur :
rien à installer, et il marche sur un Chromebook d’école. Il est fait pour les niveaux **junior** et
**débutant** : objets en blocs, salles, images et sons importés, et les quatre premières leçons. Les projets
passent librement de l’éditeur web au PyGameMaker de bureau, et inversement.

## L’ouvrir

Utilisez l’adresse que votre enseignant vous donne. Les enseignants qui veulent mettre l’éditeur en ligne,
sur le site de l’école ou sur une clé USB, trouveront les détails (en anglais) dans
[docs/WEB_HOSTING.md](https://github.com/Gabe1290/pythongm/blob/main/docs/WEB_HOSTING.md).

On ne peut pas ouvrir l’éditeur en double-cliquant sur son fichier `index.html` : il doit venir d’une adresse web.

## Ce que vous pouvez faire

| | |
|---|---|
| **Nouveau projet** | Commencer un projet vide (il contient déjà une salle). |
| **Ouvrir un projet** | Ouvrir un projet enregistré en `.zip`, par l’éditeur web ou par le PyGameMaker de bureau. Vous pouvez aussi glisser le `.zip` sur la page. |
| **Importer des images ou des sons** | Ajouter des images PNG, JPG, GIF, BMP ou WEBP et des sons WAV, OGG, MP3 ou M4A (ou les glisser sur la page). Une image devient un sprite ; un son devient un son. |
| **Objets** | *Modifier* ouvre un objet avec deux onglets : **Blocs** (les mêmes blocs Blockly que sur le bureau) et **Liste** (les événements et les actions en liste, avec leurs réglages). Au-dessus, choisissez le sprite de l’objet et cochez *Visible*, *Solide* ou *Persistant*. |
| **Salles** | *Modifier* ouvre la salle : choisissez un objet et cliquez pour le placer, faites-le glisser pour le déplacer, utilisez la *Gomme* ou le bouton droit de la souris pour l’enlever. La grille, l’aimantation, la taille et la couleur de fond sont au-dessus de la salle. *Annuler* et *Rétablir* fonctionnent ici. |
| **Sprites** | *Modifier* règle le nombre d’images (côte à côte dans l’image), la vitesse de l’animation et l’origine. |
| **▶ Tester le jeu** | Lance le jeu sous l’éditeur, avec vos dernières modifications, même non enregistrées. *Arrêter* le termine. |
| **Exporter en HTML5…** | Télécharge le jeu en un seul fichier `.html` : n’importe qui peut l’ouvrir dans un navigateur pour jouer, sans PyGameMaker. C’est le même fichier que celui de l’export HTML5 du bureau. |
| **Tutoriels** | Les quatre premiers tutoriels, à côté de l’éditeur, avec un bouton qui ajoute les images de chaque leçon à votre projet. |
| **Langue** | Le menu en haut : English, Français, Deutsch, Español, Italiano, Polski, Português, Русский, Slovenščina, Українська. |

## Enregistrer votre travail

- **L’éditeur garde un brouillon dans ce navigateur** pendant que vous travaillez (*Enregistrement automatique :
  activé*). Si la page est fermée par accident, il propose de **restaurer** le brouillon la fois suivante.
- **Le brouillon reste dans ce navigateur, sur cet ordinateur, à cette adresse.** Pour garder votre travail,
  l’emporter à la maison ou l’ouvrir dans le PyGameMaker de bureau, utilisez **Enregistrer le projet** et gardez
  le fichier.
- Si l’éditeur indique que *l’enregistrement automatique n’est pas disponible ici* (navigation privée, certains
  réglages d’école), enregistrez souvent un `.zip`.
- Ouvrir un autre projet alors que celui qui est ouvert a des modifications non enregistrées demande d’abord
  confirmation.

## Passer de l’éditeur web au bureau

Un `.zip` enregistré par l’éditeur web s’ouvre sans changement dans le PyGameMaker de bureau, et un projet du
bureau enregistré en `.zip` s’ouvre dans l’éditeur web. L’éditeur web refuse un projet créé par un PyGameMaker
plus récent que lui, plutôt que de risquer de l’abîmer.

Certains projets utilisent des choses que l’éditeur web n’a pas encore. Ils s’ouvrent, se jouent et
s’enregistrent quand même, mais :
- les **polices et les scripts** sont conservés mais ne peuvent pas être modifiés (ils ne sont pas listés), et
  **Tester le jeu** saute les actions qui appellent un script : l’exemple *treasure*, par exemple, se joue sans elles et
  les messages du jeu indiquent *Unknown action: execute_script* ;
- les **extensions** (vue 3D, micro:bit, Thymio, jeux en réseau…) ne sont pas disponibles ;
- un objet que les blocs ne peuvent pas entièrement représenter s’ouvre **verrouillé** dans l’onglet *Blocs*,
  avec un message qui dit ce qui serait perdu. Son onglet *Liste* fonctionne toujours.

## Ce qu’il ne fait pas (encore)

- Dessiner ou peindre des sprites, et modifier des sons : importez des images et des sons faits ailleurs.
- Choisir l’image de fond ou les tuiles d’une salle (celles qui existent sont affichées ; la couleur de fond
  peut être changée).
- Les jeux d’exemple ne sont pas listés dans l’éditeur : ouvrez plutôt le `.zip` d’un exemple.
- Les leçons 5 et suivantes, et les fonctionnalités des niveaux supérieurs.

## Bon à savoir

- **Tester le jeu** dans l’éditeur web utilise le même moteur de jeu que l’export HTML5, pas celui du bureau. Un jeu
  peut se comporter un peu différemment de *Tester le jeu* dans le PyGameMaker de bureau.
- Les jeux qui exécutent du code Python (l’action *Exécuter du code*, utilisée par les exemples match-3) ont
  besoin d’Internet au moment où ils démarrent.
- Rien de ce que vous créez n’est envoyé nulle part : vos projets restent dans votre navigateur et dans les
  fichiers que vous enregistrez.
