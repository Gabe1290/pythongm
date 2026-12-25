# Extensions

*[Accueil](Home_fr) | [Vue 3D](3D-View_fr) | [Réseau](Network_fr) | [micro:bit](Microbit_fr) | [Multijoueur par échange de fichiers](FileExchange_fr) | [Référence Complète des Actions](Full-Action-Reference_fr)*

---

Une **extension** est un module d'extension autonome qui ajoute des capacités à
PyGameMaker sans modifier le moteur de base. Une extension peut apporter :

- de nouvelles **actions** (elles apparaissent dans le sélecteur d'actions comme
  n'importe quelle action intégrée),
- une nouvelle façon de **dessiner une salle** (un moteur de rendu personnalisé), et
- le **code d'exportation** correspondant, afin que les jeux qui l'utilisent
  s'exportent toujours vers HTML5 et Kivy/Android.

L'extension intégrée **2.5D Raycast** (la fonctionnalité [Vue 3D](3D-View_fr)) est
l'exemple de référence : elle ajoute quatre actions « Vue 3D » et un moteur de
rendu à la première personne, et elle s'exporte vers les trois cibles. L'extension
intégrée **Réseau (multijoueur LAN)** (la fonctionnalité [Réseau](Network_fr))
est une seconde extension, plus grande : elle ajoute 15 actions « Réseau » et
six événements, et met un jeu en réseau sur le réseau local depuis l'export
ordinateur (en hôte ou en client) et l'export HTML5 (en client).
L'extension **Multijoueur par échange de fichiers** (la fonctionnalité
[Multijoueur par échange de fichiers](FileExchange_fr)) est une variante au
tour par tour du Réseau (multijoueur LAN) : elle ajoute 7 actions
« Réseau » et six événements, échangeant l'état du jeu via des fichiers
sur un lecteur partagé plutôt que par une connexion en direct, pour une
classe où un pare-feu bloque les connexions directes du Réseau
(multijoueur LAN). Exports ordinateur et Kivy/Android — voir la section
« Pourquoi pas tous les exports » de la page [Multijoueur par échange de
fichiers](FileExchange_fr).
L'extension intégrée **micro:bit** (la fonctionnalité [micro:bit](Microbit_fr))
place une BBC micro:bit simulée dans la fenêtre du jeu : 16 actions, 24
événements, une carte dessinée avec des boutons cliquables et une bande de
capteurs, du son et une radio. Elle est livrée activée mais s'active projet par
projet (**Paramètres du projet → Extensions**), et fonctionne dans Tester le
jeu et dans les exports ordinateur, HTML5 et Android (Kivy).

---

## Activer et désactiver

Les extensions sont livrées **activées**. Vous pouvez en désactiver une (ou
activer une extension livrée désactivée) sans modifier le moindre code, grâce à la
clé `extensions` de votre configuration — une table `nom de dossier → activé/désactivé` :

```json
"extensions": { "raycast_2_5d": false }
```

Une entrée **absente** signifie « utiliser la valeur par défaut de l'extension »,
de sorte que rien ne disparaît jamais parce qu'une clé manquait. Les changements
prennent effet au démarrage suivant (les actions s'enregistrent au lancement).

Avec l'extension 2.5D Raycast désactivée, une salle qui active la vue à la
première personne s'affiche simplement en vue du dessus.

---

## Quand un projet a besoin d'une extension

Comme une extension peut être désactivée, PyGameMaker vous aide à éviter les
mauvaises surprises :

- **Au chargement**, si un projet utilise des actions issues d'une extension
  actuellement désactivée, l'IDE affiche un avertissement nommant l'extension et
  les fonctionnalités concernées (pour qu'un jeu 3D ne s'affiche pas
  silencieusement en vue du dessus).
- **À l'enregistrement**, le projet consigne les extensions dont ses actions
  dépendent dans `project.json` (une liste `requires_extensions`) — une note
  durable que toute personne à qui vous partagez le projet peut voir. Un projet
  qui n'utilise aucune action d'extension omet simplement ce champ.

---

## Quelles actions d'extension apparaissent dans la palette

Activer une extension (ci-dessus) détermine si ses actions existent. Un
**second** réglage, propre à chaque projet, détermine si elles apparaissent
dans la palette Blockly et les menus « Ajouter une action »/« Ajouter un
événement » *de ce projet* : **Fichier → Paramètres du projet → Extensions**,
une case à cocher par extension activée.

- Un projet qui **utilise déjà** les actions d'une extension affiche sa case
  cochée et désactivée — le projet en dépend, donc la désactiver n'est pas
  proposée. Le libellé indique combien d'actions en dépendent.
- Cocher une extension pas encore utilisée rend ses actions disponibles à
  glisser-déposer, sans attendre d'en utiliser une à la main au préalable.
- Ceci s'ajoute au préréglage de blocs du projet (Débutant, Intermédiaire,
  …) — les actions d'une extension active apparaissent dans **tous** les
  préréglages, y compris Débutant, puisque le préréglage n'a lui-même
  aucun avis sur une extension qu'il ne connaît pas.

Le changement prend effet immédiatement dans les éditeurs déjà ouverts —
sans redémarrage (contrairement au commutateur global activer/désactiver
ci-dessus, qui nécessite un redémarrage puisque les actions s'enregistrent
au lancement).

---

## Extensions et modules d'extension (plugins)

Les deux ajoutent des actions ; ils ne diffèrent que par leur conditionnement :

| | Plugin | Extension |
|---|--------|-----------|
| Forme | un unique fichier `.py` dans `plugins/` | un dossier dans `extensions/` avec un manifeste |
| Idéal pour | un petit ensemble d'actions | une fonctionnalité répartie sur plusieurs fichiers et/ou qui dessine/exporte |
| Exemple | les actions **Audio** (`plugins/audio_actions.py`) | **2.5D Raycast** (`extensions/raycast_2_5d/`) |

---

## À quoi ressemble un dossier d'extension

Pour les curieux (et pour quiconque en écrit une), une extension est un dossier
lisible :

```
extensions/raycast_2_5d/
├── extension.json     # manifeste : nom, version, activé, provides_actions
├── actions.py         # les schémas d'actions (affichés dans le sélecteur)
├── handlers.py        # ce que font les actions à l'exécution
├── renderer.py        # le moteur de rendu de salle personnalisé (le raycaster)
├── state.py           # l'état par salle (rangé sous la salle)
├── hud.py             # les générateurs de géométrie mini-carte / barre DOOM
├── export_html5.js    # le portage HTML5, injecté dans l'export web
├── export_kivy.py     # le portage Kivy, injecté dans l'export mobile/ordinateur
└── README.md          # comment tout cela s'articule
```

La liste `provides_actions` du manifeste est ce qui permet à l'IDE de nommer
l'extension exacte lorsqu'un projet a besoin d'une extension désactivée.

---

## Voir aussi

- [Vue 3D](3D-View_fr) — la fonctionnalité fournie par l'extension 2.5D Raycast
- [Réseau](Network_fr) — la fonctionnalité fournie par l'extension Réseau (multijoueur LAN)
- [micro:bit](Microbit_fr) — la fonctionnalité fournie par l'extension micro:bit
- [Multijoueur par échange de fichiers](FileExchange_fr) — la fonctionnalité fournie par l'extension Multijoueur par échange de fichiers
- [Référence Complète des Actions](Full-Action-Reference_fr) — les actions d'extension y figurent aussi
- [Exporter des Jeux](Exportation_fr) — les fonctionnalités d'extension sont conservées dans les exports
