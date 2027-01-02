# Éditeur web

*[Accueil](Home_fr) | [Démarrage](Demarrage_fr) | [Exportation](Exportation_fr)*

---

L’**éditeur web de PyGameMaker** est un PyGameMaker simplifié qui fonctionne entièrement dans un navigateur :
rien à installer, et il marche sur un Chromebook d’école. Il est fait pour les niveaux **junior** et
**débutant** : objets en blocs, salles, sprites et arrière-plans à dessiner ou à importer, sons, et les quatre premières
leçons. Les projets passent librement de l’éditeur web au PyGameMaker de bureau, et inversement.

## L’ouvrir

L’éditeur web est en ligne à l’adresse **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**. Si votre enseignant vous donne une autre adresse (une copie propre à l’école), utilisez celle-là. Les enseignants qui veulent mettre l’éditeur en ligne,
sur le site de l’école ou sur une clé USB, trouveront les détails (en anglais) dans
[docs/WEB_HOSTING.md](https://github.com/Gabe1290/pythongm/blob/main/docs/WEB_HOSTING.md).

On ne peut pas ouvrir l’éditeur en double-cliquant sur son fichier `index.html` : il doit venir d’une adresse web.

## La disposition

L’éditeur est organisé comme le PyGameMaker de bureau :

- **la barre d’outils** en haut : de petites images, dont le nom s’affiche quand on pose la souris dessus, et
  un **Menu** ☰ tout à droite pour la langue et le thème ;
- **la liste de votre projet** à gauche : Sprites, Sons, Arrière-plans, Objets, Salles, Scripts et Polices, avec une case de
  filtre, un **+** pour créer un sprite, un arrière-plan, un objet, une salle, un script ou une police, et un menu au clic droit ou par un appui long ;
- **les éditeurs** au milieu, un **onglet** par sprite, arrière-plan, objet ou salle ouvert, après un onglet **Bienvenue** ;
- **Propriétés** à droite : le nom, le type et l’aperçu de la ressource sélectionnée, *Renommer* et
  *Supprimer* (et, quand une salle est ouverte, sa taille, sa couleur et son image d’arrière-plan) ;
- **Tutoriels** tout à droite quand ils sont ouverts, et une barre d’état en bas.

On peut changer la largeur des volets en faisant glisser les traits qui les séparent. Sur un écran étroit
(une tablette, moins d’environ 1100 pixels de large), la liste et le volet Propriétés sont repliés et
s’ouvrent par-dessus l’éditeur avec deux boutons de plus dans la barre d’outils.

## Sur un téléphone ou une tablette

Sur un téléphone, l’éditeur se réorganise pour que chaque écran tienne :

- la barre d’outils garde la liste du projet, *Enregistrer le projet*, *Tester le jeu*, Propriétés et ☰ **Menu** ; *Nouveau projet*, *Ouvrir un projet*, *Exporter en HTML5…*, *Importer des images ou des sons* et *Tutoriels* passent dans le menu ;
- dans un objet, Sprite, Parent et les cases à cocher se replient derrière un bouton **Propriétés ▸**, pour laisser l’écran aux blocs ;
- une leçon couvre l’éditeur : **Retour à l’éditeur** la range, et **📖 Afficher la leçon** en bas la rouvre à la même page ;
- dans les éditeurs de dessin, les outils et les couleurs forment des bandes au-dessus du dessin (une colonne à côté quand le téléphone est tenu en largeur) ; les autres réglages et les images de l’animation sont derrière **Plus de réglages ▸** ;
- dans une salle, un doigt place des objets ; activez **✋ Défiler** pour vous déplacer dans la salle avec un doigt, ou utilisez deux doigts.

Une tablette garde la disposition de l’ordinateur, avec des boutons plus grands. Construire un jeu entier est plus confortable sur une tablette ou un ordinateur ; un téléphone convient pour de petites modifications, les leçons et pour jouer.

## Ce que vous pouvez faire

| | |
|---|---|
| **Nouveau projet** | Commencer un projet vide (il contient déjà une salle). |
| **Ouvrir un projet** | Ouvrir un projet enregistré en `.zip`, par l’éditeur web ou par le PyGameMaker de bureau. Vous pouvez aussi glisser le `.zip` sur la page. |
| **Importer des images ou des sons** | Ajouter des images PNG, JPG, GIF, BMP ou WEBP et des sons WAV, OGG, MP3 ou M4A (ou les glisser sur la page). Une image devient un sprite (pour un arrière-plan, utilisez *Importer une image* dans le **+** à côté d’Arrière-plans) ; un son devient un son. |
| **Objets** | Un clic sur son nom (ou *Modifier* dans son menu) ouvre un objet avec deux onglets : **Blocs** (les mêmes blocs Blockly que sur le bureau) et **Liste** (les événements et les actions en liste, avec leurs réglages). Au-dessus, choisissez le sprite de l’objet et son *Parent* (un objet dont il hérite les événements et les collisions), et cochez *Visible*, *Solide* ou *Persistant*. |
| **Salles** | Un clic ouvre la salle : choisissez un objet et cliquez pour le placer, faites-le glisser pour le déplacer, utilisez la *Gomme* ou le bouton droit de la souris pour l’enlever. La grille et l’aimantation sont au-dessus de la salle ; la taille, la couleur de fond et l’image d’arrière-plan (répétée ou étirée) dans Propriétés. *Annuler* et *Rétablir* fonctionnent ici. |
| **Sprites** | *Dessiner un nouveau sprite* (le **+** à côté de Sprites), ou cliquez sur un sprite pour l’ouvrir. Dessinez avec le crayon, la gomme, la pipette, le remplissage, la ligne, le rectangle, l’ellipse et la sélection, dans toutes les couleurs, même à moitié transparentes ; ajoutez, dupliquez, déplacez et jouez les images d’une animation ; réglez la vitesse, l’origine et la collision précise ; redimensionnez ; annulez et rétablissez. |
| **Arrière-plans** | *Dessiner un nouvel arrière-plan* (640 x 480) ou importez-en un, avec les mêmes outils. Réglez *Répéter horizontalement* et *Répéter verticalement*, vérifiez les bords avec *Répété 3 x 3*, et définissez une grille de tuiles. |
| **Scripts** | Le **+** à côté de Scripts crée un script ; un clic ouvre son code Python, comme dans l’éditeur de scripts du bureau (Tab indente ; Échap puis Tab quitte la zone). *Exécuter un script* le lance, avec `argument0` à `argument4` ; renommer un script le renomme aussi dans *Exécuter un script*. |
| **Polices** | Le **+** à côté de Polices crée une police ; un clic en ouvre une : *Famille de police*, *Taille* (de 4 à 200), *Gras* et *Italique*, avec une ligne d’exemple. Une police désigne une police installée sur l’ordinateur, comme dans l’éditeur de polices du bureau ; la renommer la renomme aussi dans *Définir la police de dessin*. |
| **▶ Tester le jeu** | Lance le jeu au milieu de la page, avec vos dernières modifications, même non enregistrées (F5 dans un éditeur fait de même). *Arrêter* le termine. |
| **Exporter en HTML5…** | Télécharge le jeu en un seul fichier `.html` : n’importe qui peut l’ouvrir dans un navigateur pour jouer, sans PyGameMaker. C’est le même fichier que celui de l’export HTML5 du bureau. |
| **Tutoriels** | Les quatre premiers tutoriels, à côté de l’éditeur, avec un bouton *Ajouter les images de cette leçon*. En français, en anglais, en allemand, en espagnol, en italien, en polonais, en portugais, en russe et en slovène, ils sont écrits pour l’éditeur web lui-même : chaque étape nomme ses boutons et ses tiroirs de blocs. Dans les autres langues, ce sont les leçons du bureau, avec une note qui explique comment faire leurs étapes ici. |
| **Langue** | Dans le menu ☰ : English, Français, Deutsch, Español, Italiano, Polski, Português, Русский, Slovenščina, Українська. |
| **Thème** | Dans le menu ☰ : *Par défaut*, *Clair* ou *Sombre*, les trois du bureau. Tant qu’aucun n’est choisi, l’éditeur suit le réglage clair ou sombre de l’ordinateur ; le choix est gardé dans ce navigateur. |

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

## L’utiliser sans Internet

Une fois l’éditeur ouvert une première fois avec une connexion, il s’ouvre et fonctionne aussi **sans
Internet** à la même adresse : les leçons, toutes les langues, **▶ Tester le jeu** et **Exporter en HTML5…**.

- Quand le réseau manque, une marque **Hors ligne** apparaît dans la barre d’outils. Le **Menu** ☰ indique
  *Disponible hors ligne* une fois l’éditeur prêt ; avant cela, il indique *Pas encore prêt hors ligne*.
- **Le garder sur cet appareil**, dans le menu ☰, demande au navigateur de ne pas effacer l’éditeur ni votre
  brouillon quand le disque est plein. Enregistrer un `.zip` reste la façon sûre de garder votre travail.
- **Les jeux qui utilisent Python** (les exemples match-3, et ceux qui ont un script, comme *treasure*) demandent une étape de plus : dans le menu ☰,
  choisissez *Faire marcher les jeux Python hors ligne* (environ 14 Mo) pendant que vous êtes connecté. Le menu
  indique ensuite *Les jeux Python marchent hors ligne sur cet appareil.*, et les jeux que vous exportez
  emportent Python avec eux.
- Quand une nouvelle version de l’éditeur est publiée, un message indique
  *Une nouvelle version de l’éditeur est prête.* Appuyez sur **Recharger** quand cela vous convient : votre
  projet et son onglet ouvert reviennent tels quels.
- Dans une page d’un autre site (l’éditeur intégré à Google Sites, par exemple), il ne fonctionne qu’en ligne.

## L’installer

Sur un Chromebook, ou dans Chrome ou Edge sur un ordinateur, l’éditeur peut s’installer comme une
application : utilisez l’icône d’installation à droite de la barre d’adresse, ou *Installer* dans le menu ⋮
du navigateur. Il s’ouvre alors dans sa propre fenêtre depuis une icône de l’étagère, partage votre brouillon
avec la page, et fonctionne sans Internet comme elle. Sur un iPad : Partager → *Sur l’écran d’accueil*.

## Passer de l’éditeur web au bureau

Un `.zip` enregistré par l’éditeur web s’ouvre sans changement dans le PyGameMaker de bureau, et un projet du
bureau enregistré en `.zip` s’ouvre dans l’éditeur web. L’éditeur web refuse un projet créé par un PyGameMaker
plus récent que lui, plutôt que de risquer de l’abîmer.

Certains projets utilisent des choses que l’éditeur web n’a pas encore. Ils s’ouvrent, se jouent et
s’enregistrent quand même, mais :
- les **extensions** (vue 3D, micro:bit, Thymio, jeux en réseau…) ne sont pas disponibles ;
- un objet que les blocs ne peuvent pas entièrement représenter s’ouvre **verrouillé** dans l’onglet *Blocs*,
  avec un message qui dit ce qui serait perdu. Son onglet *Liste* fonctionne toujours.

## Le style web sur le bureau

PyGameMaker sur ordinateur peut ressembler à l’éditeur web et fonctionner comme lui : une classe peut ainsi utiliser les deux avec les mêmes leçons.
Dans *Outils → Préférences… → Apparence*, choisissez **Style web** pour **Disposition :**, puis redémarrez PyGameMaker. Ensuite :
- la barre d’outils a les boutons de l’éditeur web, dans le même ordre, et les menus se trouvent dans le menu **☰**, tout à droite ;
- chaque catégorie de l’arborescence des ressources a un **+** et indique combien de ressources elle contient, et un simple clic ouvre une ressource ;
- le panneau des propriétés a **Renommer** et **Supprimer** ;
- un objet s’ouvre sur son onglet **Blocs**, avec **Liste** à côté et ses réglages sur une ligne au-dessus.

**Classique**, le réglage par défaut, garde le bureau tel qu’il a toujours été.

![PyGameMaker sur ordinateur en disposition Style web, avec un objet ouvert sur son onglet Blocs](images/desktop-web-style.png)

**Aperçu sur une tablette ou un téléphone.** En style web, **☰ → Aperçu sur** affiche la fenêtre à la taille d’une tablette ou d’un téléphone : l’enseignant peut montrer au projecteur ce que les élèves verront dans l’éditeur web sur leurs propres appareils. **Tablette** et **Téléphone** disposent la fenêtre comme l’éditeur web : l’arborescence des ressources et le volet Propriétés glissent depuis les côtés, un téléphone garde une seule rangée de boutons (les autres passent en haut du menu **☰**), les réglages d’un objet se replient derrière **Propriétés ▸**, et une leçon recouvre l’éditeur (**Retour à l’éditeur**, **📖 Afficher la leçon**). **Téléphone à l'horizontale** le tourne. Sur un téléphone, **Tester le jeu** lance le jeu de l’éditeur web, avec ses flèches à l’écran. Les éditeurs de salle, de sprite, d’arrière-plan, de son, de police et de script gardent la disposition du bureau et défilent. **Ordinateur** rend la fenêtre habituelle. C’est un aperçu, pas un téléphone : vérifiez le ressenti sur un vrai appareil.

## Ce qu’il ne fait pas (encore)

- Modifier des sons : importez des sons faits ailleurs.
- Placer des tuiles dans une salle, ou y mettre plusieurs arrière-plans (ceux qui existent sont affichés).
- Les jeux d’exemple ne sont pas listés dans l’éditeur : ouvrez plutôt le `.zip` d’un exemple.
- Les leçons 5 et suivantes, et les fonctionnalités des niveaux supérieurs.

## Bon à savoir

- **Tester le jeu** dans l’éditeur web utilise le même moteur de jeu que l’export HTML5, pas celui du bureau. Un jeu
  peut se comporter un peu différemment de *Tester le jeu* dans le PyGameMaker de bureau.
- Les jeux qui exécutent du code Python (l’action *Exécuter du code*, utilisée par les exemples match-3, ou *Exécuter un script*, utilisée par *treasure*) ont
  besoin d’Internet au moment où ils démarrent, sauf si cet appareil a fait *Faire marcher les jeux Python hors
  ligne* (voir plus haut).
- Rien de ce que vous créez n’est envoyé nulle part : vos projets restent dans votre navigateur et dans les
  fichiers que vous enregistrez.
