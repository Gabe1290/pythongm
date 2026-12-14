# PyGameMaker Web (Lite) — a browser-only editor — plan

Written 2026-12-14. **Status: PROPOSAL, scope settled 2026-12-14** (owner answered O1–O6, see
"Decisions taken"). Nothing is built yet; the next step is spike W0. Work it unit by unit, one commit
each; the checkboxes are the resume state.

## Goal

A simplified PyGameMaker that runs 100% in a browser, from a static web page (no server, no
install, works on a school Chromebook): open a bundled sample or a project `.zip`, edit objects,
events and rooms, import sprites and sounds, press **Play**, and save the project back as a `.zip`
that **the desktop IDE opens unchanged** (and the reverse).

Target audience: the **junior and beginner editions** and tutorials 1–4 (+ 15/16). Not a
replacement for the desktop IDE.

## What already exists (verified 2026-12-14, not assumed)

| Fact | Where |
|---|---|
| The HTML5 export plays real projects in a browser: the whole project is embedded as `gameData` JSON and one interpreter (`engine.js`, ~5.8k lines) runs it. | `export/HTML5/templates/engine.js`, `game_template.html` (`decompressData({game_data})`) |
| `execute_code` actions run in Pyodide, loaded on demand only when a project uses them. | `engine.js` "Python bridge (Pyodide)", `export/HTML5/pyodide_bundle.py` |
| Blockly is already a web page, with its own generators, i18n and block definitions. But it talks to Python through **QWebChannel** (`pyBridge`) — that bridge is what a browser version must replace. | `editors/object_editor/blockly/blockly_workspace.html` (l.163), `blockly_blocks.js`, `blockly_generators.js`, `blockly_i18n.js`; `window.blocklyApi` (l.4063) |
| The project is plain JSON + asset files, folder or zip; format-version guard exists. | `core/project_manager.py`, `core/project_format.py`, `utils/project_compression.py` |
| Editions already say which tutorials, samples and Blockly blocks each tier shows. | `config/editions.py` (`junior`, `beginner`, …), `JUNIOR_BLOCKS` |
| Action schemas (names, params, categories) live in Python (`events/action_types.py` + plugin/extension `actions.py`); localized names in `config/ui_names/<lang>.py`. | see CLAUDE.md "Audio actions are plugin-owned" |
| UI strings are Qt `.ts` catalogs (11 languages); the Blockly side has its own JS tables. | `translations/`, `config/blockly_translations.py` |
| The editors (room, sprite, background, object, asset tree, dialogs) are PySide6 — **none of that can run in a browser** (PySide6 is not available in Pyodide or WebAssembly). | `editors/`, `widgets/` |

## Known engine differences a browser editor would inherit

The HTML5 engine is not the desktop engine. Pressing Play in a browser editor would show these
(all documented in the sections above of CLAUDE.md, not new findings):

- 60 steps/s regardless of `room_speed` (desktop runs `room_speed`).
- `direction_expr` is ignored (TODO.md).
- LAN multiplayer: client only (a browser cannot accept connections).
- Extension features exist on HTML5 only where an `export_html5.js` was written.

**Consequence:** "Play" in the web editor must be labelled as the web engine, and the tutorials'
reference projects (`tools/tutorial_reference_projects.py`) become the parity yardstick (D2).

## Decisions taken (owner, 2026-12-14)

| | Decision |
|---|---|
| O1 Audience | **Juniors and beginners only.** The full IDE is not a goal. |
| O2 Location | A **`web/` folder in this repo**, released with the IDE. |
| O3 Tests | **A Node test tier is allowed in CI** (new dependency accepted). |
| O4 Hosting | Teachers will reach it from **Google Sites**. Google Sites cannot host a JS app itself, only embed an external page, so the app lives on a static host (GitHub Pages is the default candidate) and the site embeds it by link or iframe. **Requirement: the editor must work inside an iframe** (file open/save, storage and audio may be restricted there) and survive a school Workspace's embedding rules. Tested in W0. |
| O5 Dependencies | **Recommended, owner has not objected:** *vendor Blockly* (the editor cannot work without it; the desktop IDE already ships a copy in `editors/object_editor/blockly/lib`), *load Pyodide from a CDN* (needed only by `execute_code`, which beginners rarely use; the HTML5 export already does this). Revisit if a school filter blocks the CDN. |
| O6 Assets | **Import-only is acceptable for release 1** (no sprite drawing, no sound editing). |

## Design decisions

- **D1 — A new front end, not a port.** Reuse: `engine.js` (play), Blockly (events), the project
  JSON format. Rewrite: room editor, asset list, properties panels, sprite import. Language:
  plain ES modules + canvas, **no build step** if possible (a teacher can host the folder as-is);
  revisit if it grows past ~10k lines.
- **D2 — One engine for Play.** Play = the existing `engine.js` in an `<iframe srcdoc>` fed the
  in-memory project (same path as the HTML5 export, minus the zip). No second interpreter.
- **D3 — Action schemas come from a generated JSON file**, produced by a script from the live
  `ACTION_TYPES` + loaded plugins/extensions (same idea as `tools/gen_action_reference.py`), with a
  CI test that the file is fresh. The browser never re-implements schemas by hand.
- **D4 — Storage.** Working copy in IndexedDB (autosave); *Open/Save* via the File System Access
  API where present (Chromium), otherwise upload/download of a `.zip` (use a small vendored zip
  library). **Inside a Google Sites iframe the File System Access API is usually blocked and
  storage may be partitioned**, so the zip upload/download path is the *primary* path, not the
  fallback, and a "your work lives in this browser" warning is shown. Round-trip with the desktop IDE is the compatibility test.
- **D5 — Edition-aware from day one.** Ship `junior` and `beginner` as the two tiers; the edition
  tables are exported to JSON (like D3) rather than copied.
- **D6 — Translations.** Export the needed catalogs to JSON with a script (the `.ts` files stay
  the source of truth). French first (accents are non-negotiable — see CLAUDE.md), others by
  the same generator.
- **D7 — Out of scope for the first release** (each can be a later stage): pixel/sprite *drawing*
  (import only), background editor, Thymio, micro:bit hardware, multiplayer, Block World,
  scripts/fonts/playgrounds, Code Editor tab, GMK import, Kivy/desktop export.
  *Export HTML5 game* **is** in scope — it is nearly free (D2).

## Units

**Stage W-A — spike (decide go/no-go before anything else)**
- [ ] **W0** Throwaway spike (not committed, notes in this doc): load `samples/maze_1` zip in a
  static page, play it through `engine.js` in an iframe, host Blockly (vendored) with the
  QWebChannel bridge replaced by a plain JS object. Measure: does tutorial-1's game play and does a
  Blockly edit reach the project JSON? Record load time on a low-end Chromebook-class machine.
  **Also host the page on a static host and embed it in a real Google Site**: do play, zip
  download/upload, IndexedDB autosave and sound all work inside that iframe?

**Stage W-B — core loop**
- [ ] **W1** Skeleton: static `web/` folder, ES modules, Node test runner wired into
  `.github/workflows/tests.yml` as its own job (O3), project model in memory, open/save zip,
  IndexedDB autosave, format-version guard ported (refuse a newer project, never overwrite).
- [ ] **W2** Generated data: `tools/gen_web_data.py` → `web/data/actions.json`,
  `editions.json`, `samples.json`; freshness test in `tests/`.
- [ ] **W3** Asset list (objects, sprites, rooms, sounds) with the shared **name validation**
  (the desktop Create-asset path had a validation gap, see FULL_AUDIT_2026-09-07) and rename that
  updates references (mirror `AssetManager` rename semantics; test against the same fixtures).
- [ ] **W4** Play: iframe + export-equivalent bundle; Stop; console errors surfaced to the page.
- [ ] **W5** Object editor, Blockly tab: `blocklyApi` bridge replaced; workspace XML round-trips
  into the object's events exactly as the desktop does (`editors/object_editor/blockly_roundtrip.py`
  is the reference — port its tests as fixtures, run in CI via Python against saved projects).
- [ ] **W6** Object editor, event list tab (non-Blockly): add/remove events and actions, parameter
  forms generated from `actions.json` param types.

**Stage W-C — rooms and assets**
- [ ] **W7** Room editor: place/move/delete instances, grid snap, background colour, room size,
  instance order. Undo/redo (command stack, not snapshot).
- [ ] **W8** Sprite/sound import: drag-drop PNG/GIF/WAV/OGG/MP3, spritesheet frame count, origin
  picker, size caps (desktop caps sprites ≤ 64 px in the room canvas only — check what the
  runtime needs before copying that).
- [ ] **W9** Tutorials 1–4 panel: render `Tutorials/` pages (already HTML/Markdown) beside the
  editor; language fallback to English as the desktop does.

**Stage W-D — polish and release**
- [ ] **W10** i18n pass (D6): FR first, then de/es/it/pt/ru/sl/uk; guard test that no shown
  string is missing from a language's catalog.
- [ ] **W11** Export HTML5 game (zip or single file) from the web editor.
- [ ] **W12** Acceptance: every project in `tools/tutorial_reference_projects.py` for tutorials
  1–4 opens, plays and re-saves in the web editor; re-opened in the **desktop** IDE with no
  diff beyond key order/whitespace (a script compares them). Chromium + Firefox + Safari smoke.
- [ ] **W13** Hosting docs (GitHub Pages / any static host / opened from a USB stick) and a wiki
  page; **publishing is outward-facing — needs explicit approval.**

**Later stages (not scheduled)**: sprite pixel editor; background editor; extensions one by one
(each needs a JS-side action schema + the existing `export_html5.js`); WebSerial/WebUSB for
Thymio and micro:bit (Chromium only); offline bundle (service worker + the deferred Pyodide
offline bundle, TODO.md).

## Risks

| Risk | Mitigation |
|---|---|
| Two editors drift (new action/param added to desktop, forgotten on web). | D3 generated data + freshness test; no hand-copied schemas. |
| Web "Play" differs from desktop "Test Game". | D2 + labelled engine; reference-project parity tests (W12); known differences listed above. |
| No JS test runner in CI today. | **O3 settled: add a Node tier** for the web editor's pure logic (project model, zip, Blockly↔event round trip, name validation). Keep the Python-side checks that load the *same project fixtures*, and keep browser tests behind Playwright, skipped where absent (the `test_microbit_html5_*.py` pattern). Note CLAUDE.md's CI landmines: a new job must read `${PIPESTATUS[0]}`, never a `tee` status. |
| Google Sites embedding restricts the iframe (storage, file APIs, audio autoplay, Workspace policy). | D4 zip-first storage; W0 tests a real embed before any other work. |
| Blockly XML ↔ event JSON round trip is subtle (the desktop has a dedicated module + tests). | W5 ports those tests as fixtures first; never reimplement from memory. |
| Large unit count tempts fan-out. | One unit ≈ one commit, one agent at a time (CLAUDE.md session-limit rule). |
| Accessibility of the editors for 8–9 year olds on touch screens. | Pointer-events (not mouse-only) in W7 from the start; test on a tablet. |
| Browser storage limits / lost work. | Autosave to IndexedDB + prominent "Save .zip" prompt; never overwrite silently. |

## Open questions

All six were answered 2026-12-14 (see "Decisions taken"). Still to confirm when the owner next
looks: that vendoring Blockly + CDN Pyodide (O5) is wanted, and which static host (GitHub Pages
assumed) will serve the page the Google Site embeds.

## Effort expectation (rough, in sessions of this repo's size)

W0 ≈ 0.5; W1–W4 ≈ 2–3; W5–W6 ≈ 2–3 (Blockly round trip is the biggest single risk); W7–W8 ≈ 2–3;
W9–W13 ≈ 2–3. Order of **10–14 sessions** for a Lite release, dominated by the object editor and
the room editor. The pixel editor alone would be several more.

## Next step

Run **W0**. Its outcome (does the Blockly bridge swap work, does the engine
play a project from memory) is the go/no-go for everything else.
