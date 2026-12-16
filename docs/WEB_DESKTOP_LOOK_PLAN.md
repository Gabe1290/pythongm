# A desktop-like look for the web editor

Written 2026-12-15. Resume state: the checkboxes below. Related: `docs/WEB_IDE_LITE_PLAN.md` (the web
editor), `docs/WEB_LESSONS_PLAN.md` (its lessons; L3–L6 wait for this plan, see D8).

## Why

A student who starts in the web editor and moves to the desktop app (or back) should recognise
everything at once: where the assets are, where an editor opens, where its settings are, which button
plays the game. Today the two look unrelated:

| | Desktop (`core/ide_window.py`, `core/ide/_menu_builder.py`) | Web (`web/index.html`, `web/src/app.js`) |
|---|---|---|
| Layout | 3 panes in a splitter, 250 / 800 / 300 px: asset tree, editor tabs, properties | one centred column |
| Top | menu bar + toolbar: New, Open, Save · Test, Debug, Export · Import Sprite, Import Sound | a row of text buttons |
| Assets | a tree (Sprites, Sounds, Objects, Rooms…) with a filter box; right-click to create, rename, delete; double-click to open | flat lists with New / Edit / Rename / Delete buttons |
| Editors | tabs, a Welcome tab first | one editor at a time, above the lists |
| Settings | the properties panel on the right (`EnhancedPropertiesPanel`) | a row above the blocks / the room |
| Lessons | a Tutorials dock on the right | a side panel on the right (already close) |
| Themes | default, dark, light (`utils/theme_manager.py`) | one light look |
| Bottom | a status bar | status lines in the column |

The browser cannot run Qt, so the look is rebuilt with HTML and CSS. The block editor is already the same
Blockly in both.

## Decisions (proposed; confirm before D1)

- **D1 Same layout, same names.** Toolbar on top; asset tree left, editor in the centre, properties right;
  status bar at the bottom; the Lessons panel docks on the far right, as the desktop's Tutorials dock does.
  Labels are the desktop's (*Test Game*, *Import Sprite*…) where the web does the same thing; their
  translations are taken from the desktop's `.ts` files, as W10 did.
- **D2 Visible actions, right-click as a shortcut.** A browser's right-click is its own menu, and touch
  screens and many Chromebooks have none. So: a **+** on each tree category creates an asset; selecting a
  tree row shows *Rename* and *Delete* at the top of the properties pane; right-click (and a long press)
  opens the same three as a menu. A single click opens the editor (the desktop's double-click also works).
- **D3 No menu bar.** The toolbar carries everything the web can do; the few desktop menu items with a web
  equivalent that is not on the toolbar (language, theme, the autosave notice) go in one small
  ☰ menu at the toolbar's right. Juniors and beginners are the web editor's audience.
- **D4 Tabs, one live editor.** The centre shows a tab per opened asset plus a **Welcome** tab (New project,
  Open, the samples, the lessons — what the desktop's Welcome tab offers). Only the active tab's editor is
  built; switching tabs rebuilds it from the project, which is always up to date (the editors write through
  to it as they change). No second Blockly frame in memory.
- **D5 Icons drawn as inline SVG**, shaped like the desktop's (its icons are Qt's standard ones plus a
  painted floppy disk and green play button, so there are no files to copy). One `web/src/icons.js`.
- **D6 Themes.** Default, light and dark, with the desktop theme manager's colours as CSS variables;
  the choice is kept in the browser; the default follows the system's light/dark setting.
- **D7 Small screens.** Under ~1100 px wide the properties pane folds into a drawer and the tree into a
  slide-out, so a tablet in portrait still works (the risk table of WEB_IDE_LITE already names tablets).
- **D8 Lessons follow the look.** Lessons 1–2 (EN + FR) were written for today's layout; they are rewritten
  in D7 below, and WEB_LESSONS_PLAN's L3–L6 wait, so that lessons 3–4 are written once, for the final look.
- **D9 Keep the test hooks.** Element ids and `data-kind` attributes the tests use stay where possible
  (`#assets section[data-kind=objects]` becomes the tree category with the same attribute); what must
  change is changed once, in shared helpers.

## Units (one commit each, pushed; full web tests + browser tests on a dev box after each)

- [x] **U0 Reference pictures.** Grab the desktop window offscreen (`QWidget.grab()`, default/light/dark,
  project open, an object editor open) and the web editor as it is, into `docs/web_look/` (small PNGs), plus
  the colour tokens read from `utils/theme_manager.py`. Every later unit is compared against these.
  *Done 2026-12-15:* `tools/capture_web_look.py` → 16 pictures + `colors.json` (default = Fusion's
  palette, read live; light/dark = `utils/themes.json`), guarded by `tests/test_web_look_references.py`.
  The desktop's Blockly tab is not captured (QtWebEngine offscreen). Desktop facts seen: the object editor
  puts Sprite / Parent / Visible / Persistent / Stay destroyed / Solid at the top of its own tab (not in the
  right-hand pane); the room editor shows Width / Height / Background Color in the right-hand pane.
- [x] **U1 Shell.** CSS grid: toolbar · tree | centre | properties · status bar; panes resizable by drag
  (sizes kept in the browser); existing elements moved into place with no behaviour change. Test helpers
  updated (D9).
  *Done 2026-12-15:* `web/index.html` is a flex frame — `header#toolbar` / `nav#treePane` | `main#centre` |
  `aside#properties` (empty and hidden until U4) | `aside#tutorial` / `footer#statusbar` (status, unsaved,
  autosave, project summary). `web/src/panes.js`: splitters (drag, ←/→, Home = default; 160 px to half the
  window; kept under `pygm-web-panes`); a splitter hides with its hidden pane. Every element id kept, so no
  existing test needed a change. One new word, `resizePane`, in all ten languages. Below 62rem the panes
  stack (U6 replaces this). Guard: `tests/test_web_panes.py`.
- [x] **U2 Toolbar.** The desktop's order and grouping, SVG icons (D5), tooltips, ▶ / ■ in one place,
  the ☰ menu (D3). Keyboard: Ctrl+S save .zip, F5 play (the browser's own F5 is reload — only when focus is
  in the editor, and a test proves the page does not reload).
  *Done 2026-12-15:* icon buttons (`web/src/icons.js`), grouped New / Open / Save | ▶ ■ / Export | Import |
  Lessons, then ☰ at the right (language + the autosave notice; Escape or a click elsewhere closes it).
  Each button keeps its old text as a screen-reader name and tooltip, so the lessons' words and the tests'
  role names still match. **The desktop's names (*Test Game*…, D1) are NOT applied yet**: changing the
  catalogue words would break lessons 1–2 now, so the rename moves to U7 with their rewrite. ▶ hides while
  ■ shows. Ctrl+S saves the zip from anywhere (also inside the blocks frame); F5 tests the game only from
  inside an editor. Ctrl+N / Ctrl+O are not offered (browsers keep them). One new word, `menu`, in ten
  languages. Guard: `tests/test_web_toolbar.py` (three mutations of the shortcuts each caught).
- [x] **U3 Asset tree.** Collapsible categories with counts, sprite thumbnails, the filter box, **+** per
  category, selection, single-click open, right-click / long-press menu (D2), arrow-key navigation,
  `role="tree"` for screen readers. Drop-a-file onto the page still works.
  *Done 2026-12-16:* `web/src/asset_tree.js`. The desktop's order (Sprites, Sounds, Backgrounds, Objects,
  Rooms; empty ones shown too), counts, folding (kept while the tree redraws), the filter box
  (`#assetFilter`), 16 px pictures (a sprite's thumbnail or picture; an object shows its sprite's). **+** on
  Objects / Rooms asks for a name; on Sprites / Sounds it opens the import file picker (Backgrounds has none:
  an imported picture becomes a sprite). A single click selects and opens; the selected row is highlighted.
  Right-click, a long press, Shift+F10 or the menu key open Edit / Rename / Delete; keys: ↑ ↓ Home End,
  ← → fold / unfold / go to the category, Enter, F2 rename, Delete, + on a category. Tree roles and one tab
  stop. Rename / Delete are only in that menu until U4 adds them to the properties pane. Tests and tools that
  clicked a row's Edit / Rename / Delete buttons now click the row or use the menu (`tools/capture_web_look.py`,
  `tools/dump_web_toolbox.py` too). New words `filterAssets`, `assetTree` (taken from the desktop's `.ts`).
  Guard: `tests/test_web_asset_tree.py` (four mutations each caught). Lessons 1–2 still say "Edit" next to a
  row: U7.
- [x] **U4 Properties pane.** The selected asset's settings: object (Sprite, Visible, Solid, Persistent; the
  Parent of WEB_LESSONS_PLAN L4 lands here), room (Width, Height, Grid, Snap, Background), sprite (frames,
  speed, origin). *Rename* / *Delete* at its top. Removed from above the blocks / the room.
  *Done 2026-12-16, following the desktop more closely than the line above:* the pane has the desktop's three
  groups — Asset Information (Name, Type, then Rename / Delete), Properties, Preview (hidden when there is no
  picture). For a selected asset the Properties are **read-only**, as on the desktop (`EnhancedPropertiesPanel.
  show_asset_properties`): room Width / Height / Background / Instances; sprite Width / Height / Frames /
  Origin X / Y / Speed / File; background Width / Height / File; object Sprite / Visible / Solid / Persistent
  (/ Parent); sound File. **Editable** only while a room is open: the room editor puts its Width / Height /
  Background Color into the pane (option `fields` of `openRoomEditor`), still through its undo history.
  Kept where the desktop keeps them: the object's Sprite / Visible / Solid / Persistent at the top of its
  tab (U0), Grid / Snap with the room editor, frames / speed / origin in the sprite editor. Opening an editor
  selects its asset in the tree. 24 words (`pane…`), all from the desktop's `.ts` files. Fixed on the way:
  the general `.row` style overrode `hidden`. Guard: `tests/test_web_properties.py` (three mutations caught).
- [x] **U5 Tabs + Welcome.** Tab strip (D4), close buttons, unsaved dot, the Welcome tab; the lesson panel's
  "open this" links still work.
  *Done 2026-12-16:* `#tabs` (tablist) at the top of the centre: Welcome first (not closable), then one tab per
  opened object / room / sprite. Only the active tab has a live editor; switching reopens it from the project
  (an object remembers Blocks / List). A red dot marks a tab whose asset changed since the last save (cleared by
  Save). The active tab's × carries the old `#closeEditor` id (D9); middle click and Delete close a tab; ←/→,
  Home / End move between tabs, Enter opens. Closing the active tab opens its neighbour, the last one leaves
  Welcome. Rename keeps the tab (the open one reopens under its new name); Delete removes it; another project
  starts with Welcome only. The Welcome tab offers New project, Open, Lessons, the drop hint and the browser
  note. **Not in it:** the samples — `data/samples.json` lists them but their zips are not shipped to the web
  yet (a separate step, WEB_IDE_LITE). The lesson panel has no "open this" links, so nothing to keep there.
  Object / room titles moved onto the tab (`#editorTitle` stays for screen readers). One new word, `welcome`
  (the desktop's). Guard: `tests/test_web_tabs.py` (four mutations caught).
- [x] **U6 Themes + small screens.** D6 and D7; Blockly's own theme follows (it is dark today in every
  theme — match the desktop's choice per theme).
  **Done.** Every colour of `index.html` is a CSS variable; `<html data-theme>` picks Default (Qt's Fusion
  palette), Light or Dark (`utils/themes.json`), all from `docs/web_look/colors.json`. `web/src/theme.js`
  keeps the choice (☰ menu → Theme, localStorage `pygm-web-theme`); with none kept the system's dark setting
  picks Dark, otherwise Default, and a later system change is followed. A tiny inline script in `<head>`
  applies the same rule before the first paint (no flash; a test pins it to `theme.js`). One deviation:
  themes.json puts white text on Light's pale blue selection, which cannot be read, so Light selects with dark
  text. **Blockly stays dark in every theme** — that is the desktop's choice (it only has `pygamemaker_dark`,
  whatever the IDE theme), so nothing changed there. Small screens: under 1100 px the tree and the properties
  pane slide in over the editor (`web/src/drawers.js`, `body[data-drawer]`), from two toolbar buttons shown
  only there (words `assetTree` / `paneTitle`); one at a time; Escape (focus back on the button), a click
  outside, a second press, opening an asset from the tree, or a wide window closes it; the tree's context
  menu counts as inside. The lesson pane stays in the row, at most 45 % wide; splitters are hidden; the old
  62rem stacking rule is gone. Four new words (`theme`, `theme_default/light/dark`) in all ten languages (the
  desktop has only "Theme:" translated; its theme names are not). Guard: `tests/test_web_themes.py` (six
  mutations caught).
- [x] **U7 Lessons 1–2 again (EN + FR).** Rewrite for the new places; `tests/test_web_lesson_follow.py`
  helpers moved to the new layout; then WEB_LESSONS_PLAN resumes at L3.
  **Done.** The toolbar now carries the desktop's names (D1), taken from its `.ts` files: *New Project*,
  *Open Project*, *Save Project*, *Test Game*, *Export as HTML5…* (the desktop Junior's one-click export,
  which is what the web export makes) and *Tutorials* for the lesson panel; *Stop* lost its ■ (the icon
  shows it) and *Import pictures or sounds* stays (the desktop has two separate imports). Ukrainian keeps the
  web's *проєкт* spelling rather than the desktop's older *проект*. The browser note and the "written for the
  desktop" note were rewritten to match (all ten languages). Lessons 1–2 (EN + FR): the + beside a category
  makes an object, a click on a name in the list on the left opens it, *Rename* is in the Properties pane,
  the × on a tab closes it, room size and background colour are in the Properties pane; page 2 of lesson 1
  now walks through toolbar (icons and what each looks like), ☰ menu (language, theme), list, tabs and
  Properties. Lesson-follow helpers rename through the Properties pane, as the lessons say. The wiki
  `Web-Editor` page and `docs/WEB_HOSTING.md` got the new button words only (their rewrite is U8). Guard:
  `test_lessons_follow_the_desktop_layout` in `tests/test_web_lessons.py` (no *Edit* / *New* row buttons,
  every toolbar word on the interface page); three mutations caught.
- [x] **U8 Wrap-up.** All ten interface catalogues complete (`tests/test_web_i18n.py`); wiki `Web-Editor`
  page (EN + FR) describes the new look; `PROJECT_STATUS.md`, CLAUDE.md. Publishing (Pages workflow,
  wiki push) only with the owner's go-ahead.
  **Done 2026-12-16.** Catalogues: all ten have the same 184 keys; the words equal to English are real
  cognates (*Sprite*, *Menu*, *Visible*…), checked one by one. Wiki `Web-Editor` (EN + FR): a new *The
  layout* section (toolbar, list, tabs, Properties, Tutorials, status bar, resizing, small screens), the
  table rewritten for clicks instead of *Edit* buttons, a *Theme* row; `tests/test_wiki_web_editor_page.py`
  now also requires the menu, language, theme, Properties, Welcome, Rename and Delete words (a wrong theme
  word caught). **Nothing published**: the site and the wiki keep the old layout until the owner approves.
  No native speaker has read the eight non-French catalogues' new words.

## Checks

- Side-by-side screenshots with U0's after each unit (a person looks; no pixel test — the two toolkits
  never draw the same pixels).
- Existing guards stay green: every button word the lessons name exists in the catalogues
  (`tests/test_web_lessons.py`), the W12 round-trip, the lesson follow-through, Play / Export.
- New: the tree, menu and tabs are usable with the keyboard alone, and at 1500, 1024 and 768 px wide.

## Risks

- **Test churn.** Many browser tests find buttons by today's layout. D9 limits it; budget for it in U1–U4.
- **Blockly in a resizable pane.** The block frame must be told to resize when a pane is dragged or a tab
  changes (Blockly's `svgResize`), or it draws at the old size.
- **The room canvas** scrolls inside its pane; placing by click must still use room coordinates.
- **Translations.** New words (Properties, Welcome, Filter, the ☰ menu items) need all ten languages; the
  desktop's own translations cover most of them.
- **Lessons 1–2 rewritten twice** if U7 is skipped — don't publish U1–U6 without U7.

## Not in scope

A menu bar copied item for item; drawing editors that the web does not have (sprite pixel editor,
background editor — WEB_IDE_LITE "Later stages"); changing the desktop app's look.
