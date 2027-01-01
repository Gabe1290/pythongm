# A "Web style" for the desktop IDE

Written 2027-01-01. Resume state: the checkboxes below. Related: `docs/WEB_DESKTOP_LOOK_PLAN.md` (the
opposite direction: the web editor laid out like the desktop, done 2026-12-16), `docs/WEB_IDE_LITE_PLAN.md`
(the web editor), `docs/KID_UI_SIMPLIFICATION_PLAN.md` (the Junior edition, which already reshapes the
desktop through `config/editions.py` flags).

## Why

Students may use both the web editor and the desktop app, sometimes in the same week. The web editor was
built to look like the desktop in December, but the desktop still differs in the places a student touches
first. The aim is an option in Preferences that makes the desktop look and behave like the web editor. Then
the same lesson, and the same habits, work in both. With the option off, the desktop stays exactly as it is
today, so existing handouts, wiki screenshots and teachers' habits stay valid.

## Where the two differ today

Compared on 2027-01-01 with `tools/capture_web_look.py` (Tutorial 2's *Catch the Star*, 1500 x 900, English,
Default theme):

| | Desktop (Classic) | Web editor |
|---|---|---|
| Top | Menu bar (File, Edit, Assets, Build, Tools, Help) + 16 px icons: New, Open, Save, Test, Debug, Validate, Import Sprite, Import Sound, Tabbed | No menu bar. Bigger icons: New, Open, Save, Test, Check, Export, Tutorials; a **☰** menu at the right |
| Asset tree | Categories in a serif bold font, no counts; create / rename / delete only by right-click; double-click opens | **+** beside each category, counts ("Objects (4)"), one click opens; right-click still works |
| Properties pane | Name / Type / Status; no buttons; hidden while an object is open (the object editor has its own properties box) | Asset Information with **Rename** and **Delete**; stays visible |
| Opening an object | The events list on the left, the **Event List** tab on the right; Blockly is the second tab, beside the events list | Straight on **Blocks**, full width, with a **Blocks / List** switch; Sprite / Parent / Visible / Solid in one row above |
| Look | Qt Fusion widgets, about 12 px type, square buttons | About 15 px type, more padding, rounded buttons and tabs, bold category names |
| Room editor | Richer (object palette, instance properties, tiles, cut/copy/paste) | A subset of the same |
| Welcome tab | Richer (recent projects, examples, guides) | New Project, Open Project, Tutorials |

The room, sprite, background and sound editors and the Welcome tab are *supersets* of the web's. A student who
learned the web version already recognises them, so they are not in scope.

## Decisions (accepted 2027-01-01)

- **D1 One setting, separate from the theme.** Preferences → Appearance gets **Layout: Classic / Web style**,
  saved as `appearance.layout_style` (`"classic"` / `"web"`). It combines with every theme (Default, Dark,
  Light, Junior) and every edition. The edition decides *what* is shown (Junior still hides scripts,
  export…), and the layout decides *how* it is shown.
- **D2 Default: Classic everywhere** (recommended). Nothing changes for anyone until a teacher switches it
  on. Once it has been used in a class, reconsider making Web style the Junior edition's default (like
  `default_theme: "junior"`).
- **D3 Applies after a restart** (recommended), like the edition. Rebuilding the menu bar, toolbar and tree
  live is where the 1.6.3 startup crash came from (a toolbar deleted while Qt still pointed at it). Preferences
  says "takes effect the next time PyGameMaker starts", in every language.
- **D4 Nothing disappears.** The ☰ menu holds the six menu-bar menus as submenus (☰ → File → New
  Project…), with the same actions, shortcuts and edition curation. So every desktop feature, and every
  written "File → …" step, is still reachable, one click deeper. Keyboard shortcuts keep working, because the
  actions stay on the window. The Alt+letter menu mnemonics are lost, which is a known cost.
- **D5 The web's icons, drawn from the same source.** The toolbar icons come from `web/src/icons.js`'s SVGs,
  rendered with QtSvg, so they are identical and cannot drift. The order is the web's (New, Open, Save |
  Test, Check | Export | Tutorials). Desktop-only buttons (Debug, Import Sprite/Sound, Tabbed) follow after a
  separator, unless the edition hides them.
- **D6 Colours stay the theme's.** The web themes were built from the desktop's colours
  (`docs/web_look/colors.json`), so they already match. Web style changes shape only: type size, padding,
  corner radius, the tree's category font, tab and button look. It is one extra stylesheet layered on
  `ThemeManager`'s, and Classic's stylesheet stays byte-identical.
- **D7 One click opens** an asset in Web style, as on the web. Double-click still works. The Properties pane
  shows the asset after the click, as it does now.
- **D8 The object editor opens on Blocks.** In Web style its tabs read **Blocks** and **List**, the web
  catalogue's own words, in that order, with Code Editor third where the edition shows it. It opens on Blocks.
  While Blocks is active, the events list on the left folds away, so the blocks get the full width as on the
  web (the blocks already show every event). The Sprite / Parent / Depth / Visible / Solid / Persistent
  settings sit in one row above the tabs.
- **D9 Rename and Delete buttons** in the Properties pane's Asset Information, as on the web, calling the
  tree's existing rename and delete (with their existing checks and Trash). The pane stays visible while an
  object is open.
- **D10 Tests prove Classic unchanged.** Every unit asserts that Classic's menu bar, toolbar actions, tab
  order and stylesheet are exactly what they were before the plan (recorded in U0).

## Units (one commit each, pushed; targeted tests locally, CI as the full gate)

- [x] **U0 Baseline and setting.** Record Classic's menu/toolbar action lists, object-editor tab order and
  generated stylesheets per theme into a test fixture (the D10 baseline). Add `appearance.layout_style`
  (default `"classic"`, unknown values read as classic) and the Preferences combo with its restart note,
  translated into all eleven languages. Teach `tools/capture_web_look.py` a `--layout web` option for
  side-by-side pictures. Tests: default and saved value (HOME pointed at a temp folder, never the real
  config), the Classic baseline.
  *Done 2027-01-01 (decisions D1–D10 accepted as proposed):* `utils/config.py` `LAYOUT_STYLES` /
  `normalize_layout_style`, `appearance.layout_style`; Preferences → Appearance → **Layout** (Classic / Web
  style, with a restart note in its tooltip), in the eleven catalogues; `tests/test_classic_layout_baseline.py`
  compares the Classic menus, toolbar, object-editor tabs (beginner + junior, English) and every theme's
  stylesheet with `tests/data/classic_layout_baseline.json` (re-record with `--record`, only for a deliberate
  Classic change); `capture_web_look.py --desktop --layout web` writes `desktop-web_<theme>_*.png`. The
  setting does nothing visible yet: U1 is the first unit that reads it.
- [x] **U1 The look (D6).** A Web-style stylesheet over each theme (including Junior): type size, padding,
  rounded buttons and tabs, bold sans-serif tree categories. Tests: present only in Web style; Classic
  byte-identical; every theme gets it. Pictures compared with the web's by eye.
  *Done 2027-01-01.* `utils/web_style.py` (colours copied from `web/index.html`'s CSS variables; Junior's
  from its own theme) is appended by `ThemeManager.apply_theme` only when `startup_layout_style()` (read once
  per run) is `web`; the type is 11 pt unless the user or the edition set a size; tree categories use the app
  font in bold. Combo boxes are left to Qt (explicit styling lost their arrow). The object editor's
  Sprite/Parent boxes may shrink to 100 px in Web style (the larger type overflowed the row); U4's layout
  gives that row the full width. `tests/test_web_style_look.py`.
- [x] **U2 Toolbar and ☰ (D4, D5).** Hide the menu bar; the web's icons and order; a ☰ button at the right
  whose menu holds the six menus. The Tutorials button toggles the existing Tutorials dock. Language changes
  refill the toolbar in place (never delete it; see `tests/test_language_change_keeps_toolbar.py`). Tests: ☰
  holds exactly the classic menus' actions, with edition-hidden ones still hidden; shortcuts fire; a language
  change keeps one toolbar.
  *Done 2027-01-01.* `MenuBuilderMixin._fill_web_style_toolbar`: the order is the web editor's real one
  (New, Open, Save | Test Game, Export Game | Import | Tutorials), not the one D5 listed; Import Sprite takes
  the web's Import icon, with Import Sound beside it. Debug Game, Tabbed and extension buttons follow, then the
  ☰ at the right. Tutorials opens the existing Tutorials window (there is no dock, as the entry above assumed).
  The icons are copied from `web/src/icons.js` into `utils/web_icons.py` by `tools/gen_web_icons.py`, because the
  packaged IDE has no web folder; a test fails if the copy drifts. The menu bar's shortcut actions are added to
  the window, because a hidden menu bar's shortcuts do not fire. A language change takes the old ones off again.
  One new string, "Menu", in 11 languages. `tests/test_web_style_toolbar.py`; the real-display crash test now
  also runs in Web style (it needs libxcb-cursor0; on this box it was run under Wayland and survived).
- [x] **U3 Asset tree and Properties pane (D7, D9).** A **+** on each category (the existing Create New…
  path, with `validate_asset_name`), counts after each category, one-click open; **Rename** / **Delete** in
  Asset Information, the pane kept visible for objects. Tests: + creates, counts follow adds and deletes,
  one click opens once (not twice with a double-click), the buttons call the same code as the right-click menu.
  *Done 2027-01-01.* The tree's + buttons sit in a second, narrow column (`setItemWidget`) and call
  `trigger_create_for_category`, the right-click menu's path (the IDE's `create_asset` checks the name). Counts
  follow the tree model's row signals. A plain click opens the asset and the double click that follows does
  nothing more; Ctrl/Shift-clicks still only select. The pane's Rename / Delete emit the shown asset, and the IDE
  calls `AssetTreeWidget.rename_asset_named` / `delete_asset_named`, i.e. `operations.rename_asset` /
  `delete_asset` on the tree item. With an object open the pane stays and shows the object read-only. U4 then moved
  the object editor's settings row above its tabs, which removed the overlap it had beside the pane. Two new strings (Rename, Delete) in 11 languages. `tests/test_web_style_tree.py`.
- [x] **U4 Object editor (D8).** Blocks / List tab names and order, open on Blocks, the events list folded
  while Blocks is active, the settings row above. Junior keeps only Blocks, as today. Tests: tab order and
  names per layout and edition; Blockly still initialises (the lazy-init trap noted in
  `object_editor_main.py`); switching to List brings the events list back; a save round-trips.
  *Done 2027-01-01.* In Web style the tabs are moved after they are built (Blocks to the front), the indices
  re-read, and Blocks is made current with the lazy Blockly creation started on a zero timer, as the junior
  edition already did. `_apply_splitter_for_tab` hides the events list while Blocks is current. The settings box
  is added to the editor above the splitter, with the check boxes on the Sprite / Parent / Depth row, and keeps
  its own height. Tab names are the web catalogue's `tabBlocks` / `tabList` in each language (Japanese and
  Chinese, which the web editor lacks: ブロック / リスト, 积木 / 列表). `tests/test_web_style_object_editor.py`.
- [x] **U5 Lessons and docs.** Tutorial 1 (in-app, all lesson languages) gains one line: in Web style,
  "File → …" is found under ☰. The wiki gets a "Web style" section (nine languages) with pictures from
  `capture_web_look.py --layout web`, plus the CHANGELOG. The web editor's lessons should then read correctly in
  the desktop's Web style; check each of lessons 1–4 against it and list any step that does not.
  *Done 2027-01-01.* Tutorial 1's interface page has the note in all 12 lesson languages
  (`id="web-style-menus"`); the wiki's Web Editor page has a "Web style on the desktop" section with
  `wiki/images/desktop-web-style.png` in its nine languages; CHANGELOG under Unreleased. Web lessons 1–4 (English)
  checked word by word against the desktop's Web style. These steps do **not** read correctly there:
  - **Import pictures or sounds**: the desktop has **Import Sprite…** and **Import Sound…** in that place.
  - **Add this lesson's pictures**: a button of the web editor's lesson panel; the desktop has none.
  - **Draw a new sprite**: on the desktop, the **+** on Sprites makes a blank sprite and opens it.
  - **Export as HTML5…**: the desktop toolbar shows **Export Game…** (beginner); Export as HTML5… is under ☰ → File.
  - **Stop**: the desktop runs the game in its own window; closing it stops the game.
  - **Language** and **Theme** in ☰: on the desktop, ☰ → Tools → Language, and the theme is in Preferences.
  - **Tutorials** opens the desktop's own lessons, not the web lessons.
  - Origin **Top left**: the desktop's preset is named **Top-Left**.
  - **Erase** in the room editor: the desktop has no Erase mode; the right click the lesson also offers works.
  Everything else (Save / Open / New Project, Test Game, Rename, Delete, Blocks, List, Visible, Solid, Parent, Grid,
  Undo, Pencil, Fill, Welcome) matches. Closing these gaps is new work, not part of this plan.
- [ ] **U6 Classroom check (a person).** A teacher switches it on, a student does web lesson 2 in the desktop,
  and then in the browser. Add the items to `docs/RELEASE_QA_CHECKLIST.md`.

## Risks

- **Busy code.** `core/ide/_menu_builder.py`, the asset tree and `object_editor_main.py` are covered by many
  tests, and some look for `menuBar()` actions. The D10 baseline should catch any Classic regression.
- **Two layouts to keep working.** From U2 on, a new menu action appears in both, because the ☰ menu is built
  from the same menus. A new object-editor tab or tree feature needs a thought about Web style; a test that
  builds the IDE in both layouts (U0) keeps this visible.
- **Blockly in a wider frame.** Folding the events list resizes the QtWebEngine view; Blockly must redraw
  (`Blockly.svgResize`) or it keeps its old width.
- **Translations.** About ten new strings (Layout, Classic, Web style, the restart note, Rename, Delete, the
  ☰ tooltip), in eleven languages; no native speaker will have read them.
- **Not pixel-identical.** Qt and the browser never draw the same pixels; "looks like" is judged by eye from
  the pictures, as in WEB_DESKTOP_LOOK_PLAN.

## Not in scope

- The room, sprite, background, sound, font and script editors and the Welcome tab (the desktop's are
  supersets of the web's).
- Making the web editor look more like the desktop's Classic layout.
- A live switch without restarting (D3).
