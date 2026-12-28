# PyGameMaker IDE

> **Select your language / Choisissez votre langue / Wählen Sie Ihre Sprache:**
>
> [English](Home) | [Français](Home_fr) | [Deutsch](Home_de) | [Italiano](Home_it) | [Español](Home_es) | [Português](Home_pt) | [Slovenščina](Home_sl) | [Українська](Home_uk) | [Русский](Home_ru)

---

**Un environnement de développement de jeux vidéo inspiré de GameMaker 7.0**

PyGameMaker est un IDE open-source qui rend la création de jeux 2D accessible grâce à la programmation visuelle par blocs (Google Blockly) et un système d'événements-actions. Créez des jeux sans connaissances approfondies en programmation, puis exportez-les vers Windows, Linux, HTML5 ou plateformes mobiles.

![L'IDE PyGameMaker avec un projet de plateforme ouvert — arborescence des ressources remplie à gauche, panneau de propriétés à droite](images/ide-main-window.png)

---

## Choisissez Votre Niveau

PyGameMaker utilise des **préréglages** pour contrôler quels événements et actions sont disponibles. Cela aide les débutants à se concentrer sur les fonctionnalités essentielles tout en permettant aux utilisateurs expérimentés d'accéder à l'ensemble des outils.

| Préréglage | Idéal Pour | Fonctionnalités |
|------------|------------|-----------------|
| [**Débutant**](Beginner-Preset_fr) | Nouveaux en développement de jeux | L'essentiel — mouvement, collisions, score, salles |
| [**Intermédiaire**](Intermediate-Preset_fr) | Quelques connaissances | Ajoute vies, santé, son, alarmes, dessin |
| **Avancé (Complet)** | Utilisateurs expérimentés | Tout — les 37 événements et 186 actions |

**Nouveaux utilisateurs:** Commencez avec le [Préréglage Débutant](Beginner-Preset_fr) pour apprendre les bases sans être submergé.

Consultez le [Guide des Préréglages](Preset-Guide_fr) pour un aperçu complet du système de préréglages.

---

## Fonctionnalités en Bref

| Fonctionnalité | Description |
|----------------|-------------|
| **Programmation Visuelle** | Codage par glisser-déposer avec Google Blockly 12.x |
| **Système Événements-Actions** | Logique événementielle compatible GameMaker 7.0 |
| **Préréglages par Niveau** | Ensembles de fonctionnalités Débutant, Intermédiaire et Avancé |
| **Vue 2.5D / Première personne** | Rendu optionnel par lancer de rayons façon Doom/Wolfenstein — voir [Vue 3D](3D-View_fr) |
| **Simulateur micro:bit** | Une BBC micro:bit simulée dans votre jeu — écran de LED, boutons, capteurs, son et radio — voir [micro:bit](Microbit_fr) |
| **Multijoueur LAN** | Héberger/rejoindre une partie sur le réseau local, variables partagées et avatars en réseau — voir [Réseau](Network_fr) |
| **Multijoueur par échange de fichiers** | Multijoueur au tour par tour via un lecteur partagé — fonctionne même quand un pare-feu scolaire bloque les connexions directes, voir [Multijoueur par échange de fichiers](FileExchange_fr) |
| **Export Multi-Plateforme** | Windows EXE, application macOS, HTML5, Linux, Kivy (mobile/bureau) |
| **Gestion des Ressources** | Sprites, sons, arrière-plans, polices et salles |
| **Interface Multilingue** | Anglais, Français, Allemand, Italien, Espagnol, Portugais, Slovène, Ukrainien, Russe |
| **Extensible** | Système d'[extensions](Extensions_fr) et de plugins pour actions et moteurs de rendu personnalisés |

---

## Pour Commencer

### Configuration Requise

- **Python** 3.10 ou supérieur
- **Système d'exploitation:** Windows, Linux ou macOS

### Installation

1. Clonez le dépôt:
   ```bash
   git clone https://github.com/Gabe1290/pythongm.git
   cd pythongm
   ```

2. Créez un environnement virtuel (recommandé):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # ou
   venv\Scripts\activate     # Windows
   ```

3. Installez les dépendances:
   ```bash
   pip install -r requirements.txt
   ```

4. Lancez PyGameMaker:
   ```bash
   python main.py
   ```

---

## Concepts Fondamentaux

### Objets
Entités de jeu avec sprites, propriétés et comportements. Chaque objet peut avoir plusieurs événements avec des actions associées.

### Événements
Déclencheurs qui exécutent des actions lorsque des conditions spécifiques se produisent:
- **Création** - Quand une instance est créée
- **Étape** - Chaque frame (généralement 60 FPS)
- **Dessin** - Phase de rendu personnalisé
- **Destruction** - Quand une instance est détruite
- **Keyboard** - Touche pressée, relâchée ou maintenue
- **Souris** - Clics, mouvement, entrée/sortie
- **Collision** - Quand des instances se touchent
- **Alarme** - Minuteries (12 disponibles)

Consultez la [Référence des Événements](Event-Reference_fr) pour la documentation complète.

### Actions
Opérations effectuées quand les événements se déclenchent. **189** actions intégrées pour:
- Mouvement et physique
- Dessin et sprites
- Score, vies et santé
- Son et musique
- Gestion des instances et salles
- Vue 3D (rendu à la première personne par lancer de rayons)
- Réseau (multijoueur LAN)
- micro:bit (carte simulée : écran, boutons, capteurs, son, radio)

Consultez la [Référence Complète des Actions](Full-Action-Reference_fr) pour la liste complète et toujours à jour.

### Salles
Niveaux de jeu où vous placez les instances d'objets, définissez les arrière-plans et la zone de jeu.

---

## Programmation Visuelle avec Blockly

PyGameMaker intègre Google Blockly pour la programmation visuelle. Les blocs sont organisés en catégories:

- **Événements** - Create, Step, Draw, Keyboard, Mouse
- **Mouvement** - Vitesse, direction, position, gravité
- **Timing** - Alarmes et délais
- **Dessin** - Formes, texte, sprites
- **Score/Vies/Santé** - Suivi de l'état du jeu
- **Instance** - Créer et détruire des objets
- **Salle** - Navigation et gestion
- **Valeurs** - Variables et expressions
- **Son** - Lecture audio
- **Sortie** - Debug et affichage

---

## Options d'Export

### Windows EXE
Exécutables Windows autonomes utilisant PyInstaller. Aucun Python requis sur la machine cible.

### Application macOS
Paquets `.app` natifs pour macOS via PyInstaller.

### HTML5
Jeux web mono-fichier qui fonctionnent dans tout navigateur moderne. Compressés avec gzip pour un chargement rapide.

### Linux
Exécutables Linux natifs pour environnements Python 3.10+.

### Kivy
Applications multiplateformes pour mobile (iOS/Android) et bureau via Buildozer.

Consultez [Exporter des Jeux](Exportation_fr) pour les détails, et notez que toute
action qu'une cible ne peut pas reproduire est signalée après l'export (jamais
supprimée silencieusement).

---

## Structure du Projet

```
nom_du_projet/
├── project.json      # Configuration du projet
├── backgrounds/      # Images d'arrière-plan et métadonnées
├── data/             # Fichiers de données personnalisés
├── fonts/            # Définitions de polices
├── objects/          # Définitions d'objets (JSON)
├── rooms/            # Dispositions des salles (JSON)
├── scripts/          # Scripts personnalisés
├── sounds/           # Fichiers audio et métadonnées
├── sprites/          # Images de sprites et métadonnées
└── thumbnails/       # Miniatures générées des ressources
```

---

## Contenu du Wiki

### Préréglages et Référence
- [Guide des Préréglages](Preset-Guide_fr) - Aperçu du système de préréglages
- [Préréglage Débutant](Beginner-Preset_fr) - Fonctionnalités essentielles pour les nouveaux utilisateurs
- [Préréglage Intermédiaire](Intermediate-Preset_fr) - Fonctionnalités supplémentaires
- [Référence des Événements](Event-Reference_fr) - Documentation complète des événements
- [Référence des Actions](Full-Action-Reference_fr) - Documentation complète des actions

### Fonctionnalités Avancées
- [Vue 3D](3D-View_fr) - Rendu à la première personne façon Doom (lancer de rayons)
- [Réseau](Network_fr) - Multijoueur LAN : héberger/rejoindre, variables partagées, avatars en réseau
- [micro:bit](Microbit_fr) - Une BBC micro:bit simulée : écran de LED, boutons, capteurs, son, radio
- [Multijoueur par échange de fichiers](FileExchange_fr) - Multijoueur au tour par tour via un lecteur partagé, compatible pare-feu
- [Extensions](Extensions_fr) - Actions et moteurs de rendu additionnels (comment la Vue 3D, le Réseau, le Multijoueur par échange de fichiers et la micro:bit sont fournis)

### Guides
- [Éditeur web](Web-Editor_fr) - PyGameMaker dans un navigateur, rien à installer (niveaux junior et débutant): **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**
- [Éditeur d'Objets](Editeur_Objets_fr) - Travailler avec les objets de jeu
- [Éditeur de Salles](Editeur_Salles_fr) - Concevoir des niveaux
- [Éditeur de Sprites](Sprite-Editor_fr) - Dessiner et animer des sprites
- [Éditeur de Code](Code-Editor_fr) - Écrire (et générer) du vrai Python pour un objet
- [Événements et Actions](Evenements_Actions_fr) - Référence de la logique de jeu
- [Programmation Visuelle](Programmation_Visuelle_fr) - Utiliser les blocs Blockly
- [Gestionnaire de Ressources](Asset-Manager_fr) - Suivi d'utilisation, Corbeille, et recherche de fichiers inutilisés/orphelins
- [Exporter des Jeux](Exportation_fr) - Compiler pour différentes plateformes
- [Raccourcis Clavier](Keyboard-Shortcuts_fr) - Référence des raccourcis de l'éditeur
- [Dépannage](Troubleshooting_fr) - Problèmes courants et où chercher
- [FAQ](FAQ_fr) - Questions fréquemment posées

### Tutoriels
- [**Tutoriels**](Tutorials_fr) - Tous les tutoriels en un seul endroit
- [Premiers Pas](Demarrage_fr) - Premiers pas avec PyGameMaker
- [Créer Votre Premier Jeu](Premier_Jeu_fr) - Tutoriel pas à pas
- [Tutoriel : Pong](Tutorial-Pong_fr) - Créez un jeu Pong classique à deux joueurs
- [Tutoriel : Casse-Briques](Tutorial-Breakout_fr) - Créez un jeu de casse-briques classique
- [Tutoriel : Sokoban](Tutorial-Sokoban_fr) - Créez un jeu de puzzle pousse-caisses
- [Tutoriel : Labyrinthe](Tutorial-Maze_fr) - Naviguez à travers les couloirs jusqu'à la sortie
- [Tutoriel : Platformer](Tutorial-Platformer_fr) - Courez, sautez et collectez des pièces
- [Tutoriel : Atterrissage Lunaire](Tutorial-LunarLander_fr) - Posez un vaisseau sur la lune
- [Initiation à la Création de Jeux](Getting-Started-Breakout_fr) - Tutoriel complet pour débutants
- [Ressources pour enseignants](Teacher-Resources_fr) - Fiches élèves, feuilles d'exercices et guides de l'enseignant·e pour les tutoriels intégrés
- [Édition Junior : fiche de l'élève](Junior-Student-Handout_fr) et [guide de l'enseignant·e](Junior-Teacher-Guide_fr) - Utiliser l'édition Junior simplifiée avec des élèves de 8 à 9 ans
- [Leçon Junior : Mon premier labyrinthe](Junior-Maze-Lesson-Student_fr) et [guide de l'enseignant·e](Junior-Maze-Lesson-Teacher_fr) - Une leçon de 90 minutes qui se termine par un jeu exporté en un seul fichier HTML
- [Leçon Junior : Labyrinthe au trésor](Junior-Treasure-Lesson-Student_fr) et [guide de l'enseignant·e](Junior-Treasure-Lesson-Teacher_fr) - Une deuxième leçon de labyrinthe de 90 minutes : portes, clés, gemmes et bombes, exporté en un seul fichier HTML

### Où trouver...?

La documentation de PyGameMaker est répartie en trois endroits, chacun adapté à un type de question différent :

| Si vous voulez... | Consultez... |
|---|---|
| Approfondir un concept ou une fonctionnalité (éditeurs, événements, actions, exportation) | **Ce wiki** |
| Suivre une leçon guidée, clic par clic, directement dans l'application | Le panneau **Tutoriels** de l'IDE (`Aide > Tutoriels`) — un parcours de 9 leçons, du premier projet jusqu'à un jeu complet avec victoire/défaite |
| Comprendre un exemple de projet précis (`examples/`) fourni avec PyGameMaker | Le **guide** propre à cet exemple — cliquez sur **📖 Guides des exemples** dans l'onglet Accueil ; chaque exemple fournit un `README.md` (traduit par langue) rédigé spécifiquement pour lui |

---

## Contribuer

Les rapports de bugs, les demandes de fonctionnalités et les pull requests
sont les bienvenus sur le
[suivi des problèmes](https://github.com/Gabe1290/pythongm/issues).

---

## Licence

Le code source de PyGameMaker est publié sous la **Licence MIT**.  Cette documentation est publiée sous **CC BY 4.0**.

Gabriel Thullen, 2025-2026

---

## Liens

- [Dépôt GitHub](https://github.com/Gabe1290/pythongm)
- [Suivi des Issues](https://github.com/Gabe1290/pythongm/issues)
- [Versions](https://github.com/Gabe1290/pythongm/releases)
