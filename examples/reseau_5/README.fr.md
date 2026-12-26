# Réseau — Dessine ensemble — reseau_5

Un tableau à dessin partagé. Chaque joueur dessine avec la souris, et tout
le monde voit chaque trait, chaque joueur dans sa propre couleur. Appuyez
sur **C** pour effacer tous les tableaux d'un coup.

C'est l'exemple réseau le plus simple : il n'utilise **que des messages
réseau**. Aucun objet n'est partagé entre les machines. Chaque machine
dessine ses propres points et indique aux autres où elle a dessiné.

## Lancer l'exemple

Deux machines sur le même réseau local **filaire** (ou deux fenêtres Test
Game sur une seule machine pour un essai rapide).

1. **Sur les deux machines :** ouvrez cet exemple et appuyez sur **Test
   Game** (F5).
2. Sur la machine qui héberge, appuyez sur **H**. Un petit écran
   « en attente des joueurs » apparaît : appuyez sur **Démarrer** quand
   tout le monde est connecté.
3. Sur chaque autre machine, appuyez sur **J**. Choisissez l'hôte dans la
   liste (ou tapez son adresse sur le réseau local), puis connectez-vous.
4. Maintenez le **bouton gauche de la souris** et dessinez. **C** efface
   tous les tableaux.

Couleurs : l'hôte dessine en rouge, puis bleu, vert et orange pour les
joueurs suivants.

## Comment ça marche

| Objet | Rôle |
|---|---|
| `obj_ctrl` | Contrôleur invisible, placé dans la salle. **H** héberge (`host_game` avec le salon d'attente), **J** rejoint (`join_game`, hôte `auto`). Tant que le **bouton gauche est maintenu** (événement souris global), il calcule le point `mouse_x * 1000 + mouse_y` ; s'il est nouveau, il crée un point à cet endroit et l'envoie avec `send_network_message` (message nommé `dot`). Quand l'événement **Message réseau** arrive d'un autre joueur, il crée le même point, dans la couleur de ce joueur. **C** détruit tous les points et envoie `clear`. |
| `obj_dot` | Un point d'un trait. Son image a quatre images, une par couleur ; son événement Create choisit l'image d'après `global.dot_colour`. |

À remarquer :

- **Un message ne transporte qu'une valeur**, donc un point voyage sous la
  forme d'un seul nombre : `x * 1000 + y`. Le destinataire le redécoupe :
  `x = (global.network_data - global.network_data % 1000) / 1000` et
  `y = global.network_data % 1000`.
- **Dessinez votre point tout de suite, ignorez votre propre message.**
  L'hôte reçoit aussi les messages qu'il envoie, mais un client jamais.
  Chaque machine dessine donc son point aussitôt, et l'événement Message
  réseau commence par `global.network_sender != global.player_id`.
- **Les messages ne sont pas conservés.** Un joueur qui arrive en retard ne
  voit que les traits dessinés après son arrivée. C'est la différence entre
  un message (envoyé une fois, puis disparu) et un état partagé
  (`set_shared_var`, qu'un nouveau venu reçoit). Essayez : dessinez, puis
  connectez une troisième machine.
- **Les points sont limités à 1 500.** Chaque point retient son numéro ; un
  point qui a plus de 1 500 de retard sur le plus récent se détruit, donc
  les plus anciens partent d'abord et une longue séance ne peut pas
  ralentir la salle.
- La salle tourne à **30 pas par seconde** : au plus un message par pas,
  bien en dessous du débit que l'hôte accepte de chaque joueur.
- Un trait rapide laisse des trous entre les points (un point par pas).
  Dessinez lentement, ou essayez de relier les points en exercice.

## Notes pour l'enseignant

- Ports : **45782/TCP** (jeu) et **45783/UDP** (découverte). Demandez au
  service informatique avant de l'utiliser sur un réseau géré.
- **Les salles filaires fonctionnent le mieux.** Beaucoup de bornes Wi-Fi
  scolaires bloquent le trafic entre appareils, ce qui empêche tout jeu en
  réseau local.
- La première fois que vous hébergez, le pare-feu du système demandera
  sans doute d'« autoriser les connexions entrantes » : un enseignant ou
  un administrateur devra peut-être l'accepter une fois.
- Hébergement sur ordinateur uniquement. Le projet est reconstruit par
  `tools/gen_reseau_5.py`.
