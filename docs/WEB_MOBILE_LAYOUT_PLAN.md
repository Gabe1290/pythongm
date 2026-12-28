# A web editor that works on a phone

Written 2026-12-28. Resume state: the checkboxes below. Related: `docs/WEB_DESKTOP_LOOK_PLAN.md` (the
layout this plan adapts; its D7 made the tree and properties panes into drawers under 1100 px),
`docs/WEB_IDE_LITE_PLAN.md`, `docs/WEB_LESSONS_PLAN.md`.

## Why

A teacher tried the published editor on a phone (2026-12-28). Test Game's arrows were missing, which is now
fixed (`0e23d379`). The rest of the editor still assumes a computer. It works below 1100 px only because the
tree and properties panes turn into drawers. Nothing else changes for a small screen.

## What happens today (measured 2026-12-28, Chromium device emulation, maze_1 open)

| | iPhone SE 320 x 568 | Pixel 5 393 x 727 | Pixel 5 sideways 727 x 393 | iPad Mini 768 x 1024 |
|---|---|---|---|---|
| Toolbar height | **131 px (3 rows)** | 89 px (2 rows) | 47 px | 47 px |
| Space left for the editor | 411 px | 612 px | **320 px** | 951 px |
| Block editor frame | 576 px tall (fixed `36rem`), **taller than the pane** | same | same | fits |
| Lesson panel open | lesson 144 px wide, editor 176 px | 177 / 216 px | 327 / 400 px | 346 / 422 px |

What the screenshots show:

1. **Toolbar.** The title "PyGameMaker Web" plus 11 buttons wrap onto 2–3 rows. Buttons are 34 px, below
   the 44–48 px size phone guidelines ask for.
2. **Block editor.** The frame is a fixed 576 px, so it runs below the screen. Dragging scrolls either the
   page or the workspace, depending on where the finger lands. Blockly's category list takes about 40 % of a
   393 px width.
3. **Lessons.** On a phone the lesson panel sits beside the editor, and both come out too narrow to use
   (the lesson text wraps one word per line).
4. **Drawing editors.** The tool column is a fixed 11.5 rem, so the canvas is pushed off the right edge or
   squeezed to almost nothing.
5. **Room editor.** Its buttons (Erase, Undo, Redo, Delete, To front, To back, Grid, Snap) take three rows
   before the room starts. One finger always paints, so the only way to scroll the room is its scrollbars.
6. **Sideways phone.** The toolbar, tabs, Blocks/List bar and the object's settings row take most of the
   393 px height, and about 150 px is left for blocks.
7. **Smaller problems.**
   - `100vh` includes the browser's address bar on phones, so the status bar can sit under it.
   - iOS zooms the page when a field with text under 16 px gets focus. The asset filter and the properties
     fields are 0.9 rem.
   - The tab close button `×` and the tree rows (about 22 px) are hard to hit.

What already works: the tree and properties drawers, the tree's long-press menu, Test Game with on-screen
arrows, and the PWA install.

## Decisions (accepted by the owner 2026-12-28, as proposed)

- **D1 One editor, adapted with CSS and a little JavaScript.** No separate mobile site. A desktop window
  (wider than 1100 px, mouse pointer) must look exactly as it does today, and every unit proves this.
- **D2 Three triggers.**
  - The existing `max-width: 1099px` (drawers).
  - A new *phone* size: `max-width: 640px` **or** `max-height: 500px`. The height rule covers a phone held
    sideways.
  - `pointer: coarse` for bigger touch targets, whatever the size, so a touch tablet benefits too.
  One file holds the queries: `web/src/drawers.js` keeps `SMALL_QUERY` and gains `PHONE_QUERY`.
- **D3 A one-row toolbar on a phone.**
  - The title is hidden.
  - Visible buttons: tree, **Test Game / Stop**, **Save Project**, properties, ☰.
  - New, Open, Export, Import and Lessons move into the ☰ menu, with their usual names and icons. They are
    the same buttons moved by the script, not copies, so ids, tests and lessons still find them.
  - Buttons are at least 44 px on touch screens.
- **D4 The lesson becomes a full-screen sheet on a phone**, with a "Back to the editor" / "Show the lesson"
  switch that keeps the page you were on. Lessons tell you to do something and then look, so switching is
  normal use. On a tablet the side panel stays.
- **D5 The block editor fills the space that is left** (flex, not `36rem`). On a phone:
  - the page itself never scrolls behind Blockly;
  - the category list is narrower;
  - the starting zoom is smaller.
  The Blockly page (`editors/object_editor/blockly/blockly_workspace.html`) is **shared with the desktop
  app** and copied byte-for-byte to `web/data/blockly/`. Any change there is switched on only by a flag the
  web editor sends (`?compact=1` or a `postMessage`), and a test proves the desktop's page behaves as
  before.
- **D6 The object's settings fold away on a phone.** The Sprite / Parent / Visible / Solid / Persistent row
  becomes one "Settings ▸" line that opens it, so the blocks get the height.
- **D7 Drawing editors put their tools above the canvas on a phone.**
  - The tool column becomes a strip: tools and colours scroll sideways.
  - Size, Opacity, Origin and the other settings go behind a "More" fold.
  - The canvas takes the full width.
- **D8 Room editor on a phone.**
  - Its buttons become one row of icons; less-used ones go into an overflow "⋯".
  - A **Move** (hand) toggle lets one finger scroll the room instead of painting.
  - Two fingers always scroll and pinch-zoom; painting starts only with a single finger.
- **D9 No new words where possible.** The moved buttons keep their names. New words (*Settings*, *More*,
  *Move*, *Show the lesson*, *Back to the editor*) are added to all ten languages, as W10 did. French with
  proper accents.
- **D10 Lessons stay valid.** They name buttons ("press **New Project**"). Where a button moved into ☰ on
  a phone, the lesson gets one shared tip ("On a phone, the buttons not on the toolbar are in the ☰ menu"),
  not a second version of every page.

## Units (one commit each, pushed; targeted web + browser tests after each, CI as the full gate)

- [x] **U0 Survey tool and baseline.**
  - Commit the survey used for the table above as `tools/survey_web_mobile.py`. It opens maze_1 on iPhone
    SE, Pixel 5 (both ways up) and iPad Mini, visits Welcome / object / tree drawer / room / sprite /
    lessons, and saves screenshots plus measurements to a folder you name (not the repo).
  - Add `tests/test_web_mobile_layout.py` with a **desktop-unchanged** guard: at 1500 x 900 with a mouse,
    the toolbar is one row, the pane widths are as today, the Blockly frame is 576 px, and so on. Every
    later unit adds its phone tests to this file.
  *Done 2026-12-28:* the guard pins a one-row 47 px toolbar with the title and every button, tree 250 /
  properties 300 / lesson 448 px (the widths come from `web/src/panes.js` DEFAULTS, not the CSS), the
  Blockly frame at 578 px with its border, the paint tool column at 184 px. Mutation-checked.
- [x] **U1 Viewport and touch basics.**
  - `100dvh` (with a `100vh` fallback).
  - Under `pointer: coarse`: fields at 16 px (no iOS zoom), 44 px buttons and tree rows, a bigger tab close
    button.
  - `env(safe-area-inset-*)` padding so a notched iPhone does not cover the toolbar or the status bar.
  *Done 2026-12-28:* the touch rules sit at the END of the style sheet (an id rule later in the sheet,
  such as `#assetFilter`, otherwise wins). The 44 px toolbar buttons moved to U2: alone they wrapped the
  iPhone SE toolbar onto more rows and pushed Test Game's arrows off the screen.
- [x] **U2 One-row toolbar (D3).** It moves the buttons into ☰ on a phone and back when the screen grows
  (rotating the phone), with no lost handlers. Tests:
  - toolbar height ≤ 56 px on all three phones;
  - every moved button still works from ☰;
  - the Test Game frame on an iPhone SE gets at least 250 px, against about 72 px today.
  *Done 2026-12-28:* `web/src/phone_toolbar.js` moves the five buttons into `#menuTools` at the top of the
  ☰ menu (placeholders keep each button's own place) and adds `body.phone`. On a phone the toolbar is
  51 px; the menu scrolls inside the screen. The title also hides on any touch screen, so an iPad Mini
  keeps every button on one row of 44 px buttons. The iPhone SE's Test Game picture went from about 72 to
  165 px (the frame is about 480 px; the picture is shrunk to leave the arrows on screen).
- [x] **U3 Block editor fills the pane (D5).** Flex height, page scroll locked behind it, the shared page's
  compact mode behind a flag. Tests:
  - the frame's bottom is on screen on every phone;
  - dragging a block on a phone moves the block and does not scroll the page;
  - the desktop app's page is unchanged (the existing offscreen Blockly tests, plus a check that the flag is
    absent there).
  *Done 2026-12-28:* on a phone the frame fills the pane (Pixel 5: 432 px, iPhone SE: 238 px until U4 folds
  the settings); `?compact=1` gives a category list of about 93 px instead of 180+ and a starting zoom of
  0.8 instead of 1.2. A tablet keeps the full editor. When even 12 rem does not fit (a small phone held
  sideways), the pane scrolls; U8 deals with that case. Landmine: a Playwright `wait_for_function` whose
  expression returns a *function* never counts as true (it cannot be sent back); wrap it in `!!(...)`.
- [x] **U4 Object settings fold (D6).** Tests: folded by default on a phone and open on a computer; every
  field still saves.
  *Done 2026-12-28:* the fold is a **Properties ▸** button (the existing word `paneTitle`, no new word) at
  the end of the Blocks / List bar, which stays one line in all ten languages on an iPhone SE (tested).
  The iPhone SE's blocks went from 238 to 375 px.
- [x] **U5 Lesson sheet (D4).** Tests:
  - on a phone the lesson covers the editor and the switch brings it back on the same page;
  - on a tablet and a computer it is unchanged.
  Includes the lesson tip from D10, in every lesson language.
  *Done 2026-12-28:* **Back to the editor** sits in the panel and **📖 Show the lesson** in the status bar;
  opening the tree, the properties or Test Game also puts the lesson away. The D10 tip is a line of the
  panel itself, in the interface language, shown only on a phone, so no lesson page had to change. Three
  new words in all ten catalogs. The panel's "written for the desktop" note now has its own class
  (`desktopNote`): `test_web_tutorials` found it as the first `p.muted`, which the tip had become.
- [x] **U6 Drawing editors (D7)**, sprite and background. Tests:
  - the canvas is at least 90 % of the width on a phone;
  - every tool can be reached;
  - a stroke still draws (the existing paint tests, run at phone size).
  *Done 2026-12-28:* tools and colours are two strips that scroll sideways, with **More ▸** (one new word) at
  the end of the colours; it unfolds the settings and the frames. The computer's column order is kept
  (the phone order uses CSS `order`). The drawing went from 162 to about 290 px on an iPhone SE. Also
  fixed: since U4, a picture editor opened after an object kept an empty Blocks/List bar (on a phone a
  stray **Properties ▸**, on a computer 12 px of margin). The U4 test had missed it because Playwright's
  `is_hidden()` accepts a 0-px element; it now checks the computed `display`.
- [x] **U7 Room editor (D8).** Tests:
  - the button row is one line;
  - with Move on, a finger drag scrolls and adds no instance;
  - a two-finger drag scrolls;
  - a one-finger tap still places an instance.
  *Done 2026-12-28:* **✋ Scroll** (two new words) shows on any touch screen. On a phone the buttons are one
  row that scrolls sideways (no "⋯" menu was needed) and the room fills the pane. A second finger undoes
  what the first one painted, then scrolls. The room editor has no zoom, so there is no pinch zoom.
  `test_web_paint_roundtrip[firefox]` times out now and then when 4 test processes run at once; it passes
  alone (seen before this plan too).
- [x] **U8 Sideways phone pass.** Re-measure at 568 x 320 and 727 x 393 after U2–U7, and fix what is left:
  the status bar hides under 420 px of height; tabs and the Blocks/List bar share a row. Test: at least
  220 px for blocks at 727 x 393.
  *Done 2026-12-28:* under 500 px of height the status bar shows only while it has a message or the Show the
  lesson button; the blocks may shrink to 9 rem, so an iPhone SE held sideways (320 px) no longer scrolls;
  the room drops its instance count; the drawing tools go back to a narrow column on the left. Pixel 5
  sideways: blocks 200 → 257 px. Tighter tab and bar paddings were tried and dropped: the 40 px tab close
  button (U1) sets the tab height, and the rest changed nothing a test could pin.
- [x] **U9 Docs and checklist.**
  - The `Web-Editor` wiki page in all nine languages gets an "On a phone or tablet" section.
  - `docs/WEB_EDITOR_TEST_CHECKLIST.md` and `docs/RELEASE_QA_CHECKLIST.md` get the items only a real phone
    can check: real touch, the on-screen keyboard covering fields, iOS Safari, an installed PWA, sound.
  - Publishing the site and the wiki needs the owner's approval, as always.
  *Done 2026-12-28:* "On a phone or tablet" in all nine `Web-Editor` pages (interface words read from the
  catalogues; a test pins the phone buttons with their symbols), a "On a phone" section in
  `docs/WEB_EDITOR_TEST_CHECKLIST.md`, a line in `docs/RELEASE_QA_CHECKLIST.md` §13, a CHANGELOG entry.
  **Not published:** the site and the wiki wait for the owner.

## Status

All units done 2026-12-28 (`237c13da` … U9). Every unit kept the computer layout identical (the U0 guard).
What only a real phone can tell is in the web checklist's "On a phone" section.

## Risks and limits

- **Emulation is not a phone.** Chromium's device emulation gives the right sizes and touch events, but
  not iOS Safari's quirks (keyboard, address bar, `dvh`). U9's real-phone checks are the proof. Firefox runs
  in the browser tests; WebKit needs `sudo playwright install-deps` on this box.
- **The shared Blockly page.** It is the riskiest unit, because the same file runs inside the desktop app.
  Keep the compact mode strictly behind the web's flag.
- **Lessons and tests name toolbar buttons.** D3 moves the elements rather than copying them, so ids and
  accessible names stay. Grep `tests/` and `web/lessons/` before renaming anything (the 2026-12-16
  landmine).
- **Scope.** Building a real game on a phone stays cramped: this plan makes every screen usable, not
  comfortable. A tablet (≥ 768 px) is the realistic classroom target; a phone is for looking, small edits
  and playing.
- **Not in scope:** the desktop app; Blockly's own drag behaviour beyond its options; a phone-only editor.

## Rough size

Ten units. U2, U3, U6 and U7 are the larger ones (about half a session each); the others are small. Budget
three to four sessions, committing and pushing after each unit.
