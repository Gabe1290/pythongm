# Démarrage

> [English](Getting-Started) | [Français](Demarrage_fr) | [Deutsch](Erste_Schritte_de) | [Italiano](Iniziare_it) | [Español](Empezar_es) | [Português](Comecar_pt) | [Slovenščina](Zacetek_sl) | [Українська](Pochatok_uk) | [Русский](Nachalo_ru)

---

> [Retour à l'accueil](Home_fr)

Ce guide vous aidera à installer et lancer PyGameMaker sur votre système.

---

## Configuration requise

- **Python** 3.10 ou supérieur
- **Système d'exploitation :** Windows, Linux ou macOS
- **Espace disque :** ~500 Mo pour l'installation
- **RAM :** 4 Go minimum, 8 Go recommandé

---

## Installation

### Étape 1 : Installer Python

Téléchargez Python 3.10+ depuis [python.org](https://www.python.org/downloads/) et installez-le. Assurez-vous de cocher « Ajouter Python au PATH » lors de l'installation sur Windows.

### Étape 2 : Cloner le dépôt

```bash
git clone https://github.com/Gabe1290/pythongm.git
cd pythongm
```

Ou téléchargez le fichier ZIP depuis la [page des releases](https://github.com/Gabe1290/pythongm/releases).

### Étape 3 : Créer un environnement virtuel

Un environnement virtuel garde les dépendances de PyGameMaker à part du reste du système :

```bash
python -m venv venv
```

Activez l'environnement virtuel :

**Windows :**
```bash
venv\Scripts\activate
```

**Linux/macOS :**
```bash
source venv/bin/activate
```

### Étape 4 : Installer les dépendances

```bash
pip install -r requirements.txt
```

### Étape 5 : Lancer PyGameMaker

```bash
python main.py
```

---

## Premier lancement

Au premier lancement de PyGameMaker, vous verrez :

1. **Barre de menu** - Fichier, Édition, Ressources, Compiler, Outils et Aide
2. **Arbre des ressources** - Panneau gauche montrant les ressources du projet
3. **Espace de travail** - Zone centrale pour éditer les ressources
4. **Panneau des propriétés** - Panneau droit pour les propriétés

![L'onglet d'Accueil au premier lancement, sans projet ouvert](images/ide-welcome.png)

---

## Créer votre premier projet

1. Allez dans **Fichier > Nouveau projet**
2. Choisissez un emplacement et un nom pour votre projet
3. Un nouveau dossier de projet est créé avec la structure standard

---

## Structure d'un projet

Chaque projet PyGameMaker contient :

```
mon_projet/
├── project.json      # Paramètres du projet
├── sprites/          # Images des sprites
├── sounds/           # Fichiers audio
├── backgrounds/      # Images d'arrière-plan
├── objects/          # Définitions des objets du jeu
├── rooms/            # Disposition des niveaux
├── fonts/            # Polices
├── scripts/          # Scripts personnalisés
└── data/             # Fichiers de données personnalisés
```

---

## Changer de langue

PyGameMaker prend en charge plusieurs langues :

1. Allez dans **Outils > Langue**
2. Sélectionnez votre langue préférée dans le menu
3. Redémarrez PyGameMaker pour appliquer le changement

Langues disponibles : anglais, français, allemand, italien, espagnol, portugais, slovène, ukrainien, russe, polonais, japonais, chinois

---

## Prochaines étapes

- [[Premier_Jeu_fr]] - Créez votre premier jeu étape par étape
- [[Editeur_Objets_fr]] - Apprenez à créer des objets
- [[Editeur_Salles_fr]] - Concevez vos niveaux
- [[Evenements_Actions_fr]] - Comprenez la logique du jeu
- [[FAQ_fr]] - Questions fréquemment posées

---

## Dépannage

### Python introuvable
Vérifiez que Python est installé et ajouté au PATH. Lancez `python --version` pour le vérifier.

### Dépendances manquantes
Si vous obtenez des erreurs d'importation, réinstallez les dépendances :
```bash
pip install -r requirements.txt --force-reinstall
```

### Problèmes d'affichage
Sous Linux, Qt (la bibliothèque graphique sur laquelle repose PyGameMaker) a besoin de
quelques bibliothèques système que `pip` n'installe pas :
```bash
sudo apt-get install -y libegl1 libxkbcommon0 libxcb-cursor0 \
    libxcb-icccm4 libxcb-keysyms1 libxcb-shape0 libasound2-dev libgl1-mesa-dev
```

---

## Obtenir de l'aide

- [GitHub Issues](https://github.com/Gabe1290/pythongm/issues) - Signaler un bug ou demander une fonctionnalité
- [[FAQ_fr]] - Questions fréquentes et réponses
