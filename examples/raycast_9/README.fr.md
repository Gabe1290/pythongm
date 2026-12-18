# 2.5 D — Niveau 9 : l'escalier ouvert

Jusqu'ici, chaque escalier était dans un couloir, encadré de murs, et ne se
montait que par un bout fixe — l'escalier du [Niveau 5](raycast_5), les cages
d'escalier des [Niveau 7](raycast_7) et [Niveau 8](raycast_8). Celui-ci montre
le même mécanisme **Définir la hauteur du sol** en train de construire une
**pyramide à degrés isolée**, posée au milieu d'une salle ouverte, sans aucun
mur à proximité. Fais d'abord le tour par l'extérieur : chaque côté se monte
exactement de la même façon.

## Comment jouer

| Touche | Action |
|---|---|
| **↑** / **↓** | Avancer / reculer |
| **←** / **→** | Tourner à gauche / à droite |

Tu commences au sud de la pyramide, face à elle. Avance tout droit et tu la
grimpes, degré par degré, jusqu'au drapeau tout en haut. Ou pas — fais le tour
par l'extérieur d'abord et grimpe plutôt par l'est, l'ouest ou le nord. Ça ne
change rien.

## Pourquoi n'importe quel côté fonctionne

Grimper n'a jamais vérifié une direction de déplacement, un mur, ni « le »
bon escalier. La règle (`extensions/raycast_2_5d/climbing.py`) ne compare que
deux nombres : la hauteur du sol là où un objet mobile *se trouvait*, et la
hauteur du sol là où il se trouve *maintenant*. Si la différence reste dans
les limites de **Hauteur max. d'une marche**, l'ascension est permise ; sinon,
le déplacement est annulé, exactement comme contre un mur solide. Cette règle
ne sait absolument pas quelle cellule est « au nord » de quelle autre — une
pyramide avec le même degré sur ses quatre côtés se grimpe donc tout aussi
bien de chacun d'eux, sans rien écrire de plus.

Le guide du [Niveau 5](raycast_5) explique en détail comment une marche est
construite : un objet ordinaire, **non solide**, avec une seule action
**Définir la hauteur du sol** dans son événement Création. Cet exemple
réutilise exactement les mêmes objets (`obj_step_8` … `obj_step_32`) — seule
la *disposition* change. Les quatre niveaux de hauteur sont placés selon la
distance de Tchebychev à la cellule centrale, ce qui est symétrique par
construction : le carré le plus extérieur est à la hauteur 8, puis 16, puis
24 — et les deux degrés les plus intérieurs partagent la hauteur 32, une
estrade de 3×3 au sommet plutôt qu'une seule cellule, pour qu'il y ait la
place de se tenir en haut de la pyramide avant que le personnage ne touche le
drapeau en son centre.

## La mini-carte

La mini-carte (en haut à gauche, `draw_minimap` dans l'événement Dessin de
`obj_person`) ombre les degrés selon leur hauteur, si bien que la pyramide se
lit comme quatre carrés imbriqués vue de haut — la même symétrie que la vue à
la première personne ne montre qu'un mur à la fois.

## Structure du projet

| Objet | Rôle |
|---|---|
| `obj_person` | Le joueur et la caméra : contrôles, réglages de la vue, mini-carte, collision avec le drapeau |
| `obj_wall` | Seulement le pourtour de la salle — rien n'encadre la pyramide |
| `obj_step_8` … `obj_step_32` | Les quatre degrés de la pyramide (Définir la hauteur du sol), réutilisés du Niveau 5 |
| `obj_goal` | Le drapeau au sommet |

La salle est générée par `tools/gen_raycast_9_pyramid.py`, donc elle peut être
reconstruite ou modifiée à un seul endroit (la suite de tests vérifie que les
fichiers correspondent, et que les quatre côtés sont vraiment identiques).

## À modifier pour voir

- Rends la pyramide asymétrique : donne aux cellules du degré extérieur
  (hauteur 8) côté nord un objet plus haut (par exemple `obj_step_48`) que
  les autres. Grimper par le nord refuse désormais (ça dépasse la Hauteur
  max. d'une marche) ; les trois autres côtés fonctionnent toujours.
- Augmente la **Hauteur max. d'une marche** à `24` : tu peux alors grimper
  directement du sol jusqu'au degré à 24 px en une seule marche, en sautant
  deux degrés à la fois.
- Ajoute une seconde pyramide, plus petite, ailleurs dans la salle — rien dans
  ce mécanisme n'impose qu'il n'y ait qu'un seul escalier par niveau.

## État de l'export

Les escaliers fonctionnent sur ordinateur, dans l'export HTML5 et dans l'export
Kivy (Android/iOS) (l'état d'export du Niveau 5 s'applique ici aussi — personne
n'a encore essayé un escalier en lancer de rayons sur un téléphone).
