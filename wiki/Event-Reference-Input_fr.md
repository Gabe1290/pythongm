# Événements d'Entrée

*[Accueil](Home_fr) | [Référence des Événements](Event-Reference_fr) | [Référence Complète des Actions](Full-Action-Reference_fr)*

### Clavier (Continu)
| Propriété | Valeur |
|-----------|--------|
| **Nom** | `keyboard` |
| **Icône** | ⌨️ |
| **Catégorie** | Entrée |
| **Préréglage** | Débutant |

**Description :** Se déclenche en continu tant qu'une touche est maintenue enfoncée.

**Idéal pour :** Mouvement fluide et continu

**Touches supportées :**
- Touches fléchées (haut, bas, gauche, droite)
- Lettres (A-Z)
- Chiffres (0-9)
- Espace, Entrée, Échap
- Touches de fonction (F1-F12)
- Touches de modification (Maj, Ctrl, Alt)

---

### Appui Clavier
| Propriété | Valeur |
|-----------|--------|
| **Nom** | `keyboard_press` |
| **Icône** | 🔘 |
| **Catégorie** | Entrée |
| **Préréglage** | Intermédiaire |

**Description :** Se déclenche une fois lorsqu'une touche est pressée pour la première fois.

**Idéal pour :** Actions uniques (sauter, tirer, sélectionner dans un menu)

**Différence avec Clavier :** Ne se déclenche qu'une fois par appui, pas pendant le maintien.

---

### Relâchement Clavier
| Propriété | Valeur |
|-----------|--------|
| **Nom** | `keyboard_release` |
| **Icône** | ⬆️ |
| **Catégorie** | Entrée |
| **Préréglage** | Full (édition Développement) |

**Description :** Se déclenche une fois lorsqu'une touche est relâchée.

**Utilisations courantes :**
- Arrêter le mouvement quand la touche est relâchée
- Terminer les attaques chargées
- Basculer les états

---

### Clavier (Aucune touche)
| Propriété | Valeur |
|-----------|--------|
| **Nom** | `keyboard_no_key` |
| **Icône** | ⌨️ |
| **Catégorie** | Entrée |
| **Préréglage** | Débutant |

**Description :** Se déclenche à chaque frame tant qu'**aucune** touche n'est maintenue.

**Quand il se déclenche :** À chaque frame où le clavier est inactif, *avant* l'événement Step.

**Utilisations courantes :**
- Arrêter le mouvement quand le joueur relâche toutes les touches (jeux de grille/labyrinthe)
- Animations au repos

---

### Souris
| Propriété | Valeur |
|-----------|--------|
| **Nom** | `mouse` |
| **Icône** | 🖱️ |
| **Catégorie** | Entrée |
| **Préréglage** | Full (édition Développement) |

**Description :** Événements de bouton de souris et de mouvement.

**Types d'événements :**

| Type | Description |
|------|-------------|
| **Mouse <Left Button>** (Right, Middle) | Quand ce bouton est enfoncé alors que le pointeur est sur l'instance |
| **Mouse <Left Released>** (Right, Middle) | Quand ce bouton est relâché sur l'instance |
| **Mouse <Left Down>** (Right) | À chaque pas tant que ce bouton est maintenu sur l'instance |
| **Mouse <Left Double Click>** (Right) | Deux clics sur l'instance en moins d'une demi-seconde |
| **Mouse <Enter>** / **Mouse <Leave>** | Une fois, quand le pointeur arrive sur l'instance / la quitte |
| **Mouse <Hover>** | À chaque pas tant que le pointeur est sur l'instance |
| **Mouse <Move>** | Quand la souris bouge, n'importe où |
| **Mouse <Wheel Up>** / **Mouse <Wheel Down>** | Quand la molette tourne, n'importe où |
| **Mouse <Drag Start>** / **<Drag>** / **<Drag End>** | Un glisser commencé sur l'instance avec le bouton gauche : au premier mouvement, à chaque mouvement, au relâchement |
| **Global Mouse <Left Button>** (Right ; aussi **<Left Released>**, **<Right Released>**) | Pareil, mais n'importe où dans la fenêtre |

« Sur l'instance » veut dire sur son sprite (son rectangle de collision ; pour un sprite
précis, ses pixels visibles). Un objet sans sprite n'est jamais sous le pointeur : un objet qui
doit réagir à un clic n'importe où -- un plateau de jeu, un menu -- utilise les événements
Global. Sur un écran tactile, un toucher compte comme le bouton gauche. Dans l'éditeur Blockly,
les choix du bloc souris marqués « (n'importe où) » sont les événements Global.

---

## Autres Catégories d'Événements

- [Événements d'Objet](Event-Reference-Object_fr) - Create, Step, Destroy
- [Événements de Collision](Event-Reference-Collision_fr) - Collisions d'objets
- [Événements de Temps](Event-Reference-Timing_fr) - Alarmes, Variantes de Step
- [Événements de Dessin](Event-Reference-Drawing_fr) - Rendu personnalisé
- [Événements de Salle](Event-Reference-Room_fr) - Transitions de salles
- [Événements de Jeu](Event-Reference-Game_fr) - Début/Fin de jeu
- [Autres Événements](Event-Reference-Other_fr) - Limites, Vies, Santé

[← Retour à la Référence des Événements](Event-Reference_fr)
