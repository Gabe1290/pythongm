# 2.5 D — Niveau 8 : l'ascenseur

L'immeuble du niveau 7 (le rez-de-chaussée, le premier étage et le deuxième
étage, reliés par deux escaliers) avec un **ascenseur** au milieu. Appelle-le,
entre, choisis un étage : les portes se ferment, la cabine se déplace, les
portes s'ouvrent en haut.

L'ascenseur est construit uniquement avec des actions que tu connais déjà :
**Set Floor Height**, **Set Ceiling Height**, des variables globales, **Go to
Room Seamlessly** et **Destroy Instance**. Aucune action spéciale « ascenseur ».

## Comment jouer

| Touche | Action |
|---|---|
| **↑** / **↓** | Avancer / reculer |
| **←** / **→** | Tourner à gauche / à droite |
| **0** / **1** / **2** | Dans la cabine, portes ouvertes : aller au rez-de-chaussée / au premier / au deuxième étage (rangée du haut, ou pavé numérique avec Verr. Num activé) |

Tu commences au rez-de-chaussée. L'ascenseur est au milieu de l'immeuble, ses
portes en acier tournées vers le sud. Quand la cabine est à un autre étage,
avance sur le palier devant les portes pour l'**appeler** : elle arrive
derrière les portes fermées, puis les portes s'ouvrent. Entre complètement,
puis appuie sur **0**, **1** ou **2** pendant que les portes sont encore
ouvertes (les touches ne font rien pendant un trajet), ou attends simplement
2 secondes : l'ascenseur part
alors tout seul vers l'étage suivant (vers le haut, puis vers le bas depuis le
dernier étage). Après un trajet automatique, sors et entre à nouveau pour le
suivant ; les touches, elles, fonctionnent tout de suite. Sur le pavé
numérique, Verr. Num doit être activé : sinon, son 2 est la flèche vers le bas
et te fait sortir de la cabine.

Les **drapeaux** du deuxième étage terminent la partie. Les escaliers
fonctionnent toujours.

## Comment fonctionne l'ascenseur

Deux variables globales gardent l'état de l'ascenseur, pour que toutes les
rooms voient le même ascenseur :

- `global.lift_z` : la hauteur du plancher de la cabine (0, 64 ou 128, ou entre les deux) ;
- `global.lift_target` : l'étage vers lequel elle va.

| Objet | Ce qu'il fait |
|---|---|
| `obj_lift_ctrl` | **Step** : rapproche `lift_z` de `lift_target` d'un pixel. Un par room ; seule la room courante s'exécute, donc la cabine bouge une seule fois par image. |
| `obj_lift_floor` | Le plancher de la cabine. **Step** : Set Floor Height `global.lift_z`, il monte et descend avec l'ascenseur. |
| `obj_lift_ceil` | Le plafond de la cabine. **Step** : Set Ceiling Height `global.lift_z + 96`. |
| `obj_lift_door_0`, `_1`, `_2` | Les portes de chaque étage (solides). Chacune se détruit quand l'ascenseur est arrêté à son étage. |
| `obj_lift_call_0`, `_1`, `_2` | Déclencheurs invisibles sur chaque palier : en toucher un met `lift_target` à cet étage. |
| `obj_lift_marker` | Le repère pour Go to Room Seamlessly, dans la cabine de chaque room. |

**Le trajet.** Appuyer sur une touche d'étage change `lift_target` et exécute
**Go to Room Seamlessly** vers la room de cet étage, *tout de suite*. La cabine
est la même dans toutes les rooms, et ses portes y sont fermées (l'ascenseur
n'est pas encore à cet étage) : rien ne change à l'écran. La cabine se déplace
ensuite dans la nouvelle room, la vue se déplace avec elle, et les portes
s'ouvrent à l'arrivée.

**Pourquoi les portes ne se referment jamais.** Une room est reconstruite
chaque fois que tu y entres, avec ses portes en place. Une porte n'a donc
jamais qu'à s'ouvrir ; un trajet quitte toujours la room au moment où les
portes devraient se fermer.

**La vue suit le plancher.** Quand le sol bouge sous toi alors que tu ne
bouges pas, la vue 2.5D bouge exactement avec lui. Quand tu montes une marche,
la vue monte en douceur.

## Des murs avec leur propre texture

La **Wall Texture** de la caméra (dans **Enable Raycast View**) est laissée
vide ici. Chaque mur dessine alors **son propre sprite** : des briques pour
`obj_wall`, de l'acier pour les portes de l'ascenseur. C'est pourquoi les
marches précisent leur texture de côté (**Side Texture** `spr_brick`).

## Structure du projet

| Objet | Rôle |
|---|---|
| `obj_person` | Le joueur et la caméra : commandes, touches d'étage, départ automatique, portiques des escaliers, déclencheurs d'appel, drapeaux |
| `obj_wall` | Murs de briques solides |
| `obj_lift_*` | L'ascenseur (voir ci-dessus) |
| `obj_floor_1`, `obj_floor_2`, `obj_step_*` | Les étages et les escaliers, comme au niveau 7 |
| `obj_ceil_96`, `obj_ceil_160` | Les plafonds abaissés, comme au niveau 7 |
| `obj_goal` | Les drapeaux du deuxième étage |

Les rooms sont produites par `tools/gen_raycast_8_lift.py`, construit sur le
générateur du niveau 7 (les tests vérifient que les fichiers lui correspondent).

## À essayer

- Rends l'ascenseur plus rapide : dans `obj_lift_ctrl`, change la **Value** des
  deux actions Set Variable de `1` / `-1` à `2` / `-2`.
- Attends plus longtemps avant le départ automatique : dans le **Step** de
  `obj_person`, change `60` (2 secondes à 30 images par seconde) dans les
  quatre conditions en `150`.
- Donne un autre plancher à la cabine : change la **Top Texture** du Set Floor
  Height de `obj_lift_floor`, et la **Floor Texture** de son Set Floor Texture
  (utilisée au rez-de-chaussée).

## Export

L'ascenseur fonctionne sur ordinateur, dans l'export HTML5 et dans l'export
Kivy (Android/iOS). Sur un téléphone, il n'y a pas de touches numériques :
attends dans la cabine et elle part toute seule.

Les exports font 60 pas de jeu par seconde, l'ordinateur fait tourner ce jeu à
30 : sur un téléphone ou dans un navigateur, l'ascenseur va donc deux fois plus
vite (environ une seconde par étage) et part au bout d'une seconde.

Personne n'a encore pris cet ascenseur dans un navigateur ni sur un téléphone :
si tu le fais, dis-nous comment ça se ressent.
