# Web Editor

*[Home](Home) | [Getting Started](Getting-Started) | [Exporting Games](Exporting-Games)*

---

The **PyGameMaker web editor** is a simpler PyGameMaker that runs entirely in a web browser: nothing to
install, and it works on a school Chromebook. It is made for the **junior** and **beginner** levels:
objects with blocks, rooms, sprites and backgrounds you draw or import, sounds, and the first four lessons.
Projects move freely between the web editor and the desktop PyGameMaker.

## Opening it

The web editor is online at **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**. If your teacher gives you another address (a school's own copy), use that one. Teachers who want to put the editor online, on a school site or on
a USB stick, will find the details in
[docs/WEB_HOSTING.md](https://github.com/Gabe1290/pythongm/blob/main/docs/WEB_HOSTING.md).

The editor cannot be opened by double-clicking its `index.html` file; it has to come from a web address.

## The layout

The editor is laid out like the desktop PyGameMaker:

- **the toolbar** at the top: small pictures, each with its name when you rest the mouse on it, and a ☰
  **Menu** at the far right for the language and the theme;
- **the list of your project** on the left: Sprites, Sounds, Backgrounds, Objects, Rooms, Scripts and Fonts, with a
  filter box, a **+** to make a sprite, background, object, room, script or font, and a menu on a right-click or a long press;
- **the editors** in the middle, one **tab** per opened sprite, background, object or room, after a **Welcome** tab;
- **Properties** on the right: the selected asset's name, type, preview, *Rename* and *Delete* (and, while a
  room is open, its size, background colour and background picture);
- **Tutorials** on the far right when opened, and a status bar at the bottom.

The panes can be resized by dragging the lines between them. On a narrow screen (a tablet, under about
1100 pixels wide) the list and the Properties pane are folded away and open over the editor from two extra
buttons in the toolbar.

## On a phone or tablet

On a phone the editor rearranges itself so that each screen fits:

- the toolbar keeps the project list, *Save Project*, *Test Game*, Properties and ☰ **Menu**; *New Project*, *Open Project*, *Export as HTML5…*, *Import pictures or sounds* and *Tutorials* move into the menu;
- in an object, the Sprite, Parent and check boxes fold behind a **Properties ▸** button, so the blocks get the screen;
- a lesson covers the editor: **Back to the editor** puts it away, and **📖 Show the lesson** at the bottom brings it back on the same page;
- in the drawing editors the tools and the colours are strips above the drawing (a column beside it when the phone is held sideways); the other settings and the frames are behind **More ▸**;
- in a room one finger places objects; turn on **✋ Scroll** to move around the room with one finger, or use two fingers.

A tablet keeps the computer's layout, with bigger buttons. A whole game is most comfortable to build on a tablet or a computer; a phone is fine for small changes, the lessons and playing.

## What you can do

| | |
|---|---|
| **New Project** | Start an empty project (it already contains one room). |
| **Open Project** | Open a project saved as a `.zip`, by the web editor or by the desktop PyGameMaker. You can also drag the `.zip` onto the page. |
| **Import pictures or sounds** | Add PNG, JPG, GIF, BMP or WEBP pictures and WAV, OGG, MP3 or M4A sounds (or drag them onto the page). A picture becomes a sprite (for a background, use *Import a picture* from the **+** beside Backgrounds); a sound becomes a sound. |
| **Objects** | A click on its name (or *Edit* in its menu) opens an object with two tabs: **Blocks** (the same Blockly blocks as the desktop) and **List** (events and actions as a list, with their settings). Above them, choose the object's sprite and its *Parent* (an object it inherits events and collisions from), and tick *Visible*, *Solid* or *Persistent*. |
| **Rooms** | A click opens the room: pick an object and click to place it, drag to move, use the eraser or the right mouse button to remove. Grid and snap are above the room; size, background colour and background picture (repeated or stretched) in Properties. *Undo* and *Redo* work here. |
| **Sprites** | *Draw a new sprite* (the **+** beside Sprites), or click one to open it. Draw with a pencil, eraser, colour picker, fill, line, rectangle, ellipse and selection, in any colour, also half-transparent; add, copy, move and play animation frames; set the speed, the origin and precise collision; resize; undo and redo. |
| **Backgrounds** | *Draw a new background* (640 x 480) or import one, with the same tools. Set *Tile horizontally* and *Tile vertically*, check the edges with *Repeated 3 x 3*, and set a tilesheet grid. |
| **Scripts** | The **+** beside Scripts makes a script; a click opens its Python code, as in the desktop's script editor (Tab indents; Esc then Tab leaves the box). *Execute Script* runs it, with `argument0` to `argument4`; renaming a script renames it in *Execute Script* too. |
| **Fonts** | The **+** beside Fonts makes a font; a click opens one: *Font family*, *Size* (4 to 200), *Bold* and *Italic*, with a sample line. A font names one installed on the computer, as in the desktop's font editor; renaming it renames it in *Set Draw Font* too. |
| **▶ Test Game** | Runs the game in the middle of the page, with your latest changes, even unsaved ones (F5 inside an editor does the same). *Stop* ends it. |
| **Export as HTML5…** | Downloads the game as one `.html` file: anyone can open it in a browser to play, no PyGameMaker needed. It is the same file the desktop's HTML5 export makes. |
| **Tutorials** | The first four tutorials, beside the editor, with an *Add this lesson's pictures* button. In English, French, German, Spanish, Italian, Polish, Portuguese, Russian and Slovenian they are written for the web editor itself: every step names its buttons and block drawers. In the other languages the lessons are the desktop ones, with a note saying how their steps are done here. |
| **Language** | In the ☰ menu: English, Français, Deutsch, Español, Italiano, Polski, Português, Русский, Slovenščina, Українська. |
| **Theme** | In the ☰ menu: *Default*, *Light* or *Dark*, the desktop's three. Until one is chosen the editor follows the computer's light or dark setting; the choice is kept in this browser. |

## Saving your work

- **The editor keeps a draft in this browser** as you work (*Autosave: on*). If the page is closed by
  accident, it offers to **restore** the draft the next time.
- **The draft stays in this browser on this computer, at this address.** To keep your work, take it home or
  open it in the desktop PyGameMaker, use **Save Project** and keep the file.
- If the editor says *Autosave is not available here* (private browsing, some school settings), save a
  `.zip` often.
- Opening another project while the open one has unsaved changes asks first.

## Using it without internet

After you have opened the editor once with a connection, it also opens and works **without internet** at the
same address: the lessons, every language, **▶ Test Game** and **Export as HTML5…**.

- While the network is gone, an **Offline** mark appears in the toolbar. The ☰ **Menu** says *Available
  offline* once the editor is ready; until then it says *Not ready to work offline yet*.
- **Keep it on this device**, in the ☰ menu, asks the browser not to remove the editor and your draft when the
  disk is full. Saving a `.zip` stays the safe way to keep your work.
- **Games that use Python** (the match-3 samples, and those with a script, such as *treasure*) need one more step: in the ☰ menu, choose *Make Python games
  work offline* (about 14 MB) while connected. The menu then says *Python games work offline on this device.*,
  and the games you export carry Python inside them.
- When a new version of the editor is published, a notice says *A new version of the editor is ready.* Press
  **Reload** when it suits you: your project and its open tab come back as they were.
- Inside a page of another site (the editor embedded in Google Sites, for example), it works only online.

## Installing it

On a Chromebook, or in Chrome or Edge on a computer, the editor can be installed as an app: use the install
icon at the right of the address bar, or *Install* in the browser's ⋮ menu. It then opens in its own window
from an icon on the shelf, shares your draft with the page, and works without internet like it. On an iPad:
Share → *Add to Home Screen*.

## Moving between the web editor and the desktop

A `.zip` saved by the web editor opens in the desktop PyGameMaker unchanged, and a desktop project saved as
a `.zip` opens in the web editor. The web editor refuses a project made by a newer PyGameMaker than it knows,
rather than risk damaging it.

Some projects use things the web editor does not have yet. They still open, play and save back, but:
- **extensions** (3D view, micro:bit, Thymio, network games…) are not available;
- an object whose blocks the web editor cannot fully show opens **locked** in the *Blocks* tab, with a message
  saying what would be lost. Its *List* tab still works.

## The Web style on the desktop

The desktop PyGameMaker can look and work like the web editor, so a class can use both with the same lessons.
In *Tools → Preferences… → Appearance*, set **Layout:** to **Web style**, then restart PyGameMaker. Then:
- the toolbar has the web editor's buttons in the same order, and the menus are in the **☰** menu at its right end;
- each category of the asset tree has a **+** and shows how many assets it holds, and one click opens an asset;
- the Properties pane has **Rename** and **Delete**;
- an object opens on its **Blocks** tab, with **List** beside it and its settings in one row above.

**Classic**, the default, keeps the desktop as it has always been.

![The desktop PyGameMaker in the Web style layout, with an object open on its Blocks tab](images/desktop-web-style.png)

**Previewing a phone or tablet.** In the Web style, **☰ → Preview as** shows the window at a tablet's or a phone's size, so a teacher can show on the projector what students will see in the web editor on their own devices. **Tablet** and **Phone** lay the window out as the web editor does there: the asset tree and the Properties pane slide in from the sides, a phone keeps one row of buttons (the others move to the top of the **☰** menu), an object's settings fold behind **Properties ▸**, and a lesson covers the editor (**Back to the editor**, **📖 Show the lesson**). **Phone sideways** turns it. On a phone, **Test Game** plays the web editor's game, with its on-screen arrows. The room, sprite, background, sound, font and script editors keep the desktop's layout and scroll. **Computer** gives the usual window back. It is a preview, not a phone: check how it feels on a real one.

## What it does not do (yet)

- Editing sounds: import sounds made elsewhere.
- Placing tiles in a room, or more than one background in it (existing ones are shown).
- The sample games are not listed in the editor; open a sample's `.zip` instead.
- Lessons 5 and later, and the features of the higher levels.

## Good to know

- **Test Game** in the web editor uses the same game engine as the HTML5 export, not the desktop one. A game can
  behave slightly differently from *Test Game* in the desktop PyGameMaker.
- Games that run Python code (the *Execute Code* action, used by the match-3 samples, or *Execute Script*, used by *treasure*) need internet access
  when they start, unless this device has done *Make Python games work offline* (see above).
- Nothing you make is sent anywhere: your projects stay in your browser and in the files you save.
