# Web Editor

*[Home](Home) | [Getting Started](Getting-Started) | [Exporting Games](Exporting-Games)*

---

The **PyGameMaker web editor** is a simpler PyGameMaker that runs entirely in a web browser: nothing to
install, and it works on a school Chromebook. It is made for the **junior** and **beginner** levels:
objects with blocks, rooms, imported pictures and sounds, and the first four lessons. Projects move freely
between the web editor and the desktop PyGameMaker.

## Opening it

Use the address your teacher gives you. Teachers who want to put the editor online, on a school site or on
a USB stick, will find the details in
[docs/WEB_HOSTING.md](https://github.com/Gabe1290/pythongm/blob/main/docs/WEB_HOSTING.md).

The editor cannot be opened by double-clicking its `index.html` file; it has to come from a web address.

## What you can do

| | |
|---|---|
| **New Project** | Start an empty project (it already contains one room). |
| **Open Project** | Open a project saved as a `.zip`, by the web editor or by the desktop PyGameMaker. You can also drag the `.zip` onto the page. |
| **Import pictures or sounds** | Add PNG, JPG, GIF, BMP or WEBP pictures and WAV, OGG, MP3 or M4A sounds (or drag them onto the page). A picture becomes a sprite; a sound becomes a sound. |
| **Objects** | *Edit* opens an object with two tabs: **Blocks** (the same Blockly blocks as the desktop) and **List** (events and actions as a list, with their settings). Above them, choose the object's sprite and tick *Visible*, *Solid* or *Persistent*. |
| **Rooms** | *Edit* opens the room: pick an object and click to place it, drag to move, use the eraser or the right mouse button to remove. Grid, snap, size and background colour are above the room. *Undo* and *Redo* work here. |
| **Sprites** | *Edit* sets the number of frames (side by side in the picture), the animation speed and the origin. |
| **▶ Test Game** | Runs the game below the editor, with your latest changes, even unsaved ones. *Stop* ends it. |
| **Export as HTML5…** | Downloads the game as one `.html` file: anyone can open it in a browser to play, no PyGameMaker needed. It is the same file the desktop's HTML5 export makes. |
| **Tutorials** | The first four tutorials, beside the editor, with a button that adds each lesson's pictures to your project. |
| **Language** | The menu at the top: English, Français, Deutsch, Español, Italiano, Polski, Português, Русский, Slovenščina, Українська. |

## Saving your work

- **The editor keeps a draft in this browser** as you work (*Autosave: on*). If the page is closed by
  accident, it offers to **restore** the draft the next time.
- **The draft stays in this browser on this computer, at this address.** To keep your work, take it home or
  open it in the desktop PyGameMaker, use **Save Project** and keep the file.
- If the editor says *Autosave is not available here* (private browsing, some school settings), save a
  `.zip` often.
- Opening another project while the open one has unsaved changes asks first.

## Moving between the web editor and the desktop

A `.zip` saved by the web editor opens in the desktop PyGameMaker unchanged, and a desktop project saved as
a `.zip` opens in the web editor. The web editor refuses a project made by a newer PyGameMaker than it knows,
rather than risk damaging it.

Some projects use things the web editor does not have yet. They still open, play and save back, but:
- **fonts and scripts** are kept but cannot be edited (they are not listed), and **Test Game** skips the actions
  that call a script: the *treasure* sample, for example, plays without them and the game's messages say
  *Unknown action: execute_script*;
- **extensions** (3D view, micro:bit, Thymio, network games…) are not available;
- an object whose blocks the web editor cannot fully show opens **locked** in the *Blocks* tab, with a message
  saying what would be lost. Its *List* tab still works.

## What it does not do (yet)

- Drawing or painting sprites, and editing sounds: import pictures and sounds made elsewhere.
- Choosing a room's background image or tiles (existing ones are shown; the background colour can be changed).
- The sample games are not listed in the editor; open a sample's `.zip` instead.
- Lessons 5 and later, and the features of the higher levels.

## Good to know

- **Test Game** in the web editor uses the same game engine as the HTML5 export, not the desktop one. A game can
  behave slightly differently from *Test Game* in the desktop PyGameMaker.
- Games that run Python code (the *Execute Code* action, used by the match-3 samples) need internet access
  when they start.
- Nothing you make is sent anywhere: your projects stay in your browser and in the files you save.
