# Previewing the web editor's phone layout in the desktop IDE

Written 2027-01-01. Resume state: the checkboxes below. Decisions D1–D10 accepted by the owner 2027-01-01, as
proposed. Related: `docs/DESKTOP_WEB_STYLE_PLAN.md` (the desktop's Web style, which this plan extends),
`docs/WEB_MOBILE_LAYOUT_PLAN.md` (what the web editor does on a phone or tablet; this plan copies its rules),
`docs/WEB_DESKTOP_LOOK_PLAN.md` (the tree and properties drawers under 1100 px).

## Why

The desktop's Web style makes the desktop IDE look like the web editor on a computer. But students also open the
web editor on a phone or a tablet, and there it looks different:

- a one-row toolbar with most buttons in ☰;
- the tree and the properties as drawers;
- a compact block editor with the object's settings folded;
- the lesson as a full-screen sheet;
- on-screen arrows in Test Game.

A teacher should be able to show this on the classroom projector, and a student should be able to practise it,
without a phone. The aim is a **preview**: the desktop window takes a phone's or a tablet's size and follows the
web editor's phone rules, while still working on the student's real project.

## What the two do today

- **Web editor.** Three triggers, all in `web/src/drawers.js` and `web/src/phone_toolbar.js`:
  - under 1100 px wide, the tree and properties become drawers (`SMALL_QUERY`);
  - at 640 px wide or less, or 500 px tall or less on a touch screen, it switches to the phone layout
    (`PHONE_QUERY`);
  - on a touch screen (`pointer: coarse`), buttons, tree rows and fields get bigger.

  The phone layout's pieces are listed in `WEB_MOBILE_LAYOUT_PLAN.md` U1–U8.
- **Desktop.** The main window cannot be made smaller than 1000 x 700 (`core/ide_window.py`,
  `setMinimumSize`). Several panes have their own minimum widths:
  - asset panel 200 px;
  - right panel stack 250 px;
  - object editor panels 200 px;
  - sprite editor 300 px;
  - tile palette 300 px.

  So a 393 px window is impossible today. Whatever else breaks at phone size will be measured in P0, not
  guessed.
- **Blockly.** The shared Blockly page already has the web's compact mode
  (`editors/object_editor/blockly/blockly_workspace.html`, `?compact=1`). It is read once, when the page loads.
- **Test Game.** The desktop's Test Game is a pygame window, which has no on-screen buttons. The web editor
  shows its arrows when the page detects a touch screen (`web/src/play.js`, `export/HTML5/templates/engine.js`
  `_fitTouchLayout`).

## Decisions (accepted 2027-01-01)

- **D1 Native Qt, not the web editor in a browser view** (recommended).
  - The preview rearranges the desktop's own Web-style widgets, as the web editor rearranges its page. The
    student keeps editing the project they have open, with undo, saving and every desktop feature.
  - *Alternative considered:* open the real web editor (from `web/`, served locally) in a phone-sized
    QtWebEngine view. It would be exact, but it is a different program: the project would have to go there and
    back as a `.zip`, and what the student practises is not the desktop. It is still used for Test Game (D7).
- **D2 Offered only in Web style**, from ☰ → **Preview as** ▸ **Computer / Tablet / Phone / Phone
  sideways**.
  - Classic has no phone layout to copy, so it gets no menu item and stays untouched (the baseline test).
  - Switching preview needs no restart, unlike Web style itself. It only moves, hides and resizes widgets that
    already exist, as the web editor does when a phone rotates.
- **D3 Sizes from the web's own survey** (`tools/survey_web_mobile.py`): Tablet 768 x 1024, Phone 393 x 727,
  Phone sideways 727 x 393. Sizes are logical pixels, as in the browser.
  - The window is taken out of maximised, set to the device size and held there while the preview is on.
    **Computer** restores the previous size and position.
  - If the screen is too small (a tablet's 1024 px on a 1080 px screen with a taskbar), the height is cut to
    what fits, and the status bar says so.
- **D4 The web's rules, but only while a preview is on** (recommended).
  - Tablet → drawers. Phone and Phone sideways → the phone layout.
  - A preview always counts as a touch screen, so targets are big.
  - A Web-style window on a computer never changes with its size. The web reacts to any narrow window; the
    desktop keeps its 1000 x 700 minimum outside a preview, so nobody gets a surprise.
- **D5 Which web behaviours are copied.** Each one matches a unit of `WEB_MOBILE_LAYOUT_PLAN.md`:
  - touch sizes, 44 px buttons and tree rows (web U1);
  - the tree and properties as drawers, opened by toolbar buttons and closed by a click outside
    (`drawers.js`);
  - the one-row phone toolbar: tree, Test Game, Save Project, properties, ☰. New, Open, Export, Import and
    Tutorials move to the top of ☰, as the same actions, not copies (web U2);
  - the compact block editor (web U3) and the object's settings folded behind **Properties ▸** (web U4);
  - the lesson as a full sheet, with **Back to the editor** / **📖 Show the lesson** (web U5);
  - the status bar shown only when it has something to say in a sideways phone (web U8).
- **D6 The room, sprite, background, sound, font and script editors are not reshaped.**
  - The Web style plan left them as the desktop's (they are supersets of the web's), and a phone layout for
    them would be a second editor each.
  - In a preview they must only open, fit and scroll without errors. A one-line note in the preview says these
    editors look different on a phone. Copying the web's phone layout for them (web U6, U7) is a possible later
    plan.
- **D7 Test Game in a Phone preview runs the web's game** (recommended).
  - The project is built with the existing HTML5 export, the same single file the web editor makes (W11). It
    plays in a QtWebEngine view the size of the game area, with the on-screen buttons forced on. The engine
    needs a small switch for that (for example `?touch=1`), because it detects touch itself.
  - Computer and Tablet keep the normal pygame Test Game.
  - If QtWebEngine is missing, or the game uses something the HTML5 export can't run (say, offline Python
    without the cache), it falls back to pygame and the status bar explains why.
- **D8 Words.** The web's words are reused: **Properties ▸**, **Back to the editor**, **📖 Show the lesson**.
  - New strings: *Preview as*, *Computer*, *Tablet*, *Phone*, *Phone sideways*, the too-small-screen note and
    the D6 note.
  - They go in all 11 desktop languages, in the concrete class contexts (`PyGameMakerIDE` …), with French
    accents.
  - Where the web catalogues already have the word (the web survey names the devices), its translation is
    reused.
- **D9 Leaving a preview restores everything.** Every unit adds to one round-trip test: Computer → device →
  Computer gives back the same toolbar actions, menu, splitter sizes, visible panes, docks and window geometry.
  - Classic's baseline (`tests/test_classic_layout_baseline.py`) stays green.
  - A Web-style window that never enters a preview is unchanged (the U0–U5 tests).
- **D10 It is a picture of the layout, not a phone.** There is no real touch, no on-screen keyboard and none of
  iOS Safari's quirks. The web checklist's "On a phone" section stays the real proof, and the wiki says so.

## Units (one commit each, pushed; targeted tests locally, CI as the full gate)

- [x] **P0 Survey and guard.**
  - `tools/capture_web_look.py` gains `--device tablet|phone|phone-sideways`. It shows the desktop and the web
    editor side by side at the same size (Tutorial 2's project), so a person can compare them.
  - Record what breaks today when the minimum sizes are lifted: which widgets overflow, which editors refuse to
    shrink.
  - Add `tests/test_desktop_phone_preview.py` with the D9 round-trip guard, which at this point only passes
    through Computer.
  *Done 2027-01-01.* `tools/desktop_layout.py` holds `DEVICES`, `layout_snapshot` (geometry, minimum, menu bar,
  toolbar, ☰ menu, splitter, panes, docks, status bar, style sheet) and `measure` (where each main part sits, its
  minimum, whether the window's edge cuts it off). `capture_web_look.py --device` writes
  `compare_<device>_<step>.png`; the browser shot is scaled down to the device's logical width so both sides are
  at one scale.
  **Measured** with the window's own minimum lifted (Tutorial 2, Web style, offscreen). The contents still hold
  it far above every device:

  | | width | height |
  |---|---|---|
  | Project open (Welcome tab) | 1136 | 655 |
  | Object open | 1358 | 741 |
  | Room open (object still open) | 1358 | 766 |

  The parts' minimum widths:
  - the Welcome tab: 664 px;
  - the object editor: 886 px (the one-row settings of Web style U4 plus its toolbar);
  - the room editor: 342 px;
  - the asset panel: 200 px (set in code);
  - the Properties pane: 216–287 px, depending on what it shows.

  A `QTabWidget` is as wide as its widest page, so one open object holds the window at 1358 px whatever tab is
  shown. P1 cannot just lift the window's minimum: each preview must fold or hide these parts (P2–P6), or the
  window stays computer-sized. The desktop's Blockly view draws nothing offscreen, so its half of the object
  picture is blank; Blockly is compared on a real display.
  The tests prove the snapshot notices 13 kinds of change. Mutation-checked: 8 breaks of the helper, all
  caught once the test dock floats. Before that, a dock that took room was only noticed through the splitter
  sizes. One break is equivalent: an action's own visibility, which its button's visibility already shows.
- [x] **P1 The preview command and sizes (D2, D3, D4).**
  - The ☰ → Preview as submenu.
  - The window is held at the device size, and the minimum sizes are lifted only while a preview is on.
  - The touch-size stylesheet: 44 px targets, bigger tab close buttons.
  - The screen-too-small clamp.
  - Tests: each device size is reached; Computer restores the geometry; the Classic menus have no such item.
  *Done 2027-01-01.* `core/ide/_device_preview.py` (`DevicePreviewMixin`: `set_device_preview`, `device_preview`,
  `PREVIEW_SIZES`, `TOUCH_STYLE`).
  - **Change from D2:** the desktop has no View menu, and adding one to the menu bar would change Classic. So
    **Preview as** is the last entry of the ☰ menu itself, after a separator.
  - A preview holds the window with `setFixedSize`, adds `TOUCH_STYLE` to the window's style sheet, and
    un-maximises. Computer restores the style sheet, the minimum and maximum, the geometry, and maximised or
    full-screen.
  - `closeEvent` leaves a preview before saving the geometry and state.
  - Until P2–P6 fold the panes, the window's contents are cut off at the device's edge (the P0 numbers).
  - Six new strings in 11 languages, in `PyGameMakerIDE`: *Preview as*, the four devices and the
    screen-too-small note. "Computer" (de, it) and "Tablet" (de, it, pl, pt) are the same word, allowlisted.
  - Landmines:
    - offscreen's screen is 800 x 800, so the tests patch `_preview_screen_size`;
    - an earlier test can leave an offscreen window under its own 1000 px minimum, so width checks compare with
      the width before the preview;
    - `closeEvent` is also called on a stand-in window (`test_modified_editor_preservation`), so it reads
      `_preview_device` with `getattr`.
  - Mutation-checked: 9 breaks, all caught.
- [x] **P2 Tablet drawers.**
  - The tree and the Properties pane leave the splitter. They become panels that slide over the editor from the
    left and the right.
  - Two toolbar buttons open them, with the web's icons from `utils/web_icons.py`; a click outside or Escape
    closes them.
  - Tests: the editor gets the full width; both drawers open and close; an asset clicked in the drawer still
    opens (and closes the drawer, as on the web).
  *Done 2027-01-01.* Every preview device is under 1100 px, so every preview has the drawers.
  - The tree panel and the Properties stack leave the splitter for two `QFrame`s that are children of the
    window (250 / 300 px, laid over the splitter's rectangle and kept there by a filter on the splitter).
  - The buttons are two checkable actions with the web's icons, after a separator before the spacer.
    Their tooltips are *Assets* and *Properties*. Both existed in `PyGameMakerIDE` only as vanished entries,
    so they were revived in all 11 languages with the web editor's own words.
  - Computer puts both panels back at their indexes and restores sizes, collapsibility and visibility. The
    snapshot now records collapsibility too (a break there survived until it did).
  - **Also moved here from P3:** every preview hides the toolbar's title, as the web does on any touch
    screen. Without that the tablet's toolbar ran past 768 px and hid ☰. The tablet and the sideways phone
    now fit; the upright phone's toolbar is still cut off until P3.
  - **Crash found and fixed.** The first version closed a drawer on an outside press with an
    application-wide Python event filter. With a drawer preview on, opening a room after an object and
    grabbing the window segfaulted inside PySide (`getWrapperForQObject`, re-entered through
    `doSetProperty`). Now:
    - while a drawer is out, a see-through cover over the rest of the window takes the press;
    - Escape is a window shortcut, enabled only while a drawer is out.
    **Never install an application-wide event filter from Python here.**
  - Difference from the web: the press that puts a drawer away does nothing else. The one exception is a
    press on the other drawer's button, which opens that drawer.
  - Tests click whatever is on top at a point (`window.childAt`), because `QTest.mouseClick` alone
    delivers straight to the widget it is given.
  - The crash has a regression test that runs in a child process. It fails when the old filter is put back.
  - Mutation-checked: 15 breaks, all caught.
- [x] **P3 Phone toolbar (web U2).**
  - One row. The five actions move to the top of ☰ and come back, with their shortcuts still working.
  - The title is hidden.
  - Tests: the toolbar is one row at 393 and 320 px; every moved action fires from ☰; rotating (Phone ↔ Phone
    sideways) loses nothing.
  *Done 2027-01-01.* Phone and Phone sideways both get the phone toolbar; the web's `PHONE_QUERY` covers a
  phone either way up.
  - The row is tree, **Save Project**, **Test Game**, properties, then ☰. That is the order the web editor
    really shows on a phone (checked in the P0 pictures); D3's wording had Test before Save.
  - Every other action moves to the top of ☰, in the toolbar's order, followed by a separator: New, Open,
    Export, Import Sprite, Import Sound, Tutorials, Debug, the window mode, and any extension buttons. The web
    moves New, Open, Export, Import and Lessons, in the same order.
  - The toolbar's title, spacer and ☰ are `QWidgetAction`s that never leave. Every other action is put back
    in front of the widget action that followed it. (`widgetForAction` also returns a button for a plain
    action, so it cannot tell the two apart.)
  - The title was already hidden in P2. The row fits 393 px (about 273 px wide) and is 59 px tall, one row of
    44 px buttons. The web's 56 px target is for its own toolbar, so the test pins one row instead.
  - Measured at 393 and 727 x 393; 320 px is not a preview device.
  - A language change refills the toolbar and rebuilds the phone row. The tests pin the edition, because an
    earlier test file can leave Junior set (Junior shows Export as HTML5 instead).
  - Mutation-checked: 7 breaks, all caught.
- [x] **P4 Object editor (web U3, U4).** *Done 2027-01-01.*
  - A small `setCompact(on)` function in the shared Blockly page does what `?compact=1` does at load (class and
    starting zoom), so the desktop can switch it live without reloading the workspace. The web editor keeps its
    URL flag.
  - The settings row folds behind **Properties ▸**.
  - Tests: compact on in Phone and off in Computer; every setting still saves from the fold; the desktop's
    Blockly page without the call behaves as before (the existing offscreen Blockly tests).
  - *Done:* `ObjectEditor.set_preview_device(device)`, called by the preview for every open editor and for
    one opened later (when its tab is shown). **Any** device splits Web style's one settings row in two
    (`ObjectPropertiesPanel.set_wrapped`): measured, the one row needs 811 px and a tablet gives the editor
    754, so a tablet needed it too (now 466 px). A **phone** also folds the row behind a checkable
    **Properties ▸ / ▾** button in the Blocks / List bar's corner (closed to start with) and makes the blocks
    compact (`BlocklyWidget.set_compact`, sent again when the page loads). The editor then needs 200 px
    and gets 379 (phone) / 713 (sideways). Not done, on purpose: an icon-only editor toolbar. Its buttons
    have text with emoji and no icons, so the style changes nothing; the toolbar already folds what does
    not fit into its » menu. `layout_snapshot` records each editor's state, so every round trip checks it.
    "Properties" translated in the ObjectEditor context in 11 languages (the web editor's words).
    Mutation-checked, 11 of 11.
- [x] **P5 Lesson sheet (web U5).** *Done 2027-01-01.*
  - In a Phone preview the Tutorials dock covers the editor, with **Back to the editor**, and **📖 Show the
    lesson** appears in the status bar.
  - The same page stays open across the switch.
  - Tests: the sheet covers the editor and comes back on the same page; in Tablet and Computer the dock is
    unchanged.
  - *Done:* in a Phone preview (either way up) the tutorial panel moves from its dock into a sheet
    (`PreviewLessonSheet`) laid over the editor area. It does not cover the toolbar or the status bar.
    **Back to the editor** is at the sheet's top, and **📖 Show the lesson** is a button in the status bar.
    A lesson opened during the preview goes straight into the sheet (`show_tutorials` calls
    `_preview_lesson_shown`). A lesson docked when the preview starts moves in, and it goes back into its
    dock, on the same page, when the phone is left. The panel's Float button is hidden in the sheet (a
    phone has no second window). A lesson already floated in its own window is left alone. Showing the
    lesson puts an open drawer away. The web editor's words are reused (ja / zh are new). Mutation-checked,
    13 of 13.
- [x] **P6 Other editors fit (D6).** *Done 2027-01-01.* Open the room, sprite, background, sound, font and script editors at 320,
  393 and 727 x 393. Fix only what overflows or errors: minimum widths and scroll areas. Show the D6 note.
  - Tests: each editor opens, and its main area is on screen at every device size.
  - *Done:* measured in `maze_2` / `treasure`. On a phone Qt squeezed the room, sprite, background
    and font editors below their own minimum size: room fields crushed (min 342 x 711), the sprite tool
    column crushed (606 high), the background side panel cut in both directions (450 wide), font rows
    overlapping sideways (301 high). Sound and script fit. Fix: on a phone every tab page without a
    device layout of its own is put in a scroll area inside the same page (`widgets/preview_scroll.py`,
    which moves the page's layout into a scroll area and back). Editors stay in their tabs, so nothing
    that finds them there changes. The background editor then scrolls sideways; D6 asks only that it be
    usable. The **Welcome tab** (664 px) stacks its two columns and wraps its title on a phone
    (`WelcomeTab.set_preview_device`). One real overflow on every device: the sprite frame strip capped
    its height at a fixed 124 px, so the touch-sized buttons pushed its thumbnails 16 px under the
    status bar. The cap now follows the strip's own layout, never below 124, so the desktop is unchanged.
    The **D6 note** ("On a phone the web editor shows this editor differently.") shows in the status bar
    when one of those editors is shown in a Phone preview (11 languages). `layout_snapshot` records
    scrolled pages and the Welcome tab's columns, so the round trips check them. 320 px wide is left to
    P8's re-measure (no preview device is that narrow). Mutation-checked, 14 of 14.
- [x] **P7 Test Game on a phone (D7).** *Done 2027-01-01.*
  - An engine switch that forces the on-screen buttons. It stays off in every normal export, and a test proves
    the export is byte-identical without it.
  - Phone Test Game: the HTML5 export in a QtWebEngine view of the game area, and a Stop that closes it.
  - The fallback to pygame, with a reason in the status bar.
  - Tests: the game page shows its arrows; a tapped arrow moves the player in a small project; the fallback
    path.
  - *Done:* `engine.js` reads `?touch=1` beside its own touch detection (nothing is baked into an export:
    a test proves the phone game's page is byte-identical to a normal export). In a Phone preview Test
    Game builds that export into a temporary folder and plays it in a `QWebEngineView` laid over the
    editor area, under a **■ Stop** bar (the web editor's word). Stop, leaving the phone, or a second Test
    Game removes the page and its folder; turning the phone keeps the game. A Python game uses the
    offline Python copy when it is cached. Fallbacks to the computer's game, each with a status-bar
    reason: no QtWebEngine; Python not downloaded yet; the export failed. Verified: the forced layout
    fits the preview's game area in Chromium (379 x 555), and in the IDE's own web view a pressed →
    moves Tutorial 2's player. An offscreen web view paints white when grabbed (no GPU), so the pictures
    come from Chromium. Also fixed on the way: `test_html5_remaining_actions`'s Stop-if-no-keys test
    raced the game loop (failing about 1 run in 6 before this change); it now runs in one JavaScript
    turn. Mutation-checked, 13 of 13.
- [x] **P8 Sideways phone (web U8).** *Done 2027-01-01.* Re-measure 727 x 393 and 568 x 320. Show the status bar only when it has
  a message. Test: the blocks get at least 220 px of height at 727 x 393, as on the web.
  - *Done:* measured the blocks at 148 px at 727 x 393. Two changes, both as on the web. (1) Held
    sideways the status bar shows only while it has a message or the **📖 Show the lesson** button
    (`_sync_status_bar`, following the bar's `messageChanged`); upright and on a computer it is unchanged.
    (2) The object editor's toolbar joins the Blocks / List bar's row at its left, in a holder, because a
    tab widget lays a corner widget out at its size hint and a toolbar's hint ignores its maximum width.
    It is fitted to the room the tabs leave, on the tab widget's own resize; the rest goes into its »
    menu. Result: blocks 230 px at 727 x 393, and 157 px at 568 x 320 (an iPhone SE sideways, above the
    web's 144 px floor), with every tab visible. Turning upright puts the toolbar back in its own row.
    `layout_snapshot` records where the toolbar is. Found on the way: two HTML5 exports differ by their
    gzip timestamp (seconds), so the P7 byte-identical test now compares the pages with each payload
    unzipped. Mutation-checked, 12 of 12.
- [x] **P9 Docs.** *Done 2027-01-01, not published.*
  - The Web Editor wiki page's "Web style on the desktop" section gains a short "Preview as a phone" paragraph,
    in the nine wiki languages.
  - A CHANGELOG entry.
  - `docs/RELEASE_QA_CHECKLIST.md`: compare the preview with a real phone once.
  - Publishing the wiki needs the owner's approval, as always.
  - *Done:* a "Previewing a phone or tablet" paragraph after the Web-style picture of `wiki/Web-Editor*.md`,
    in all nine wiki languages. It quotes each language's own menu words, and a test checks them against the
    compiled translations. CHANGELOG (Added, plus the frame-strip fix under Fixed). `RELEASE_QA_CHECKLIST.md`
    §12b lists what a person should look at, including the one comparison beside a real phone. Nothing has
    been pushed to the live wiki.
- [ ] **P10 Classroom check (a person).** A teacher shows the Phone preview on the projector; a student does web
  lesson 2 in the preview, then on a real phone. Note what differed.

## Risks and limits

- **Busy code, live moves.** The toolbar, splitter and docks are rebuilt or moved while the IDE runs. This is
  the 2026-11 startup crash's territory (a deleted toolbar that Qt's saved state still pointed at). Move
  widgets; never delete and recreate the main toolbar. Run the real-display language-change test with a preview
  on.
- **Saved window state.** A preview's size and its hidden panes must never be saved as the window's normal
  state. Leave the preview before `saveState` / `saveGeometry`, or don't save while one is on. Reopening the
  IDE always starts in Computer.
- **Screens and window managers.** A 1024 px tablet preview won't fit every screen (D3's clamp). A tiling
  window manager may ignore a fixed size. High-DPI screens are fine, because sizes are logical pixels.
- **The shared Blockly page** runs in both the desktop and the web. `setCompact` is additive, and the web keeps
  its URL flag; a test pins both.
- **Test Game through HTML5** can differ from pygame in the places listed in `TODO.md` (Export). In a Phone
  preview, that is what a real phone would show, which is the point; the status bar says which engine runs.
- **Scope.** It is a layout preview. D6 leaves five editors unshaped, and D10 is not a phone. The web's phone
  layout for the room and drawing editors would be its own plan.
- **Translations.** About seven new strings in 11 languages; no native speaker will have read them.

## Not in scope

- A phone layout for the room, sprite, background, sound, font and script editors (D6).
- A preview in Classic (D2).
- Reacting to the window's size outside a preview (D4).
- Emulating real touch input, the on-screen keyboard or a browser's quirks (D10).
