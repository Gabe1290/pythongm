# Éditeur de salles

> [English](Room-Editor) | [Français](Editeur_Salles_fr) | [Deutsch](Raum_Editor_de) | [Italiano](Editor_Stanze_it) | [Español](Editor_Salas_es) | [Português](Editor_Salas_pt) | [Slovenščina](Urejevalnik_Sob_sl) | [Українська](Redaktor_Kimnat_uk) | [Русский](Redaktor_Komnat_ru)

---

> [Retour à l'accueil](Home_fr)

Les salles sont les niveaux, écrans ou scènes de votre jeu. L'éditeur de salles vous permet de concevoir ces espaces en plaçant des objets, en définissant les arrière-plans et en réglant les propriétés de la salle.

---

## Ouvrir l'éditeur de salles

1. Double-cliquez sur une salle existante dans l'arbre des ressources, ou
2. Clic droit sur **Salles** > **Créer une salle**

![L'Éditeur de Salles : une palette d'objets à gauche pour choisir quoi
placer, la zone de la salle au centre avec un niveau de plateforme
rempli (outils grille, aimantation et sélection dans la barre d'outils
au-dessus), et les propriétés de salle/instance plus un aperçu miniature
à droite](images/room-editor.png)

---

## Propriétés de la salle

### Propriétés de base

Sélectionnez la salle (ou cliquez sur une partie vide) pour voir ses propriétés dans le panneau **Propriétés** :

| Propriété | Description |
|-----------|-------------|
| **Nom** | Identifiant unique (ex. : `room_niveau1`) ; renommez-la dans l'arbre des ressources |
| **Largeur** | Largeur de la salle en pixels |
| **Hauteur** | Hauteur de la salle en pixels |
| **Couleur d'arrière-plan** | Couleur derrière tout le reste |
| **Arrière-plans** | **Configurer...** ouvre les couches d'arrière-plan (voir plus bas) |
| **Activer les vues** | Active la caméra ; **Configurer...** ouvre les vues (voir plus bas) |
| **Instances** | Le nombre d'instances dans la salle |

Deux réglages ne sont pas dans ce panneau : la **vitesse du jeu** est la même pour toutes les
salles (60 pas par seconde, sauf si le projet en décide autrement) et se change pendant le jeu
avec l'action **Définir la vitesse de la salle** ; pour qu'une salle garde son état quand on la
quitte, utilisez l'action **Définir la persistance de la salle**.

### Convention de nommage

Utilisez le préfixe `room_` pour les salles :
- `room_menu`
- `room_niveau1`
- `room_fin_de_partie`
- `room_credits`

---

## Interface de l'éditeur de salles

### Barre d'outils
- **Enregistrer** - Enregistrer la salle (Ctrl+S)
- **Annuler** / **Rétablir** - Annuler ou rétablir la dernière modification (Ctrl+Z / Ctrl+Y)
- **Copier**, **Couper**, **Coller**, **Dupliquer** - Agir sur les instances sélectionnées (Ctrl+C / X / V / D)
- **Grille** - Afficher ou masquer la grille
- **Magnétisme** - Aligner sur la grille les instances placées ou déplacées
- **Tout décaler** - Déplacer toutes les instances d'un décalage X/Y
- **Tout effacer** - Retirer toutes les instances de la salle
- **Palette de tuiles...** - Peindre des tuiles à partir d'un jeu de tuiles (**+** ouvre une autre palette)
- **Détacher** - Ouvrir l'éditeur dans sa propre fenêtre

### Panneaux
- **Objets** (à gauche) - Les objets que vous pouvez placer ; cliquez sur l'un d'eux, puis dans la salle
- **Salle** (au centre) - La salle elle-même, où vous placez, sélectionnez et déplacez les instances
- **Propriétés** (à droite) - Les propriétés de la salle, ou celles de l'instance sélectionnée

---

## Placer des objets

### Ajouter des instances

1. Sélectionnez un objet dans le panneau **Objets**
2. Cliquez dans la salle pour placer une instance
3. Cliquez et glissez pour en peindre plusieurs à la suite

### Sélectionner des instances

- Cliquez sur une instance pour la sélectionner (cliquer de nouveau sur une pile d'instances choisit la suivante en dessous)
- Maintenez **Maj** et cliquez pour ajouter une instance à la sélection, ou l'en retirer
- Tracez un rectangle sur une partie vide de la salle pour sélectionner toutes les instances qu'il contient

### Déplacer des instances

- Faites glisser les instances sélectionnées avec la souris
- Avec le **Magnétisme**, elles se posent sur la grille
- **Tout décaler** déplace d'un coup toutes les instances de la salle

### Supprimer des instances

- Sélectionnez des instances et appuyez sur **Suppr**, ou
- Faites un clic droit sur une instance pour l'effacer (un glisser avec le bouton droit efface toutes celles que vous survolez)
- **Tout effacer** les retire toutes

---

## Paramètres de grille

La grille fait 32 x 32 pixels :

1. Cliquez sur **Grille** dans la barre d'outils pour l'afficher
2. Cliquez sur **Magnétisme** pour que les instances placées ou déplacées s'alignent dessus

---

## Arrière-plans

### Définir un arrière-plan

1. Dans les **Propriétés** de la salle, cliquez sur **Configurer...** à côté d'**Arrière-plans**
2. Choisissez une couche (**Arrière-plan 0** à **Arrière-plan 7**) et une **Image**
3. Réglez les options d'affichage

### Options d'arrière-plan

| Option | Description |
|--------|-------------|
| **Visible** | Afficher ou masquer la couche |
| **Premier plan** | Dessiner devant les objets |
| **Image** | La ressource d'arrière-plan à afficher |
| **Étirer** | Étirer pour remplir la salle |
| **Tuile H** | Répéter horizontalement |
| **Tuile V** | Répéter verticalement |
| **Vitesse H** | Vitesse de défilement horizontal (parallaxe) |
| **Vitesse V** | Vitesse de défilement vertical (parallaxe) |

### Couches d'arrière-plan

Une salle accepte jusqu'à **8 couches d'arrière-plan**, chacune avec sa propre vitesse de
défilement pour des effets de parallaxe. Exemple :
- Couche 0 : le ciel (tout au fond)
- Couche 1 : les montagnes (défilement lent)
- Couche 2 : les arbres (défilement moyen)
- Couche 3 : le sol (pas de défilement)

---

## Vues (caméra)

Les vues déterminent quelle partie de la salle est visible à l'écran. Jusqu'à **8 vues**
(Vue 0 à Vue 7) peuvent être réglées par salle — la Vue 0 est visible par défaut ; activez
d'autres vues pour un écran partagé ou une image dans l'image.

### Activer les vues

1. Cochez **Activer les vues** dans les propriétés de la salle
2. Cliquez sur **Configurer...** juste en dessous et réglez la Vue 0 (la vue principale)

### Propriétés d'une vue

| Propriété | Description |
|-----------|-------------|
| **Vue dans la salle : X/Y** | Coin supérieur gauche de la vue dans la salle |
| **Vue dans la salle : largeur/hauteur** | Taille de la zone visible |
| **Affichage à l'écran : X/Y** | Position à l'écran |
| **Affichage à l'écran : largeur/hauteur** | Taille à l'écran (peut étirer) |
| **Suivre** | L'objet que la vue suit |
| **Bord H / Bord V** | Zone morte avant que la caméra bouge |
| **Vitesse H / Vitesse V** | La vitesse maximale de la caméra (-1 = sans limite) |

### Suivre un objet

Pour que la caméra suive le joueur :
1. Réglez **Suivre** sur `obj_joueur`
2. Ajustez **Bord H** et **Bord V** pour un défilement doux

---

## Ordre des salles

L'ordre des salles dans l'arbre des ressources détermine :
1. Quelle salle se charge en premier (celle du haut est la salle de départ)
2. L'ordre suivi par les actions **Salle suivante** et **Salle précédente**

### Changer l'ordre des salles

- Faites glisser les salles dans l'arbre des ressources
- Ou faites un clic droit et choisissez **Déplacer vers le haut** / **Déplacer vers le bas**

---

## Propriétés de l'instance

Quand vous sélectionnez une instance, vous pouvez modifier :

| Propriété | Description |
|-----------|-------------|
| **Position (X, Y)** | Coordonnées exactes |
| **Échelle** | Facteur de taille |
| **Rotation** | Angle en degrés |
| **Visible** | Si l'instance est dessinée |

---

## Conseils et bonnes pratiques

### Organisation
- Nommez clairement les salles selon leur rôle
- Gardez le menu principal en première salle
- Utilisez des tailles de salle cohérentes dans un même jeu

### Performance
- Ne placez pas trop d'instances dans une même salle
- Utilisez des tuiles pour le décor fixe des niveaux
- Détruisez les instances hors de l'écran quand c'est possible

### Conception de niveaux
- Commencez par une disposition approximative
- Testez souvent pendant que vous construisez
- Laissez de la place pour les déplacements du joueur
- Pensez au placement des ennemis et à la difficulté

---

## Exemple : disposition d'un niveau de plateforme

```
room_niveau1 (640 x 480)

Instances :
- obj_joueur en (64, 400)
- obj_sol en (0, 448), (32, 448), (64, 448)... (toute une rangée)
- obj_plateforme en (200, 350)
- obj_plateforme en (350, 250)
- obj_piece en (220, 320), (370, 220)
- obj_ennemi en (400, 416)
- obj_arrivee en (600, 400)

Arrière-plan :
- bg_ciel (en tuiles, sans défilement)
- bg_nuages (en tuiles horizontalement, vitesse = 1)
```

---

## Prochaines étapes

- [[Editeur_Objets_fr]] - Créer des objets à placer dans les salles
- [[Evenements_Actions_fr]] - Rendre vos niveaux interactifs
- [[Exportation_fr]] - Partager votre jeu terminé
