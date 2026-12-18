# 2.5 D — Niveau 7 : l'immeuble

Le septième niveau en vue subjective : un immeuble de **trois niveaux** (le
rez-de-chaussée, le premier étage et le deuxième étage) reliés par deux
escaliers. Tu montes l'escalier et tu arrives à l'étage, sans que rien ne
montre où un niveau s'arrête et où le suivant commence.

Il prolonge le niveau 6. La vue 2.5D ne peut pas mettre un sol au-dessus d'un
autre sol : **chaque étage est donc une room à part**, et **Go to Room
Seamlessly** te fait passer de l'une à l'autre au milieu d'un escalier. Ce qui
est nouveau ici : les étages sont à leur **vraie hauteur**. Le premier étage
est à 64 px au-dessus du sol, le deuxième à 128 px, et l'escalier monte
vraiment ces 64 px.

## Comment jouer

| Touche | Action |
|---|---|
| **↑** / **↓** | Avancer / reculer |
| **←** / **→** | Tourner à gauche / à droite |

Tu commences au rez-de-chaussée, face à la porte du **premier escalier** (à
l'est). Passe-la, tourne à gauche et monte. Au premier étage, le **second
escalier** est de l'autre côté de l'immeuble (à l'ouest). Les **drapeaux**
sont au milieu du deuxième étage : les toucher termine la partie. Tu peux
aussi redescendre.

Chaque étage a son propre sol : des dalles grises au rez-de-chaussée, un
carrelage de pierre au premier étage, un parquet au deuxième étage.

## Un étage à sa vraie hauteur

Le premier étage est un **sol surélevé** sur toute la room : chaque case du
hall porte un `obj_floor_1`, dont l'événement **Create** exécute **Set Floor
Height** (3D View) avec **Height** `64` et **Top Texture** `spr_tiles`. Le
deuxième étage fait de même avec `obj_floor_2` (hauteur `128`, `spr_planks`).

Pour que cela tienne, la **Wall Height** de la caméra (dans **Enable Raycast
View**) vaut `7` cases, soit 224 px : deux étages de 64 px plus 96 px de
hauteur sous plafond. Le rez-de-chaussée et le premier étage abaissent leur
plafond avec **Set Ceiling Height** : `obj_ceil_96` (96 px) et `obj_ceil_160`
(160 px, c'est-à-dire 96 px au-dessus du premier étage). Le deuxième étage
garde le plafond de la room, à 224 px.

## Les escaliers

Chaque escalier monte de 64 px en **8 marches de 8 px** (la **Max Step** de la
caméra vaut `12` : une marche de 8 px se monte, tout ce qui est plus haut te
bloque). Les marches sont `obj_step_8` … `obj_step_120`, un objet par
hauteur, comme au niveau 5.

Un escalier est dans une **cage d'escalier** : des murs des deux côtés,
fermée aux deux bouts, avec une **porte latérale** en bas et en haut. Chaque
porte donne sur un petit **vestibule** (deux cases de long).

## Le passage invisible

Le premier escalier existe dans **deux rooms**, le rez-de-chaussée et le
premier étage, et il est **exactement le même** dans les deux : mêmes murs,
mêmes marches, mêmes paliers, mêmes vestibules. Seul le fond de chaque
vestibule change. Il est ouvert à l'étage auquel il appartient et muré à
l'autre : au premier étage, le vestibule du rez-de-chaussée est un petit bloc
de murs dans le hall.

En travers de l'escalier, il y a des **portiques** invisibles :

| Portique | Room | Mène à |
|---|---|---|
| `obj_gate_up_a` | rez-de-chaussée | premier étage |
| `obj_gate_down_a` | premier étage | rez-de-chaussée |
| `obj_gate_up_b` | premier étage | deuxième étage |
| `obj_gate_down_b` | deuxième étage | premier étage |

Chacun exécute **Go to Room Seamlessly** avec le **repère** de la cage
d'escalier (`obj_marker_a` ou `obj_marker_b`), que les deux rooms placent au
même endroit. Tu arrives à la même distance du repère, tourné dans la même
direction, à la même vitesse et à la **même hauteur de vue**. Comme la cage
d'escalier est identique, la nouvelle room dessine exactement l'image que
dessinait l'ancienne.

Un portique de descente est placé deux rangées plus bas que le portique de
montée auquel il répond : en arrivant, tu ne tombes donc jamais sur le
portique qui te renverrait aussitôt en arrière.

## Structure du projet

| Objet | Rôle |
|---|---|
| `obj_person` | Le joueur et la caméra : commandes, réglages de la vue, les quatre portiques, les drapeaux |
| `obj_wall` | Murs solides |
| `obj_floor_1`, `obj_floor_2` | Le premier et le deuxième étage (Set Floor Height 64 / 128) |
| `obj_step_8` … `obj_step_120` | Les marches (Set Floor Height) |
| `obj_ceil_96`, `obj_ceil_160` | Les plafonds abaissés du rez-de-chaussée et du premier étage |
| `obj_marker_a`, `obj_marker_b` | Les repères, un par escalier |
| `obj_gate_up_a` … `obj_gate_down_b` | Déclencheurs invisibles qui exécutent Go to Room Seamlessly |
| `obj_goal` | Les drapeaux du deuxième étage |

| Room | Étage |
|---|---|
| `room0` | Rez-de-chaussée (sol à 0 px, plafond à 96 px) |
| `room1` | Premier étage (sol à 64 px, plafond à 160 px) |
| `room2` | Deuxième étage (sol à 128 px, plafond à 224 px) |

Les rooms sont produites par `tools/gen_raycast_7_building.py` : on peut les
reconstruire ou les modifier à un seul endroit (les tests vérifient que les
fichiers correspondent au générateur).

## À essayer

- Donne une autre **Top Texture** à `obj_floor_1`, par exemple `spr_planks` :
  le premier étage ressemble maintenant au deuxième.
- Mets la **Height** de `obj_ceil_160` à `130` : le premier étage, et
  l'escalier qui y mène, ont maintenant un plafond bas.
- Déplace `obj_marker_a` dans **une seule** room : en montant le premier
  escalier, tu es maintenant décalé sur le côté. Les deux repères doivent être
  au même endroit.

## Export

Les sols surélevés, les plafonds abaissés et le passage invisible
fonctionnent sur ordinateur, dans l'export HTML5 et dans l'export Kivy
(Android/iOS). Personne n'a encore joué à cet exemple dans un navigateur ni
sur un téléphone : si tu le fais, dis-nous comment l'escalier se ressent.
