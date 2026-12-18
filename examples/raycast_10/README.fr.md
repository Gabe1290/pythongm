# 2.5 D — Niveau 10 : le plateau

Une plate-forme surélevée, posée librement au milieu ouvert d'une salle, avec
un escalier qui monte à un bout et un escalier qui descend à l'autre — rien
n'encadre ni l'un ni l'autre. Avance tout droit sur toute la longueur : ça
monte, ça traverse le sommet plat, ça redescend de l'autre côté.

## Comment jouer

| Touche | Action |
|---|---|
| **↑** / **↓** | Avancer / reculer |
| **←** / **→** | Tourner à gauche / à droite |

Tu commences à l'ouest du plateau, face à l'est. Maintiens **↑** et tu
grimperas l'escalier ouest, traverseras le sommet plat du plateau,
descendras l'escalier est, et atteindras le drapeau — un seul trajet continu,
sans avoir besoin de tourner.

## Pourquoi ce n'est pas tout à fait une fosse

L'idée derrière ce niveau était un escalier qui monte *au-dessus* du sol et
un autre qui descend *en dessous* — mais `extensions/raycast_2_5d/
heights.py` limite chaque hauteur de sol à l'intervalle `[0, max]`
(« pas de fosses ») : le sol de la salle lui-même est déjà la hauteur la plus
basse possible pour une cellule. Ici, le « haut » et le « bas » sont donc
tous deux mesurés depuis ce même sol — le plateau s'élève *au-dessus* de lui
aux deux bouts, et redescendre par l'un ou l'autre bout te ramène *à* ce même
niveau. Le moteur n'a simplement pas encore de fosse sous le sol à montrer ;
voir « À modifier pour voir » ci-dessous pour ce qu'il faudrait changer.

## Isolé, mais pas grimpable de partout

La pyramide du [Niveau 9](raycast_9) se grimpe par n'importe lequel de ses
quatre côtés. Ce plateau, lui, est délibérément **différent** : seuls ses
deux petits côtés ont un escalier. Approche-toi plutôt de son bord nord ou
sud, et tu verras qu'il te bloque exactement comme un mur — une seule marche
de 32 px dans une cellule dépasse largement la **Hauteur max. d'une marche**
(12 px), la même règle que le pilier du [Niveau 5](raycast_5) utilisait pour
arrêter son monstre. Rien n'est dessiné là pour t'avertir ; la seule
différence de hauteur fait office de mur. « Isolé » ne veut pas dire
« grimpable partout » — ce sont deux choix de conception séparés, et ce
niveau montre qu'on peut choisir l'un ou l'autre.

## Structure du projet

| Objet | Rôle |
|---|---|
| `obj_person` | Le joueur et la caméra : contrôles, réglages de la vue, mini-carte, collision avec le drapeau |
| `obj_wall` | Seulement le pourtour de la salle — rien n'encadre le plateau ni les escaliers |
| `obj_step_8` … `obj_step_32` | Les deux escaliers et le sommet plat du plateau (Définir la hauteur du sol), réutilisés du Niveau 5 |
| `obj_goal` | Le drapeau après l'escalier est |

La salle est générée par `tools/gen_raycast_10_mesa.py`, donc elle peut être
reconstruite ou modifiée à un seul endroit (la suite de tests vérifie que les
fichiers correspondent, et que les deux escaliers sont de vrais miroirs l'un
de l'autre).

## À modifier pour voir

- Ajoute un troisième escalier sur le bord nord ou sud du plateau : copie les
  trois objets de marche de l'escalier ouest vers de nouvelles colonnes à cet
  endroit. Ce côté se grimpe désormais aussi — la règle « seulement les deux
  bouts » était un choix de ce niveau, pas une limite du mécanisme.
- Une vraie fosse (un sol *sous* le sol de la salle) n'est pas encore prise
  en charge — `max_floor_height`/`_clamped` dans `heights.py` auraient besoin
  d'un côté « sol » qui corresponde à leur côté « plafond », et la marche en
  colonnes du moteur de rendu devrait aussi dessiner vers le bas. Ça
  vaudrait un document de plan si on le souhaite un jour ; la forme « plateau »
  de cet exemple est le substitut honnête d'aujourd'hui.

## État de l'export

Les escaliers fonctionnent sur ordinateur, dans l'export HTML5 et dans
l'export Kivy (Android/iOS) (l'état d'export du Niveau 5 s'applique ici aussi
— personne n'a encore essayé un escalier en lancer de rayons sur un
téléphone).
