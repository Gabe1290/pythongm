# Labyrinthe 3 avec Blockly — Leçon 4 : Des portes qui s'ouvrent toutes seules — Guide de l'enseignant·e

*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*

**Télécharger :** [PDF](downloads/Teacher-Guide-maze-3-blockly-04-level2-doors_fr.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-04-level2-doors_fr.odt) · [Projets de référence (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Quatrième leçon de *Labyrinthe 3 avec Blockly* (exemple **Labyrinthe — Niveau 3**). Les élèves doivent avoir fait les leçons 1 à 3. La même leçon avec la liste des événements est la leçon 4 de *Labyrinthe 3, niveau par niveau*.

## Vue d'ensemble

Le niveau 2 ajoute un seul objet, `obj_door`, qui porte trois idées : le bloc **À chaque étape** (du code qui s'exécute à chaque étape, ici 30 fois par seconde), une question qui **compte des instances** (**Tester le nombre d'instances** : reste-t-il 0 `obj_diamond` ?), et la paire **Début de Bloc** … **Fin de Bloc**, pour qu'une seule question contrôle deux blocs. La porte est aussi un troisième usage de l'héritage : enfant de `wall_corner`, elle arrête le chat sans aucun bloc à elle.

> **Info:** C'est un autre style de question qu'à la leçon 3. Là, **Si niveau suivant existe** garde ses blocs dans des bouches **alors** et **sinon**. Ici, comme **Tester l'alignement sur la grille** à la leçon 2, la question est un bloc plat qui contrôle le bloc juste en dessous, et **Début de Bloc** … **Fin de Bloc** fait du « bloc suivant » un groupe. Blockly montre le tout comme une seule pile plate, dans le même ordre que la liste des événements ; il vaut la peine de dessiner les deux formes côte à côte au tableau.

## Durée suggérée (45 minutes)

| Moment | Durée | Ce qui se passe |
|---|---|---|
| Jouer | 5 min | Partie 1 : la porte bloque, puis disparaît après le 20e bonbon |
| La porte est un mur | 5 min | Partie 2, étape 3 : parent `wall_corner` |
| À chaque étape et la question | 15 min | Partie 2, étapes 4 à 8 |
| Modifier | 15 min | Partie 3 : 10 bonbons restants ; enlever la paire |
| Feuille d'exercices | 5 min | Parties A et B en classe |


## Déroulé étape par étape et difficultés fréquentes

**La porte est un mur.** `obj_door` est solide avec le parent `wall_corner` : placé sous la porte en (32, 96) et dirigé vers le haut, le chat s'arrête sous la porte et ne peut pas atteindre le drapeau en (32, 32).

**À chaque étape et la question.** Le seul bloc d'événement est **À chaque étape** : **Tester le nombre d'instances** avec **Objet:** `obj_diamond`, **Nombre:** 0, **Comparaison:** `égal` ; puis **Début de Bloc**, **Jouer un son**, **Détruire cette instance**, **Fin de Bloc**. Le niveau 2 a 20 bonbons. La porte reste tant qu'il reste un bonbon et disparaît à l'étape qui suit le dernier bonbon mangé. Le niveau 3 a quatre portes ; elles s'ouvrent toutes ensemble, puisque chacune pose la même question.

**Idée fausse fréquente :** les élèves pensent que la porte « remarque » le dernier bonbon. Dites clairement que la porte pose la même question 30 fois par seconde et que c'est la réponse qui change ; rien n'est envoyé à la porte.

**Un mot qui se répète.** Dans ce cours, tout est un « bloc », et **Début de Bloc** / **Fin de Bloc** sont aussi des blocs. Parlez de « la paire » ou des « crochets » pour éviter « le bloc de blocs ».

**Changer la condition (étape 9).** **Nombre:** 10 avec **Comparaison:** `inférieur ou égal` ouvre la porte dès qu'il reste 10 bonbons (vérifié dans le moteur avec les blocs modifiés ainsi : encore fermée à 11, ouverte à 10). En français, la liste déroulante affiche `inférieur ou égal` ; en anglais, elle affiche la valeur brute `less_equal`.

**Enlever la paire (étape 10).** Le moment le plus instructif de la leçon, et celui où l'on se trompe le plus dans Blockly. Faire glisser un bloc emmène tous les blocs en dessous, donc un·e élève qui fait glisser **Début de Bloc** vers la corbeille jette toute la pile. La fiche utilise plutôt le menu du clic droit : **Supprimer le bloc** n'enlève que ce bloc, et les blocs en dessous remontent (vérifié dans le moteur : la question ne contrôle alors que **Jouer un son**, et **Détruire cette instance** s'exécute sans condition dès la première étape, donc la porte disparaît avant que le joueur bouge). Demandez aux élèves de prédire avant de tester. Pour remettre la paire, ils prennent **Début de Bloc** et **Fin de Bloc** dans la catégorie **Contrôle** de la boîte à outils et les déposent chacun à sa place.

> **Astuce:** **Projets de référence.** Les téléchargements du cours contiennent l'exemple avec la porte qui s'ouvre à 10 bonbons, et avec la paire enlevée, les mêmes que pour *Labyrinthe 3, niveau par niveau*.

## Vocabulaire introduit

| Terme | Ce que ça veut dire ici |
|---|---|
| À chaque étape | Bloc d'événement qui s'exécute à chaque étape tant que l'objet existe |
| Instance | Un exemplaire d'un objet dans une salle |
| Tester le nombre d'instances | Bloc question qui compte les instances d'un objet |
| Début de Bloc … Fin de Bloc | Un groupe de blocs contrôlé par une seule question |


## Questions de discussion

- Est-ce du gaspillage de poser la même question 30 fois par seconde ? Quelle serait l'autre solution ?
- Pourquoi la règle est-elle écrite dans la porte et pas dans le bonbon ?
- Quelles autres règles d'un jeu pourraient être « surveiller jusqu'à ce que ça devienne vrai » ? (Gagner quand il n'y a plus d'ennemis ; un minuteur.)
- Pourquoi les quatre portes du niveau 3 s'ouvrent-elles au même moment ?

## Différenciation

- **Soutien :** imprimez l'image des blocs de la porte et laissez les élèves tracer un crochet de **Début de Bloc** à **Fin de Bloc** ; jouez la scène (un·e élève est la porte et demande « il reste des bonbons ? » pendant que les autres « mangent » des bonbons en papier).
- **Approfondissement :** le défi *Va plus loin* (une porte qui attend les monstres, avec **Tester le nombre d'instances** sur un objet monstre).

## Corrigé de la feuille d'exercices

**Partie A :** 1-D, 2-C, 3-A, 4-B.

**Partie B :** 1. « Reste-t-il exactement 0 bonbon dans la salle ? » 2. **Jouer un son** et **Détruire cette instance** (les blocs entre **Début de Bloc** et **Fin de Bloc**). 3. La porte elle-même (l'objet qui exécute le bloc). 4. `wall_corner` : la porte est son enfant, donc le bloc **Quand collision avec** `wall_corner` du chat l'arrête devant la porte.

**Partie C :**

1. 40 s × 30 = environ 1200 fois.
2. **Début de Bloc** et **Fin de Bloc** ont été enlevés. La question ne contrôle alors que **Jouer un son**, donc **Détruire cette instance** s'exécute à chaque étape, dès la première.
3. Non : chaque porte est une instance du même `obj_door`, donc chacune exécute le même bloc **À chaque étape** et s'ouvre quand le dernier bonbon a disparu.

**Parties D et E :** réalisation et bilan.

## Grille d'évaluation : Les portes

| Niveau | Ce que l'élève sait montrer |
|---|---|
| 4 - Complet | Explique **À chaque étape**, la question et la paire, et pourquoi la porte arrête le chat ; a fait les deux modifications et a prédit l'effet de l'enlèvement de la paire |
| 3 - Fonctionnel | Explique la question et la paire ; a fait une modification |
| 2 - En partie | Trouve **À chaque étape** mais ne sait pas dire pourquoi la paire est nécessaire |
| 1 - Commencé | A joué au niveau 2 et ouvert l'onglet Blockly de `obj_door` |


## Liste de vérification de fin de séance

- [ ] Chaque élève a remis la paire et la condition de la porte à 0 `égal`
- [ ] Chaque élève sait dire à quelle fréquence s'exécute un bloc **À chaque étape**
- [ ] Notez qui confond encore « le bloc suivant » et « la paire »
