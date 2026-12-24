# Éditeur d'objets

> [English](Object-Editor) | [Français](Editeur_Objets_fr) | [Deutsch](Objekt_Editor_de) | [Italiano](Editor_Oggetti_it) | [Español](Editor_Objetos_es) | [Português](Editor_Objetos_pt) | [Slovenščina](Urejevalnik_Objektov_sl) | [Українська](Redaktor_Obiektiv_uk) | [Русский](Redaktor_Obektov_ru)

---

> [Retour à l'accueil](Home_fr)

Les objets sont les éléments de base de votre jeu. Ils représentent tout, des joueurs aux ennemis, des objets à collecter aux éléments d'interface.

---

## Ouvrir l'éditeur d'objets

1. Double-cliquez sur un objet existant dans l'arbre des ressources, ou
2. Clic droit sur **Objets** > **Créer un objet**

![L'Éditeur d'Objets : une liste d'événements à gauche (Create, Step,
plusieurs événements de Collision, Keyboard, Plus de vies, Début du jeu),
les propriétés de l'objet (sprite, parent, Visible/Persistent/Solid) à
droite, et les onglets Liste d'Événements / Blockly / Éditeur de Code qui
changent la façon d'écrire les actions de chaque
événement](images/object-editor.png)

---

## Propriétés de l'objet

### Propriétés de base

| Propriété | Description |
|-----------|-------------|
| **Nom** | Identifiant unique de l'objet (ex. : `obj_joueur`) |
| **Sprite** | La représentation visuelle de l'objet |
| **Visible** | Si l'objet est dessiné (par défaut : oui) |
| **Solide** | Utilisé pour la détection de collision avec les objets solides |
| **Profondeur** | Ordre de dessin (plus bas = dessiné au-dessus) |
| **Persistant** | L'objet survit aux changements de salle |

### Convention de nommage

Utilisez le préfixe `obj_` pour les objets :
- `obj_joueur`
- `obj_ennemi`
- `obj_piece`
- `obj_mur`

---

## Événements

Les événements sont des déclencheurs qui provoquent l'exécution d'actions. Cliquez sur **Ajouter un événement** pour en ajouter un.

### Événements courants

| Événement | Quand il se déclenche |
|-----------|----------------------|
| **Création** | Une fois, quand une instance est créée |
| **Destruction** | Quand l'instance est détruite |
| **Étape** | À chaque pas du jeu (60 fois par seconde par défaut) |
| **Dessin** | Pendant la phase de dessin |
| **Alarme [0-11]** | Quand le compte à rebours d'une alarme atteint zéro |

### Événements clavier

| Événement | Quand il se déclenche |
|-----------|----------------------|
| **Appui sur une touche** | Une fois, quand une touche est enfoncée |
| **Relâchement d'une touche** | Une fois, quand une touche est relâchée |
| **Clavier (maintenu)** | À chaque pas tant qu'une touche est maintenue |
| **Clavier <aucune touche>** | Quand aucune touche n'est enfoncée |

### Événements souris

| Événement | Quand il se déclenche |
|-----------|----------------------|
| **Bouton de souris** | Lors d'un clic sur l'instance |
| **Souris globale** | Lors d'un clic n'importe où |
| **Entrée de la souris** | Quand le curseur entre dans l'instance |
| **Sortie de la souris** | Quand le curseur quitte l'instance |

### Événements de collision

| Événement | Quand il se déclenche |
|-----------|----------------------|
| **Collision avec [objet]** | Quand l'instance touche un autre type d'objet |

### Autres événements

| Événement | Quand il se déclenche |
|-----------|----------------------|
| **Hors de la salle** | Quand l'instance sort des limites de la salle |
| **Touche le bord de la salle** | Quand l'instance touche le bord de la salle |
| **Début du jeu** | Une fois, au lancement du jeu |
| **Fin du jeu** | Une fois, à la fermeture du jeu |
| **Début de la salle** | En entrant dans une salle |
| **Fin de la salle** | En quittant une salle |

---

## Actions

Les actions sont des opérations effectuées lorsque les événements se déclenchent. Chaque événement peut avoir plusieurs actions, exécutées dans l'ordre.

### Actions de mouvement

- **Définir la vitesse** - Définir la vitesse de déplacement
- **Définir la direction** - Définir la direction du déplacement (0-360 degrés)
- **Définir la vitesse horizontale** - Vitesse vers la gauche ou la droite
- **Définir la vitesse verticale** - Vitesse vers le haut ou le bas
- **Se déplacer vers un point** - Se diriger vers des coordonnées
- **Sauter à une position** - Se placer aussitôt à des coordonnées
- **Sauter à la position de départ** - Revenir à la position de départ
- **Sauter à une position aléatoire** - Se placer à un endroit au hasard

### Actions d'instance

- **Créer une instance** - Faire apparaître un nouvel objet
- **Détruire une instance** - Supprimer l'instance actuelle
- **Changer d'instance** - Se transformer en un autre type d'objet

### Actions de temps

- **Régler une alarme** - Lancer un compte à rebours
- **Attendre** - Faire une courte pause

### Actions de dessin

- **Dessiner un sprite** - Dessiner l'image d'un sprite
- **Dessiner du texte** - Afficher du texte à l'écran
- **Dessiner un rectangle** - Dessiner un rectangle plein ou son contour
- **Dessiner le score** - Afficher le score actuel
- **Dessiner les vies** - Afficher les vies restantes
- **Dessiner la barre de santé** - Afficher la barre de santé

### Score, vies et santé

- **Définir le score** - Changer la valeur du score
- **Définir les vies** - Changer le nombre de vies
- **Définir la santé** - Changer la valeur de santé
- **Tester le score** - Vérifier une condition sur le score
- **Tester les vies** - Vérifier une condition sur les vies
- **Tester la santé** - Vérifier une condition sur la santé

### Actions de salle

- **Salle suivante** - Aller à la salle suivante
- **Salle précédente** - Aller à la salle précédente
- **Redémarrer la salle** - Réinitialiser la salle actuelle
- **Aller à la salle** - Aller directement à une salle précise

### Actions de son

- **Jouer un son** - Jouer un effet sonore
- **Arrêter un son** - Arrêter un son en cours
- **Jouer une musique** - Jouer une musique de fond
- **Arrêter la musique** - Arrêter la musique de fond

### Actions de variable

- **Définir une variable** - Donner une valeur à une variable
- **Tester une variable** - Vérifier une condition sur une variable

---

## Programmation visuelle avec Blockly

Au lieu d'utiliser la liste d'actions, vous pouvez passer à l'onglet **Blockly** pour la programmation visuelle :

1. Ouvrez un objet
2. Cliquez sur l'onglet **Blockly**
3. Glissez des blocs depuis la boîte à outils pour créer la logique
4. Les blocs s'emboîtent pour former des programmes complets

Voir [[Programmation_Visuelle_fr]] pour plus de détails.

---

## Conseils et bonnes pratiques

### Organisation
- Donnez aux objets des noms parlants
- Regroupez les objets liés avec des préfixes semblables
- Réservez l'événement Création à l'initialisation

### Performance
- Évitez les calculs lourds dans l'événement Étape
- Utilisez des alarmes plutôt que de compter les pas à la main
- Détruisez les instances qui sortent de la salle

### Débogage
- Utilisez l'action **Afficher un message** pour voir des valeurs
- Regardez la console pour repérer les erreurs
- Testez souvent pendant que vous construisez

---

## Exemple : une IA d'ennemi simple

```
Événement Création :
  - Régler l'alarme[0] = 60 (1 seconde à 60 pas par seconde)
  - Définir la direction = random(360)
  - Définir la vitesse = 2

Événement Alarme[0] :
  - Définir la direction = random(360)
  - Régler l'alarme[0] = 60

Collision avec obj_joueur :
  - Définir les vies, relatif = -1
  - Détruire l'instance
```

---

## Prochaines étapes

- [[Editeur_Salles_fr]] - Placer des objets dans vos niveaux
- [[Evenements_Actions_fr]] - Référence complète des événements et actions
- [[Programmation_Visuelle_fr]] - Apprendre la programmation par blocs
