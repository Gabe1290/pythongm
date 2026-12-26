# Network — Draw Together — reseau_5

A shared drawing board. Every player draws with the mouse, and everyone
sees every stroke, each player in their own colour. Press **C** to wipe
every board at once.

It is the gentlest network sample: it uses **network messages only**. No
object is shared between the machines. Each machine draws its own dots, and
tells the others where it drew.

## Run it

Two machines on the same **wired** LAN (or two Test Game windows on one
machine for a quick check).

1. **Both machines:** open this sample and press **Test Game** (F5).
2. On the machine that will host, press **H**. A small "waiting for
   players" screen appears: press **Démarrer / Start** when everyone has
   joined.
3. On every other machine, press **J**. Pick the host from the list (or
   type its LAN address), then connect.
4. Hold the **left mouse button** and draw. **C** clears every board.

Colours: the host draws in red, then blue, green and orange for the next
players.

## How it works

| Object | Role |
|---|---|
| `obj_ctrl` | Invisible controller, placed in the room. **H** hosts (`host_game` with the waiting room), **J** joins (`join_game`, host `auto`). While the **left button is held** (global mouse event) it works out the point `mouse_x * 1000 + mouse_y`; if it is new, it creates a dot there and sends it with `send_network_message` (message name `dot`). When a **Network message** event arrives from another player, it creates the same dot, in that player's colour. **C** destroys every dot and sends `clear`. |
| `obj_dot` | One dot of a stroke. Its picture has four frames, one colour each; its Create event picks the frame from `global.dot_colour`. |

Things worth noticing:

- **A message carries one value**, so a point travels as one number:
  `x * 1000 + y`. The receiver takes it apart again:
  `x = (global.network_data - global.network_data % 1000) / 1000` and
  `y = global.network_data % 1000`.
- **Draw your own dot at once, ignore your own message.** The host also
  receives the messages it sends, but a client never does. So every
  machine draws its own dot straight away, and the Network message event
  starts with `global.network_sender != global.player_id`.
- **Messages are not saved.** A player who joins late sees only the strokes
  drawn after they arrived. That is the difference between a message (sent
  once, then gone) and shared state (`set_shared_var`, which a newcomer
  receives). Try it: draw, then join a third machine.
- **The dots are capped at 1,500.** Every dot remembers its number; a dot
  more than 1,500 behind the newest one destroys itself, so the oldest go
  first and a long session cannot slow the room down.
- The room runs at **30 steps per second**: at most one message per step,
  well under the rate the host accepts from each player.
- A fast stroke leaves gaps between dots (one dot per step). Draw slowly,
  or try joining the dots as an exercise.

## Notes for teachers

- Ports: **45782/TCP** (game) and **45783/UDP** (discovery). Ask IT
  before using on a managed network.
- **Wired labs work best.** Many school Wi-Fi access points block
  device-to-device traffic, which stops LAN multiplayer entirely.
- The first time you host, the OS firewall will likely ask to "allow
  incoming connections": a teacher/admin may need to approve it once.
- Desktop only for hosting. The project is rebuilt by
  `tools/gen_reseau_5.py`.
