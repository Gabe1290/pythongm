# PyGameMaker Web (Lite) — a browser-only editor — plan

Written 2026-12-14. **Status: scope settled 2026-12-14** (owner answered O1–O6, see "Decisions taken").
**Spike W0 done 2026-12-14: GO** (see "W0 findings"), with one human check left (a real Google Site embed).
The next unit is W1. Work it unit by unit, one commit
each; the checkboxes are the resume state.

## Where to pick up (2026-12-15)

W1-W13 are done, committed and pushed. **Published 2026-12-15** (owner's go-ahead): Pages enabled with source
*GitHub Actions*, *Publish web editor* run once (succeeded) -- the editor is at
https://gabe1290.github.io/pythongm/ -- and the wiki pushed (`Web-Editor`/`Web-Editor_fr`, Breakout checkpoint
zip). Re-publish after web changes by running the workflow again (it stays manual). Next is W0b (a real Google
Site embed), a human step. The later stages below are not scheduled.
W10 put the interface in ten languages (en, fr, de, es, it, pl, pt, ru, sl, uk); none of the
non-French catalogues has had a native speaker's read.
Open candidates for the next unit (none decided; ask the owner) -- updated 2026-12-28:
- W0b (the owner embeds the published editor in a Google Site).
- ~~Web versions of lessons 1-4 (FR + EN)~~ done 2026-12-16 (`docs/WEB_LESSONS_PLAN.md`, closed; published 2026-12-16);
  German added 2026-12-28, Spanish 2026-12-30, Italian, Polish, Portuguese, Russian and Slovenian 2027-01-02. The other language (Ukrainian) still shows the desktop text + a note.
- ~~Wiki `Web-Editor` page in the other seven languages~~ done: the page exists in all nine wiki languages.
- ~~The Breakout lesson's wrong toolbox categories~~ done 2026-12-18 (`TODO.md` "Tutorials").
- ~~Phones~~ done 2026-12-28 (`docs/WEB_MOBILE_LAYOUT_PLAN.md`, U0-U9, published the same day).
- ~~Fonts in the web editor~~ done 2026-12-28: a Fonts category and a font tab with the desktop font editor's
  fields (`web/src/font_editor.js`, `tests/test_web_fonts.py`).
- ~~Scripts in the web editor~~ done 2026-12-30: a Scripts category and a script tab, the code in a plain text box as
  the desktop's script editor (`web/src/script_editor.js`, `tests/test_web_scripts.py`); Execute Script's field lists
  the project's scripts. It needed Execute Script in the HTML5 engine, which had none (`49a9784f`).

Running the tests (from the repo root). **The browser tests skip silently without Playwright and `node`**, so on a
new machine set them up first and read the skip list (`-rs`):
- Playwright + browsers, without touching the project venv (what this Linux box used; any pip works):
  `pip install --target <scratch>/pw --python-version 3.12 --only-binary=:all: playwright`, then
  `PYTHONPATH=<scratch>/pw python -m playwright install chromium firefox` (add `webkit`; on Linux it also needs
  `sudo playwright install-deps`, otherwise `test_web_browsers.py` skips it, which is fine). Or simply
  `pip install playwright` into the venv.
- `node` (>= 20): if none is installed, Playwright's bundled one works when put on `PATH`
  (`ln -s <scratch>/pw/playwright/driver/node <dir on PATH>/node`, or the same file under the venv's
  `site-packages/playwright/driver/` when installed there). On Windows, install Node normally.
- Then: `PYTHONPATH=<scratch>/pw python -m pytest tests/test_web_*.py tests/test_wiki_web_editor_page.py -q -rs`
  (about 2 min) and `cd web && node --test` (no directory argument).
- After changing anything `web/data/` is generated from: `python tools/gen_web_data.py` (`--check`).
- Try the editor: `python web/serve.py` (opens the browser), or `python -m http.server -d web`.
- Compare two projects by hand: `python tools/compare_projects.py a/ b.zip --desktop`.

Last full web run (2026-12-14, W13): 106 Python tests passed (`tests/test_web_*.py` + `test_wiki_web_editor_page.py`), 1 skipped (WebKit, see W12); 68 Node tests passed. The rest of the
repository's test suite was not run during this work.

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

- ~~60 steps/s regardless of `room_speed` (desktop runs `room_speed`).~~ Fixed 2026-12-24: the HTML5 engine now steps `room_speed` times a second, like the desktop.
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
| O4 Hosting | Teachers will reach it from **Google Sites**. Google Sites cannot host a JS app itself, only embed an external page, so the app lives on a static host (**GitHub Pages, confirmed 2026-12-14**) and the site embeds it by link or iframe. **Requirement: the editor must work inside an iframe** (file open/save, storage and audio may be restricted there) and survive a school Workspace's embedding rules. Tested in W0. |
| O5 Dependencies | **Confirmed by the owner 2026-12-14:** *vendor Blockly* (the editor cannot work without it; the desktop IDE already ships a copy in `editors/object_editor/blockly/lib`), *load Pyodide from a CDN* (needed only by `execute_code`, which beginners rarely use; the HTML5 export already does this). Revisit if a school filter blocks the CDN. |
| O6 Assets | **Import-only is acceptable for release 1** (no sprite drawing, no sound editing). Sprite and background drawing came later: `WEB_PAINT_EDITORS_PLAN.md` (2026-12-21). |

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

## W0 findings (spike run 2026-12-14, headless Chromium on the Linux dev box)

The spike was throwaway code kept outside the repo (it served `engine.js`, `game_template.html`,
`pako.min.js` and a copy of `editors/object_editor/blockly/` from a plain static folder, driven by
Playwright). Results:

**1. Play from memory: works, and the data matches the Python exporter exactly.**
- A ~150-line JS reader (central-directory parser + `DecompressionStream('deflate-raw')`, no zip
  library needed) opened `maze_1.zip` and `maze_2.zip`; a JS port of the exporter's assembly built
  `gameData` / `spritesData` / `soundsData`. **Deep comparison against the real Python exporter's
  output: 0 differences** for both samples (ints/floats compared numerically — JSON cannot tell
  `1` from `1.0`).
- `engine.js` + the unmodified `game_template.html` ran that data in an iframe at ~60 FPS; a real
  key press moved the player (`obj_person` 32→106 px). **No engine change was needed.** Data is
  handed over in memory (`window.parent.__PROJ__`); production should use `postMessage` or a blob.
- What the exporter does in Python that the web editor must therefore redo (the spike ported the
  first four; the rest is **W4a** below): the room/object/sprite side-file merge kernels
  (`utils/project_file_merge.py`, three key whitelists), `_fill_auto_collision_bbox` (PIL → a
  canvas alpha scan), `resolve_translations`, sprite/sound/background → data-URL encoding;
  *not yet ported*: `_collect_extension_data` (extension `export_data.py`), the window-size rule,
  `_detect_keyboard_controls` (touch pad), `room_end_notices_for_export` (the spike copied its
  output), `execute_code` / Pyodide wiring.
- Speed: open + build `maze_1` (31 KB zip) 16–25 ms; `maze_2` (5 MB, with sounds) 130–800 ms.
  With Chromium's CPU throttling at 4× / 6× (a rough Chromebook stand-in, not a real one):
  maze_1 105 / 306 ms, maze_2 563 / 1431 ms, and the game still ran at 60 FPS. **Real low-end
  hardware is still unmeasured.**

**2. Blockly runs in a plain browser; replacing the bridge is trivial.**
- `blockly_workspace.html` is already self-contained (all libraries local, `lib/` is 1.6 MB).
  Opened from a static server it is ready in ~180 ms; the only failure is the `qrc:///` QWebChannel
  script, which is harmless. Setting `window.pyBridge = { onBlocksChanged(json) {…} }` was enough:
  an edit made to the workspace reached the bridge with the new events JSON.
- Blockly already turns events ⇄ blocks **in JS** (`blocklyApi.loadEvents` / `getCode`). What the
  Qt widget adds around it is Python: **`fold_events`** (`flat_conditionals.py`, 216 lines),
  **`diff_events`** (`blockly_roundtrip.py`, 183 lines — the "can the blocks represent this object?"
  lock) and **`registerCustomBlocks`**, fed from the action schemas.
- Without the schemas only 2 of 14 sample objects survive the round trip. **With
  `registerCustomBlocks` fed from a generated `actions.json` (137 actions, 60 KB, 95 blocks created)
  and the Python `fold_events` + `diff_events` applied, 14 of 14 objects of maze_1, maze_2,
  plateforme_1 and treasure pass the desktop's own safety check.** This confirms D3: the schema file
  is the missing link, and W5 reduces to porting those two ~200-line modules plus their tests.

**3. Embedding (a stand-in for Google Sites — *not* a real Site).** A page on one site was embedded
in a cross-site iframe (`localhost` ⊃ `127.0.0.1`), plain and under three `sandbox` settings:

| | plain iframe | sandbox with `allow-same-origin` + `allow-downloads` | same-origin, **no** `allow-downloads` | `allow-scripts` + `allow-modals` (opaque origin; modals since 2026-12-16 so the game's own dialogs show) |
|---|---|---|---|---|
| Open a `.zip` (file input) / build / play | works | works | works | **fetch fails** (needs CORS) |
| localStorage, IndexedDB | works | works | works | **blocked** |
| Download a `.zip` on a user click | works | works | **silently does nothing** | **nothing** |
| `showOpenFilePicker` / `showSaveFilePicker` | **SecurityError** | **SecurityError** | **SecurityError** | **SecurityError** |

  - **D4 is confirmed:** the File System Access API is refused in *every* cross-origin iframe, so
    zip upload / download is the only open/save path inside an embed (not a fallback).
  - **Downloads need `allow-downloads`** if the host sandboxes the frame. If a real Google Site
    does not grant it, "Save" must offer another route (e.g. open the blob in a new tab, which
    needs `allow-popups`, or "copy to Drive" later). **Unknown until tested on a real Site.**
  - **An opaque origin removes IndexedDB**, so autosave would not exist; the editor must detect it
    and say so. GitHub Pages answers with `access-control-allow-origin: *` (checked), so the
    opaque-origin `fetch` failure above is only an artefact of the spike's test server.
  - Audio could not be judged: headless Chromium reports `AudioContext` as `running` without a
    gesture. Keep the engine's resume-on-first-gesture behaviour and test by ear.

**Go / no-go: GO.** The engine needs no change, Blockly needs only its bridge swapped, and the
Python it leans on is two small, already-tested, dependency-free modules. The remaining unknown is
the Google Sites sandbox itself.

**Human step (W0b), cannot be done from here:** once a page is on GitHub Pages (W1), embed it in a
real Google Site (Embed → by URL) and run a small probe page (storage, download, file upload,
play, sound). Until then the table above is a stand-in, not a verdict.

## Units

**Stage W-A — spike (decide go/no-go before anything else)**
- [x] **W0** (done 2026-12-14, findings below) Throwaway spike (not committed, notes in this doc): load `examples/maze_1` zip in a
  static page, play it through `engine.js` in an iframe, host Blockly (vendored) with the
  QWebChannel bridge replaced by a plain JS object. Measure: does tutorial-1's game play and does a
  Blockly edit reach the project JSON? Record load time on a low-end Chromebook-class machine.
  **Also host the page on a static host and embed it in a real Google Site**: do play, zip
  download/upload, IndexedDB autosave and sound all work inside that iframe?

**Stage W-B — core loop**
- [ ] **W0b** (human, after W1 is on GitHub Pages) Embed it in a real Google Site and run the probe
  (storage, download on click, file upload, play, sound). Record which sandbox flags Sites really
  grants; adjust D4 and the Save route if downloads are blocked.
- [x] **W1** (done 2026-12-14) Skeleton: static `web/` folder, ES modules, Node test runner wired into
  `.github/workflows/tests.yml` as its own job (O3), project model in memory, open/save zip,
  IndexedDB autosave, format-version guard ported (refuse a newer project, never overwrite).
  Built as `web/src/{project_format,zip,project,store,i18n,app}.js` + `index.html` (see `web/README.md`);
  27 Node tests (`cd web && node --test`), `tests/test_web_skeleton.py` (guard parity with
  `core/project_format.py` over 29 values, and zips both ways with the desktop: every byte of
  maze_1 / plateforme_3 / microbit_1 survives a web round trip), `tests/test_web_app_browser.py`
  (real page: open, autosave, restore after reload, save, refuse a newer format).
  Notes for later units: a draft is re-validated on restore (the guard cannot be bypassed through it);
  Python's `int()` accepts digits of any script, so the guard does too (`"٢.٠"` is 2.0, too new);
  the zip reader drops `.trash/`, `__MACOSX/` and `.DS_Store` like the desktop's own zip export.
- [x] **W4a** Port the exporter's project assembly to JS (the part of W0 that already worked): side-file
  merge kernels, bbox scan, translations, data-URL encoding, **plus** what the spike skipped
  (extension export data, window-size rule, touch controls, room-end notices, Pyodide wiring). Acceptance:
  deep-equal against `HTML5Exporter`'s own output for every bundled beginner/junior sample, as a
  Python-driven test (the spike's `oracle.py` approach).
  Done: `web/src/bundle.js` (`buildBundle`, `buildPage`) + `image_probe.js` (collision boxes via canvas).
  `tests/test_web_bundle.py` runs it in Chromium against `HTML5Exporter`: for the 10 supported samples plus a
  synthetic project (translations in en/fr/de, bare-string entries, a views room, a missing file, a `.mid`
  sound, a name with quotes) the game data is equal, the art and sound data URLs identical and the **whole
  page byte for byte identical** (only the gzip blobs are masked). `tools/gen_web_data.py` now also writes
  `web/data/runtime/` (engine.js with the extension marker emptied, template, pako, room-end notices in 12
  languages) -- the engine is the export's own, copied verbatim. Not ported: extension data (D7), and
  collision boxes of formats a browser cannot decode (.tga) -- those keep the box in the project.
- [x] **W2** (done 2026-12-14) Generated data: `tools/gen_web_data.py` → `web/data/actions.json`,
  `editions.json`, `samples.json`; freshness test in `tests/test_web_generated_data.py`
  (`python tools/gen_web_data.py --check`). `actions.json` is the input of
  `blocklyApi.registerCustomBlocks` (name, display name, description, category, icon, parameters with
  type/default/choices) plus the form metadata W6 needs (description, required, min/max, aliases,
  `supports_applies_to`).
  - **Single source (D3):** the desktop widget's inline loop moved to `config/blockly_action_defs.py`
    (`build_action_defs(language)`), used by both the IDE and the generator. Proven identical to the old
    code in 12 languages × 137 actions before the move.
  - **128 actions** = core + the audio plugin; extensions are forced **off** during generation (this
    box's own config would otherwise leak raycast/micro:bit actions in) and the generator asserts none
    got through. Parameter types the web forms must implement (pinned in the test, no more, no less):
    number, string, boolean, float, choice, multi_choice, object, action_list, color, sprite, sound,
    room, text, code, script.
  - **`editions.json`:** junior + beginner (default beginner), their tutorial and sample lists, the two
    flags, and the Blockly presets as the desktop sends them (junior 62 blocks, beginner 99).
  - **`samples.json`:** the 15 samples of the two editions; **10 open in the web editor** (maze_1,
    plateforme_1–3, match3_1–3, views_1–2, sky_strike_1; the match3 ones need Pyodide), 5 do not, each
    with its reason: maze_2/3/4 use **fonts**, treasure uses **scripts**, microbit_1 needs the micro:bit
    extension. **maze_2 is a junior sample, so junior loses it until fonts are supported** (candidate
    for a later unit). Sample zips are built on demand (`--zips DIR`, deterministic, READMEs left out)
    and not committed.
  - **The D3 acceptance test passes:** fed only `actions.json`, the unmodified Blockly page represents
    every object of every supported sample exactly (the desktop's own `diff_events` finds nothing lost).
  - Landmines: the runtime's `ACTION_ALIASES` runs *both* ways (`game_end` is the real schema name and
    maps to the handler `end_game`), so "known action" means the name or its alias target is in the set;
    `ActionParameter`'s docstring lists `position` but the data uses `text` and `script`.
- [x] **W3** Asset list (objects, sprites, rooms, sounds) with the shared **name validation**
  (the desktop Create-asset path had a validation gap, see FULL_AUDIT_2026-09-07) and rename that
  updates references (mirror `AssetManager` rename semantics; test against the same fixtures).
  Done: `web/src/{asset_name,project_merge,references,assets}.js` + the list on the page (New for
  objects/rooms, Rename, Delete with a usage count). `tests/test_web_assets.py` pins the merge key lists
  and the name rules/messages to Python, and runs 8 rename scenarios through the real
  `AssetManager.rename_asset` and the web model with identical results.
  - Web-only rules: digit-only names are refused (JS reorders integer-like keys) and names that differ only
    by case count as duplicates (zips are extracted on case-insensitive disks).
  - Rename finds references the desktop misses: `sub_actions` nesting and typed parameters from `actions.json`.
  - Limits: delete has no trash and no undo. (Backgrounds named by actions and tiles are renamed since P6 of
    `WEB_PAINT_EDITORS_PLAN.md`.)
- [x] **W4** Play: iframe + export-equivalent bundle; Stop; console errors surfaced to the page.
  Done: `web/src/play.js` + Play/Stop buttons and a message list on the page. Play builds the page from the
  project **in memory** (unsaved edits included) with `bundle.js`, and runs it with the export's own engine in
  an iframe sandboxed with `allow-scripts` only: an opaque origin, so a game (or a student's `execute_code`)
  cannot reach the editor, its drafts or its storage. `error`/`warn` output, uncaught errors and unhandled
  rejections are forwarded to the page (shown as text, never markup; 200 lines kept). Opening another project
  stops the game. Test: `test_play_runs_the_game_sandboxed_and_reports_errors` (canvas drawn, parent
  unreachable, error forwarded, Stop). Not verified: a real Google Sites embed (W0b) and Pyodide games
  (match3) running offline-less; both need a human/network.
- [x] **W5** Object editor, Blockly tab: `blocklyApi` bridge replaced (W0: one assignment) and
  `fold_events` + `diff_events` + the lock/unlock rule ported to JS; workspace XML round-trips
  into the object's events exactly as the desktop does (`editors/object_editor/blockly_roundtrip.py`
  is the reference — port its tests as fixtures, run in CI via Python against saved projects).
  Done: `web/src/object_editor.js` + an Edit button per object. The desktop's Blockly page is copied
  unchanged into `web/data/blockly/` (generated, freshness-checked) and driven through `blocklyApi`.
  `web/src/blockly_sync.js` ports `fold_events` and `diff_events`; `tests/test_web_blockly_sync.py`
  compares both with Python on every sample object and thousands of random inputs.
  `tests/test_web_object_editor.py` (Chromium): opening every maze_1 / plateforme_3 object changes
  nothing (saved zip byte-identical), an edit reaches the side file, the workspace XML and the summary,
  and an unsupported action locks the object.
  - Difference from the desktop: a saved workspace XML is used only if its code matches the events;
    otherwise the blocks are rebuilt from the events (the desktop trusts the XML and skips the check).
  - Found on the way, fixed in the desktop too: `diff_events` raised `KeyError` when Blockly added an
    `operation`/`directions` parameter, leaving the lock undecided.
  - Limits: English only; no Python/code view; toolbox follows the edition (`?edition=junior`); the
    browser logs one harmless failed load of the Qt bridge script.
- [x] **W6** Object editor, event list tab (non-Blockly): add/remove events and actions, parameter
  forms generated from `actions.json` param types.
  Done: Blocks / List tabs; `web/src/event_model.js` (event shapes as the desktop stores them) and
  `list_editor.js`; `web/data/events.json` (generated: event labels/kinds, keys, mouse events, what each
  edition's preset offers). Add/remove events, add/remove/reorder actions, branches, "Applies to". A
  parameter is written only when its field changes. A list edit drops the object's saved block layout, and
  a saved layout is now also rejected when its set of events differs (a removed event could otherwise
  come back). Tests: `web/test/event_model.test.js`, `tests/test_web_list_editor.py`.
  - Limits: `if_condition` cannot be added or its condition changed here (the desktop uses a dedicated
    dialog); existing ones show the condition read-only with editable branches. No "copy/paste", no drag
    reorder.

**Stage W-C — rooms and assets**
- [x] **W7** Room editor: place/move/delete instances, grid snap, background colour, room size,
  instance order. Undo/redo (command stack, not snapshot).
  Done: `web/src/room_model.js` (undoable commands on the saved room dict) + `room_editor.js` (canvas,
  pointer events). Paint by dragging, drag to move, erase (button or right button), Delete and arrow keys,
  front/back, grid/snap, width/height/background colour, Ctrl+Z/Y; one gesture is one undo step. Draws
  sprites (first frame, origin), background images/layers and tiles. Sizes clamped to the runtime's 64..16384.
  Tests: `web/test/room_model.test.js`, `tests/test_web_room_editor.py`.
  - Limits: one selected instance at a time (no multi-select, copy/paste); no editing of rotation/scale,
    views, backgrounds or tiles (kept and drawn); history is lost when the editor closes; room order (which
    room starts) cannot be changed. Not tried on a real tablet.
- [x] **W8** Sprite/sound import: drag-drop PNG/GIF/WAV/OGG/MP3, spritesheet frame count, origin
  picker, size caps (desktop caps sprites ≤ 64 px in the room canvas only — check what the
  runtime needs before copying that).
  Done: `web/src/asset_import.js` (same entry shape and paths as `core/asset_manager.py`, desktop
  thumbnail included), `sprite_editor.js` (frames, speed, origin), Import button and drag-drop (a dropped
  zip still opens as a project). The object editor also got the object's sprite / visible / solid /
  persistent, without which an imported picture could not be used. Also PNG/JPG/BMP/WEBP and M4A.
  The runtime needs no 64 px cap; limits are 4 MB and 4096 px for a picture, 10 MB for a sound.
  Tests: `web/test/asset_import.test.js`, `tests/test_web_asset_import.py` (parity with the desktop
  import, desktop load, the picture visible in the running game).
  - Limits: horizontal strips only (no grid sheets); a GIF is one still picture, as on the desktop; no
    background import; replacing an asset's file means delete and re-import; no sound preview; no
    object parent or collision-mask editing.
- [x] **W9** Tutorials 1–4 panel: render `Tutorials/` pages (already HTML/Markdown) beside the
  editor; language fallback to English as the desktop does.
  Done: a "Lessons" side panel (`web/src/tutorial_panel.js`), pages generated unchanged into
  `web/data/tutorials/` in every language the lessons exist in (en de es fr it pl pt ru sl uk;
  `?lang=` or the browser's language, else English), shown in a sandboxed, script-free iframe.
  Lesson 1 could not be followed without two more things, added here: **New project** (the desktop's
  blank project, `data/blank_project.json` + `new_project.js`) and **Add this lesson's pictures**
  (the reference projects' art for lessons 1–3, lesson 4's own files), since the web editor cannot draw.
  Tests: `web/test/tutorial.test.js`, `tests/test_web_tutorials.py` (Lesson 1 from an empty project,
  then opened by the desktop's loader).
  - Limits: the lesson texts are the desktop's, so they name desktop menus, F5 and the Sprite Editor
    (a note at the top of the panel, translated since W10, maps them). Lessons 2–4 have not been
    followed through step by step here (W12). Lessons 15/16 are not included (one entry each in
    `WEB_LESSONS`, plus their pictures). The open lesson and page are not remembered after a reload.

**Stage W-D — polish and release**
- [x] **W10** i18n pass (D6): FR first, then de/es/it/pt/ru/sl/uk; guard test that no shown
  string is missing from a language's catalog.
  *Done 2026-12-14:* French (`c8ad3eae`), then de/es/it/pt (`d8f76781`), then pl/ru/sl/uk. Each catalogue
  uses the desktop's own terms; words identical to English are allowlisted per language in
  `web/test/i18n.test.js` only where the desktop uses the same word. In pl/ru/sl/uk counts read
  "objekti: {n}" so they need no plural forms. No native speaker has read any catalogue but French.
  - Interface text: one catalogue per language, `web/src/i18n/<lang>.js` (exactly English's keys; the text that
    was written into the editors moved there). Language: `?lang=`, else the one chosen last time
    (localStorage), else the browser's, else English; a menu on the page switches live (no reload, so an
    unsaved project is untouched) and reopens the open editor and lesson.
  - Action, event and category names are **not** in the catalogues: `tools/gen_web_data.py` writes
    `web/data/i18n/<lang>.json` (only what differs from English) from the desktop's own tables, and
    `web/src/localize.js` applies it. Blockly gets exactly `build_action_defs(lang)`; the List tab gets the
    desktop events panel's names (`core/ui_names`). Blockly also loads its own message file
    (`lib/msg/<lang>.js`, now copied for these languages) before `setBlocklyLanguage`, in the desktop's order.
    The overlays are generated for all nine languages already, so a new language needs only its catalogue.
  - Play bakes the game's texts (authored translations, room-end notices) in the interface language, as the
    desktop's Test Game does with the IDE language.
  - Tests: `web/test/i18n.test.js` (keys, placeholders, nothing left in English, French accents, no English
    written into the code), `tests/test_web_i18n.py` (the overlays give exactly the desktop's names in all nine
    languages; the page, the List tab, Blockly and the room editor in French; live switch back to English).
  - Kept in English, as on the desktop: key names in the event menu, mouse-event names (neither edition
    offers mouse events), the round-trip lock's parity labels in `blockly_sync.js` (the page passes translated
    ones). Spanish and Portuguese get no Blockly action-block overlay until their Blockly workspace exists
    (OPEN_WORK_2026-11-22 A1).
- [x] **W11** Export HTML5 game (zip or single file) from the web editor.
  Done 2026-12-14: **single file**, the desktop's default HTML5 export. "Export game (.html)" downloads the page Play
  runs, minus Play's console reporter (`exportGame` in `web/src/play.js`), named by the desktop's
  `_sanitize_filename` rule (`gameFileName`); game texts are baked in the interface language, as Play does. The
  file holds the engine, art and sounds and plays straight from disk. Test: `tests/test_web_export.py` -- the file
  name rule on awkward names, and for maze_1 and plateforme_1 renamed `" Tom & <Jerry>: niveau 2. "` the clicked
  download equals `HTML5Exporter`'s file (same name, same data, page byte for byte); the downloaded file run from
  `file://` draws with no page error. Not offered (desktop options): the folder export (`external_assets`), PWA,
  offline Pyodide (match3 games load Pyodide from the CDN, as the desktop's default export does).
- [x] **W12** Acceptance: every project in `tools/tutorial_reference_projects.py` for tutorials
  1–4 opens, plays and re-saves in the web editor; re-opened in the **desktop** IDE with no
  diff beyond key order/whitespace (a script compares them). Chromium + Firefox + Safari smoke.
  Done 2026-12-14. `tests/test_web_tutorial_roundtrip.py`: all 11 checkpoint projects of tutorials 2–4 (every
  phase) open in the real page with no message, play with no error and a drawn canvas, open in every editor
  (each object in Blocks -- not locked -- then List, each room, each sprite) without marking the project
  changed, and save; `tools/compare_projects.py` (new; also a command-line tool) then finds no difference in the
  files beyond key order/whitespace and none in what the desktop's `ProjectManager` builds from them. Tutorial 1
  has no reference builder; `test_web_tutorials.py` already follows it from an empty project into the desktop
  loader. `tests/test_web_browsers.py` runs the same round trip on the finished First Game in Chromium, Firefox
  and WebKit: Chromium and Firefox pass here; **WebKit is skipped on this Linux box** (its host libraries need
  `sudo playwright install-deps`), so Safari is still unchecked -- a human on a Mac, or a box with those libraries.
  Five mutations (save flips a flag / drops a picture; the comparison ignores numbers / missing files) are caught.
  - **Found and fixed:** Breakout's finished game opened *locked* in Blocks, because the reference builder wrote
    the runtime alias `end_game`, which no block represents. A student following the lesson adds the *End Game*
    block, which saves `game_end` (the runtime maps it to the same handler). The builder now writes `game_end`;
    `wiki/downloads/solutions/04_breakout_checkpoints.zip` was regenerated (the live wiki still has the old one
    until the next approved publish). The desktop's own Blockly has the same limit for `end_game` (e.g. GMK
    imports) -- unchanged, the web editor mirrors it.
  - **Found, not fixed:** the Breakout lesson page (`07_game_controller.html`) says *End Game* is "from
    *Game*"; the toolbox has it under *Room* (`config/blockly_config.py`, BLOCKLY_CATEGORY_MISMATCH_2026-10-15).
    Logged in `TODO.md`.
- [x] **W13** Hosting docs (GitHub Pages / any static host / opened from a USB stick) and a wiki
  page; **publishing is outward-facing — needs explicit approval.**
  Done 2026-12-14 (written, tested, committed); published 2026-12-15.
  - `docs/WEB_HOSTING.md`: what there is to host (5.5 MB of files, no server program, nothing sent anywhere,
    internet only for Pyodide games), `?lang=` / `?edition=junior` links, drafts tied to one address, then
    GitHub Pages, any static host, USB stick / shared drive, Google Sites (link recommended; the embed's real
    sandbox is W0b), troubleshooting.
  - `.github/workflows/web-pages.yml`: publishes `web/` minus `test/` and `package.json` after `node --test`;
    **`workflow_dispatch` only**, pinned by `tests/test_web_hosting.py` (a push/schedule trigger, even one-line,
    fails it).
  - **USB stick: double-clicking `index.html` does not work** (measured: Chromium blocks the modules from
    `file://`; Firefox starts but cannot fetch its data). New `web/serve.py` (stdlib, Python 3.7+): serves its
    own folder on 127.0.0.1 only, port 8000 or any free one, opens the browser, and always sends `.js` as
    JavaScript -- a plain `python -m http.server` can send `text/plain` on Windows (types from the registry),
    which leaves the page blank; the test reproduces that trap and shows serve.py avoids it. No route on a
    Chromebook (no Python).
  - Wiki: `wiki/Web-Editor.md` + `_fr` (what it does, saving and drafts, moving to/from the desktop, limits),
    linked from both Home pages; other wiki languages not written. `tests/test_wiki_web_editor_page.py`
    checks the button names against the editor's catalogues -- it caught "Open project (.zip)" (the button
    says "Open a project (.zip)").
  - Measured while writing: projects with fonts or scripts (maze_2-4, treasure) **do** open, play and save
    back -- the earlier "do not open" (W2 notes, `samples.json`) is too strong; fonts/scripts are simply not
    listed or editable, and Play skips `execute_script` ("Unknown action" in the game's messages).

**Later stages (not scheduled)** (the sprite and background editors are built:
`docs/WEB_PAINT_EDITORS_PLAN.md`): extensions one by one
(each needs a JS-side action schema + the existing `export_html5.js`); WebSerial/WebUSB for
Thymio and micro:bit (Chromium only). The offline bundle (service worker, update notice, installable
app, opt-in offline Pyodide) is **built**: `docs/WEB_OFFLINE_PLAN.md` (OF0-OF7, 2026-12-21/22), published 2026-12-22.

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

None. All six were answered 2026-12-14, and the two leftovers (vendored Blockly + CDN Pyodide,
GitHub Pages) were confirmed the same day. Next: spike W0.

## Effort expectation (rough, in sessions of this repo's size)

W0 ≈ 0.5; W1–W4 ≈ 2–3; W5–W6 ≈ 2–3 (Blockly round trip is the biggest single risk); W7–W8 ≈ 2–3;
W9–W13 ≈ 2–3. Order of **10–14 sessions** for a Lite release, dominated by the object editor and
the room editor. The pixel editor alone would be several more.

## Next step

Run **W0**. Its outcome (does the Blockly bridge swap work, does the engine
play a project from memory) is the go/no-go for everything else.
