# Input Events

*[Home](Home) | [Event Reference](Event-Reference) | [Full Action Reference](Full-Action-Reference)*

### Keyboard (Continuous)
| Property | Value |
|----------|-------|
| **Name** | `keyboard` |
| **Icon** | ⌨️ |
| **Category** | Input |
| **Preset** | Beginner |

**Description:** Fires continuously while a key is held down.

**Best for:** Smooth, continuous movement

**Supported Keys:**
- Arrow keys (up, down, left, right)
- Letters (A-Z)
- Numbers (0-9)
- Space, Enter, Escape
- Function keys (F1-F12)
- Modifier keys (Shift, Ctrl, Alt)

---

### Keyboard Press
| Property | Value |
|----------|-------|
| **Name** | `keyboard_press` |
| **Icon** | 🔘 |
| **Category** | Input |
| **Preset** | Intermediate |

**Description:** Fires once when a key is first pressed.

**Best for:** Single actions (jump, shoot, menu select)

**Difference from Keyboard:** Only fires once per press, not while held.

---

### Keyboard Release
| Property | Value |
|----------|-------|
| **Name** | `keyboard_release` |
| **Icon** | ⬆️ |
| **Category** | Input |
| **Preset** | Full (Development edition) |

**Description:** Fires once when a key is released.

**Common uses:**
- Stop movement when key released
- End charging attacks
- Toggle states

---

### Keyboard (No Key)
| Property | Value |
|----------|-------|
| **Name** | `keyboard_no_key` |
| **Icon** | ⌨️ |
| **Category** | Input |
| **Preset** | Beginner |

**Description:** Fires each frame while **no** key is being held.

**When it fires:** Every frame that the keyboard is idle, *before* the Step event.

**Common uses:**
- Stop movement when the player releases all keys (grid/maze games)
- Idle animations

---

### Mouse
| Property | Value |
|----------|-------|
| **Name** | `mouse` |
| **Icon** | 🖱️ |
| **Category** | Input |
| **Preset** | Full (Development edition) |

**Description:** Mouse button and movement events.

**Event Types:**

| Type | Description |
|------|-------------|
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

---

## Other Event Categories

- [Object Events](Event-Reference-Object) - Create, Step, Destroy
- [Collision Events](Event-Reference-Collision) - Object collisions
- [Timing Events](Event-Reference-Timing) - Alarms, Step variants
- [Drawing Events](Event-Reference-Drawing) - Custom rendering
- [Room Events](Event-Reference-Room) - Room transitions
- [Game Events](Event-Reference-Game) - Game start/end
- [Other Events](Event-Reference-Other) - Boundaries, Lives, Health

[← Back to Event Reference](Event-Reference)
