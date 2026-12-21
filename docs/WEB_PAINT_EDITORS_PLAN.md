# Drawing sprites and backgrounds in the web editor — plan

Written 2026-12-21. Resume state: the checkboxes under **Units**. **Next: P10** (P0–P9 can be published once the owner says so)**.** The owner agreed
to the plan and answered its three questions on 2026-12-21 (last section). Parent: `docs/WEB_IDE_LITE_PLAN.md` ("Later stages": sprite pixel editor,
background editor). Desktop models: `editors/sprite_editor/`, `editors/background_editor/`
(`docs/BACKGROUND_EDITOR_PLAN.md`).

## Why

On the web a student can only import pictures. To draw a hero, or change one pixel of a lesson's ball, they need
another program or the desktop IDE. Backgrounds are worse off: the web cannot create one, open one, or put one in
a room.

## Where things stand (checked in the code, 2026-12-21)

| | Desktop | Web today |
|---|---|---|
| New sprite | blank 32 x 32 PNG, origin 16, 16, editor opens (`core/ide/_assets.py`) | **+** opens the file picker only |
| Sprite editor | 8 tools, brush 1–16, palette, frames, mirror, resize / scale, zoom, grid, undo | frames in a strip, speed, origin (`web/src/sprite_editor.js`) |
| New background | asset with no file; the editor starts blank | none; an imported picture always becomes a sprite |
| Background editor | same tools on one image + tiling and tileset settings | none |
| Background in a room | eight layers, set in the properties panel | drawn, but cannot be chosen |

The desktop editors share their tools, so the web needs **one paint surface used twice**, plus a frame strip for
sprites and a settings panel for backgrounds.

**Two existing bugs found while planning (P0):**
1. *Web:* the room editor reads `tile_horizontal` / `tile_vertical` on background **layers**; the real keys are
   `tile_h` / `tile_v`. It also ignores `stretch`, and shows a layer whose `visible` is missing (the game hides it).
   So a room with tiled or stretched layers looks different from the game.
2. *Desktop:* `examples/raycast_4`'s `spr_face` has `animation_type: "strip"`, which `SpriteEditor.load_data` does
   not know. With 4 frames it finds none and falls back to one **blank** frame; saving would erase the picture.
   (Reproduced by a test, then fixed.)

## Decisions

- **D1 One paint module, no library.** Plain JS like the rest of `web/`. The pixel work (`paint_tools.js`) takes an
  RGBA array and has no DOM, so Node can test it; the canvas (`paint_canvas.js`) only shows and points.
- **D2 The desktop's tools and pixels.** Pencil, eraser, picker, fill, line, rectangle, ellipse, select; same keys
  (P E I G L R O S), brush sizes, 16 colours. The algorithms are ported, and a differential test compares them with
  the desktop's Python tools pixel by pixel.
- **D3 The desktop's file format.** Always PNG; frames in one horizontal strip; the same metadata as
  `SpriteEditor.get_data` and `BackgroundEditor.get_data`. Unknown keys are kept. Adding a frame does **not** move
  the origin (today's web *Frames* box does; it stays for cutting an imported strip).
- **D4 Never rewrite a picture nobody drew on.** Opening a sprite, or changing only its speed, origin or tiling,
  leaves the file's bytes alone. A JPEG becomes a PNG at the first pixel changed; the old file is removed, and the
  new path must be free.
- **D5 Write through.** Each finished stroke goes to the project (the web has no per-editor Save), so tabs,
  autosave and Test Game always see the current picture. PNG encoding is asynchronous: closing the tab, Save, Test
  Game and Export must wait for the last write.
- **D6 Undo in the editor**, one step per stroke, storing only the changed rectangle, with a memory cap (about
  64 MB, oldest steps dropped). As in the room editor, history ends when the tab closes.
- **D7 Size limits.** New sprite 32 x 32; new background 640 x 480, the size of a new room (the desktop too since P0;
  it was 1024 x 768). Drawing up to 2048 x 2048; larger pictures (import allows 4096) open with settings only, and a
  message says why.
- **D8 Touch first.** Pointer events; one finger draws, two fingers scroll and zoom; visible − / + zoom and Undo
  buttons; tool buttons at least 40 px. Ctrl + wheel zooms.
- **D9 Same interface, same words.** Tools in a left strip, canvas in the centre, frames below, settings where the
  desktop has them (origin and tiling in the editor, not in the Properties pane). Words come from the desktop's
  `SpriteEditor` / `BackgroundEditor` translations, in all ten languages.
- **D10 No name shared by a sprite and a background.** The HTML5 game keeps both in one table, so one would replace
  the other. The web refuses it when creating, importing or renaming.
- **D11 One background per room first.** The room gets a *Background* drop-down with *Tile horizontally*,
  *Tile vertically* and *Stretch*, which edits layer 0. A project's other seven layers are kept and drawn, not
  edited. Placing tiles from a tileset is a separate, later plan.

## Units

One commit each, pushed; full web tests in Chromium after each. Sprites (P1–P5) can be published before
backgrounds (P6–P8).

**Before starting**
- [x] **P0 Fix the two bugs above.** Web layers drawn as the engine does (`_drawBgLayers`); the desktop reads
  `"strip"` as `strip_h`, and never replaces a picture it could not cut with a blank one. One commit each, with a
  test that fails first.
  **Done 2026-12-21.** Web: `web/src/background_layers.js`, compared pixel by pixel with the real `engine.js` in
  `tests/test_web_background_layers.py`; foreground layers now cover the instances, a visible layer replaces the
  older single background, and that one is stretched unless `bg_stretch` is false. Desktop: any unknown layout word
  is cut row by row, and a picture that cannot be cut is shown whole (`tests/test_sprite_editor_unknown_strip.py`);
  its thumbnail shows the first frame. New desktop backgrounds are 640 x 480. Left over: the HTML5 game ignores
  `bg_stretch: false` (`TODO.md`, Export).
- [x] **P1 Spike: exact pixels.** A canvas 2D context stores premultiplied colour, so a half-transparent pixel can
  change slightly on load and save. 19 of the 309 example PNGs have such pixels. Compare, in Chromium and Firefox:
  (a) canvas 2D; (b) decoding with `premultiplyAlpha: 'none'` read back through WebGL; (c) our own small PNG writer
  (`CompressionStream`). Also time fill, undo and PNG writing at 640 x 480 and 2048 x 2048. *Go when* a load → one
  pixel changed → save leaves every other pixel identical, or the owner accepts the measured difference.
  **Done 2026-12-21: GO, with our own PNG reader and writer** (`web/src/png.js`, no library, no graphics card).
  Chromium 161 and Firefox 162, all 309 example pictures plus one holding every opacity:

  | Way | Visible pixels changed in the examples | Every opacity |
  |---|---|---|
  | (a) canvas 2D | 16 files, about 6,900 pixels, by at most 1 of 255 | 43,600 of 65,280 pixels, by up to 127 |
  | (b) WebGL reading | none | none (not used: it needs WebGL) |
  | (c) `png.js`, read → write → read | **none** | **none** |

  The canvas also ignores the pixel values of a file with a gamma setting; `png.js` does not. It leaves
  interlaced and 16-bit PNGs, and other formats, to the browser: there the canvas is exact for opaque pictures.
  Guard: `tests/test_web_png.py` (both browsers, 13 kinds of PNG; four deliberate mistakes caught).
  Times on the dev box (Chromium / Firefox, ms), school computers will be slower:

  | | 640 x 480 | 2048 x 2048 |
  |---|---|---|
  | write a drawing | 10 / 7 | 117 / 89 |
  | write pure noise (worst case) | 36 / 35 | 465 / 485 |
  | read a drawing | 7 / 6 | 93 / 81 |
  | fill everything | 3 / 2 | 86 / 66 |
  | copy the whole picture (an undo step) | 0.4, 1.2 MB | 7 / 6, 16 MB |

  **For P2–P4:** keep the picture as our own RGBA array and use the canvas only to show it; write the PNG a moment
  after the last stroke rather than after each one, and at once when a tab closes, Save, Test Game or Export
  needs it. D7's 2048 limit stands.

**Sprites**
- [x] **P2 Pixel tools without a screen.** `web/src/paint_tools.js` and `paint_history.js`: the eight tools, mirror,
  resize (nine anchors), scale, changed-rectangle undo. Node tests, plus the differential test against
  `sprite_tools.py` over random strokes. Scaling is smoothed by Qt, so only its size and edges are compared.
  **Done 2026-12-21.** `tests/test_web_paint_tools.py`: 300 pictures per tool, four random strokes each, plus
  random cut / copy / paste / drag sequences, mirrors and resizes: every pixel equal. Not compared exactly: scaling
  (same size, close colours) and a half-transparent selection laid on other pixels (within 2 of 255). As on the
  desktop, *Size* changes the pencil and eraser only, and scaling up smooths pixel art. The comparison found
  a desktop bug (a pencil or eraser stroke coming in from beyond the left edge left a gap), fixed the same day.
  A picture stays the same object through resize and undo, so the canvas (P3) and
  frames (P5) can hold on to it; an undo step stores one copy of the changed rectangle and swaps it.
- [x] **P3 Paint canvas.** `web/src/paint_canvas.js`: chequerboard, integer zoom 1–64, pixel grid, brush outline,
  shape preview, moving selection, mouse / touch / keyboard. Colour panel: 16 colours, any colour, transparency.
  Strokes interrupted by the browser are undone.
  **Done 2026-12-21.** `web/src/paint_canvas.js` (surface) and `web/src/paint_panel.js` (`createPaintEditor`: tools,
  size, filled, colours and opacity on the left; undo, copy / cut / paste / delete / select all, mirror, grid and zoom
  above; empty `side` and `below` for P4, P5 and P7 to fill). **Nothing in the page opens it yet**: P4 does. The
  words are the desktop's `SpriteEditor` ones in all ten languages (31 keys `paint…`; *Color*, *Opacity*, *Drawing
  area* and *Rectangle* are ours). Keyboard: arrows move a cursor, Space draws, one Space starts a shape and the next
  ends it, Escape cancels. Different from the desktop on purpose: picking an empty spot keeps the colour; undo right
  after a paste takes back the paste; a paste lands where it can be seen. **Still for P4:** the resize / scale dialog.
  Guard: `tests/test_web_paint_canvas.py` (mouse, simulated fingers, keyboard, a 2048 x 2048 picture).
  **Needs a person:** a finger on a real tablet.
- [x] **P4 Sprite editor.** The paint canvas joins today's settings in the sprite tab: origin marker and presets,
  *Precise collision*, writing the PNG, thumbnail and collision box; D4 and D5 tests. **+** on Sprites offers *Draw
  a new sprite* and *Import*.
  **Done 2026-12-21.** `sprite_editor.js` (the tab), `picture_file.js` (reading and delayed writing),
  `sprite_sheet.js` (cutting frames as the desktop does), `resize_dialog.js`. Strokes are written 0.4 s after the last
  one; `project.settled()` waits for them in the zip, the draft, Test Game, the export and before a sprite opens again,
  so new code that reads `project.files` must await it first. The file is always a PNG: a JPEG, or a PNG two sprites
  share, gets a new free name at the first stroke. *Resize / Scale* works per frame and is one undo step together with the sprite's size.
  The origin is now chosen in a list or by number, no longer by clicking the picture (lessons 2 and 3, EN + FR, say so).
  **Limits:** the HTML5 game ignores *Precise collision* (its tooltip says so; `TODO.md`, Export); its collision box
  still follows the drawing. Autosave of the largest example (5 MB) takes about 22 ms.
  Guards: `tests/test_web_sprite_editor.py` (six deliberate mistakes, all caught). The wiki page still says the web cannot draw:
  change it when this is published.
- [x] **P5 Frames.** Frame strip with add, duplicate, delete, move left / right (new; the desktop has no move),
  play / stop, and *show the previous frame faintly*. Opens `strip_h`, `strip_v` and `grid` sheets and saves
  `strip_h`, as the desktop does. A strip wider than 4096 px is refused before the frame is added.
  **Done 2026-12-21.** `frame_strip.js` (the strip) and `sprite_editor.js` (`reshape`: every change of the frames is one
  undo step, in the same history as the strokes; undoing a stroke shows the frame it was on). The file is joined into
  `strip_h` only once something is drawn or a frame changes; until then an opened sheet, whatever its layout, keeps its
  bytes. *Frames (side by side)* still cuts an imported strip and can now be undone. Any key or press outside the strip
  stops the animation at the frame shown, as on the desktop. The previous frame is shown under the drawing at 30 %, never
  on the first frame. The 2048 limit is now per frame. Guard: `tests/test_web_sprite_frames.py` (random add / duplicate /
  delete compared with the desktop's `FrameTimeline`; six deliberate mistakes, all caught).

**Backgrounds**
- [x] **P6 Backgrounds in the project.** Create (blank), import as a background (**+** on Backgrounds), open in a
  tab, rename, delete. References in `set_background` and tiles are renamed too (a limit noted in WEB_IDE_LITE).
  D10's check.
  **Done 2026-12-21.** `background_editor.js`: the drawing surface on one picture, with *Resize / Scale*; P7 adds the
  settings to the same tab. The desktop's *Create Background* makes no file, so such a background opens blank; larger than
  2048 it is only shown. Names: `Assets.takenNames` (create, import, rename); a project that already has a pair opens
  and can be repaired by renaming. Renaming follows `set_background`, `draw_background` and room tiles (so does the
  desktop since the same day). **Also fixed:** renaming or deleting one asset while another was open left an empty
  middle under the active tab, which now opens again; the room editor did not wait for a picture being written.
  Guards: `tests/test_web_backgrounds.py` and two Node tests (six deliberate mistakes; one got through at first, and its
  test was made stricter).
- [x] **P7 Background editor.** `web/src/background_editor.js`: the paint canvas on one image, *Tiling* and
  *Tilesheet grid* settings with the grid drawn over the picture, and a "repeated 3 x 3" preview for checking seams.
  **Done 2026-12-21.** `tile_sheet.js` (the grid: the desktop's fields, limits and starting values; its tiles compared with
  the desktop's on 60 random sheets), `tiling_preview.js` (a window, as large as the page allows). As on the desktop, all
  grid numbers are written when one changes and none before; settings never touch the picture's file and are not undo
  steps. They also work on a picture too large to draw on. Tiles under 3 screen pixels are not outlined. Guard:
  `tests/test_web_background_settings.py` (six deliberate mistakes, all caught).
  **For P8:** nothing reads a background's own *Tile horizontally / vertically* yet, on the desktop either: a game uses
  the room's. Take them as the starting values when a room is given the background.
- [x] **P8 Background in a room.** D11's drop-down and flags beside the room's background colour, with undo; old
  single-background rooms are converted exactly as `_migrate_backgrounds` does. The web room, Test Game and the
  desktop engine show the same frame.
  **Done 2026-12-21.** *Background* with *Tile horizontally / vertically* and *Stretch* under the room's colour in the
  Properties pane (`backgroundLayers` / `backgroundCommand` in `web/src/room_model.js`); 100 random rooms convert as
  `_migrate_backgrounds` converts them. Two differences from the desktop's window, on purpose: choosing a picture also
  makes the layer visible, and *None* also empties the older `background_image`, which the game would otherwise show
  again. A room whose layers are all hidden while an older single background shows gets that one as its first layer.
  Choosing a background starts from its own repeat settings; a repeated one cannot be stretched, as in the game.
  Frames compared with `engine.js` and `runtime/room.py`. Guard: `tests/test_web_room_background.py`.

**Finish**
- [x] **P9 Languages and small screens.** All ten catalogues complete; the editor usable at 1500, 1024 and 768 px,
  by keyboard, and in the three themes.
  **Done 2026-12-21.** The catalogues were already complete. Fixed: long words cut off in the tool column (German), in
  the room's properties (all languages, worst in Russian) and in the frame settings beside a lesson; on a small screen
  the keyboard's place was lost when an asset was opened from the tree, and drawing a new picture left the tree over
  the editor. The drawing area is taller. Guard: `tests/test_web_paint_screens.py` (ten languages at three sizes, with and
  without a lesson; contrast in the three themes; a sprite drawn and a room dressed by keyboard only). Not checked: a
  real tablet, and native speakers have not read the words.
- [x] **P10 Round trip.** Draw on the web → open and save in the desktop editors → reopen on the web: same pixels
  and metadata, both ways (`tools/compare_projects.py`). Chromium and Firefox.
  **Done 2026-12-21.** `tests/test_web_paint_roundtrip.py`, Chromium and Firefox: a two-frame sprite and a tiled
  tileset background in a room, drawn on the web, opened and saved by the real desktop IDE (untouched, then with a
  pixel added to each), reopened on the web. Metadata kept (the desktop keeps a sprite's and a room's settings in the
  side file), pixels exact including half-transparent mixed colours, untouched pictures byte-identical, and the web's
  save equals the desktop's (`compare_projects`). No product bug found. Four deliberate mistakes caught (the first
  version of the test missed two).
- [x] **P11 Lessons and documentation.** Wiki `Web-Editor` (EN + FR); lesson 1 or 2 gains an optional "draw your
  own" step (EN + FR), with the ready-made pictures still offered; `WEB_IDE_LITE_PLAN.md`, `PROJECT_STATUS.md`,
  CLAUDE.md. Publishing only with the owner's go-ahead.
  **Done 2026-12-21.** Lesson 1 offers drawing `spr_player` instead of adding the ready picture (followed from an empty
  project in `tests/test_web_tutorials.py`); its interface page and lesson 4's "your own pictures" note say the web
  draws (EN + FR). Wiki `Web-Editor` (+ `_fr`): drawing, backgrounds, a room's background. **Not published:** the
  wiki describes what only a new *Publish web editor* run puts online, so push both together, with the owner's go-ahead.

## Checks

- Tests that matter most: tools equal to the desktop's pixel by pixel; an untouched picture byte-identical; no
  stroke lost when a tab closes or Test Game starts at once; undo / redo back to the exact pixels.
- Each new guard is checked by breaking the code once.
- The Node tests run only in the publish workflow unless Node is installed: install it on the development machine
  before P2. Browser tests need Playwright and otherwise skip silently (`-rs`).
- **People, not tests:** a student draws a sprite with a mouse and with a finger on a tablet; someone looks at the
  tool icons in the three themes.

## Risks

| Risk | Answer |
|---|---|
| Half-transparent pixels change on save | P1 decides before anything is built on it; D4 |
| The last stroke is lost because PNG writing is asynchronous | D5, with a test that closes and plays immediately |
| Large backgrounds are slow or fill the memory | D6, D7; P1 measures them |
| Two fingers draw instead of scrolling | D8; a second finger cancels the stroke; tested on a real tablet |
| Autosave rewrites the whole project after each stroke | the existing 1.5 s delay; measured in P4 with a large project |
| Web and desktop tools drift apart | the differential test runs both |

## Not in scope

Eight-layer editing, the tile palette, layers inside a picture, text on pictures, filters, animated GIF import,
a sound editor, changing the desktop editors (apart from P0).

## Size

About 5–7 sessions: P0–P1 one, P2–P3 one to two, P4–P5 one to two, P6–P8 one, P9–P11 one. The largest unknowns are
exact pixels (P1) and touch (P3).

## The owner's answers (2026-12-21)

1. **Order:** sprites first, published on their own (publishing still needs a go-ahead each time).
2. **Junior:** the same eight tools as Beginner.
3. **New background size:** 640 x 480 like a new room, on the desktop as well.
