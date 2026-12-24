# Room Editor

> [English](Room-Editor) | [Français](Editeur_Salles_fr) | [Deutsch](Raum_Editor_de) | [Italiano](Editor_Stanze_it) | [Español](Editor_Salas_es) | [Português](Editor_Salas_pt) | [Slovenščina](Urejevalnik_Sob_sl) | [Українська](Redaktor_Kimnat_uk) | [Русский](Redaktor_Komnat_ru)

---

> [Back to Home](Home)

Rooms are the levels, screens, or scenes in your game. The Room Editor lets you design these spaces by placing objects, setting backgrounds, and configuring room properties.

---

## Opening the Room Editor

1. Double-click an existing room in the resource tree, or
2. Right-click **Rooms** > **Create Room**

![The Room Editor: an object palette on the left for picking what to
place, the room canvas in the center with a populated platformer level
(grid, snap, and selection tools in the toolbar above it), and room/
instance properties plus a minimap preview on the right](images/room-editor.png)

---

## Room Properties

### Basic Properties

Select the room (or click an empty part of it) to see its properties in the **Properties** panel:

| Property | Description |
|----------|-------------|
| **Name** | Unique identifier (e.g., `room_level1`); rename it in the resource tree |
| **Width** | Room width in pixels |
| **Height** | Room height in pixels |
| **Background Color** | Colour behind everything else |
| **Backgrounds** | **Configure...** opens the background layers (see below) |
| **Enable Views** | Turns the camera on; **Configure...** opens the views (see below) |
| **Instances** | How many instances the room holds |

Two settings are not in this panel: the **game speed** is the same for every room
(60 steps a second unless the project says otherwise) and is changed while the game
runs with the **Set Room Speed** action, and a room is made to keep its state when you
leave it with the **Set Room Persistent** action.

### Naming Convention

Use the `room_` prefix for rooms:
- `room_menu`
- `room_level1`
- `room_game_over`
- `room_credits`

---

## Room Editor Interface

### Toolbar
- **Save** - Save the room (Ctrl+S)
- **Undo** / **Redo** - Undo or redo the last change (Ctrl+Z / Ctrl+Y)
- **Copy**, **Cut**, **Paste**, **Duplicate** - Work on the selected instances (Ctrl+C / X / V / D)
- **Grid** - Show or hide the grid
- **Snap** - Snap placed and moved instances to the grid
- **Shift All** - Move every instance by an X/Y offset
- **Clear All** - Remove every instance from the room
- **Tile Palette...** - Paint tiles from a tileset (**+** opens another palette)
- **Float** - Open the editor in its own window

### Panels
- **Objects** (left) - The objects you can place; click one, then click in the room
- **Room** (centre) - The room itself, where you place, select and move instances
- **Properties** (right) - The room's properties, or the selected instance's

---

## Placing Objects

### Adding Instances

1. Select an object in the **Objects** panel
2. Click in the room to place an instance
3. Click and drag to paint several instances in a row

### Selecting Instances

- Click an instance to select it (clicking again on a pile of instances picks the next one down)
- Hold **Shift** and click to add an instance to the selection, or remove it
- Drag a rectangle on an empty part of the room to select every instance inside it

### Moving Instances

- Drag the selected instances with the mouse
- With **Snap** on, they land on the grid
- **Shift All** moves every instance in the room at once

### Deleting Instances

- Select instances and press **Delete**, or
- Right-click an instance to erase it (right-drag erases every instance you pass over)
- **Clear All** removes them all

---

## Grid Settings

The grid is 32 x 32 pixels:

1. Click **Grid** in the toolbar to show it
2. Click **Snap** so instances you place or move line up with it

---

## Backgrounds

### Setting a Background

1. In the room's **Properties**, click **Configure...** next to **Backgrounds**
2. Pick a layer (**Background 0** to **Background 7**) and an **Image**
3. Set the display options

### Background Options

| Option | Description |
|--------|-------------|
| **Visible** | Show/hide the layer |
| **Foreground** | Draw in front of objects |
| **Image** | The background resource to show |
| **Stretch** | Stretch to fill the room |
| **Tile H** | Repeat horizontally |
| **Tile V** | Repeat vertically |
| **H Speed** | Horizontal scroll speed (parallax) |
| **V Speed** | Vertical scroll speed (parallax) |

### Background Layers

A room supports up to **8 background layers**, each with its own scroll
speed for parallax effects. Example layout:
- Layer 0: Sky (farthest back)
- Layer 1: Mountains (slower scroll)
- Layer 2: Trees (medium scroll)
- Layer 3: Ground (no scroll)

---

## Views (Camera)

Views control what portion of the room is visible on screen. Up to **8
views** (View 0 through View 7) can be configured per room — View 0 is
visible by default; enable additional views for split-screen or picture-
in-picture setups.

### Enable Views

1. Check **Enable Views** in the room's properties
2. Click **Configure...** under it and set up View 0 (the primary view)

### View Properties

| Property | Description |
|----------|-------------|
| **View in Room: X/Y** | Top-left corner of the view in the room |
| **View in Room: Width/Height** | Size of the visible area |
| **Port on Screen: X/Y** | Position on screen |
| **Port on Screen: Width/Height** | Size on screen (can stretch) |
| **Follow** | Object the view follows |
| **H Border / V Border** | Dead zone before the camera moves |
| **H Speed / V Speed** | How fast the camera may move (-1 = no limit) |

### Following an Object

To make the camera follow the player:
1. Set **Follow** to `obj_player`
2. Adjust **H Border** and **V Border** for smooth scrolling

---

## Room Order

The order of rooms in the resource tree determines:
1. Which room loads first (top room = starting room)
2. Order for "Next Room" and "Previous Room" actions

### Changing Room Order

- Drag rooms in the resource tree to reorder
- Or right-click and use **Move Up** / **Move Down**

---

## Instance Properties

When you select an instance, you can modify:

| Property | Description |
|----------|-------------|
| **Position (X, Y)** | Exact coordinates |
| **Scale** | Size multiplier |
| **Rotation** | Angle in degrees |
| **Visible** | Whether the instance is drawn |

---

## Tips and Best Practices

### Organization
- Name rooms clearly by purpose
- Keep the main menu as the first room
- Use consistent room sizes within a game

### Performance
- Don't place too many instances in one room
- Use tiles for static level geometry
- Destroy off-screen instances when possible

### Level Design
- Start with a rough layout
- Test frequently as you build
- Leave space for player movement
- Consider enemy placement and difficulty

---

## Example: Platform Level Layout

```
room_level1 (640 x 480)

Instances:
- obj_player at (64, 400)
- obj_ground at (0, 448), (32, 448), (64, 448)... (full row)
- obj_platform at (200, 350)
- obj_platform at (350, 250)
- obj_coin at (220, 320), (370, 220)
- obj_enemy at (400, 416)
- obj_goal at (600, 400)

Background:
- bg_sky (tiled, no scroll)
- bg_clouds (tiled horizontal, speed = 1)
```

---

## Next Steps

- [[Object-Editor]] - Create objects to place in rooms
- [[Events-and-Actions]] - Add interactivity to your levels
- [[Exporting-Games]] - Share your completed game
