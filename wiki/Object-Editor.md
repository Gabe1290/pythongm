# Object Editor

> [English](Object-Editor) | [Français](Editeur_Objets_fr) | [Deutsch](Objekt_Editor_de) | [Italiano](Editor_Oggetti_it) | [Español](Editor_Objetos_es) | [Português](Editor_Objetos_pt) | [Slovenščina](Urejevalnik_Objektov_sl) | [Українська](Redaktor_Obiektiv_uk) | [Русский](Redaktor_Obektov_ru)

---

> [Back to Home](Home)

Objects are the core building blocks of your game. They represent everything from players and enemies to collectibles and UI elements.

---

## Opening the Object Editor

1. Double-click an existing object in the resource tree, or
2. Right-click **Objects** > **Create New Object...**

![The Object Editor: an event list on the left (Create, Step, several
Collision events, Keyboard, No More Lives, Game Start), object properties
(sprite, parent, Visible/Persistent/Solid) on the right, and the Event
List / Blockly / Code Editor tabs that switch how you author each event's
actions](images/object-editor.png)

---

## Object Properties

### Basic Properties

| Property | Description |
|----------|-------------|
| **Sprite** | The picture the object shows |
| **Parent** | An object this one inherits from (events, including collisions) |
| **Depth** | Drawing order: a lower depth is drawn in front |
| **Visible** | Whether the object is drawn (default: on) |
| **Persistent** | The object survives room changes |
| **Stay destroyed** | Once destroyed, it does not come back when the room restarts |
| **Solid** | Solid objects block movement |

The object's **name** (e.g. `obj_player`) is its name in the resource tree; rename it there.

### Naming Convention

Use the `obj_` prefix for objects:
- `obj_player`
- `obj_enemy`
- `obj_coin`
- `obj_wall`

---

## Events

Events are triggers that cause actions to execute. Click **+ Add Event** to add one.

### Common Events

| Event | When It Triggers |
|-------|------------------|
| **Create** | Once when an instance is created |
| **Destroy** | When the instance is destroyed |
| **Step** | Every game step (60 times per second by default) |
| **Begin Step** / **End Step** | At the start / end of every step |
| **Draw** | During the drawing phase |
| **Draw GUI** | On top of everything, not moved by the view (for a score or a HUD) |
| **Alarm [0-11]** | When an alarm timer reaches zero |

### Keyboard Events

| Event | When It Triggers |
|-------|------------------|
| **Keyboard Press** | Once when a key is pressed down |
| **Keyboard Release** | Once when a key is released |
| **Keyboard (held)** | Every step while a key is held |
| **Keyboard <No Key>** | Every step while no key is held |

### Mouse Events

| Event | When It Triggers |
|-------|------------------|
| **Mouse <Left Button>** (Right, Middle) | When that button is pressed while the pointer is over the instance |
| **Mouse <Left Released>** (Right, Middle) | When that button is released over the instance |
| **Mouse <Left Down>** (Right) | Every step while that button is held over the instance |
| **Mouse <Left Double Click>** (Right) | Two clicks on the instance within half a second |
| **Mouse <Enter>** / **Mouse <Leave>** | Once, when the pointer comes onto the instance / goes off it |
| **Mouse <Hover>** | Every step while the pointer is over the instance |
| **Mouse <Move>** | When the mouse moves, anywhere |
| **Mouse <Wheel Up>** / **Mouse <Wheel Down>** | When the wheel turns, anywhere |
| **Mouse <Drag Start>** / **<Drag>** / **<Drag End>** | A left-button drag begun on the instance: at the first movement, at each movement, at the release |
| **Global Mouse <Left Button>** (Right; also **<Left Released>**, **<Right Released>**) | The same, but anywhere in the window |

"Over the instance" means over its sprite (its collision box; for a precise sprite, its
visible pixels). An object without a sprite is never under the pointer: an object that must
react to a click anywhere -- a game board, a menu -- uses the Global events. On a touch screen,
a touch is the left button. In the Blockly editor, the mouse block's choices marked
"(anywhere)" are the Global events.

### Collision Events

| Event | When It Triggers |
|-------|------------------|
| **Collision With...** [object] | When the instance starts touching an instance of that object |

### Other Events

| Event | When It Triggers |
|-------|------------------|
| **Outside Room** | When the instance is completely outside the room |
| **Intersect Boundary** | When the instance overlaps the room's edge |
| **Game Start** | Once when the game begins |
| **Game End** | Once when the game closes |
| **Room Start** | When entering a room |
| **Room End** | When leaving a room |
| **Animation End** | When the sprite's animation reaches its last frame |
| **No More Lives** / **No More Health** | When lives / health drop to 0 |

---

## Actions

Actions are operations performed when events trigger. Each event can have multiple actions that execute in order.

### Movement Actions

- **Set Speed** - Set movement speed
- **Set Direction** - Set movement direction (0-360 degrees)
- **Set Horizontal Speed** - Set left/right velocity
- **Set Vertical Speed** - Set up/down velocity
- **Move Towards Point** - Move toward coordinates
- **Jump To Position** - Instantly move to coordinates
- **Jump to Start Position** - Return to starting position
- **Jump to Random Position** - Move to random position

### Instance Actions

- **Create Instance** - Spawn a new object
- **Destroy Instance** - Remove the current instance
- **Change Instance** - Transform into another object type

### Timing Actions

- **Set Alarm** - Start a countdown timer
- **Sleep** - Pause execution briefly

### Drawing Actions

- **Draw Sprite** - Draw a sprite image
- **Draw Text** - Display text on screen
- **Draw Rectangle** - Draw a filled or outlined rectangle
- **Draw Score** - Display the current score
- **Draw Lives** - Display remaining lives
- **Draw Health Bar** - Display health bar

### Score/Lives/Health

- **Set Score** - Change the score value
- **Set Lives** - Change lives count
- **Set Health** - Change health value
- **Test Score** - Check score condition
- **Test Lives** - Check lives condition
- **Test Health** - Check health condition

### Room Actions

- **Next Room** - Go to the next room
- **Previous Room** - Go to the previous room
- **Restart Room** - Reset the current room
- **Go to Room** - Jump to a specific room

### Sound Actions

- **Play Sound** - Play a sound effect
- **Stop Sound** - Stop a playing sound
- **Play Music** - Play background music
- **Stop Music** - Stop background music

### Variable Actions

- **Set Variable** - Assign a value to a variable
- **Test Variable** - Check a variable condition

---

## Visual Programming with Blockly

Instead of using the action list, you can switch to the **Blockly** tab for visual programming:

1. Open an object
2. Click the **Blockly** tab
3. Drag blocks from the toolbox to create logic
4. Blocks snap together to form complete programs

See [[Visual-Programming]] for more details.

---

## Tips and Best Practices

### Organization
- Give objects descriptive names
- Group related objects with similar prefixes
- Keep the Create event for initialization only

### Performance
- Avoid heavy calculations in the Step event
- Use alarms instead of counting frames manually
- Destroy instances that leave the room

### Debugging
- Use the **Show Message** action to display values
- Check the console output for errors
- Test frequently as you build

---

## Example: Simple Enemy AI

```
Create Event:
  - Set Alarm[0] = 60 (1 second at 60 FPS)
  - Set direction = random(360)
  - Set speed = 2

Alarm[0] Event:
  - Set direction = random(360)
  - Set Alarm[0] = 60

Collision with obj_player:
  - Set Lives relative = -1
  - Destroy Instance
```

---

## Next Steps

- [[Room-Editor]] - Place objects in your game levels
- [[Events-and-Actions]] - Complete reference of all events and actions
- [[Visual-Programming]] - Learn Blockly block programming
