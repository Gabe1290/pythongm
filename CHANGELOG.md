# Changelog

All notable changes to PyGameMaker will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.10.0] - 2027-01-02

### Added
- **A "Web style" layout for the desktop.** In Preferences > Appearance, **Layout: Web style** (after a restart) makes the desktop look and work like the web editor, so a class can use both with the same lessons: the web editor's toolbar icons in its order with the menus under **☰**, a **+** and a count on each asset-tree category, one click to open an asset, **Rename** / **Delete** in the Properties pane, and objects that open on **Blocks** (with **List** beside it) with their settings in one row above. Every menu entry and shortcut is still there. **Classic**, the default, is unchanged. Plan: `docs/DESKTOP_WEB_STYLE_PLAN.md`.
- **Preview the web editor's phone layout on the desktop.** In the Web style, **☰ → Preview as** holds the window at a tablet's or a phone's size (upright or sideways) and lays it out as the web editor does there, so a teacher can show on the projector what students will see on their own devices: the asset tree and Properties slide in from the sides, a phone keeps one row of toolbar buttons (the rest move to the top of ☰), an object's settings fold behind **Properties ▸**, a lesson covers the editor (**Back to the editor** / **📖 Show the lesson**), and **Test Game** plays the web editor's game with its on-screen arrows. The room, sprite, background, sound, font and script editors keep the desktop's layout and scroll. **Computer** gives the usual window back. Plan: `docs/DESKTOP_PHONE_PREVIEW_PLAN.md`.
- **A new network example, "Network — Draw Together" (`reseau_5`).** Players on the same network draw on a shared board with the mouse, each in their own colour, and C wipes every board. It uses network messages only, so it is the gentlest start to the network actions; its guide (English and French) explains why a player who joins late sees only new strokes.

- **The web editor works on a phone.** On a phone the toolbar is one row, with the other buttons in ☰; the blocks, drawings and rooms fill the screen; an object's settings fold behind **Properties ▸**; a lesson covers the editor, with **Back to the editor** / **Show the lesson**; the drawing tools scroll sideways, with **More ▸** for the settings; a room scrolls with two fingers or with **✋ Scroll**; a phone held sideways gets a layout of its own. Tablets keep the computer's layout with bigger touch targets, and a computer sees no change. Plan: `docs/WEB_MOBILE_LAYOUT_PLAN.md`.
- **Fonts in the web editor.** The asset tree has a **Fonts** category: **+** makes a font, a click opens it with the desktop font editor's fields (font family, size, bold, italic) and a sample line. Renaming a font renames it in *Set Draw Font* too. The web editor used to keep a project's fonts without showing them.
- **Scripts in the web editor.** The asset tree has a **Scripts** category: **+** makes a script, a click opens its Python code in a text box, as in the desktop's script editor (Tab indents; Esc then Tab leaves the box). Renaming a script renames it in *Execute Script* too, and *Execute Script* (blocks and list) now offers the project's scripts in a drop-down, on the desktop as well.
- **The web editor's first four lessons in German.** In German, lessons 1–4 are now written for the web editor itself (as in English and French), naming its buttons, drawers and blocks as the German editor shows them; they used to be the desktop lessons with a note.
- **The web editor's first four lessons in Italian.** In Italian too, lessons 1–4 are now written for the web editor itself, naming its buttons, drawers and blocks as the Italian editor shows them.
- **The web editor's first four lessons in Polish.** Lessons 1–4 are now written for the web editor in Polish too, naming its buttons, drawers and blocks as the Polish editor shows them.
- **The web editor's first four lessons in Portuguese.** Lessons 1–4 are now written for the web editor in Portuguese too (Brazilian, like the editor's own Portuguese), naming its buttons, drawers and blocks as the Portuguese editor shows them.
- **The web editor's first four lessons in Russian.** Lessons 1–4 are now written for the web editor in Russian too, naming its buttons, drawers and blocks as the Russian editor shows them.
- **The web editor's first four lessons in Slovenian.** Lessons 1–4 are now written for the web editor in Slovenian too, naming its buttons, drawers and blocks as the Slovenian editor shows them.
- **The web editor's first four lessons in Ukrainian.** Lessons 1–4 are now written for the web editor in Ukrainian too, naming its buttons, drawers and blocks as the Ukrainian editor shows them. All ten interface languages now have them.
- **The web editor's first four lessons in Spanish.** In Spanish too, lessons 1–4 are now written for the web editor itself, naming its buttons, drawers and blocks as the Spanish editor shows them.

### Changed
- **A resized instance now collides at the size it is drawn.** An instance given a scale (in the room editor's instance properties, or by an action) was drawn bigger or smaller but still bumped into things at its original size. It is now drawn, collides and is clicked at its drawn size, grown or shrunk about its origin point, on the desktop, in HTML5 and Android/iOS exports and in the room editor; a negative scale mirrors it. Projects that scaled an instance may play differently.
- **The Export dialog no longer shows an "Include Assets" check box.** It did nothing: every export always includes the game's pictures, sounds and other assets, which it needs to run.
- **The toolbar can no longer be hidden by accident.** Students right-clicked the menu bar, unticked the toolbar, and it then stayed hidden at every start. It is no longer offered in that menu; whether it shows is now the **Show toolbar** checkbox in Preferences > Appearance (on by default), and a toolbar hidden by an older version comes back at the next start.

### Fixed
- **The sprite editor's frame strip is no longer cut off when its buttons are taller.** Its height was capped at a fixed size, so bigger buttons (the phone preview's touch-sized ones) pushed the frame thumbnails under the window's edge. The cap now grows with the strip's buttons; at the usual size nothing changes.
- **Execute Script works in HTML5 exports and the web editor's Test Game.** The browser engine had no Execute Script, so a project script never ran there: in the Treasure example the monsters never chose a new way at a crossing. It now runs the script as Python (with `argument0`–`argument4`), and a script can call `game.check_collision_at_position` as on the desktop. A game that uses a script now loads Python in the browser, like one that uses Execute Code.
- **A new script runs as it is.** A script made with **New Script** started with `// Script code goes here`, which is not Python, so the game stopped with an error as soon as the script ran unedited. It now starts with `# Script code goes here`.
- **The web editor counts one of a kind in the singular.** Its status bar said "1 fonts" (French "1 polices", German "1 Räume"); it now says "1 font", "1 police", "1 Raum" in English, French, German, Spanish, Italian and Portuguese. Polish, Russian, Slovenian and Ukrainian already wrote counts as "fonts: 1".
- **On a phone, the game's on-screen arrows are on the screen** in the web editor's Test Game and in HTML5 exports. They were drawn under the game's title, the keyboard hint and the Pause/Restart bar, below the bottom of a phone's screen, so it looked as if there were none. On a touchscreen the arrows and buttons now come straight under the game, the title and the keyboard hint are left out, and the game is made smaller (keeping its shape) until everything fits; Test Game also fits the game to the part of the editor you can see. On a computer nothing changes.
- **The Outside Room event fires at the right moment in HTML5 exports.** For a sprite whose origin is not its top-left corner (a centred ball, say), the browser placed the sprite's box by the origin point rather than by the picture, so Outside Room fired half a sprite late on one side of the room and half a sprite early on the other. It now fires when the picture is wholly outside the room, as in Test Game and Android/iOS exports. HTML5 games that wrap or remove objects at the room's edge may do so a little earlier or later than before.
- **A falling character lands exactly on the floor** on the desktop and in Android/iOS exports, instead of stopping up to a pixel above it, and in HTML5 exports, where it could stop as far above the floor as it was falling fast.
- **The room thumbnail in the Properties panel shows each object where the game shows it.** An object whose sprite has its origin in the middle was drawn half a sprite too far right and down, and a resized or turned one was resized about the wrong point.
- **Objects with a parent behave in Android/iOS exports as they do in Test Game.** An event such as "collision with a wall" now also fires for the wall's children, and an object with no events of its own uses its parent's. Before, the monsters in the platform examples walked through the invisible markers meant to turn them, collision events aimed at a parent wall in the mazes and Treasure never ran for its children, and Treasure's child objects ignored their parent's events.
- **Scripts and code blocks see the same world in Android/iOS exports as in Test Game.** `self.x` is the origin point, `game.check_collision_at_position` checks where you asked (it used to check a mirrored height), and a speed set by a direction is exactly 0 across, so `hspeed == 0` works; Treasure's monsters now choose their way at crossings as they do in Test Game. An object moved by its Create event is also drawn in its new place from the very first frame.
- **Game Start, Room Start and Room End events run in Android/iOS exports.** They never ran there, so a game that set up its score, lives or timers in Game Start (Sky Strike's enemies, for one) did nothing on a phone. An object created by an alarm or a Step event now also runs its Create event and starts moving straight away, as in Test Game.
- **Walls stop the player in Android/iOS exports of the 2.5D examples.** A collision event with no actions (which is how those examples say "the wall blocks the player") was left out of the export, so the player could walk through walls on a phone.
- **The Intersect Boundary event now runs**, on the desktop, in HTML5 and in Android/iOS exports. It was offered in the event list but never fired. It fires once, when the sprite starts to cross an edge of the room, and not again until the sprite has been wholly inside or wholly outside the room.
- **The French and Polish Lunar Lander lesson sends students to the real toolbox drawers** (Variables / Apparence, Zmienne / Wygląd), not to categories the toolbox no longer has.
- **The asset tree's right-click menu reads correctly in every language.** "Create New...", "Import..." and "Import ... Package" put the English type into a translated sentence ("Créer un nouveau Object..."); each type now has its own sentence, with the right gender.
- **The mouse event picker speaks the interface language.** Its tabs, event names and descriptions were English in every language, and so was a mouse event's name in the object's event list. The descriptions now also say what the events really do ("over the instance", "anywhere").
- **Mouse events work as in GameMaker, on the desktop, in HTML5 and in Android/iOS exports.** A button event (Left Button, Left Released, Left Down...) now runs only while the pointer is over the instance's sprite; the **Global Mouse** events run wherever the click lands. Before, every button event ran for a click anywhere, and Wheel, Enter, Leave, Hover, Double Click and Drag never ran (Enter ran on every movement). They all run now. An object without a sprite is never under the pointer, so it needs the Global events: the match-3 and file-exchange examples and Tutorial 10 now use them. The Blockly mouse block has four new choices marked "(anywhere)".

## [1.9.0] - 2026-12-22

### Changed
- **Export as HTML5 asks with an ordinary "Save as" window.** It used to ask for a folder, so students could not see their other `.html` files or tell what the game would be called. The window now starts on the Desktop with the project's name, shows web pages, adds `.html` when none is typed and asks before replacing a file; the game is saved under exactly that name.

### Fixed
- **HTML5 export: games with Python code work again.** Since 1.2.0 a room's Create event could run before Python had loaded, so its code was skipped (the three match-3 examples showed errors and no board). A room that uses Python now waits for it.
- **HTML5 export with the Python runtime bundled ("works offline") really works offline.** The browser still fetched one Python file from the internet, so the game did not start without a connection.
- **HTML5 export: "Precise collision" on a sprite works.** Collision events and the "is this place free" checks look at the drawn pixels when both sprites are precise, as on the desktop; walls still stop movement by the rectangle on both.
- **HTML5 export: a room set not to stretch its background** shows the picture at its own size.
- **HTML5 export: a sprite's automatic collision box** counts only pixels more than half opaque, as on the desktop, so a faint edge no longer makes it bigger.
- Renaming a background keeps its tiles in every room, and the Set Background and Draw Background actions that use it. "Clean up unused assets" no longer offers a background used only by a room's layers or by those actions.
- The sprite editor opens a picture whose frame layout it does not know with its frames, instead of a blank frame that saving would have kept; a stroke coming in from beyond the left edge has no gap.
- A new background is 640 x 480, like a new room.
- Blockly in another language: an extension's own category (Network, 3D View…) and If Collision's "Against" are translated.

## [1.8.1] - 2026-12-18

### Fixed
- **The download shows all eight classroom examples.** It now starts with the micro:bit and File Exchange extensions switched on (every other extension still starts off). In 1.8.0 `microbit_1` and `fichier_1` were hidden. A choice saved in Preferences still wins.

## [1.8.0] - 2026-12-18

### Changed
- **Classroom-friendly projects.** The bundled games moved from `samples/` to `examples/` (listed in `examples/index.json`). Opening an example works on a scratch copy that never enters Recent projects; Save turns it into a project of your own. The Welcome tab lists examples according to `build_config/build_profile.json` (`"examples": "all" | "collapsed" | "hidden"`); the Beginner build shows eight and an "Examples..." dialog (File > Open Example) with search and themes. Old unchanged example copies are offered a one-time move into `PyGameMaker Projects/Old examples` (nothing is deleted).
- **A new project has no room**, and a new room is 640 x 480. Test Game and Export say "Create a room first" instead of failing. Game-over template rooms are flagged `end_room` and never start the game. The lessons and handouts now say "Create New Room".

### Fixed
- Web editor and HTML5 / Android exports: an alarm event built with blocks now fires. The blocks save it nested (`alarm` → `alarm_0`); only the desktop read that form, so a timer such as Catch the Star's star spawner never went off in the browser.

## [1.7.2] - 2026-12-11

### Fixed
- **A tiled background layer's X/Y offset only behaved correctly within one tile's own size.**
  All four renderers (desktop, HTML5, Kivy, and the room editor's own preview) computed the
  tiling loop's starting position as `offset - tile_size` without first wrapping `offset` into
  `[0, tile_size)`. Within that range the result is a correct, gapless shift — genuinely hard to
  notice on a seamlessly repeating texture, not a bug. Once the offset reached or passed the
  tile's own size, the un-wrapped subtraction left a permanent gap along the left/top edge
  instead of the intended shift. The room editor's preview had a second, worse version of the
  same bug (no wrap at all, so *any* nonzero offset on a tiled layer showed a gap), which is why
  the editor and the actual running game could visibly disagree.

## [1.7.1] - 2026-12-11

### Fixed
- **macOS: the released IDE opened two Dock icons and quitting either one closed both.** The
  macOS build wrapped a onefile executable directly in the `.app` bundle — the bootloader launched
  as one process (one icon), unpacked to a temp folder, then re-exec'd the real program as a
  *second*, separate process outside the bundle (a second icon), with the first disappearing once
  it handed off. Rebuilt as onedir (`EXE(exclude_binaries=True)` → `COLLECT()` → `BUNDLE()`),
  matching the pattern already used for exported games. Takes effect on the next downloaded build.
- **HTML5 export: a `#` in a message dialog showed as a literal `#` instead of a line break.**
  GameMaker's `#`-means-newline convention (`\#` for a literal `#`) was already honored by the
  desktop engine but never ported to the browser export's message/confirm dialogs.
- **HTML5 export: a monster bouncing off a wall could register a false collision with something
  a full grid cell away.** Repeated floating-point addition left its position a few `1e-13` off
  an exact value, which was enough to flip a strict touch-exclusion check. Collision overlap is
  now computed with a small tolerance instead of a bare strict inequality.
- **HTML5 export: a collision handler could see a stale collision partner left over from an
  earlier, unrelated collision.** The collision-context reference was never cleared after a
  handler finished running, unlike the desktop engine, which already does this. Confirmed against
  `maze_2`/`maze_3`/`maze_4`, `plateforme_3`, `raycast_2`/`raycast_3`.
- **Linux: PyGameMaker shows its icon outside its own window.** A Linux executable cannot carry an
  icon the way the Windows `.exe` does, so the file manager, the dock and the applications menu
  showed a generic one. The release build now installs, for the current user, its icon and a
  desktop entry (`~/.local/share/applications/pygamemaker.desktop`) at each start, so PyGameMaker
  appears in the applications menu with its icon and the dock shows it; GNOME Files also shows
  the icon on the executable itself. Moving the folder is followed at the next start.

## [1.7.0] - 2026-12-08

### Added
- **PyGameMaker tells you when a new version is out.** A downloaded (released) build checks once a
  day and shows a slim bar at the top of the window, *PyGameMaker X is available*, with What's new,
  Download (this system's file, straight from that release), Later and Skip this version. A release
  is announced only 48 h after it is published, so a faulty one can be withdrawn first.
  **Help → Check for Updates…** asks at any time. Only the version is sent (`User-Agent:
  PyGameMaker/<version>`); offline, it stays silent. Switch it off with Preferences → Advanced →
  Updates, `PYGM_NO_UPDATE_CHECK=1`, or an empty `pygamemaker-no-updates` file next to the
  executable (classrooms). Each release now carries a `latest.json` manifest with every file's
  size and SHA-256. (`docs/AUTO_UPDATE_PLAN.md`; versions 1.6.3 and earlier need one last manual
  download.)
- **Install updates in place (Windows and Linux).** On those systems the bar's button is
  **Install**: it downloads the new version (progress, Cancel), checks its size and SHA-256, runs it
  once in the background to prove it starts on this machine (a build that fails is deleted and
  nothing changes), then replaces the program, keeping the previous one as `PyGameMaker.old.exe` /
  `PyGameMaker.old` until the new version has run for 10 seconds (if it crashes on its first start,
  the `.old` file is kept and Help → Check for Updates… explains how to go back). **Restart Now** closes the IDE the normal way (the unsaved-project prompt still
  runs; Cancel there cancels the restart) and opens the new version; **Later** leaves it for the next
  start. Nothing installs without the click. macOS, and a read-only program folder, keep Download.

- **Teacher resources can now hold courses built on a sample** (`docs/handouts/courses/<course>/`):
  lessons get the same student handout, worksheet, answer key and teacher guide in EN/FR, a course
  page on the wiki and a section on the Teacher Resources page. First course: *Maze 3, level by
  level* (`docs/MAZE_3_COURSE_PLAN.md`), lessons 1 (the start room), 2 (grid, walls, parents) and 3 (score, goal,
  controller), 4 (doors), 5 (monsters), 6 (triggers and bombs) and 7 (blocks and holes) published,
  with a teachers' overview and a zip of reference projects (each modify task already done).

- **Room editor: hover over an instance to see its object's name.** Where several instances are
  stacked at that spot, the tooltip lists them all, topmost first.

- **The Events list shows a condition's nested actions.** Under a condition that holds its actions
  inside itself (as Blockly writes it), a "Then" and an "Else" row list them, to any depth. Edit,
  Remove, Copy/Paste and Move Up/Down work on those rows, and you can paste onto a "Then"/"Else" row.

- **Blockly's Move block looks like a compass:** a clean 3×3 grid of direction boxes (centre = stop)
  with the arrows around it, instead of an arrow squeezed in front of every box.

### Fixed
- **Save Project As asks for a new name.** It used to open a bare folder picker with no name
  field: saving under a new name meant creating and picking a folder first, and picking a
  non-empty folder saved the copy under the *old* name. It now asks for the project name and a
  location (the folder holding the current project), shows the folder it will create, and saves
  the project, renamed, in `<location>/<name>/`. A folder of that name that isn't a project is
  never written into (choose another name); an existing project is replaced only after
  confirming.
- **File and folder pickers: "Look in" and "Files of type" are translated.** They stayed in
  English in every language except German.
- **Losing the last life now always restarts the game.** When one object asked for both
  *Restart Room* and *Restart Game* in the same step (maze_3's R key on the last life: No More Lives
  restarts the game, then the key restarts the room), the room restart won and the game went on in
  the same level with 0 lives. *Restart Game* now takes priority, as in GameMaker.
- **maze_3, maze_4 and treasure: the background music loops again** and no longer plays twice
  after Restart Game: they used *Play Sound* with an imported `loop` setting the action ignores
  (the 5-minute track played once, and a restart started a second copy over the first); they now
  use *Play Music*. Their *Set Window Caption* settings were imported under names the action
  ignores; they now use the real ones (the caption is unchanged).
- **HTML5 exports: *Play Music* and *Stop Music* work** (they did nothing in a browser).
- **maze_3's bombs now show their explosion.** The explosion's "Destroy at Position" also hit the
  explosion itself, so it vanished on the frame it appeared and its Animation End never ran; it now
  steps aside first (as maze_4's does), so the 16-frame blast plays and clears the same area.
- **The object editor's Events list names keys in the IDE language** (« Flèche gauche »,
  « <Aucune touche> », « Touche R »…) instead of always in English.
- **HTML5 and Android/iOS exports now draw a room's background layers** (GameMaker's 8 per-room
  backgrounds), as the game does in the IDE: tiled, stretched, offset or scrolling, and in front of
  the objects when marked foreground. Before, exports showed only the room's single background
  picture, so maze_2's and maze_3's start screens lost their bricks, maze_4's title screen showed
  a stretched texture and maze_2's levels a different picture. The HTML5 export also now reads every
  room setting from the room files, not just the objects placed in them.
- **Next Room in the last room (or Previous Room in the first) no longer fails silently.** It still
  does nothing, but the game window now shows a notice for a few seconds naming the room, the object
  that asked, and the test that avoids it ("Check first with *If Next Room Exists*"), in the game's
  language; it is also logged as a warning. It used to go only to a debug log no student sees.
  The HTML5 and Android/iOS (Kivy) exports show the same notice in the export language.
- **Android/iOS exports: one Next Room too many no longer blocks every later room change.** The
  exported game opened a modal English popup and left a "room change pending" flag set, so from
  then on Next/Previous Room and *If Next/Previous Room Exists* (e.g. maze_3's goal) silently did
  nothing for the rest of the game.
- **maze_3's N / P debug keys check first** with *If Next / Previous Room Exists*, like its goal,
  so they are a correct example (the guides say so in all nine languages).
- **Blockly showed GameMaker-style conditions wrongly.** In the action list a question guards only the
  next action (and an Else the one after it). Blockly drew such a question as an empty "if / then /
  else" block with the guarded actions stacked after it, so the blocks said something the game does
  not do. They now appear inside the block's then and else slots. Nothing changes in how the game runs;
  conditions Blockly cannot show exactly this way are left as before.
- **Just opening the Blockly tab no longer changes an object's events.** Blockly sent its freshly
  loaded blocks back as if they were an edit, so the Events list switched to the nested if/else form
  (shown as one action, its branches hidden). The events now change only when the blocks are really
  edited, and undoing that edit brings back the original list. Undo right after opening can no longer
  remove the blocks themselves. In the Events list, a condition holding nested actions now shows how
  many its then and else branches contain.
- **Many Blockly blocks were still in English** in French (about 180 texts) and in German, Polish,
  Italian, Ukrainian and Russian (100–140 each): the mouse and Thymio events, the If block's
  conditions, keys and "then/else", Move at direction, Set variable, the room blocks, the key names
  "Any Key"/"No Key"/"Shift", the drop-down values of generated blocks (comparisons, "all",
  materials, micro:bit gestures and sensors) and "(none)"/"Custom name..." outside French. They are
  now translated, micro:bit's blocks are translated into Polish, and a test renders every block in
  these six languages and fails on any English text left.
- **Blockly blocks now all have their drawer's colour.** The earlier Scratch-style recolour had only
  reached a few blocks: 67 hand-written blocks kept an older colour, so in "Control" the "Go to next
  room" block was brown beside an orange "Go to previous room". Movement blocks are now the same blue,
  score/lives/health the Variables orange, instance blocks light blue, value blocks green, events
  yellow — the colour of the drawer they come from, like every generated block already was.
- **maze_1's goal now reads the way it plays:** "if a next room exists, go to it, else restart the
  game" (the N and P debug keys likewise). It used to rely on the engine handling a next-room request
  before a restart in the same frame, and it carried a leftover Set Health action.
- **A Set Lives or Set Health with no value** (GameMaker imports have them) means 3 lives / full health
  everywhere now. Blockly loaded it as 0 and wrote that 0 into the project on its next save, so the
  action started emptying the health bar; the HTML5 export also read it as 0.

### Changed
- **maze_3's `obj trigger` is now `obj_trigger`** (no space in an object name students copy into
  actions); guides updated.
- **maze_3 and maze_4 look like maze_2:** maze_2's start screen (the "Maze Game / PyGameMaker"
  title over tiled bricks, centred in maze_4's larger rooms) and its brick tile under every level.
  Their `background_main` is removed. Their start logic is unchanged (maze_4's old title also
  advertised F1 help and F6 loading, which the game never had).
- **The downloaded IDE now starts simple:** the Beginner edition, every extension switched off, and a
  sample list with only the beginner samples that need no extension. Extensions are switched on in
  Preferences -> Extensions (restart the IDE). Choices already saved in Preferences are kept. Running
  from source and exported games are unchanged.

## [1.6.3] - 2026-11-23

### Fixed
- **The 1.6.2 downloads did not start at all** — on every platform, in every
  language, they closed before any window opened (`No module named
  'config.blockly_block_i18n_pl'`). The Blockly translations for Polish,
  Portuguese, Japanese and Chinese were loaded by a computed module name, so
  the packaged build left them out. They are now imported normally, and a
  test stops any code that goes into the executable from doing this again.
  Everything listed under 1.6.2 below ships in this version, including the
  fix for the crash at startup in a non-English language with a saved
  maximised window.

## [1.6.2] - 2026-11-23

> Withdrawn: this build does not start. Use 1.6.3.

### Fixed
- **The IDE crashed right after opening, on every launch, in any language
  other than English once its window had been closed maximised.** At
  startup the IDE switched its menus and toolbar to the chosen language by
  deleting the toolbar and building a new one, while Qt was still restoring
  the saved maximised window around the old one — a native crash that
  logging out, rebooting or downloading again did not cure (seen on a
  classroom machine and on a teacher's computer, Debian 12, French). The
  toolbar is now refilled in place. Earlier builds: switch the IDE to
  English, or remove `window_geometry_b64` and `window_state_b64` from
  `~/.pygamemaker/config.json`.
- A second, greyed copy of the toolbar no longer appears next to the real
  one after the startup language change.
- **Kivy (Android/iOS) exports: Begin Step and End Step events broke every
  frame.** Their handlers were generated without the `dt` argument the scene
  passes, so each call failed and the rest of that frame was skipped — in
  `maze_4` and `treasure`, among others.
- **2.5D floors now line up with the walls.** The floor and ceiling were
  drawn as if the eye were lower than the walls assumed, so floor tiles were
  two-thirds of a cell wide and slid against the wall bases as you walked.
- HTML5 export: the game runs at the same speed on 90/120 Hz screens (fixed
  60 Hz logic step); "If mouse…" conditions work (they always took the
  "else" branch) and mouse events use room coordinates in a room with views;
  Set/Test Variable honour "Applies to".
- Kivy (Android/iOS) export: "If" conditions on position, collision and the
  mouse are no longer always true; every action that reads or sets `y` uses
  the author's coordinates; Destroy Instance with target "object" destroys
  every instance; Play Music, Stop Music and Set Volume work.
- Blockly: object, sprite, sound and room fields on generated blocks are
  drop-down lists; each block appears once in the toolbox; the Beginner
  toolbox can build every Beginner tutorial.
- Junior edition: dialogs no longer clip their text at the larger font.
- Tall action forms scroll instead of running off a laptop screen.
- Block World: walking is about 2.3× faster.
- Translations: about 150 strings that showed in English even in French
  (and other languages) are now translated, as are Qt's standard dialog
  buttons (Save, Discard, Cancel…).

### Added
- **Action and event names in every language.** The events panel, the
  action dialog, the events list and Blockly now name actions, events and
  their parameters in the IDE's language (all eleven languages).
- **LAN multiplayer on phones and in the browser.** An Android/iOS export
  can host a game (with the waiting room) or join one, finds hosts by
  itself, and plays its own avatar; a browser player controls the avatar
  the host gives it. Shared-folder (file exchange) multiplayer also runs on
  Android/iOS.
- Thymio: File → Stop Thymio robot, and File → Export Open Roberta XML.
- **Climbable stairs in the 2.5D (raycast) view.** A new **Set Floor Height**
  action (3D View) turns a non-solid object into a step: the cells it covers
  become raised floor, drawn as real steps — fronts, textured tops, walls
  hidden behind them — with pickups and monsters standing on their own
  floor. The player (and anything that moves) climbs steps up to **Max
  Step** pixels, slides along higher ones and can walk off ledges; the view
  rises and falls smoothly. New **Wall Height** and **Max Step** settings on
  Enable Raycast View; two readable variables, `raycast_floor_z` and
  `raycast_step_blocked`; the minimap shades raised cells. Works on desktop,
  in the HTML5 export and in the Kivy (Android/iOS) export. New sample
  **raycast_5** (*2.5 D — Level 5*, « Les escaliers »). Plan and proofs:
  `docs/RAYCAST_STAIRS_PLAN.md`.
- **Wall Height** for every raycast room: taller walls repeat their
  texture instead of stretching it.

## [1.6.1] - 2026-11-18

### Fixed
- **The IDE could close straight away on every launch, for good.** A damaged
  entry in a user's settings file (`~/.pygamemaker/config.json`) stopped the
  IDE at startup, and the release build exited without any message; logging
  out, rebooting or downloading again did not help (seen in a classroom on
  Debian 12). The IDE now sets the damaged file aside
  (`config.json.broken-<date>`, kept for diagnosis), records the error in
  `~/.pygamemaker/startup_error.log` and starts with default settings. If it
  still cannot start, it shows an error dialog (French and English) instead
  of vanishing. A file named like the `~/PyGameMaker Projects` folder is no
  longer fatal either, and native crashes are recorded in
  `~/.pygamemaker/crash.log`.
- **"Only one IDE at a time" is now per user, not per computer.** The lock
  was shared by every account on the machine, so one user's IDE — or a stuck
  one — silently turned every other launch away. It is now private to each
  user (on Linux, in the session's runtime folder, emptied at logout).
- The IDE can be stopped normally again: the sound library had been
  swallowing the stop signal (`kill`, logout), so a stuck IDE kept running.
- A second launch now brings back an IDE whose window was hidden, instead of
  showing nothing.
- On GNOME (seen on Ubuntu 26.04) the IDE no longer aborts before its window
  appears; Qt now uses its generic platform theme there.
- Thymio simulator: the ground sensors read the floor instead of the robot's
  own shell, so black tape and table edges are detected; a button's handler
  also runs on release (as on the real robot), and a draw event on a robot
  object now draws.
- HTML5 export: destroying all instances of an object (target "object") now
  works.
- The main toolbar's Save icon is a floppy disk, like every editor's.
- Student handouts: French "MOT-CLÉ :" callouts no longer turn into
  mis-coloured tip boxes, PDF text is left-aligned, and the Treasure Maze
  handout no longer splits a table or callout across pages.
- Polish: the Thymio robot diagram's labels and tooltips are translated.

### Added
- **Send to Thymio robot** (File menu): sends a program straight to a real
  Thymio II through the Thymio Suite's device manager, without Aseba Studio.
  New sample `thymio_hw_test` (six small programs for a first run on a real
  robot).
- The Thymio simulator is audible: tones and the factory sounds play through
  the computer's speaker (press M to mute).
- Thymio simulator activity sheets in French (nine sheets, with answer key,
  PDF and ODT) and three starter projects.
- Preferences → Extensions can switch an extension's interface on (Thymio's
  tab and menus no longer need a config edit).
- 2.5D view: `set_billboard_rotation` shows different sides of a billboard
  as the camera walks around it; `draw_minimap` can draw a breadcrumb trail
  of visited cells (`show_trail`, `trail_color`).
- Junior lessons: "My First Maze" and "Treasure Maze" (90 minutes each,
  English and French), with starter and finished projects, student handouts
  and teacher guides.

## [1.6.0] - 2026-11-02

### Added
- **micro:bit simulator** (a folder extension, `extensions/microbit/`): a
  simulated BBC micro:bit drawn in the game window — 5×5 LED display,
  buttons A/B, touch logo, pins 0/1/2, a tilt pad, shake button and light /
  temperature / compass / sound sliders, a square-wave speaker and a radio
  between boards. 16 actions and 24 events (`microbit_*`), shown only in
  projects that activate the extension (Project Settings → Extensions).
  The new sample **micro:bit — Dice and Moods** (`microbit_1`, also in the
  beginner edition) and a wiki page (English and French) show how it works.
  Works in Test Game and the desktop export; HTML5 and Android exports still
  run but skip the micro:bit actions and don't draw the board yet.
- **micro:bit: a ready-to-flash `.hex` for V2 boards, and one file for both.**
  File -> "Export micro:bit (MicroPython) code..." can now build a `.hex` that a
  factory-fresh V2 board runs by drag-and-drop (previously V1 only), and a new
  "Both" choice builds ONE Universal Hex that flashes on either a V1 or a V2.
  Built from the official MIT-licensed V2 firmware (v2.1.2) vendored in the
  repository. Not yet tried on a real board.
- Extensions can now ship their own translations for the auto-generated
  Blockly blocks (`PLUGIN_GENERATED_BLOCK_TRANSLATIONS`); the micro:bit's are
  in French.

### Fixed
- The action-reference generator crashed on the "Score/Lives/Health" category
  (the `/` became a path separator), so the wiki's reference had not been
  regenerated since the categories were merged; it now covers all 184 actions.

### Changed
- The Export Game dialog now greys out export targets a packaged build
  of the IDE cannot actually produce (Windows .exe, Linux binary, macOS
  .app, iOS, and Android outside of WSL), instead of letting you select
  one and only finding out after clicking Export. The label explains why
  — run PyGameMaker from its Python source code, or use the Web (HTML5)
  export, which works from any build. Android and iOS exports also gained
  their own clear refusal if reached any other way.

## [1.5.9] - 2026-10-15

### Fixed
- Exporting a game to a native Windows/Linux/macOS executable from a
  **packaged** build of the IDE (the binaries this project publishes on
  GitHub) now refuses immediately with a clear, actionable message
  instead of silently failing. The packaged IDE's own `sys.executable`
  is itself, not a real Python, so it cannot shell out to run
  PyInstaller — previously this launched a second, spurious IDE window
  and then reported a misleading "could not be copied" or "PyInstaller
  build failed" error. Run PyGameMaker from its source checkout to
  export a native executable, or use the Web (HTML5) export, which
  works from any build.

## [1.5.8] - 2026-10-14

### Added
- Tutorial 16, "Fruit Basket" — a new in-app tutorial (EN + FR) for
  students not yet ready for Tutorial 15's held-fruit variable. A
  complete catch/avoid/win game built entirely from single, pre-wired
  actions (collision, destroy instance, score, restart room, a built-in
  instance-count check) with no `set_variable` and no authored
  if/else anywhere. Ships with a reference project, teacher handouts
  (student/worksheet/teacher/answer key, EN + FR), and illustrated wiki
  pages.

## [1.5.7] - 2026-10-12

### Fixed
- The Blockly "Go to room" action never actually worked — it silently
  did nothing no matter which room was selected. It now switches rooms
  correctly.

## [1.5.6] - 2026-10-11

### Fixed
- A collision event's target object (e.g. "When colliding with
  obj_fruit_cherry") could silently lose that object name when an
  object's Blockly program loaded, so the whole collision handler
  stopped matching real collisions — looking like the If/Else logic
  inside it was broken, when the actual logic was fine all along.
  Object/sprite/sound/room dropdown fields in Blockly now always load
  correctly regardless of timing.

## [1.5.5] - 2026-10-11

### Fixed
- Tools → Configure Action Blocks...: checking a single block that
  wasn't on by default (like "Set Variable") could silently undo
  itself before you ever clicked OK, and could also turn off other
  blocks in the same category that were already enabled. Checking and
  unchecking individual blocks now works correctly and actually saves.

## [1.5.4] - 2026-10-11

The real fix for the recurring Test Game crash on Linux — 1.5.2's fix
addressed a symptom, not the cause.

### Fixed
- Test Game (and Debug Game, which had the same bug independently)
  could still crash the whole compiled Linux build with a GLX error,
  even after 1.5.2. The real cause: in a packaged build, the game used
  to run in the same process as the IDE itself, and that process
  shares one connection to the graphics system between two different
  toolkits (Qt and pygame) that both need it — something no amount of
  software-rendering tuning can fix, because the two are fighting over
  the same resource, not over which driver handles it. Test Game and
  Debug Game now always launch the game as a fully separate process,
  the same way they already did on Windows and macOS. Starting a test
  run takes a few seconds longer as a result, which is a worthwhile
  trade for it working reliably every time.

## [1.5.3] - 2026-10-11

Continued fallout from the same classroom report's Linux build: two more
real issues found in the terminal log after 1.5.1/1.5.2 landed.

### Fixed
- The Linux build no longer bundles its own `glib`/`gio`/`gobject`/
  `gmodule`. Same shadowing bug as 1.5.1's `libstdc++` fix, one layer
  down: the bundled copies were breaking the system's own GIO modules
  (desktop integration conveniences like the GSettings/dconf backend
  and GVFS trash support in file dialogs) with "undefined symbol"
  errors. The system's own copies are used instead now.
- Pressing Ctrl+C or Ctrl+V while an object's events panel had focus
  could trigger Qt's "ambiguous shortcut" warning and behave
  unpredictably, because the panel's own Copy/Paste shortcuts and the
  main Edit menu's Copy/Paste were both bound window-wide to the same
  keys. The panel's shortcuts are now scoped to itself, so both work
  correctly depending on what has focus.

## [1.5.2] - 2026-10-11

Classroom-reported fix: "Test Game" could crash the whole compiled Linux
build on the same machine the 1.5.1 Blockly fix was reported from.

### Fixed
- On Linux, Mesa's hardware GPU driver is now forced into software
  rendering (`LIBGL_ALWAYS_SOFTWARE=1`) for the whole app. Test Game
  runs pygame's window in the same process as Qt in a packaged build,
  and on at least one real machine that led to a fatal X server error
  when both tried to use the GPU at the same time. Forcing software
  rendering means neither one touches the GPU at all, so there's
  nothing left to conflict over.

## [1.5.1] - 2026-10-10

Classroom-reported fix: the Blockly tab could crash the whole compiled
Linux build.

### Fixed
- The Linux build no longer bundles its own `libstdc++`/`libgcc_s`. On at
  least one real machine, the bundled (older) copies shadowed the
  system's newer ones, breaking Mesa's Intel GPU driver and, through it,
  EGL/OpenGL context creation — which crashed the whole app the moment
  the Blockly tab tried to open its embedded web view. The system's own
  libraries are used instead now.
- A missing-system-library pre-flight check (`ldd`, read-only) runs
  before the Blockly tab ever constructs its web view, so a real gap on
  some other machine now shows this tab's normal "not available"
  fallback message instead of risking a crash.

## [1.5.0] - 2026-10-10

A new tutorial, a full Blockly reliability pass, a new UI language, and
classroom-reported fixes for two ways a student could get stuck with no
way back to their work.

### Added
- **Tutorial 15 "Fruit Fusion"** — a new in-app tutorial (EN+FR), whitelisted
  for the beginner edition, with a bundled reference project and a full
  illustrated teacher-resources set (student handout, worksheet, teacher
  guide and answer key, with real screenshots of the actual game) published
  to the wiki.
- **Polish (pl) UI translation** — the full interface, Blockly blocks
  included.
- An "if condition" Blockly block, real math functions (`sqrt`, `ln`,
  `log10`, `exp`) on all three engines (desktop/HTML5/Kivy), and value
  blocks for speed/mouse-position/comparisons/boolean logic that previously
  silently saved as their default instead of the authored expression.
- A generic extension-event Blockly block, so LAN and file-exchange
  multiplayer events (`player_joined`, `network_message`, …) no longer
  disappear from an object's event list when edited in Blockly.

### Fixed
- **Duplicate IDE instances could corrupt a shared project.** A student
  relaunching the IDE after losing track of the (minimized) window could
  end up with many processes open on the same project folder at once; each
  one's independent saves silently accumulated into the folder instead of
  overwriting each other, so Test Game loaded a mash-up of every instance's
  edits rather than any one student's actual work. The IDE now refuses to
  start a second instance on the same machine — a relaunch instead raises
  the existing window.
- **A modal dialog (e.g. the sprite editor's colour picker) could get
  stuck behind the main window** if a student clicked the IDE while it was
  open — on some window managers Qt's modality blocks input to the main
  window but doesn't stop it from being raised, leaving both windows
  effectively unusable. The IDE now re-raises its own modal dialog the
  moment it notices this happened.
- **A full Blockly round-trip audit closed with zero data-loss cases**
  across all 98 bundled sample objects (down from 644 at the start):
  typed-0 values, conditions, parameters, expressions and value blocks
  that the Blockly tab silently dropped or replaced with a wrong default
  on save/reload are now preserved exactly, across desktop, HTML5 and
  Kivy exports. A new safety net also locks the Blockly tab (with an
  on-screen explanation) if it ever detects it's about to lose data
  loading an object authored outside Blockly, instead of losing it
  silently.
- The printable PDF/ODT handout and worksheet generators no longer render
  an HTML comment marker as literal visible text on the page.
- Two false claims caught while writing Tutorial 6's facing-direction
  notes and other teacher-guide content.

## [1.4.0] - 2026-09-23

New content plus reliability fixes: Block World crafting, a second
folder-shared LAN multiplayer extension for firewalled classrooms, four new
2.5D tutorial lessons, and a full teacher-resources package (student
handouts, worksheets, answer keys and teacher guides for every tutorial,
EN+FR, published to the wiki).

### Added
- **Block World crafting (Tier 8).** `set_crafting_recipe` / `craft_item`
  actions (desktop + HTML5 + Kivy parity); `set_block_reward` now also
  works on the Kivy export target (previously desktop/HTML5 only). New
  sample: `block_world_3`, a standalone crafting demo.
- **File-exchange multiplayer** (`extensions/multiplayer_files/`) — a
  second, independent LAN multiplayer extension alongside
  `multiplayer_lan`: 1990s-BBS-style turn-based play over a shared folder
  instead of a direct socket connection, for classroom LANs where a
  firewall blocks the peer-to-peer connections the socket-based extension
  needs. Host-authoritative rounds (`host_game_files` / `join_game_files`
  / `leave_game_files` / `set_shared_var_files` / `get_shared_var_files` /
  `end_turn`), a deadline-based round advance that skips a missing player
  instead of blocking the game, its own built-in connect/lobby screen, and
  a new sample, `fichier_1`.
- **Four new in-app 2.5D tutorial lessons (11-14):** First Steps,
  Textures/Sky/Floor, Goals/Gems/Monsters, and HUD/Minimap (EN+FR).
- **Teacher resources for all 14 tutorials, EN+FR** — a student handout, a
  worksheet, an answer key and a teacher guide (timing, common mistakes,
  differentiation, a rubric) for every tutorial, plus reference-solution
  checkpoint projects, all published to the wiki's new "Teacher Resources"
  section. The answer key is its own printable page, separate from the
  teacher guide, so a teacher can hand out just the worksheet and keep
  just the answers.
- A one-page student download flyer (EN+FR) with a QR code to the latest
  release.

### Fixed
- **`start_moving_direction`'s Direction Expression read a plain number as
  a direction *name*, not degrees** — `"45"` fell back to 0° (right)
  instead of pointing the object at 45°.
- **HTML5 exports had no "stay destroyed" (`remember_destroyed`) support
  at all** — desktop and Kivy already honoured it; a destroyed instance
  respawned on room re-entry in an exported HTML5 game.
- **Test Game window focus, three fixes:** the IDE now minimizes itself
  the moment a test game launches and reliably comes back on top when it
  closes (`raise_()` + `activateWindow()`, plus a `QApplication.alert()`
  fallback for window managers — confirmed on GNOME/Wayland — that refuse
  to hand focus to a background app at all). Previously the game window
  could get buried behind the editor with no reliable way back.
- Two modal text-entry loops (the `multiplayer_lan` and
  `multiplayer_files` connect screens, and
  `GameRunner._show_name_entry_dialog`) read `event.unicode`
  unconditionally off the whole process's event queue; a keystroke posted
  anywhere else in the app while the modal was open could crash it.
- A missing `Qt` import, dropped during an earlier IDE refactor, broke the
  GameMaker-import event picker and the Blockly-workspace dock.
- The asset-type editor registry is now a single formalized table that
  fails loudly at startup instead of three independently hand-kept lists
  that had already drifted (one was missing the `playgrounds` asset type
  entirely).
- Two false claims caught while writing the teacher guides: Tutorial 2's
  alarm timing (60 steps is 1 second at the default 60 fps, not 2) and
  Tutorial 14's default draw-text colour.

## [1.3.1] - 2026-09-08

Patch release. The downloadable 1.3.0 builds were missing their bundled
extensions and plugins, so several features that work when running from
source did nothing in the packaged app.

### Fixed
- **Packaged builds now include the folder extensions and single-file
  plugins.** The PyInstaller spec bundled `samples/`, `Tutorials/` and
  the Blockly assets but not `extensions/` or `plugins/`, which
  `plugin_loader` reads off disk at startup. In the 1.3.0 downloads this
  meant zero extensions loaded, so **LAN multiplayer** (`host_game` /
  `join_game` — e.g. the H / J keys in the `reseau_4` sample), **audio
  actions** (`play_sound`, `play_music`, …) and the **2.5D raycast** and
  **Block World** renderers all silently did nothing. Fixed builds carry
  both directories; `tests/test_ide_bundle_spec.py` guards the spec so it
  can't regress.

### Changed
- The "LAN Multiplayer — Demo" (`multiplayer_lan_1`) sample is no longer
  listed on the Welcome tab. It has no in-game networking UI — it only
  connects when launched from a terminal with `run_game.py --net-host` /
  `--net-client` — so from the IDE it just ran single-player and looked
  broken. The `reseau_1`–`reseau_4` samples are the LAN multiplayer
  examples; `reseau_4` hosts and joins straight from the Test Game button.

## [1.3.0] - 2026-09-03

**The multiplayer release.** 1.2.0 shipped LAN multiplayer as a
spectator-only slice (one host broadcasting positions, client input
inert). 1.3.0 turns it into something students actually build networked
games with — a shared-state API, networked instances with ownership, a
built-in connection screen, three new samples, and HTML5 export parity —
still a self-contained folder extension with zero core engine changes.
Also folds in three real runtime/export bug fixes and an internal
codebase cleanup.

### Added
- **LAN multiplayer, v2** (`extensions/multiplayer_lan/`) — the full
  student-facing feature on top of 1.2.0's spectator slice:
  - **Shared blackboard (Tier A):** `host_game` / `join_game` /
    `leave_game` / `start_networked_game` / `set_shared_var` /
    `get_shared_var` / `send_network_message`, the `network_started` /
    `player_joined` / `player_left` / `network_message` /
    `network_game_started` / `connection_lost` events (category
    **Réseau**), and readable globals (`is_host`, `player_id`,
    `player_count`, `network_role`, `network_connected`, plus every
    shared var mirrored as `global.<name>`). Good for quizzes, shared
    scoreboards, turn-based games, draw-together.
  - **Networked instances (Tier B):** `network_spawn` (interpolated
    ghosts on every client), `sync_instance` (deterministic netids),
    `set_instance_owner` / `is_instance_owner` with validated
    client-owned avatars, `bind_network_input` / `remote_input` (named
    input), `set_sync_rate`, replicated instance vars.
  - **Connection UX:** UDP LAN discovery beacon + a built-in French
    modal connect / lobby screen (server browser, manual-IP entry,
    "this machine" hint, host waiting-room). `join_game host="auto"`
    opens the client screen; `host_game show_lobby=true` shows the
    lobby. Runner-window caption shows `🌐 Hôte — N joueurs` /
    `🌐 Client — connecté`. `PYGM_NET_AUTOHOST` / `PYGM_NET_AUTOJOIN=<ip>`
    env vars start a session with zero authoring.
  - **HTML5 export parity:** the desktop host also opens a hand-rolled
    RFC 6455 WebSocket listener (`port+1`), and an exported HTML5 game
    joins as a client — full Tier A plus Tier B ghost viewing. Kivy
    exports run single-player (the 15 network actions no-op cleanly).
  - Wire protocol: TCP newline-JSON, delta-compressed ~20 Hz snapshots,
    100 ms interpolation, every inbound value sanitized, single-threaded
    transport pumped from the frame loop.
- **New samples:** `reseau_1` ("Salle partagée", a Tier B shared room
  with arrow-key avatars), `reseau_2` ("Quiz de classe", Tier A),
  `reseau_3` ("Récolte en équipe", co-op Tier B).
- `tools/smoke_run_multiplayer.py` — a real two-OS-process, real-socket
  smoke test for the multiplayer stack.
- `wiki/Network.md` (+ `_fr`) documenting the network actions/events.

### Fixed
- **`global.X` inside an `if_condition` "expression" (or Test
  Expression) was a silent no-op** on desktop — `global` is a reserved
  word, so the underlying `eval()` raised `SyntaxError`, which a broad
  `except` swallowed. The whole "`if is_host(): …`" authoring pattern
  was affected. Fixed with a `global.X → _global.get('X', 0)`
  substitution ahead of `eval()`.
- **`global.X` in a condition crashed the entire Kivy export** — the
  same reserved-word issue reached the generated file as unparseable
  Python and killed the module's import. Fixed with a
  `_strip_global_refs` pre-pass.
- **HTML5 `execute_code`'s `game` object now persists custom
  attributes** set on it across calls, matching the desktop runtime.

### Changed
- Internal: `runtime/action_handlers/` dropped 10 dead/no-producer
  handler modules (14 → 5); `editors/object_editor/object_events_panel.py`
  (2,111 LoC) was split into an `editors/object_editor/events/` mixin
  package (`_panel.py` now 800 LoC). No behaviour change — the full test
  suite is green throughout.

## [1.2.0] - 2026-08-24

**The Block World, multiplayer, and real-desktop-export release.** The
largest release since 1.0: a new 3D voxel sandbox extension with full
cross-platform export parity, a LAN multiplayer extension, a rewrite of
the desktop export pipeline to freeze the actual pygame engine instead of
a second, less-compatible Kivy-based one, the raycast/2.5D system
maturing into its own extension with a DOOM-style HUD and minimap, three
new samples, full UI translation for three more languages plus a sweep
that filled in over 1,100 previously-empty translations across the seven
already-shipped ones, a wiki completeness pass (screenshots, split pages,
all 9 languages), an Asset Manager/Clean Project/Trash workflow for
managing a project's files safely, and — the work immediately behind this
release — HTML5-exported games are now genuinely playable on a phone
browser (responsive layout + on-screen touch controls), not just on
desktop.

### Added
- **Block World**, a new 3D voxel-sandbox extension
  (`extensions/block_world/`): place/break blocks, gravity and jump
  physics, an inventory with per-type block protection, seed-based
  procedural terrain (including an infinite-terrain mode), real
  per-pixel wall/top/bottom textures, occlusion culling, and a HUD
  (crosshair + hotbar). Full HTML5 and Kivy/Android export parity, an
  in-IDE editor (place/break, undo/redo, save/load through the Room
  Editor), and two shipped samples (`block_world_1`, `block_world_2`).
- **LAN multiplayer**, a new extension (`extensions/multiplayer_lan/`):
  real network play over a local network, plus the `multiplayer_lan_1`
  sample.
- **Desktop exports (`.exe`/Linux/macOS) now freeze the real pygame
  engine**, not a second Kivy-based one — the exported build is now
  provably the same game Test Game runs, not an ~80%-compatible
  reimplementation. Verified pixel-identical against the IDE's own
  renderer across all five bundled samples.
- **The 2.5D raycast system matured into `extensions/raycast_2_5d/`**
  with a DOOM-style status bar (`draw_doom_hud`: health bar + reactive
  face, score, lives, objective counter), a minimap (`draw_minimap`),
  and a letterboxed viewport (`viewport_height`) — shipped across
  desktop, HTML5, and Kivy. Two new samples, `raycast_3` (health/medkit
  survival) and `raycast_4` (DOOM-style status bar showcase), plus
  `raycast_2`'s two-level dungeon crawl.
- **New sample: `sky_strike_1`**, a Xevious-style vertical shooter
  (bombing crosshair, forward-falling bombs, scrolling terrain).
- **Full UI translation for Portuguese, Japanese, and Chinese** — all
  1,369 real distinct UI strings, matching the existing 7 languages'
  coverage exactly.
- **Asset Manager / Clean Project workflow**: usage tracking (which
  assets are actually referenced, and where), a name filter on the
  Asset Tree, bulk multi-select delete, orphaned `.tmp`/physical-file
  detection, and a soft-delete **Trash** (Tools → Restore Deleted
  Assets…) so a deletion — bulk or single — can be undone instead of
  being immediately permanent.
- **On-screen touch controls for HTML5 exports.** The exporter now scans
  a project's keyboard events and auto-generates a d-pad (for arrow/WASD
  movement) plus one action button per other bound key (e.g. space to
  shoot, a letter to use an item) — shown only on an actual touchscreen,
  never to a desktop visitor with a keyboard. A game with no keyboard
  events (pure tap/click) gets no panel.
- **HTML5-exported games are now responsive on a phone browser.** The
  canvas and HUD used to be pinned to the room's exact native pixel
  size and simply overflowed a narrow viewport; they now scale down
  together (preserving aspect ratio and crisp pixel art) while staying
  at exact 1:1 scale on desktop.
- **Export polish**: PWA manifest + service worker (opt-in, installable
  HTML5 exports), an HTML5 external-asset export mode, a fully
  self-contained offline Pyodide bundle for `execute_code` games, Kivy
  debug-vs-release Android build presets, desktop code signing (Windows
  `signtool`, macOS `codesign`/notarization), and app-icon wiring across
  Windows/macOS/HTML5/iOS.
- **Room editor**: click a stacked instance repeatedly to cycle through
  every instance under the cursor, instead of only ever selecting the
  topmost one.
- **Extensions on/off settings UI**, completing the two-tier warning
  (disabled-but-present vs. not-installed-at-all) for a project that
  references an extension this install doesn't have active.

### Fixed
- **HTML5 export completeness sweep** (dozens of parity gaps against the
  desktop runtime, found mostly via the raycast/Block World/promo-game
  work): collision events now fire once per overlap instead of every
  frame an instance keeps touching another (a real "player sinks through
  the floor" bug); gravity/friction now accumulate at the room's
  configured `room_speed`, not the browser's real, uncapped frame rate;
  a sprite's collision box is now auto-derived from its opaque pixels
  instead of defaulting to the full frame; `create_instance`,
  `if_condition`'s condition-type dispatch, `xstart`/`ystart`,
  `set_draw_font` halign/valign, authored depth, and `move_to_contact`'s
  direction were all previously silent no-ops or wrong; `draw_text` no
  longer leaks the desktop quote-escaping convention into displayed
  text; score/lives/health and global-variable readouts now resolve
  correctly inside `set_variable`/`draw_text` expressions, including
  `max()`/`min()`.
- **HTML5's `restart_game` no longer wipes global variables.** It was a
  full `window.location.reload()`, which also destroyed
  `game.globalVariables` (any cross-level score tracking) — now an
  in-process reset matching desktop's actual semantics. This also
  surfaced and fixed a latent bug present on **both** engines: a
  `game_start` handler meant to run once at first load was silently
  re-firing (and re-zeroing state) on every `restart_game`, since
  `restart_game` correctly re-fires `game_start` to match real
  GameMaker.
- **Kivy/Android export parity sweep**: held keyboard events, `anykey`,
  and named-direction keys now dispatch correctly; solid-object
  collision now blocks movement per axis instead of both at once;
  sub-image expressions and vertical-sign convention bugs fixed; the 4
  Room actions (`set_room_speed`, `set_background_color`,
  `set_room_persistent`, `set_background`) now have working codegen;
  `execute_code`/`execute_script` now bind a real `game` object and copy
  locals back onto the instance, matching desktop.
- **1,101 previously-empty (`type="unfinished"`) translation entries
  filled in** across German, Spanish, French, Italian, Russian,
  Slovenian, and Ukrainian — strings that had simply never been
  translated despite those languages otherwise being "done."
- **Two real dead-translation bugs fixed, present in every shipped
  language**: a translation context named `"self.ide"` that Qt's
  `tr()` never actually resolves at runtime (the context comes from the
  runtime class name, not the call-site text) orphaned 18 real,
  correctly-translated strings; and `self.tr(f"...")` f-strings in the
  Thymio Playground window were fully interpolated before `tr()` ever
  saw them, so their (correct, human-written) translations could never
  match at runtime either.
- **The extension-system UI (Preferences' Extensions tab, unrecognized-
  action warnings) was 100% untranslated in all 10 languages** — the
  session that added those 15 strings never touched a translation
  catalog. Fixed for every shipped language.
- A room bigger than the game window is no longer shown all at once
  (viewport clipping was missing for oversized rooms).
- Two missing commas were blacking out every HTML5 export under certain
  project shapes.

### Changed
- **Wiki completeness pass**: real screenshots throughout, large pages
  (Full-Action-Reference, Event-Reference) split into an index plus
  per-category pages for readability, and an accuracy + diacritics pass
  across all 9 languages.
- Sample guides (README-style in-app documentation) translated into all
  languages that have them; sample game *content* (in-game messages)
  deliberately stays English, since students author and read those in
  their own language via ordinary `show_message` actions.

## [1.1.2] - 2026-08-09

**The extension-compatibility release.** Ships the concrete, provable
parts of `docs/extension_compat_2_0/PLAN.md` (2.0 extension-system
compatibility plan, drafted in a mobile design session): a format-version
guard shipped first because it has a real deadline (must exist before
any real 2.0-format project file does), plus two bugs the plan's own
investigation surfaced in the extension-dependency system that already
existed in this codebase, plus the first half of Kivy `execute_code`
environment parity.

### Added
- **Project-file format-version guard.** `core/project_format.py`'s
  `check_project_format()` reads a project's `format_version` field
  (absent means 1.0-era — unchanged behavior for every project saved so
  far) and raises `ProjectTooNewError` if it's newer than this build
  supports. `ProjectManager.load_project()` calls it immediately after
  parsing the file, before any further processing (asset-file merges,
  legacy-action migration) could touch data this build doesn't fully
  understand — a too-new project is refused outright, with a specific
  "This project was made with a newer version of PyGameMaker" dialog
  (`core/ide_window.py`'s `_show_load_failure_message`), not a generic
  load-failure message. No project saved by 1.0.0 through 1.1.1 is
  affected — none of them write `format_version` at all.
- **Unrecognized actions (a disabled or not-installed extension's) are
  now visually distinct and explain themselves.** The Object Events
  panel already survived and rendered them, but in the normal action
  color (looked broken, not intentionally inert) and double-clicking one
  silently did nothing. Now renders amber with the owning extension named
  when its manifest is on disk, and double-clicking explains whether the
  extension is disabled or not installed at all — the action itself is
  never touched either way.
- **Kivy `execute_code` now has a working `game` object.** Previously
  unbound (`NameError` on any `game.*` reference) with no error handling.
  Now exposes `game.score`/`game.lives`/`game.health` as plain
  read/write values (matching the desktop runtime's actual semantics —
  a raw attribute write there doesn't trigger a caption update or
  `no_more_lives` crossing check either), and an error in the block is
  caught and logged instead of silently crashing the event.

### Fixed
- **Resaving a project without one of its extensions installed could
  silently erase the record that it needed that extension**, even though
  the extension's actions themselves were untouched and preserved. The
  dependency manifest (`requires_extensions`) is recomputed from
  installed extensions on every save; an editor without a given
  extension has no way to confirm its dependency is still real, so that
  entry is now kept rather than dropped. Only entries this editor can
  positively verify are stale (the extension IS installed here and its
  actions are genuinely no longer used) are still cleaned up.

## [1.1.1] - 2026-07-14

**The export-audit release.** An adversarial code review of the entire
export subsystem (the complement to 1.1.0's end-to-end verification),
plus a consolidation of the two overlapping export dialogs. The findings
were the class end-to-end testing can't catch — invalid generated code
for unusual project data, silent asset loss, and a few resource leaks —
so this is a pure bug-fix/hardening release. Registry:
`docs/EXPORT_AUDIT_2026-07.md`.

### Fixed
- **HTML5 conditionals were broken in shipped samples (was live).**
  `test_expression`, `check_empty`, and `check_collision` weren't
  recognized as conditionals in the exported engine and were no-op
  stubs, so their guarded branches ran unconditionally. maze_2/3 and the
  platformers use these, so their HTML5 exports had broken logic. Also
  fixed: the `if_collision` condition ignored sprite origin
  (centered-origin sprites mis-detected), and the project name was
  interpolated unescaped into the page (`&`/`<`/quote corrupted the
  markup; a `:`/`<>` name also crashed the file write on Windows).
- **Kivy/Android generated code hardened against unusual project data.**
  Room names are sanitized into valid identifiers (a room "level 1"
  broke the whole export, like the earlier "obj trigger" object); a
  cleared numeric field, a bare-variable expression, a malformed value,
  or a caption/name with a quote no longer emit uncompilable Python that
  silently kills the exported object module; room dimensions are clamped
  (a 0×0 room crashed Android startup); a punctuation-only asset name
  gets a valid class name.
- **Android build robustness.** Cancel/timeout now kills the whole build
  tree (native via process group, WSL via best-effort pkill) instead of
  orphaning gradle/gcc/p4a; the WSL run-script self-deletes on every exit
  (was leaking on failed builds); staging failures fail loudly instead of
  producing an empty log.
- **Exporter I/O.** A missing sprite/background is now logged instead of
  silently dropped under a "success" dialog; a malformed (non-dict) asset
  or room entry, or a nameless project, no longer aborts the whole
  export; the HTML5 success dialog / "Open in browser" now points at the
  actually-written (sanitized) filename.

### Changed
- **One export dialog instead of two.** `File → Export Project…` and
  `Build → Export Game…` now open the same registry-driven dialog
  (`export/registry.py`); the overlapping second dialog was retired and
  its distinct targets (raw Kivy project, source zip) became registry
  entries. The Export Options checkboxes now actually reach every
  exporter.

## [1.1.0] - 2026-07-11

**The export release.** Every export target was verified end-to-end for
the first time — by actually building and playing the results — and the
gaps that surfaced were closed. All nine bundled samples are now covered
by an enforced feature-parity matrix
(`tests/test_export_feature_matrix.py`) across the desktop runtime, the
HTML5 export, and the Kivy/Android export.

### Added
- **New bundled sample: `match3_1`** — the first sample authored natively
  in the pygm2 format (Welcome tab: "Match-3 — Level 1", translated into
  all seven locales). One controller object drives a full match-3 game:
  click/tap-swap, match flash, visible cascade slide, scoring. Fully
  documented in `samples/match3_1/README.md` (gameplay, architecture,
  roadmap for match3_2/3) with CC0 art credits.
- **HTML5 export: Python games run in the browser.** Projects using
  `execute_code` load the Pyodide runtime on demand and execute their
  Python events with the IDE's semantics; pure-action games stay fully
  offline. Taps/clicks dispatch as mouse events (phone-friendly
  `touchstart` included), the draw queue renders to canvas, and sounds
  are embedded and played (wav/mp3/ogg/m4a).
- **HTML5 export: full engine parity for the bundled samples** — the
  action vocabulary (draw family, instance creation cluster,
  `set_sprite`, `play_sound`, `move_to_contact`, variables/conditionals,
  …), the event set (`destroy`, `game_start`, `no_more_lives`,
  `outside_room`), GM-correct flat conditional semantics (a question
  gates the next action/block; `exit_event` aborts the event), and
  sprite-strip animation with `animation_end`. Verified in headless
  Chromium: all nine samples boot and play with zero errors.
- **Kivy/Android export: parity batch.** Draw queue + draw events, touch
  dispatched as mouse events with room-coordinate `mouse_x`/`mouse_y`,
  the draw family and creation cluster, sprite `animation_end`,
  `no_more_lives`, and a virtual D-pad that appears only for
  keyboard-driven games.
- **Android APK builds actually finish.** Buildozer now runs in a
  persistent per-project workspace (`~/pygm_builds/<project>`) that
  survives retries and login sessions — an interrupted first build
  resumes instead of restarting — with hang-failsafe timeouts instead of
  the old 40-minute kill. Verified end-to-end on Windows/WSL with a real
  42 MB APK of the match-3 sample. New classroom-oriented guide:
  `docs/ANDROID_EXPORT.md`.

### Fixed
- HTML5 exports of `maze_1`–`maze_3` and `plateforme_1`–`5` were broken
  in ways nobody had seen (the player couldn't move in maze_1; all 120
  plateforme_1 instances crashed the loader; conditional branches
  over-ran). All nine samples now play in the browser.
- The Kivy exports of `maze_3` and `plateforme_4`/`5` had never compiled
  (an orphaned `else` from GMK mis-imports; an object name containing a
  space). Every module of every sample's Kivy export is now
  compile-gated in CI.
- The exporters read stale object data from `project.json`'s embedded
  copies; they now merge the authoritative `objects/*.json` side files
  like the project loader does.
- `maze_3`, `plateforme_4`, and `plateforme_5` still carried their GMK
  working names ("maze3_reimport", "*_refresh2") in `project.json`.
- The About dialog reported "1.0.0-rc.13": `utils`/`core` carried their
  own stale `__version__`; they are now bumped by the release script.

## [1.0.0] - 2026-06-28

**First stable release.** PyGameMaker 1.0 ships as a focused, game-only IDE:
visual event/action programming, Google Blockly, built-in sprite and room
editors, a tutorial set, and export to Windows / macOS / Linux / HTML5 /
Kivy (mobile + desktop).

The Thymio robot and Open Roberta tooling are **hidden** from the 1.0 UI —
the Tools "Thymio Programming" submenu, "Configure Thymio Blocks…", the File
menu's Aseba export and Open Roberta import, the toolbar quick-add, the
Welcome-tab import entry, and the Playgrounds asset-tree category. The
underlying code is retained behind `# [1.0]` markers for a planned post-1.0
extension (see `docs/POST_1_0_REFACTOR.md`).

This promotes `1.0.0-rc.14` to stable with no functional changes beyond the
version bump. See the release-candidate entries below for the full pre-1.0
history — most notably the complete 2026-06-11 audit (15 high / 61 medium /
35 low, all closed with regression tests) and the Kivy/Android export now
writing UTF-8 source files.

### Changed
- Version promoted to **1.0.0** across `__init__.py`, `pyproject.toml`, the
  Windows exe metadata (`version_info.txt`), the README badge, the language
  flyers, and the platform test checklists.

## [1.0.0-rc.14] - 2026-06-27

Release-candidate ahead of the 1.0 stable cut. Hides the Thymio robot and
Open Roberta entry points from the UI so 1.0 ships a focused, game-only
IDE; the underlying code is retained for a planned post-1.0 Thymio
extension (see `docs/POST_1_0_REFACTOR.md`).

### Removed
- **Thymio robot menu entries.** The `🤖 Thymio Programming` submenu (Tools),
  `Configure Thymio Blocks...` (Tools), `Export Aseba (Thymio) code...`
  (File), and the `Thymio` toolbar quick-add button are commented out in
  `core/ide_window.py`. All underlying methods (`show_thymio_playground`,
  `show_thymio_event_selector`, `configure_thymio`, `export_aseba_code`,
  etc.) and the `runtime/` / `export/Aseba/` / `dialogs/` Thymio code are
  left intact for the future extension. Object-editor context-menu Thymio
  entries were already gated behind `project_has_playgrounds()` and stay
  hidden for normal projects.
- **Open Roberta menu entries.** `Import Open Roberta XML...` (both the File
  menu copy and the Thymio-submenu copy) is hidden; `import_roberta_xml` and
  `importers/roberta_importer.py` are retained for the extension.
- **Committee Demo edition** and its dedicated `minimal` Blockly preset. The
  edition existed only to gate the IDE down to a curated demo for committee
  approval; with the project accepted it's no longer needed. The
  `09_catch_the_coins` tutorial it showcased is kept as standalone content.
  Projects previously saved under the `minimal` preset load fine — an unknown
  preset name falls back to the saved/global toolbox config.

### Changed
- Version bumped to **1.0.0-rc.14** across `__init__.py`, `pyproject.toml`,
  the Windows exe metadata (`version_info.txt`), and the README badge.

## [1.0.0-rc.13] - 2026-06-15

Stabilization release. Closes the complete, adversarially-verified
full-codebase audit (`docs/FULL_AUDIT_2026-06-11.md`): **111 findings
(15 high / 61 medium / 35 low), every one fixed with a regression test.**
No new features — correctness, data-integrity and robustness only.

### Fixed

Highlights across subsystems (see the audit registry for the full per-finding
list, all checkboxes closed, and the `tests/test_audit_*` regression tests):

- **Runtime / game loop.** GMK-imported games no longer run at double speed
  (`settings['room_speed']` is honoured); instances created during an event are
  no longer processed the same frame; persistent instances survive a room
  restart; re-entering a visited room no longer re-fires `create` events;
  collision push-back lands flush with nonzero sprite origins; the
  `if_condition` `mouse_check` (button / over-object) actually evaluates.
- **Editors.** Sprite-editor frame add/duplicate/delete and room-editor
  Clear All / Shift All are now undoable; the eyedropper no longer paints when
  dragged; a same-named asset of a different type no longer collides on one
  editor slot; playground robots each get a distinct port.
- **Export.** Kivy/Android code generation emits valid Python (conditional
  scoping, keyboard handlers, a defined `check_collision_at`, message
  escaping); Aseba `.aesl` output fixes; EXE export reports real
  success/failure; project names containing quotes no longer break the build.
- **Importers.** GMK and Roberta import hardened against malformed / oversized
  input; GMK resource names guarded against path traversal.
- **IDE / project.** New Project description is persisted; asset rename keeps
  room order and updates nested references; zip projects reopen from Recent;
  Auto-Save settings persist; asset delete / refresh no longer discard unsaved
  in-memory work.

### Changed

- Version bumped to **1.0.0-rc.13** across all `__version__` declarations,
  `pyproject.toml`, the Windows exe metadata (`version_info.txt`), the README
  badge, and the user manuals / flyers (which were still labelled rc.9).

## [1.0.0-rc.12] - 2026-05-23

Bundles three tracks of work on top of rc.11. First, the Phase 2 features
the rc.11 trajectory was held open for — pixel-perfect collision and the
views/camera system. Second, a full pre-1.0 audit: fixed cross-platform
gaps, removed dead code, consolidated duplicated export paths, narrowed
silent exception swallowers, and wired the standalone Aseba code exporter
into the File menu. Third, a focused IDE visual pass: redesigned Welcome
tab, empty-state hints in the asset tree and right panel, toolbar tooltips
with shortcut hints, theme-aware window title, dialog button-bar
consistency.

### Added
- **Pixel-perfect collision (static-only).** Opt-in per sprite via a new
  `precise` field on the sprite asset (`sprite_data['precise'] = True`).
  When enabled, `GameSprite` builds a `pygame.mask` per frame at load
  time. Collision checks (`instances_overlap`,
  `check_collision_at_position`, `check_movement_collision_with_blocker`,
  and the per-tick collision-event detector that consumes them) refine
  AABB hits via `mask.overlap()`. Rotated or non-unity-scaled instances
  fall back to AABB — that's the honest documented static-only
  limitation. GMK imports honor the source project's per-sprite precise
  flag (pre-v800 `_precise` bool; v800+ `shape == 0`). Removes the
  corresponding `TODO.md` entry at `runtime/action_executor.py:497`.
- **Sprite editor: `Precise Collision` checkbox.** The sprite editor
  now exposes a checkbox below the origin spinboxes that toggles the
  per-sprite `precise` flag — the same field already honored by the
  runtime (Phase 2a) and the GMK importer. Round-trips through
  `load_data` / `get_data` and emits `data_modified` on toggle.
- **Views / camera system (Phase 2b–2c).** The 8-view data structure
  that's been declared on every `GameRoom` since the views action was
  first added is now actually read by the renderer.
  - **Phase 2b — single-view minimum.** When `room.views_enabled` is
    True and at least one view is visible, `GameRoom.render()` clips to
    each view's port rect and translates room coords so the view's
    top-left maps to the port's top-left. View 0 is visible by
    default. `GameRoom.update_views()` (called per frame from
    `GameRunner.render()`) handles follow targets: when a view's
    `follow` names an instance, the view nudges so the target stays
    inside `(hborder, vborder)` of the view edges, clamped to the
    room. With `views_enabled=False` (the default) behaviour is
    byte-identical to before — the new `view_offset` parameter on
    `GameInstance.render`, `render_tiles`, `_render_legacy_background`,
    and `_render_bg_layers` defaults to `(0, 0)`.
  - **Phase 2c — multi-view / split-screen.** `GameRoom.render()` now
    loops over every visible view in index order (0 first, 7 last)
    instead of just rendering the first one. The bg color fills the
    whole screen once before the loop so areas not covered by any port
    show the bg color, not stale pixels. Two players side-by-side with
    independent cameras now works: configure `view_0` and `view_1`
    with adjacent ports. Per-view follow shifts now respect the
    `hspeed` / `vspeed` clamp from the view config — positive values
    cap the per-frame camera movement (GameMaker convention; `-1` =
    instant). `GameRoom.current_view_index` is set during render so
    future draw events can query the active camera. The `set_view`
    action handler (already defined in
    `runtime/action_executor.py:3841`) is unchanged but now actually
    affects what's drawn.
- **Aseba (Thymio) code export wired into the File menu.** The existing
  `AsebaExporter` class is now reachable from `File → Export →
  Export Aseba (Thymio) code…`. Runs synchronously (it just writes
  `.aesl` text files), defaults the output directory to
  `<Desktop>/<project>_aseba`, and offers to open the output folder on
  success. The class previously only existed as a `__main__` CLI; the
  menu wiring closes audit item B3.
- **Welcome tab redesigned.** Two-column layout replacing the small
  "Quick Actions" frame. Left column: visible New Project and Open
  Project buttons, plus a "More options" dropdown for Open ZIP /
  Import GMK / Import Roberta, and a "Choose a sample" dropdown that
  imports any of the bundled `.gmk` files into a user-chosen output
  folder. Right column: inline `QListWidget` of up to 8 recent projects
  with "N days ago" timestamps; previously this required a click into
  a popup menu. Footer links: Documentation / Tutorials / About.
  Styling is palette-driven so both light and dark themes render
  cleanly.
- **Asset tree empty-state hint.** When no project is loaded, the asset
  tree paints an italic, palette-aware hint below the category list
  ("No project loaded. Use File → New / Open Project to begin.") so
  the panel doesn't read as a blank clickable surface on first launch.
- **Right panel empty-state placeholder.** The Asset Information /
  Properties / Preview group boxes are hidden when no project is
  loaded; a single centred explanatory label takes their place.
  Switches back to the full panel on project load via the new
  `EnhancedPropertiesPanel.set_project_loaded(bool)` hook.
- **Toolbar tooltips with shortcut hints.** Every toolbar action now
  has a descriptive `setToolTip(...)` (e.g. "Save Project (Ctrl+S)",
  "Test Game (F5)"). The toolbar now reuses the menu's stored QAction
  references, so enable/disable state from `update_ui_state()` applies
  to both menu and toolbar through a single call.
- **`utils.desktop_dir()` / `utils.documents_dir()` helpers.** Wrap
  `QStandardPaths.writableLocation(...)` with sensible fallbacks. The
  IDE now defaults export and project-save dialogs to the localised
  user folder (Bureau / Schreibtisch on Linux, OneDrive-redirected
  Desktop on Windows). Closes audit item X3.
- `CLAUDE.md` at the repo root: working notes for Claude / agent
  sessions — test baseline, audit-cleanup methodology, TODO.md
  conventions, and recent agent-session context. Travels with the repo
  across machines.

### Changed
- **Consolidated five platform export methods into one helper** (audit
  item B5). `export_windows_exe`, `export_linux_binary`,
  `export_macos_app`, `export_android_apk` and `export_ios_app` were
  ~100-line copy-paste implementations of the same flow. They now
  delegate to a shared `_run_export_with_progress(...)` helper plus
  two smaller helpers (`_require_open_project`, `_ask_export_dir`).
  Net: 430 lines removed, 187 added. New export targets are now ~25
  lines of shell rather than another 100-line copy. Behaviour preserved
  per a throwaway offscreen-Qt harness covering four scenarios per
  method (success, failure, cancel, no-project-open) — diff against
  pre-refactor HEAD was empty across all 17 exercised scenarios.
- **Window title format.** Was `"PyGameMaker - <Project>"`; now
  `"<Project> — PyGameMaker IDE"` (em dash, document name first) so
  the project name survives taskbar / Alt-Tab clipping. Trailing `*`
  marker now refreshes live as the user edits, via a new connection to
  `project_manager.dirty_changed`.
- **Tools menu greys out items that need a project.** Validate Project,
  Migrate to Modular Structure, and the Thymio Add Event/Action
  submenu items are disabled when no project is loaded. Items that
  legitimately work without a project (Preferences, Configure Action
  Blocks, Configure Thymio Blocks, Language, Open Playground, Import
  Open Roberta XML) stay enabled.
- **Dialog button bars use `QDialogButtonBox`.** `sprite_strip_dialog`
  and `_block_config_dialog_base` previously used hand-rolled
  `QHBoxLayout` button rows with hardcoded Cancel/OK or Save/Cancel
  ordering. Both now use `QDialogButtonBox`, which orders the standard
  buttons per host-platform convention (OK/Cancel on Windows + Linux,
  Cancel/OK on macOS).
- `runtime/action_executor.py`: extracted shared `_set_speed_component`
  kernel for `execute_set_hspeed_action` / `execute_set_vspeed_action`.
  Behaviour-preserving — same parameter precedence (`hspeed`/`vspeed` →
  `value` → `speed`), same log strings, same float-coercion path.
- `runtime/thymio_action_handlers.py`: reworded the
  `execute_thymio_play_system_sound_action` docstring to honestly describe
  the simulator's tone-only audio surface (was: *"placeholder - just play a
  tone"*). Sampled-audio playback remains a known limitation tracked in
  `TODO.md`.
- **Narrowed 20 silent `except Exception: pass` swallowers** across 10
  files (audit item B4). 18 sites narrowed to specific exception
  classes (e.g. `(OSError, ValueError)` for PIL image reads,
  `(TypeError, RuntimeError, AttributeError)` for Qt signal disconnect)
  or replaced with `logger.debug(...exc_info=True)`. 2 sites kept as
  broad `pass` with explanatory comments (the crash-log writer inside
  the object-editor crash handler; the keyboard-handler unbind in the
  exported Kivy game's `_do_room_switch`).

### Fixed
- **Cross-platform export "open folder" prompts** (audit item X1).
  `export_linux_binary` previously called only `xdg-open` (crashes on
  Windows / macOS); `export_ios_app` called only `open` (crashes on
  Windows / Linux). Both now use the proper 3-way `platform.system()`
  switch matching the other export methods.
- **Stale `precise` parameter in `execute_bounce_action` docstring**
  (audit item B1). The docstring claimed a `precise` parameter the
  function had never read. Removed the misleading line.
- **Windows console flash when launching the game from the IDE in dev**
  (audit item X5). `subprocess.Popen` now passes
  `creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)` — the
  getattr keeps the same call working as a no-op on POSIX.
- **Test fixtures read JSON without `encoding='utf-8'`** (audit item
  X4). Five sites across `tests/conftest.py`, `tests/test_config.py`
  and `tests/test_project_manager.py` were relying on the default
  platform encoding, which is `cp1252` on Windows and would have
  silently mis-decoded any non-ASCII fixture data.
- `editors/object_editor/object_events_panel.py`: defensive
  `try / except RuntimeError` around the `QTimer.singleShot(100, ...)`
  column-width callback. The closure captured `self.events_tree`; when
  the panel was destroyed before the 100 ms timer fired (common in
  fast test teardown), calling `.viewport()` on the freed-C++
  `QTreeWidget` raised. Surfaced once new sprite-editor tests were
  added; root cause is the deferred callback, not the new tests.
- **CI: widget-tests and integration-tests jobs no longer wedge on
  QtWebEngine sandbox.** Added `QTWEBENGINE_DISABLE_SANDBOX=1` and
  `--no-sandbox --disable-gpu --disable-dev-shm-usage` Chromium flags,
  per-test `--timeout=60 --timeout-method=thread`, job-level
  `timeout-minutes` ceilings, and the missing Chromium runtime libs
  (`libnss3`, `libxcomposite1`, `libxdamage1`, etc.) for the GitHub
  Actions Ubuntu runner.
- **CI: widget-test teardown deadlock.** `tests/conftest.py` now
  auto-dismisses `QMessageBox.question / information / warning /
  critical` during widget tests so pytest-qt's automatic
  `widget.close()` teardown can't hit a modal "Save changes?" prompt
  with no user to click it.
- **README version badge bumped from `1.0.0-rc.6` to `1.0.0-rc.11`**
  (was factually wrong on `main` after the rc.11 release; bumped again
  to `rc.12` for this release).

### Removed
- **Dead duplicate `Config` class** in `utils/__init__.py` (84 lines,
  audit item X2). No production code imported it. Its `get_config_path()`
  pointed to `~/.gamemaker_ide/config.json`, a different location from
  the real `utils.config.Config` (`~/.pygamemaker/config.json`) — would
  have silently split user settings across two locations if anything
  had ever imported it.
- **Dead `VisualCanvas` / `VisualCodeGenerator` stub subsystem** in
  `editors/object_editor/object_editor_main.py` (68 lines, audit item
  B2). The real `visual_programming` module was commented out long ago
  and replaced with stubs that returned `None` / `{}`. Five methods and
  the paired project-save/load branches all gated on
  `hasattr(self, 'visual_canvas')`, which was never True anywhere in
  the codebase. The active Blockly path (`create_visual_programming_tab`,
  `blockly_tab`, `blockly_workspace`) is unrelated and untouched.

## [1.0.0-rc.11] - 2026-05-21

Three tracks bundled in this entry. First, a relicensing pass: the project is
now MIT-licensed for the source code and CC BY 4.0 for the documentation (see
License section below) — and the new licensing is surfaced in the About
dialog so users see it without leaving the app. Second, follow-up to rc.10's
encoding audit: the rc.10 fix only covered the runtime's split-file readers,
but the same locale-dependent `open()` pattern was still present in 25+ other
sites across the IDE, exporters, and runtime. This pass closes the rest of
the cluster, hardens project-file writes against partial-write corruption,
and narrows the bare `except:` clauses in shipped Kivy runtime code. Third,
a UX truth-in-advertising sweep: every menu item that used to open a "Not
Implemented" placeholder dialog has been removed, the deferred features are
now tracked in a top-level `TODO.md`, and a macOS-specific Qt menu-role bug
that was silently hijacking the App-menu Preferences slot was fixed. All
behaviour-preserving; the full test suite stays green (502 tests, including
extended encoding regressions and new atomic-write tests).

### License
- **Source code relicensed from GPLv3 to the MIT License.** The author is the
  sole copyright holder (sole git contributor across the repo's history) and
  chose to drop the copyleft for a permissive license that requires attribution
  only. Verified no dependency required GPL compatibility: `QScintilla` was
  declared in `requirements.txt` but had **zero imports** anywhere in the
  source — it has been removed (and with it the transitive `PyQt5` / `PyQt5-Qt5`
  / `PyQt5-sip` chain). PySide6 (LGPLv3) and Pygame (LGPLv2.1) remain compatible
  with MIT via dynamic linking; Pillow / Blockly / Kivy / watchdog / Jinja2 /
  PyInstaller (runtime-exception) are all permissive-compatible.
- **Documentation relicensed under Creative Commons Attribution 4.0
  International (CC BY 4.0).** Covers everything under `docs/`, `wiki/`, the
  in-app tutorial content, the README, the CHANGELOG, the manuals and the
  flyers. Teachers and other adopters can now remix the documentation into
  class handouts under a single attribution requirement. The CC license
  applies to content only; the IDE source code stays MIT. New `LICENSE-docs`
  file added at the repo root with the CC BY 4.0 notice, attribution text and
  canonical URL.
- **Required attribution form: "Gabriel Thullen, 2025-2026".** Both licenses
  require attribution. Use this exact form in any reuse or derivative work.
  The standard MIT `LICENSE` file contains a `Copyright (c) 2025-2026 Gabriel
  Thullen` line because the license format requires identifying the
  rights-holder; informational/attribution lines elsewhere in the project
  (file docstrings, About dialog, flyer footers, manual footers, wiki license
  sections) use the bare `Gabriel Thullen, 2025-2026` form per author
  preference.
- **Previously released versions (`1.0.0-rc.10` and earlier) remain under
  GPLv3.** A retroactive license change is not possible for copies already
  distributed under the prior license; only the current `main` branch and
  future releases are MIT + CC BY 4.0.
- Touches: `LICENSE` (rewritten as MIT + dual-license note + updated third-
  party list), new `LICENSE-docs`, `pyproject.toml` (license field), `main.py`
  (GPL preamble stripped from module docstring), `dialogs/about.py` (credits
  text), `version_info.txt` (Windows `LegalCopyright` suffix), `README.md`
  (license badge + License section rewritten), `requirements.txt` (QScintilla
  removed), 8 × `docs/USER_MANUAL*.md` (localized footers), 8 ×
  `docs/FLYER*.md` (localized license bullets), 9 × `wiki/Home*.md` (localized
  License sections in EN, FR, DE, ES, IT, PT, RU, SL, UK).

### Fixed
- **Encoding gaps closed across the IDE, exporters and runtime.** rc.10 added
  `encoding='utf-8'` to the runtime's split rooms/objects/sprites readers; this
  pass extends the same fix to every remaining text-mode `open()` that touches
  project, config, save-state, highscore, log, or generated-launcher files —
  approximately 30 sites across `runtime/game_runner.py`,
  `runtime/action_executor.py` (`save_state` / `load_state`), every desktop
  exporter (`exe`, `linux`, `macos`, `android`, `ios`, `Aseba`), the Kivy
  exporter's emitted state file, every editor and asset-tree widget that reads
  project.json directly, `utils/config.py`, `utils/theme_manager.py`,
  `config/blockly_config.py`, and the IDE crash log. The encoding regression
  test now also exercises `project.json` and the highscore save/load round-
  trip under the hostile-locale subprocess, not just the split files.
- **Project saves are now atomic.** `core/project_manager.py` previously wrote
  `project.json` and every external `rooms/*.json`, `objects/*.json`,
  `sprites/*.json`, `playgrounds/*.json` with a plain `open(..., 'w')` →
  `json.dump(...)`. A crash, kernel panic, or power loss mid-write could leave
  the user with a truncated, unparseable project. A single
  `_atomic_write_json(path, data)` helper now backs all nine save sites: it
  writes to `path.tmp`, `fsync`s, and `os.replace`s into the final name (atomic
  on POSIX and Windows). On any failure the `.tmp` is unlinked and the original
  file is left untouched. Added tests covering the success path, the no-stray-
  tmp invariant, and the crash-during-replace scenario.
- **Bare `except:` clauses in shipped Kivy runtime code narrowed.** Four
  in `export/Kivy/kivy_exporter.py` (DPI-awareness probe, DPI-scale lookup,
  crash-log write, and stale-state-file cleanup) and two in
  `export/Kivy/template/scene.py.template` (color parser and keyboard unbind)
  were swallowing `KeyboardInterrupt` and `SystemExit` along with the
  exception they actually meant to handle. Each is now narrowed to specific
  expected types (`(OSError, AttributeError)`, `Exception` at the outer
  boundary, `(OSError, ValueError)`, `OSError`, `(ValueError, IndexError,
  TypeError)`, `(AttributeError, KeyError)` respectively), matching the
  pattern rc.9 established for the two `hex_to_rgb` helpers.
- **Spatial-grid full-rebuild on destroy replaced with incremental removal.**
  After each frame's destroy pass, `runtime/game_runner.py` rebuilt the entire
  spatial grid from scratch — O(n) over every surviving instance, even when
  only one was destroyed. Bullet/explosion patterns with many simultaneous
  destroys paid this cost repeatedly. The destroy pass now calls the existing
  `_remove_from_grid()` (O(k) per instance via the `_instance_cells` reverse
  map) only for the instances actually being removed, walks the instance list
  exactly once to filter, and flips `_depth_dirty` directly. Net: O(destroyed
  × cells) instead of O(surviving).

### Changed
- **Single `_hex_to_rgb` helper.** Two scope-local copies inside
  `runtime/action_executor.py` (in `execute_show_highscore_action` and
  `execute_set_draw_color_action`) collapsed to one module-level function.
  Behavior preserved; ~25 LOC removed.
- **Single module-level `ExportThread`.** The same five-line `QThread`
  subclass was defined inline inside each of the five platform-export methods
  in `core/ide_window.py` (`export_exe`, `export_linux_binary`,
  `export_macos`, `export_android`, `export_ios`). All five copies are
  byte-identical. Pulled to one module-level class; ~85 LOC removed.
- **Removed dead `actions/__init__.py` re-exports.** `get_action_v2` and
  `get_actions_by_tab_v2` were `GM80_ALL_ACTIONS`-prebound wrappers from a
  long-completed migration; no callers in the source tree. Deleted along with
  their `__all__` entries and the now-unused `typing.List` import.
- **Platform-exporter preamble single-sourced.** The exe / linux / macOS /
  Android exporters each repeated the same 15-line `export_project` preamble
  verbatim — set ``self.project_path`` / ``output_path`` / ``export_settings``,
  branch on file-vs-directory project paths, read ``project.json`` as UTF-8,
  call ``_load_rooms_from_files`` and ``_load_objects_from_files``. Lifted to
  ``BaseKivyExporter._load_project()``; each subclass now calls it on a single
  line. Removed the now-unused ``json`` module import from all four
  subclasses. ~60 LOC removed; encoding fixes propagate automatically.
- **`ThemeManager` switched from `print()` to logger.** Seven raw stdout
  prints (theme-load warnings, fallback-theme notice, "applied X theme"
  confirmations) routed through `core.logger.get_logger(__name__)` to match
  the rest of the codebase. Removes the last `print()` outside generated /
  exported game code.
- **`parse_color` clusters single-sourced to `utils/color.py`.** The runtime
  (``runtime/action_handlers/base.py``) and the Kivy exporter
  (``export/Kivy/project_adapter.py``) each defined a ``parse_color`` with
  the same shape but different output (0-255 ints vs 0-1 floats). Both now
  delegate to `to_rgb255` / `to_kivy_rgba` in a new ``utils/color.py``
  module; the existing import names are preserved so the 10+ runtime call
  sites don't churn. The unit gap between the two flavours is now explicit
  in one place instead of duplicated.
- **`action_types` alias self-mapping derived, not enumerated.** The
  four-entry ``ACTION_TO_BLOCKLY_MAP.update({...})`` literal that kept the
  picker UI from leaking block-style room aliases past preset gating is now
  generated from the intersection of ``BLOCKLY_TO_ACTION_MAP`` and
  ``ACTION_TYPES``. Adding a new room alias requires editing only the two
  source dicts; the self-mapping follows automatically.
- **Test fixture writers now write UTF-8.** Thirteen ``open(..., 'w')`` /
  ``open(..., 'r')`` sites across ``tests/conftest.py``, ``test_exporters.py``,
  ``test_game_runner.py`` and ``test_integration.py`` now specify
  ``encoding='utf-8'`` (with ``ensure_ascii=False`` on the ``json.dump``s),
  bringing the test fixtures into parity with the runtime/IDE encoding pass.

### Added
- **About dialog now surfaces the new licensing.** The About PyGameMaker
  dialog (`core/ide_window.py`) gained a License section listing the
  MIT-licensed source code and CC BY 4.0-licensed documentation, with a one-
  line note about the GPLv3 → MIT/CC BY 4.0 relicensing rationale (lowering
  the barrier to reuse for educators, students, and downstream projects).
  The new section is wrapped in its own `self.tr(...)` call rather than
  appended to the existing About body, so previously translated locales
  (FR/DE/IT/RU/SL/UK) keep working unchanged — only the License paragraph
  itself needs to be picked up by translators per locale.
- **French translation for the new License paragraph** added to
  `pygm2_fr.ts` (the source compiled to `pygm2_fr.qm`, the .qm French users
  actually load) and mirrored in the split `pygm2_fr_core.ts`.
- **`TODO.md` at the repo root** lists every deferred feature with scope,
  current workaround, and the file path where the stub used to live. Created
  to replace the "Not Implemented" placeholder dialogs (see Removed below)
  so deferred work isn't lost now that the lying UI is gone.

### Removed
- **User-visible "Not Implemented" placeholder dialogs.** Every menu item or
  button that produced a `QMessageBox` saying "X is not yet implemented" has
  been removed along with its handler and any enable/disable references:
  `Edit → Find...` (Ctrl+F), `Edit → Find and Replace...` (Ctrl+H),
  `Build → Build Game...` (F7), `Build → Build and Run` (F8),
  `Tools → Asset Manager...`, `Tools → Clean Project`. Two defensive
  fallback dialogs (`open_asset_editor`'s unknown-asset-type branch and
  `asset_tree`'s create-asset fallback) were demoted to silent
  `logger.warning` since they were catch-alls the user shouldn't normally
  hit. The orphaned `test_object` method in the Object Editor (no UI
  element called it; the planned "Play Object" toolbar button was never
  wired) is also gone. All of these are tracked in the new `TODO.md`.
- ~190 lines of dead handler code removed; net diff including `TODO.md` and
  the macOS Preferences fix was −49 lines.

### macOS
- **App-menu Preferences no longer hijacked by `Configure Thymio Blocks...`.**
  On macOS, Qt auto-promotes `QAction`s to the App menu by matching the
  action text against keywords like `preferences`, `settings`, `config`,
  `setup` (case-insensitive contains-match). `Configure &Thymio Blocks...`
  was matching the `config` substring and getting promoted to the App-menu
  Preferences slot — silently shadowing the real `&Preferences...` action,
  so on Mac the App-menu Preferences opened the Thymio block configurator
  instead of the multi-tab PreferencesDialog (with the IDE Edition
  selector, etc.). Linux/Windows were unaffected because they don't have
  the App-menu merge mechanism. Fixed by explicitly setting
  `QAction.PreferencesRole` on the real Preferences action and
  `QAction.NoRole` on the two `Configure ...` actions, bypassing Qt's
  text heuristic. Bug was reproducible from both git clone and the rc.10
  release build.

## [1.0.0-rc.10] - 2026-05-19

Completes the pre-1.0 codebase audit (duplicate- and dead-code pass) and fixes a
latent UTF-8 bug that affected exported games. No intentional feature changes in
the audit work — every consolidation is behaviour-preserving and was proven
identical to the previous release before landing; the full test suite stays green.

### Fixed
- **Exported games could corrupt or fail to load on non-UTF-8 locales.** The
  game runtime read the split `rooms/`, `objects/` and `sprites/` JSON files with
  the OS-default text encoding, while the editor writes them as UTF-8. On end-user
  systems whose locale is not UTF-8 (e.g. some Windows code pages), any project
  containing non-ASCII instance data, event scripts or asset filenames could
  mojibake or crash on load. The runtime now reads these files as UTF-8, matching
  the editor and exporters. Added a regression test that reproduces a non-UTF-8
  end-user locale.
- **Exported games could fail to *start* on non-UTF-8 locales** (regression
  surfaced by the new encoding test). `utils.config` ran `Config.load()` eagerly
  at module-import time and printed decorative emojis (`📄`, `❌`, …) to stdout
  for first-run / error paths. When `sys.stdout.encoding` was `ascii` (LC_ALL=C,
  minimal Windows code page, stripped CI runner), the prints raised
  `UnicodeEncodeError`, the exception handler raised the same on its own emoji
  print, and the second crash escaped — aborting the entire `runtime.game_runner`
  import chain. All such prints now route through a `_safe_print` helper that
  falls back to `errors='replace'`, so decorative output degrades to `?` instead
  of taking down the runtime.
- **French translation regression**: removed a spurious `pygm2_fr_misc.qm` and
  hardened the translation loader so it can no longer be reintroduced.

### Added
- **Dockable tutorial panel** with editor-style detach/re-dock (and translated
  Float / Re-dock strings for DE/ES/FR/IT/RU/SL/UK).
- Per-platform pre-1.0 IDE test-checklist PDF generator (developer tooling).

### Changed
- **Pre-1.0 codebase audit (§0–§3) completed.** Fixed a broken package root,
  removed 10 orphaned modules and 65 verified-dead symbols (~800 lines), and
  single-sourced every remaining duplicate-code cluster onto shared bases/helpers:
  Kivy platform exporters, the room-editor rendering stack, the Blockly/Thymio
  configuration dialogs, the editor Float/Attach toolbar, the tutorials-path
  helper, the pygame keymap, the Thymio event→region map, the split-project-file
  merge kernel, and the exe/linux/macOS dependency-check messages. All
  behaviour-preserving, each proven against the prior release.

## [1.0.0-rc.9] - 2026-05-09

Pre-1.0 codebase audit pass. No new features — focus is correctness, lifecycle, and parity for the floating-window infrastructure introduced in rc.8.

### Added
- **Playground editor floating-window support**: 🪟 Float button in the toolbar, `update_window_title()` method so the floating title bar reflects modification state, and connection plumbing in `open_playground_editor`. Brings parity with Object/Sprite/Room editors.
- **Cross-window CI release pipeline**: pushing a `v*.*.*` tag now builds Windows / macOS Intel / macOS ARM / Linux / Python sdist and creates the GitHub Release automatically using the relevant `CHANGELOG.md` section as the release body.

### Fixed
- **Crash on Object editor load** (NameError): `load_project_assets` referenced `project_data` after a try-block that could leave it unbound; `load_data` referenced `events_data` from a branch that could skip its assignment. Both initialised before the relevant block.
- **Crash on exporter timeout** (NameError): `process` was referenced from `subprocess.TimeoutExpired` / generic-except branches before `Popen` had bound it. Affected android, exe, linux, and macos exporters; all four initialise `process = None` up front so the existing `if process:` guards behave.
- **Movement runtime crash** (NameError): `handle_move_free` called the undefined `handle_set_direction_speed`; now delegates to `ctx.execute_set_direction_speed_action`.
- **Bare `except:` in two `hex_to_rgb` helpers** narrowed to `(ValueError, IndexError, TypeError)` so they no longer swallow `KeyboardInterrupt` / `SystemExit`.
- **Connection leak**: `close_editor_tab` now disconnects `float_requested` / `reattach_requested` (parity with `_destroy_detached_editor`), so closing and reopening editors no longer accumulates stale connections.
- **Detached editors ignored Undo / Redo / Cut / Copy / Paste / Duplicate**: the IDE menu actions always dispatched to the active *tab*. They now use a focus-aware `_active_editor()` helper that finds the editor whether it lives in a tab or a detached window.
- **`refresh_object_sprites` skipped detached editors**: a sprite assignment change now propagates to floated room editors immediately.
- **Asset rename didn't follow detached editors**: renaming an asset that's open in a floating window now rekeys `open_editors` / `detached_editor_windows`, updates the editor's `asset_name`, refreshes its window title, and updates tab text in lockstep.
- **`auto_save_timer` could fire after a widget was deleted**: stopped in `BaseEditor.closeEvent`. Five `QTimer` instances (BaseEditor, EditorStatusWidget, ProjectManager, RoomEditor, PlaygroundEditor) now have explicit Qt parents so they don't outlive their owners.
- **Restored `QLabel` import** in `runtime/playground_runner.py` that the rc.8 unused-import sweep mistakenly removed (it was used as a base class).
- **Floating window minimum height** halved (Object editor's `center_tabs` and Blockly's `web_view` minimums) so floated windows can be made meaningfully smaller for side-by-side comparison.

### Changed
- **Removed dead orphan signals**: `actionSelected` / `eventSelected` on `EventActionWidget`, `sprite_editor_activated` on `SpriteEditor`, `playground_editor_activated` on `PlaygroundEditor` — none had any consumers.
- **Lint cleanup**: 98 unused imports removed (auto-fixed across 41 files); 15 F841 unused-locals addressed (gmk_parser binary-stream reads renamed to `_var` per Python convention; placeholder tests cleaned); 13 E741 ambiguous variable names (`l` → `line` / `layer`); 2 multi-statement-on-one-line splits.
- **Removed dead `is_solid` read** in `runtime/game_runner.py` movement collision loop — comment already said solid no longer auto-blocks.

## [1.0.0-rc.8] - 2026-05-09

### Added
- **Floating editor windows**: Object, Sprite, and Room editors can be popped out of the tab strip into independent movable windows for side-by-side comparison. Each editor's toolbar has a "🪟 Float" button; closing the floating window reattaches it. Floating window title bars track the editor's modification state.
- **Global window-mode toolbar button**: single click toggles every open editor between Tabbed and Floating mode. Doubles as the recovery affordance — when a floating window has been dragged off-screen, the toggle pulls every detached editor back into tabs. The chosen mode is persisted across sessions and applied to newly opened editors.
- **Cross-editor asset sync**: saving in one editor now broadcasts to siblings, so floated/tabbed Object editors refresh their Blockly asset dropdowns immediately rather than waiting for the next manual refresh.

### Changed
- **Object editor toolbar streamlined**: `Sync from Events`, `Clear All`, `Reload`, and `Configure Blocks…` buttons removed (Events / Blockly / Python now auto-sync, so they were dead weight). The Detach button remains.
- **Object editor default layout**: events panel narrower by default. Switching to the Blockly tab snaps the events panel to its minimum width to give Blockly maximum working space; switching back to Event List or Code Editor restores the default split.
- **Blockly action coverage**: alarm events route through the same nested-subtype format as keyboard events; `grid_move` and `if_can_push` action mappings are now wired up.

### Fixed
- Removed dead `core/event_system.py` module and the malformed `events/__init__,py` file (typo'd filename — was unused).
- Eliminated duplicate inline copies of the Blockly code generators that had drifted out of sync with `blockly_generators.js`.
- Hardcoded asset preset names (`spr_player`, `snd_jump`, `bgm_main`, `obj_bullet`, `room0`) removed from Blockly toolbox / `createAssetField` defaults so dropdowns reflect the current project rather than ghost names.
- Floating editor window now reparents and shows the editor explicitly — `QTabWidget.removeTab` hides the page widget without reparenting it, which previously caused the floated window to appear blank.

## [1.0.0-rc.7] - 2026-05-05

### Added
- **IDE editions system**: Beginner, Advanced, and Development modes with per-edition Blockly toolbox presets and event-panel filtering. Switch via `Tools > Edition`. Includes a one-click Committee Demo edition for committee approvals, plus a "Catch the Coins" tutorial tailored to it.
- **GameMaker 8.0 import**: `File > Import GameMaker .gmk File...` brings legacy `.gmk` projects in. v800 parser now handles double-precision triggers/constants timestamps, with per-phase progress logging.
- **Object editor: parent-property inheritance**. A child object now inherits any property its ancestors define that the child itself doesn't set (closest parent wins, walks up to 10 levels). `sprite`, `visible`, `solid`, and `persistent` are deliberately child-only — they never come from a parent. Events already inherited; this completes the picture for non-event properties.
- **Object events**: alarm event support (`alarm_0` through `alarm_11`) in the events panel.
- **Blockly actions**: `bounce`, `move_to_contact`, `wrap_around_room`, `move_free`, `set_speed`, `set_direction`. Closes 12 of the previously unmapped action pickers.
- **Tutorials**: rewritten with a progressive "play early" approach; new Game Over starter template; French translations updated for the redesigned tutorials.
- **Packaging**: Python source distribution support (`pip install`); `pyproject.toml` version bumped to `1.0.0rc7` (was still `1.0.0rc6`).

### Translations
- Full French resync: `pygm2_fr.ts` re-run through `lupdate`, picking up 389 new strings added since rc.6, with all 311 unfinished entries translated by hand. The monolithic `pygm2_fr.qm` is regenerated (1399 finished entries) and the six split French `.qm` files (`actions`, `blockly`, `core`, `dialogs`, `editors`, `misc`) are removed — they were 4–7 weeks stale and were overriding the monolithic file at runtime, so the IDE was actually loading outdated French. French is now monolithic-only; other languages still use their split files.

### Changed
- **Object editor UI** (Blockly tab): removed the `Test Object` toolbar action (not implemented), removed the duplicate `View Code` controls (the Code Editor tab supersedes them), removed the bottom status strip (`Loaded:` / `Saved` line), moved the Auto-save indicator to the right end of the toolbar, put the Sprite and Parent dropdowns on a single row, and removed the "Visual Block Programming / Drag blocks…" header — all to recover vertical space when working with Blockly.
- Lazy-import the Blockly widget and defer QtWebEngine initialization until the tab is selected, reducing startup cost.
- Asset relative paths normalised to forward slashes for cross-platform project portability.
- Language change now shows a manual-restart message instead of attempting auto-restart (which crashed under PyInstaller).

### Fixed
- Asset rename propagation, parent-event inheritance, and collision blocking — multiple regressions resolved.
- Alarm system: parameter-name mismatch and wrong data structure caused alarms to silently no-op.
- Action editing not saving in some flows; ball stuck above death zone in Breakout; Sokoban walking through `Box_Stored` after `change_instance`.
- Grid-based push mechanics: pushers now land on-grid after pushing a blocker; cross-object movement actions added.
- PyInstaller builds: object editor crash on launch, app restart crash on language change, restart in one-file builds (now fully detaches the new process).
- GMK v800 parse failure on triggers/constants timestamps.
- Import-as-new-project menu items being silently disabled.
- Blockly toolbox and events panel ignoring project preset on startup.
- Asset dropdowns in Blockly now refresh when assets change.
- HTML5 engine.js test fixture forced to UTF-8.
- Monospace font rendering and ASCII-art alignment in tutorial layouts.

### Performance
- Eliminated per-frame `hasattr()` checks on three hot paths.
- Short-circuit movement collision check when no collision targets exist.
- Skip Thymio per-frame work when no Thymio instances are in the room.
- Removed 113 dead modular action handlers (set_variable, test_variable, and Phase 2 priority losers) — runtime bytecode footprint and dispatch table both shrunk.

### Removed
- `dialogs/new_project.py` (dead prototype) and the broken `drawing_actions` example plugin.

## [1.0.0-rc.6] - 2026-04-18

### Added
- Thymio playground simulation: ground sensor support for line following, mirroring Aseba Studio's playground. Two virtual sensors sample pixel brightness under the robot and expose the Aseba-style 0–1020 range via `ground_delta`.
- Blockly/event actions: `read ground`, `if ground dark`, `if ground light` (threshold at 300).
- Playground editor and exporter: ground texture stored in arena metadata and bundled in `.playground` ZIP.

## [1.0.0-rc.4] - 2026-03-05

### Added
- Sprite editor: origin crosshair marker with preset dropdown (Top-Left, Center, Center-Bottom, etc.) and X/Y spinboxes
- Object editor: parent object selector with runtime collision inheritance (walks parent chain up to 10 levels)
- Draw GUI event type for HUD rendering in screen coordinates (not affected by camera)
- Tutorial window is now a detached floating dialog that can be moved freely, no longer blocking the right-hand properties panel

### Changed
- Rewrote Sokoban, Platformer, and Lunar Lander tutorials from GML code to Blockly visual blocks
- Tutorials now reference only actually implemented Blockly blocks (move_grid, if_can_push, set_gravity, draw_text, etc.)

### Fixed
- PyInstaller spec: guard Tree() calls against missing gitignored directories (fixes CI build)
- Sokoban win condition tutorial: use Draw event instead of non-existent Draw GUI Blockly block

## [1.0.0-rc.3] - 2026-03-04

### Added

#### 100% Action Implementation
- All 120 game actions now fully implemented across all tabs:
  - Draw Tab: `draw_circle`, `set_alpha`, `draw_scaled_text`, `draw_background`
  - Main1/Main2 Tabs: 6 actions including score, lives, and health management
  - Rooms Tab: 3 room transition and lifecycle actions
  - Info Tab: 5 information display actions
  - Resources Tab: Dynamic asset loading at runtime
  - Extra Tab: 3 utility actions including `execute_script`
  - Particles Tab: 8 particle effect actions
  - Timing Tab: 6 timing and alarm actions

#### Sprite Editor
- Full pixel-art editor with pencil, eraser, fill, and selection tools
- Tool icons and brush cursor overlay
- Selection clipboard with copy/paste
- Context menu and undo/redo support
- Lightened canvas background for better visibility

#### Export Improvements
- macOS application export (.app bundles)
- Android APK export via WSL on Windows (with buildozer)
- Auto-install Android build-tools 33.0.2 for aidl compatibility
- Live buildozer output in the export progress dialog
- Fixed Linux binary export (black window issue)
- Fixed Android crash on room change in Kivy export
- Android fullscreen and touch controls
- Various WSL build fixes (filesystem, encoding, permissions)

#### Tutorials
- 7 in-IDE tutorials: Introduction to Game Creation, Pong, Breakout, Sokoban, Maze, Platformer, Lunar Lander
- All tutorials translated to 9 languages (EN, FR, DE, ES, IT, PT, SL, UK, RU)
- Resizable tutorial panel
- Breakout and Maze tutorials rewritten with Blockly
- Sample sprites for tutorials included in builds

#### GMK Importer
- Import GameMaker project files into PyGameMaker

#### Blockly Enhancements
- `grid_move` and `if_can_push` blocks for Sokoban-style mechanics
- `wrap_around_room` block
- Dynamic block registration system
- Fixed keyboard event deduplication

#### Code Editor
- Python code templates for all action types
- Bidirectional sync improvements

#### Thymio Enhancements
- Dedicated Thymio panel in object editor
- Thymio Programming Window with visual robot diagram

### Changed
- Runtime engine rewritten with modular architecture and performance optimizations
- Sound system integrated into game runner
- Room lifecycle events (create, destroy) properly implemented
- Animated GIF support for sprites (static and animated)
- Centralized logging replacing debug print statements
- Project migration tool for upgrading older projects
- IDE memory improvements
- All translations synchronized and completed to 100%

### Fixed
- Sprite transparency for static and animated GIFs
- `destroy_instance` in collision events
- `if_condition` with `instance_count` and `create_instance` in Kivy export
- Blockly widget attach/detach and event sync
- Persistent object handling and `keyboard_release` events across room changes
- Multiple runtime action and draw event system fixes
- Various test failures and CI workflow issues

---

## [0.12.0-alpha] - 2026-01-11

### Added - Thymio Educational Robot Support

This major update introduces complete support for the Thymio educational robot, enabling students to visually program robots, test with a real-time simulator, and deploy to real hardware.

#### Visual Programming Interface
- **28 new Thymio actions**:
  - Motor control: `set_motor_speed`, `move_forward`, `move_backward`, `turn_left`, `turn_right`, `stop_motors`
  - LED control: `set_led_top`, `set_led_bottom_left`, `set_led_bottom_right`, `set_led_circle`, `set_led_circle_all`, `leds_off`
  - Sound: `play_tone`, `play_system_sound`, `stop_sound`
  - Sensor reading: `read_proximity`, `read_ground`, `read_button`
  - Conditionals: `if_proximity`, `if_ground_dark`, `if_ground_light`, `if_button_pressed`, `if_button_released`, `if_variable`
  - Timers: `set_timer_period`
  - Variables: `set_variable`, `increase_variable`, `decrease_variable`

- **14 new Thymio events**:
  - Button events: `thymio_button_forward`, `thymio_button_backward`, `thymio_button_left`, `thymio_button_right`, `thymio_button_center`
  - Sensor events: `thymio_proximity_update`, `thymio_ground_update`
  - Timer events: `thymio_timer_0`, `thymio_timer_1`
  - Special events: `thymio_tap`, `thymio_sound_detected`, `thymio_sound_finished`, `thymio_any_button`, `thymio_message_received`

#### Real-Time Simulator
- Physics engine with differential drive kinematics
- 7 proximity sensors using raycasting (0-4000 range, 10 Hz update)
- 2 ground sensors with pixel color sampling (0-1020 range, 10 Hz update)
- 5 button simulation via keyboard (Arrow keys + Space)
- LED system: top RGB, bottom left/right RGB, 8 circle LEDs
- Sound playback tracking
- Timer systems (2 configurable timers)
- 60 FPS smooth rendering
- Visual sensor feedback (proximity rays, ground indicators)
- LED glow effects

#### Aseba Code Export
- Complete translator for all 28 actions to Aseba syntax
- Event mapping: PyGameMaker events → Aseba `onevent` handlers
- Automatic variable declaration scanning
- Control flow handling (if/else/end) with proper indentation
- README generation with upload instructions
- Command-line interface for batch export
- Generates valid `.aesl` files for Aseba Studio

#### GameRunner Integration
- Automatic Thymio object detection (by name prefix or `is_thymio` flag)
- Simulator lifecycle management in game loop
- Event triggering at correct update rates
- Keyboard button mapping
- Position synchronization between simulator and game instances
- Visual rendering integration

#### New Files
- `actions/thymio_actions.py` - 28 action definitions (340 lines)
- `events/thymio_events.py` - 14 event definitions (165 lines)
- `runtime/thymio_simulator.py` - Physics and sensor simulation (515 lines)
- `runtime/thymio_renderer.py` - Visual rendering engine (303 lines)
- `runtime/thymio_action_handlers.py` - Action execution handlers (424 lines)
- `export/Aseba/aseba_exporter.py` - Aseba code generator (900+ lines)

#### Test Scripts
- `test_thymio_actions.py` - Verify action loading
- `test_thymio_events.py` - Verify event loading
- `test_thymio_simulator.py` - Interactive physics/rendering test
- `test_thymio_integration.py` - Full GameRunner integration test
- `test_aseba_export.py` - Aseba exporter validation

#### Documentation
- `docs/THYMIO_COMPLETE.md` - Complete overview and quick start guide
- `docs/THYMIO_RELEASE_NOTES.md` - Detailed release notes
- `docs/THYMIO_ACTIONS.md` - All 28 actions with examples
- `docs/THYMIO_EVENTS.md` - All 14 events with code samples
- `docs/THYMIO_SIMULATOR.md` - Technical specifications
- `docs/THYMIO_GAMERUNNER_INTEGRATION.md` - Integration guide
- `docs/THYMIO_PHASE_2_COMPLETE.md` - Simulator completion summary
- `docs/THYMIO_PHASE_4_COMPLETE.md` - Exporter completion summary
- `docs/THYMIO_IMPLEMENTATION_STATUS.md` - Overall progress tracker

### Changed
- `actions/__init__.py` - Registered Thymio actions
- `actions/core.py` - Added Thymio tab to action palette
- `events/event_types.py` - Registered Thymio events
- `runtime/game_runner.py` - Integrated Thymio simulator lifecycle
- `__init__.py` - Updated version to 0.12.0-alpha, added Thymio to description

### Technical Details
- Robot size: 110×110 pixels (11×11 cm at 10px = 1cm scale)
- Motor speed range: -500 to 500 (500 = 20 cm/s)
- Proximity sensors: 7 sensors, 100px range, raycasting at 2px steps
- Ground sensors: 2 sensors, pixel color sampling
- Update rates: 60 Hz physics, 10 Hz sensors, 20 Hz buttons
- LED intensity: 0-32 per channel (mapped to 0-255 for rendering)

### Statistics
- Total new code: ~7,736 lines
- Implementation: ~4,500 lines
- Documentation: ~2,000 lines
- Tests: ~1,000 lines
- Files created: 22
- Files modified: 5

### Educational Benefits
- Visual programming eliminates syntax errors
- Immediate feedback through simulation
- Safe testing environment before hardware deployment
- Real robot deployment via Aseba Studio
- Event-driven programming concepts
- Sensor-based reactive logic

---

## [0.11.0-alpha] - 2026-01-09

### Added
- Python Code Editor with bidirectional synchronization
- Code Editor test projects for comprehensive validation

### Changed
- Removed hardcoded keyboard shortcuts and behaviors from game engine
- Removed hardcoded game over logic from engine

---

## [0.10.1-alpha] - Previous Release

Earlier development versions - see git history for details.

---

## Version Numbering

PyGameMaker follows semantic versioning:
- **1.0.0** - First stable release
- **-rc.N** suffix indicates release candidate
- **-beta.N** suffix indicates beta pre-release
- **-alpha** suffix indicates alpha pre-release
