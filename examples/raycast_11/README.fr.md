# 2.5 D — Niveau 11 : l'escalier à retour

L'escalier à retour d'un vrai bâtiment — on monte une volée, on tourne sur
un palier, et la volée de retour repart dans l'autre sens, juste à côté de
la première, pour atteindre un niveau plus haut — construit ici en isolé :
aucun mur à proximité de l'une ou l'autre volée, un espace de sol ouvert
entre les deux, rien d'autre que des différences de hauteur pour tenir la
forme ensemble.

## Comment jouer

| Touche | Action |
|---|---|
| **↑** / **↓** | Avancer / reculer |
| **←** / **→** | Tourner à gauche / à droite |

Tu commences au sud de la première volée (volée A), face au nord. Avance
tout droit et tu monteras jusqu'au palier. Tourne à droite là-bas et marche
vers l'est — tu es maintenant au-dessus de l'espace entre les deux volées,
toujours à la hauteur du palier, rien ne cède sous tes pieds. Continue
jusqu'à être au-dessus de la volée B, tourne encore à droite, et avance :
tu montes la volée de retour, jusqu'au drapeau tout en haut.

## Pourquoi il fallait deux volées séparées, pas une seule rampe

La pyramide du [Niveau 9](raycast_9) et le plateau du [Niveau 10](raycast_10)
atteignent tous les deux leur sommet en marchant tout droit dans une seule
direction, du début à la fin. Un vrai escalier dans un bâtiment ne peut
généralement pas faire ça — il n'y a pas assez d'*espace au sol* dans une
seule direction pour une longue ligne droite, alors le bâtiment divise la
montée en deux volées plus courtes et te fait faire demi-tour sur un palier
pour faire tenir la même hauteur totale dans une emprise plus petite. C'est
exactement pour ça qu'un palier existe : pas une fioriture de conception,
un changement de direction.

Le palier ici fait deux rangées de profondeur et s'étend sur toute la
largeur (les deux volées *et* l'espace entre elles) pour qu'il y ait la
place de vraiment s'arrêter et tourner, plutôt que d'avoir besoin d'un
minutage au pixel près. Remarque que rien n'est spécial dans le fait d'y
marcher ou de le traverser — c'est exactement un `obj_step_16` de plus,
posé sur une zone plus large, le même objet que le haut de la volée A
utilise déjà.

## Isolé, avec de l'espace ouvert jusqu'à l'intérieur de la montée elle-même

Le [Niveau 9](raycast_9) et le [Niveau 10](raycast_10) sont tous deux des
structures isolées avec du sol ouvert *autour* d'elles. Celui-ci va plus
loin : il y a du sol ouvert *à l'intérieur* même de l'emprise de l'escalier
à retour — la colonne qui sépare la volée A de la volée B est un sol tout
simple (hauteur 0) à chaque rangée sauf celle du palier. Rien ne t'empêche
de marcher dans cet espace plutôt que de suivre les marches ; tu te
retrouverais simplement au sol, entre les deux montées, exactement comme si
tu étais sorti par le côté d'un vrai escalier.

## Structure du projet

| Objet | Rôle |
|---|---|
| `obj_person` | Le joueur et la caméra : contrôles, réglages de la vue, mini-carte, collision avec le drapeau |
| `obj_wall` | Seulement le pourtour de la salle — rien n'encadre l'escalier à retour |
| `obj_step_8` … `obj_step_32` | La volée A, le palier et la volée B (Définir la hauteur du sol), réutilisés du Niveau 5 |
| `obj_goal` | Le drapeau en haut de la volée B |

La salle est générée par `tools/gen_raycast_11_switchback.py`, donc elle
peut être reconstruite ou modifiée à un seul endroit (la suite de tests
vérifie que les fichiers correspondent, que les deux volées montent dans
des directions opposées, et que rien n'encadre aucune partie de la
structure).

## À modifier pour voir

- Rends le palier profond d'une seule rangée au lieu de deux : y tourner
  demande maintenant une vraie précision, comme ce serait le cas pour un
  joueur sans marge — une leçon utile sur pourquoi les vrais paliers ne sont
  pas dessinés au plus juste.
- Ajoute une TROISIÈME volée : une volée C, parallèle à la volée A,
  continuant à monter vers le nord depuis un second palier après le sommet
  de la volée B. Rien dans ce mécanisme ne limite un escalier à retour à
  deux volées.
- Compare avec les cages d'escalier du [Niveau 7](raycast_7), qui utilisent
  exactement la même idée d'escalier à retour mais encadrée de murs, dans
  deux salles séparées, plutôt qu'isolée dans une seule.

## État de l'export

Les escaliers fonctionnent sur ordinateur, dans l'export HTML5 et dans
l'export Kivy (Android/iOS) (l'état d'export du Niveau 5 s'applique ici
aussi — personne n'a encore essayé un escalier en lancer de rayons sur un
téléphone).
