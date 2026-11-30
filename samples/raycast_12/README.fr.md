# 2.5 D — Niveau 12 : cinq volées

Le simple escalier à retour du [Niveau 11](raycast_11), prolongé : cinq
volées, quatre paliers, la direction qui alterne à chaque volée — de quoi
monter tout un étage d'un vrai bâtiment, 80 px en tout, toujours isolé et
toujours construit avec de simples objets `Définir la hauteur du sol`.

## Comment jouer

| Touche | Action |
|---|---|
| **↑** / **↓** | Avancer / reculer |
| **←** / **→** | Tourner à gauche / à droite |

Tu commences au sud de la première volée, face au nord. Le trajet a
toujours la même forme : monter une volée, tourner, traverser jusqu'à la
base de la volée suivante, tourner encore, monter. Fais ça cinq fois et tu
atteins le drapeau tout en haut.

## Pourquoi chaque volée a besoin de son propre bout de sol

La hauteur d'un sol est une propriété de *l'endroit où tu te trouves dans
la salle*, pas du nombre de fois que tu as déjà grimpé quelque chose — il
n'existe aucun moyen de faire exister « le même endroit, mais plus haut »
deux fois. Cinq volées ne peuvent donc pas s'empiler dans la même emprise
comme le feraient les étages d'une cage d'escalier réelle ; chacune a
besoin d'une bande de salle toute neuve, décalée plus loin que la
précédente, environ 16 px plus haute que celle d'avant. C'est toute la
raison pour laquelle cet exemple est large plutôt que de grimper visuellement
vers le haut vu de dessus : cinq couloirs côte à côte, chacun réutilisant
les quatre hauteurs de marche basses du [Niveau 5](raycast_5) (8, 16, 24,
32) n'y suffit plus une fois passée la deuxième volée, alors cet exemple
dessine six marches de plus (40, 48, 56, 64, 72, 80), en continuant le même
dégradé pour qu'une marche plus claire se lise toujours comme plus haute.

## La direction continue d'alterner — et le sens du virage aussi

Les couloirs 0, 2, 4 montent vers le **nord** ; les couloirs 1, 3 montent
vers le **sud** — exactement comme au [Niveau 11](raycast_11), juste
répété. Le détail surprenant, si tu regardes de près : le virage que tu
fais pour passer d'une volée à la suivante alterne lui aussi, entre deux
virages à droite et deux virages à gauche, un palier sur deux. Monter vers
le nord puis tourner pour faire face à l'est, puis tourner encore pour
faire face au sud, ce sont deux virages **dans le même sens** (horaire).
Mais pour passer de la *fin* d'une volée qui monte vers le sud à nouveau
face à l'est pour la traversée suivante, il faut tourner dans **l'autre**
sens — sinon tu repartirais tout droit d'où tu viens. Rien dans le
mécanisme n'impose ça ; ça découle directement de la géométrie dès qu'on la
dessine.

## Isolé de bout en bout

Comme aux [Niveau 9](raycast_9), [10](raycast_10) et [11](raycast_11), rien
n'encadre aucune volée ni aucun palier — chaque palier est, en dessous,
simplement une zone plus large du MÊME objet de marche que la volée
en dessous utilise déjà. Marcher hors du bord d'un palier te ramène au sol
ordinaire ; le seul moyen de monter, c'est l'escalier lui-même.

## Structure du projet

| Objet | Rôle |
|---|---|
| `obj_person` | Le joueur et la caméra : contrôles, réglages de la vue, mini-carte, collision avec le drapeau |
| `obj_wall` | Seulement le pourtour de la salle — rien n'encadre aucune volée |
| `obj_step_8` … `obj_step_80` | Les dix hauteurs de marche utilisées sur les cinq volées et les quatre paliers (Définir la hauteur du sol) |
| `obj_goal` | Le drapeau en haut de la cinquième volée |

La salle est générée par `tools/gen_raycast_12_tower.py`, donc elle peut
être reconstruite, ou étendue à six ou sept volées, à un seul endroit (la
suite de tests vérifie que les fichiers correspondent, que le sommet de
chaque volée est exactement là où la montée suivante continue, et que rien
n'encadre aucune partie de la structure).

## À modifier pour voir

- Change `N_FLIGHTS` de 5 à 7 dans le générateur et régénère : toute la
  disposition, chaque nouvelle hauteur de marche, et la position du drapeau
  se recalculent automatiquement — rien dans le mécanisme ne le limite à
  cinq.
- Rétrécis un palier à une seule rangée au lieu de deux (comme le suggère
  déjà le [Niveau 11](raycast_11) lui-même) sur UN SEUL des quatre
  passages, et vérifie si tu peux encore y tourner de façon fiable.

## État de l'export

Les escaliers fonctionnent sur ordinateur, dans l'export HTML5 et dans
l'export Kivy (Android/iOS) (l'état d'export du Niveau 5 s'applique ici
aussi — personne n'a encore essayé un escalier en lancer de rayons sur un
téléphone).
