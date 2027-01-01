# Project status — where things actually stand

**Read this first.** Written 2026-09-02 and revised 2026-09-06 (items 1
and 2 had both gone stale within days — see their own notes); **revised
again 2026-12-13**: items 9 and 10 brought up to date, item 11 added, and an
index of the ~30 plan docs written since September (see "Plan index" below),
after a full
audit of every
planning/audit/status document that had accumulated in `docs/` since
early 2026 (~50 files). Each doc's own status claim was verified against
its body and against current code, not just trusted — several were
stale. The ~55 confirmed-closed docs that audit found were **deleted**
the same day (not archived) — their content is fully captured either
here, in `TODO.md`, in `CHANGELOG.md`, or in `CLAUDE.md`'s session-note
history, so keeping them around was pure clutter. Full history (every
file, byte-for-byte, at the commit that removed it) is still in `git
log` if anyone ever needs the original text.

**One accepted trade-off from the deletion:** ~140 comments across the
live codebase (`extensions/`, `export/`, `runtime/`, several test
docstrings) point at specific deleted docs for design rationale — e.g.
`extensions/raycast_2_5d/__init__.py` used to say "see
`docs/RAYCAST_EXTENSION_PLAN.md`." Those comments now name a file that
no longer exists on disk (still recoverable via `git log -- docs/
<name>.md`). Rewriting all ~140 was judged out of scope for a docs
cleanup — the comments' own surrounding prose still explains the *why*
inline in the vast majority of cases; only the "go read more" pointer is
stale. Fix a given one in passing if you're already editing that file,
not as a standalone sweep. The usual fix: keep the name, say it was deleted, and give
the command that prints it -- `git show 0fc511da^:docs/<name>.md` for the 57
deleted on 2026-09-02 (a doc deleted later: `git log --diff-filter=D -1 --
docs/<name>.md` gives its commit). First done that way in
`extensions/block_world/renderer.py` (2026-12-28).

---

## Currently open work

> **Working queues:** `docs/FOLLOWUPS_2026-12-26_PLAN.md` (instance scale, Intersect
> Boundary, the 1.5-px landing difference, LAN sample `reseau_5`) is **closed** (2026-12-26); only its
> person-needed checks remain, in `docs/RELEASE_QA_CHECKLIST.md`. `docs/OPEN_WORK_2026-12-25.md` is done apart from its optional §4, which is now that plan's D.
> It was the queue (TODO sweep,
> Kivy `bg_stretch`, Blockly screenshot pass, Kivy sprite origin/scale, ja/zh in-app
> lessons). `docs/OPEN_WORK_2026-11-22.md` is fully ticked. `docs/OPEN_WORK_2026-10-29.md` has only
> hardware/device items left (C1–C5). The numbered items below are the larger
> initiatives; the "Plan index" after them lists every plan doc and its state.

This is the complete list. Everything else that used to be tracked in
`docs/` is done and has been deleted.

1. **Multiplayer LAN — code COMPLETE, blocked on hardware.**
   *(Updated 2026-09-06. This entry said "Phases 7–8 open"; both landed on
   2026-09-02/03, right after this document was written.)*
   `docs/MULTIPLAYER_LAN_V2_PLAN.md` has eight unticked boxes and six of them
   are the standing manual-QA list below — two real machines on a school LAN,
   the discovery beacon, a Windows firewall prompt, `reseau_2` with 4+ clients,
   an HTML5 export joining from a Chromebook, a Kivy export still running
   single-player. Of the other two, **6.3 (runner caption) is a stale box** —
   verified wired in `extensions/multiplayer_lan/handlers.py` — and **8.4 is a
   name collision**: it wants a *draw-together* `reseau_4`, while the
   `examples/reseau_4` that exists is "Salle partagée (Test Game)", a
   Test-Game-launchable rebuild of `reseau_1`. It is marked optional.
   **Nothing here is code work anyone can do without two machines.**

2. **`docs/POST_1_0_REFACTOR.md` — DONE, all four files split.**
   *(Updated 2026-09-06. This entry said "Zero progress ... estimated ~3 months
   of focused work", which was true when written and wrong within days.)*
   File 1 `object_events_panel.py` → `editors/object_editor/events/`;
   File 2 `core/ide_window.py` 5,316 → **955** LoC across 9 mixins in
   `core/ide/`; File 3 `runtime/game_runner.py` 6,063 → **2,540** across
   `sprite`/`room`/`instance`/`input_handler`/`collision`; File 4
   `runtime/action_executor.py` 6,520 → **1,427** across ten
   `runtime/action_*.py` mixins, in twelve one-cluster-per-commit steps each
   proven bytecode-identical against pre-refactor HEAD.
   **The companion cleanup is closed too** (2026-09-06): the decision it was
   blocked on was made — legacy action names are not worth carrying, there
   being too few legacy projects — so `runtime/action_handlers/` and Phase 2
   of `_register_action_handlers` are gone, with the live handlers folded into
   the mixins. **This plan now has no open work at all.**

3. **`docs/WIKI_TUTORIAL_SCREENSHOTS_PLAN.md` — DONE + PUBLISHED
   (2026-09-10), picked up on an explicit ask.** All six English
   tutorials (Breakout, Pong, Sokoban, Maze, Platformer, LunarLander) AND
   all 48 translated variant pages carry per-step screenshots
   (`wiki/images/tutorial-<name>-*.png`) at their `## Step N` headings,
   from a committed re-runnable tool
   (`tools/capture_tutorial_screenshots.py`, one `SCENARIOS` entry each)
   that drives a real offscreen `PyGameMakerIDE` through a scratch
   project matching the tutorial's own text. The Platformer + LunarLander
   translations had drifted to ~half the current English length and were
   rewritten as full translations of the current English first (17-/15-
   section structural parity), then screenshotted like the rest.
   Everything is live on the GitHub wiki via targeted pushes (`pythongm.wiki`)
   — not a full `sync_wiki.sh push`, which would also carry unrelated
   cross-session wiki drift (FileExchange page, Full-Action-Reference
   regens, Home/Network/Extensions edits — still un-published, a separate
   concern). **This plan has no open work.**

4. **Full crafting system for Block World — DONE, all 4 units closed
   the same day it was written (2026-09-09).** *(This entry's own
   previous "planned, not started" wording was written earlier the same
   day the plan was drafted and never revisited once the units actually
   landed a few hours later — stale in exactly the way this doc's own
   "Discipline for future doc-writing" section warns about; caught and
   fixed 2026-09-11 rather than trusted at face value.)*
   `docs/BLOCK_WORLD_CRAFTING_PLAN.md` says "Closed 2026-09-09 — all 4
   units done, same day" and the code backs it up:
   `set_crafting_recipe`/`craft_item` (`extensions/block_world/actions.py`
   + `handlers.py`) ship on desktop + HTML5 + Kivy, translated into all
   10 UI languages + 8 wiki languages, documented in the extension's own
   README, and covered by 46 tests including a cross-engine parity suite.
   Outputs stay block types (no new "item" asset type); no crafting-table
   gating, no dedicated crafting HUD (all explicit, written cuts — see
   the plan's own "Explicitly out of scope"). The one thing found along
   the way and logged rather than chased at the time — Kivy had no
   `set_block_reward` port at all (Tier 7b, pre-existing, unrelated to
   crafting) — is **also closed now (2026-09-11)**: `_bw_set_block_reward`
   + `_cg_set_block_reward` added to `extensions/block_world/export_kivy.py`,
   mirroring `set_block_protection`'s exact shape, with 15 new tests
   (`tests/test_kivy_block_world_reward.py` +
   `tests/test_block_world_reward_export_parity.py`, mutation-tested).
   **This item has no open threads left at all.**

5. **`docs/BLOCK_WORLD_PERF_PLAN.md` — the Block World fps gap. CLOSED
   2026-09-09; Phase 1 shipped, re-measured, stopping there per the plan's
   own recommendation.** *(Superseding this item's 2026-09-06 "now scoped"
   framing, which had gone stale the same way items 1/2 above once did —
   Phase 1 landed the next day, 2026-09-07, and this entry was never
   updated.)* Distance fog + `render_distance` 10 (all three targets — see
   the plan doc's 1.1–1.4) is live in code today: `fog_amount`/`fog_mix` in
   `extensions/block_world/renderer.py`, ported to `export_html5.js` and
   `export_kivy.py`, both samples' cameras at `render_distance: 10`.
   **Fresh measurement 2026-09-09** (`tools/measure_block_world_fps.py`,
   interleaved, 30fps target): `block_world_1` static 37.9 (met), walking
   16.2 (1.8x under — an enclosed maze, never render-distance-bound, so fog
   doesn't touch it); `block_world_2` static 26.5 / walking 27.3 (both only
   ~1.1x under, down from ~2x pre-fog). Asked the user whether to chase the
   remaining ~10% on `block_world_2` (Phase 2, estimated ~+5%, likely not
   enough on its own) or investigate `block_world_1` walking (a different,
   unscoped near-wall-pixel-cost regime) — **decision: stop here.** Neither
   sample is in the Welcome tab (see `TODO.md`'s Block World section), Phase
   1 already delivered on its own stated goal, and the plan doc itself says
   not to start Phase 2/3 without a clear need. Re-open only on a fresh,
   explicit ask.

6. **`TODO.md`'s own small leftover — DONE 2026-09-09, before this note was
   last touched.** *(This entry described the item as still open; TODO.md
   itself already marked it `~~DONE~~` — caught 2026-09-11 while working
   through this same list on an explicit ask, the same stale-doc pattern
   as item 4 above.)* `ASSET_TYPE_REGISTRY`
   (`widgets/asset_tree/asset_utils.py`) is the single source for all 8
   asset types; `PyGameMakerIDE.__init__` calls
   `AssetsMixin._verify_asset_editor_registry()` at startup, which raises
   if a registered `editor_method` doesn't exist on the class — a new
   asset type now fails loudly at startup instead of silently at first
   double-click. Commit `61b16a0e`. **No open work here.**

7. **`docs/MULTIPLAYER_FILE_EXCHANGE_PLAN.md` — 1990s-style file-exchange
   multiplayer. Track E Phases 1–2–4 of 5 done; Track T done and
   reconciled against the landed API (2026-09-10). Only Phase 5
   (real-hardware QA) remains, and it needs a human + a second machine,
   not agent time.** A new, additional extension
   (`extensions/multiplayer_files/`) alongside — not a replacement for —
   the socket-based `multiplayer_lan`: turn-based games played over a
   shared folder instead of a live connection, for a school LAN whose
   firewall blocks the direct connections sockets need.
   Host-authoritative rounds; `host_game_files`/`join_game_files`/
   `leave_game_files`/`set_shared_var_files`/`get_shared_var_files`/
   `end_turn`/`send_network_message_files`, the six file-session
   lifecycle events, and a built-in connect screen
   (`host_game_files(show_lobby=true)` waiting room,
   `join_game_files(folder="auto")` a typed/validated shared-folder path
   instead of hand-editing the action) — all shipped with real translated
   action names in all 10 languages (`tests/test_extension_action_i18n.py`);
   `examples/fichier_1` ("File Exchange — Tic-Tac-Toe") is the finished
   bundled sample, `h`/`j` hosts/joins straight from Test Game, `j` now
   using the connect screen. Split across two independent tracks for
   parallel work on two machines (see the plan doc's own "Splitting the
   work across two machines" section). **Track T (Teaching:
   `wiki/FileExchange.md` + Tutorial 10) was written in parallel against
   the plan's original action surface, then reconciled against the real
   landed API once both tracks synced** (action/event renames,
   `global.round_number` starting at 1 not 0, an unset shared variable
   reading as `0` not `""`, the non-active-player-must-call-End-Turn
   requirement, and — the one finding big enough to force a rewrite —
   `set_shared_var_files`'s `name` param being always literal, never a
   computed expression, which meant Tutorial 10's original
   nine-`obj_cell`-instances design wasn't buildable at all; rearchitected
   around a single `obj_game` object matching `fichier_1`'s own proven
   layout). All three deliverables (extension, sample, Tutorial) are now
   consistent with each other and fully done modulo Phase 5.

8. **`docs/THYMIO_EXTENSION_PLAN.md` — planned 2026-09-28; DONE, every
   stage closed (2026-10-01).** *(This entry said "Stage 0 done, Stages
   A–G not started" — true when written, stale within days; corrected
   here rather than trusted at face value, same discipline this doc's own
   "Discipline for future doc-writing" section asks for.)* Turned
   Thymio-robot support (hidden from the UI via `# [1.0]` markers, code
   previously living in core — see CLAUDE.md's "Thymio hidden for 1.0"
   note; the markers and the hidden-by-default product decision are
   unchanged by this move) into a real `extensions/thymio/` folder
   extension — ~9,300 lines of actions/handlers/simulator/renderer/
   playground-editor/Aseba+Roberta-export code, the biggest of the
   raycast/multiplayer/block-world/Thymio extraction precedents. Needed
   **six new generic core seams first** (Stage 0: an `Instance.
   extension_state` slot, a per-instance render hook, an input hook, a
   pluggable asset-type registry for "Playgrounds," an IDE-chrome
   contribution point for menus/dialogs/asset-tree categories/object-editor
   panels, a Blockly-category registry), then the actual code move across
   Stages A (pure logic) → B (rendering/input) → C (playground editor/
   runner/window) → D (Aseba/Roberta export) → E (object-editor tab) → F
   (Blockly toolbox) → G (re-enable/markers/tooling sweep). **Stage G5b**
   (a late addition, found while finishing G: the object editor's
   *Standard* panel — reachable with the dedicated Thymio tab off, on any
   project with a `thymio*` object — still had four Thymio-specific call
   sites) needed **four more seams**: `ToolboxVisibilityFilter` (G5b.1,
   hides Thymio Blockly blocks/categories without a playground),
   `AddEventMenuContribution` (G5b.2, the "Add Event" menu's Thymio
   submenu), `AddActionMenuContribution` (G5b.3, the events-tree context
   menu's "🤖 Thymio Action..." entry), and `PLUGIN_EVENTS_DATA_TRANSFORMS`
   (G5b.4, the post-load `execute_code`→`thymio_*` parsing pass) — all four
   now-generic seams any future extension's own events/actions can reuse.
   End state: none of `editors/object_editor/blockly_widget.py`,
   `_event_crud.py`, `_context_menu.py`, `_action_crud.py`, or `_panel.py`
   carry any Thymio-specific code at all; core carries zero Thymio
   knowledge outside what was then the one deliberately-accepted exception
   (`python_code_parser.py`'s parsing *engine* internals, e.g.
   `THYMIO_METHOD_TO_ACTION`) — **also closed, 2026-10-04**: see the
   dedicated entry right after this one for what moved and how. Landed
   across many commits over several sessions (`52eb8640`
   through `136518c3`), one cluster per commit, full suite green after
   each (final state: 5607 passed, only the 2 pre-existing
   `test_zip_save_state.py` flakes). The plan doc had no unchecked boxes
   left and has been **deleted (2026-10-01)**, folded into this entry per
   this doc's own convention (full original text still in `git log`).
   Worth keeping from it:
   - **Default stays `enabled: false`.** The plan explicitly left this as
     an open product call rather than deciding it, but recommended keeping
     the extension manifest disabled-by-default so the refactor itself
     changes nothing about the shipped (Thymio-hidden) product — matches
     the pre-existing `# [1.0]` hiding decision. Flipping it to `true` is
     a one-line follow-up whenever that product call actually gets made;
     this entry is where to look for why it's still `false`.
   - **Explicitly out of scope, not forgotten:** redesigning the Blockly
     preset/category UX; and a generalized "second robot platform" base
     class ahead of any second real use case (the new seams are generic by
     *name*, not by a shared abstraction — premature abstraction this
     repo's own standing preference argues against). Splitting
     `widgets/thymio_playground.py` into smaller modules — **done
     2026-10-04**: that file had already moved to `extensions/thymio/
     playground_window.py` (1,249 lines, not the "1,339"/`widgets/` path
     recorded above — stale even before this fix) during the extraction
     itself; split into six mixins under `extensions/thymio/editor/`
     (`_camera.py`, `_simulation.py`, `_status.py`, `_input.py`,
     `_resize.py`, `_undo.py`, plus a shared `_constants.py`), following
     `core/ide_window.py`'s own File 2 mixin pattern exactly. Class name
     and import path unchanged; `tests/
     test_thymio_playground_mixins_resolve.py` mirrors
     `test_ide_mixins_resolve.py`'s AST-resolves-every-name guard.
   - **Moving `python_code_parser.py`'s Thymio-aware parsing behind a
     generic seam — done 2026-10-04.** Turned out to be more than a data
     table: real AST pattern-matching (6 methods: call/assignment/
     aug-assignment/conditional/compare/button-check dispatch), a
     per-parse `self._code_uses_thymio` gate, and thymio_* rows mixed into
     3 otherwise-generic dicts (`ACTION_TO_PYTHON`, `QUOTED_STRING_PARAMS`,
     `EVENT_METHOD_NAMES`), plus one generator special-case
     (`action_name.startswith('thymio_if_')`). Added a `RobotPlatformParser`
     contract + `register_robot_platform_parser(platform)` to
     `python_code_parser.py`; `ThymioParser(RobotPlatformParser)` (the
     moved methods/tables, `self.` → `parser.` for the shared utilities
     `_eval_value`/`_extract_actions_from_body`/`_get_compare_op_str`)
     lives in `extensions/thymio/code_parsing.py` and self-registers at
     its own module bottom. `python_code_parser.py` now names "thymio"
     exactly once — a guarded bottom-of-file bootstrap
     (`_register_builtin_robot_platforms`) that lazily imports
     `extensions.thymio.code_parsing` for its registration side effect —
     **required**, not just tidiness: several existing tests (e.g.
     `test_audit_python_parser_string_escaping.py`) exercise Thymio
     codegen through `python_code_parser.py` directly, without ever
     importing `extensions.thymio`, and this module must keep working
     standalone regardless of the Thymio extension's `enabled: false`
     default (a parsing-engine concern, unrelated to that product flag).
     The mutual import this implies resolves safely (whichever side's
     import starts first finds the other already in `sys.modules`, with
     every name it needs already bound by the time it's referenced).
     **One real pre-existing quirk preserved, not fixed**: the
     aug-assignment dispatch (`counter += 1` → `thymio_increase_variable`)
     has no `_code_uses_thymio`-equivalent gate at all, unlike plain
     assignment's heuristic branch — so it still misfires on an ordinary
     non-Thymio game's `score += 5`; out of scope for a behaviour-
     preserving refactor, logged here rather than silently fixed.
     Verified with a throwaway proof harness (pre-refactor HEAD `bc5fc277`
     vs. the new code, 68 checks across call/assignment/aug-assignment/
     conditional dispatch with and without Thymio context, generator
     templates including quoted-string escaping, the event-name reverse
     map, and a full class round-trip) — 68/68 matched, including the
     preserved aug-assignment quirk. Full suite: 5662 passed across the 3
     CI-matching batches (`test_[a-g]/[h-p]/[q-z]*.py` from inside
     `tests/`), identical to the mixin-split commit's own run — 0 failed
     (pure refactor, no new runtime behaviour; the existing Thymio test
     files already cover the moved code, so no new test file was added).
   - **Two pre-existing test-suite flakes documented while working through
     this plan, neither caused by it, worth recognizing if hit again:**
     (1) running `tests/test_raycast_view.py` before
     `tests/test_multiplayer_lan_ghosts.py` in one process fails
     `TestNamedInput::test_default_inputs_are_bound` with `KeyError:
     'input_binds'` (each passes alone; re-run the ghosts file alone to
     confirm it isn't a real regression). (2) A long chain of
     IDE-window-constructing test files (15+ in one pytest process) can
     crash the whole run with a Windows `access violation` inside
     `core/ide_window.py`'s `changeEvent`, non-deterministically —
     reads as a dangling `QMainWindow` from a prior test's window
     receiving a queued Qt event during a later test's setup; split a long
     IDE-heavy file list into ~4-file sub-batches rather than treating it
     as a real failure (possibly worth its own audit finding some day — a
     real window-leak, most likely a floated/detached editor or a test's
     `PyGameMakerIDE()` missing `deleteLater()` + an event-loop pump).

### Standing manual-QA backlog (not code work — needs a human/real device)

**`docs/RELEASE_QA_CHECKLIST.md`** is the master checklist that sequences
every manual test into one release-validation pass and folds in the
items below. Use it for a release sign-off; the list here is the
quick index.

Consolidated from what used to be repeated caveats scattered across a
dozen now-deleted docs:

- Kivy/Android on-device test (real APK install/run — the stub-kivy
  harness covers logic, not the real GL layer).
- HTML5 embedded-Pyodide real-browser verification (`loadPyodide()`
  end-to-end in an actual browser).
- Raycast samples and `plateforme_3`'s depth-order fix, never watched
  rendering on Android. **Browser (2026-12-09, Windows):** `raycast_2`/`_3`/`_4`
  were played in a browser; that found and fixed five bugs (stuck key after a
  dialog, stationary monsters, two exits on the route to a pickup, no minimap
  dots in HTML5) -- see the note at the top of QA §8 for what is still to
  re-watch. `raycast_1` and `raycast_5`-`12` and `plateforme_3` not yet played
  in a browser.
- pt/ja/zh visual spot-check beyond the Preferences + New Project
  dialogs (main window, Room/Object Editor, Export dialog unchecked).
  One known Qt-framework-string gap already found (OK/Cancel button box
  falls back to `qtbase_<lang>.qm`, not this app's catalog) — a
  packaging decision, not a code fix.
- Published GitHub wiki spot-check (accents, language-switcher banners,
  ToC anchors) — not viewed live since the 2026-07-29 sweep.
- `docs/RELEASE_QA_CHECKLIST.md` — the standing, currently-blank
  Linux/macOS/Windows manual pass (it absorbed the old split checklist
  set: `test_checklist.md`, `PLATFORM_DISPLAY_CHECKLIST.md`,
  `TESTING_CHECKLIST.md`, `TESTING_PRESET_CHECKLIST.md`,
  `blockly_editor_test_checklist.md`). Use it when picking up any of the
  above rather than inventing a new one. ODT/PDF regenerate via
  `scripts/generate_release_qa_odt.py` / `generate_checklist_pdf.py`.
- Antivirus false-positive scan on the Windows `.exe`; real mobile-
  browser/touch testing for HTML5 exports.

9. **`docs/MICROBIT_EXTENSION_PLAN.md` — micro:bit. Stages S, X and P DONE;
   only Stage L (live link) open, and it needs a real board.**
   *(Revised 2026-12-13; this entry used to say X and P were not started.)*
   Stage S (simulator, 2026-10-26): `extensions/microbit/`, 16 actions, 24 events,
   clickable board, sound, radio, sample `microbit_1`, wiki in all nine languages.
   Stage X (MicroPython export, `docs/MICROBIT_STAGE_X_PLAN.md`, 2026-10-27): File →
   "Export micro:bit (MicroPython) code...", copy to a board via `microfs`, and a
   ready-to-flash `.hex` for V1, V2 and a Universal Hex
   (`docs/MICROBIT_V2_HEX_PLAN.md`). Stage P (HTML5 + Kivy run the simulator,
   `docs/MICROBIT_STAGE_P_PLAN.md`, 2026-10-29). Follow-ups M1–M6
   (`docs/MICROBIT_FOLLOWUPS_PLAN.md`, 2026-11-01; M7 only if a teacher asks).
   **Open, all needing hardware or eyes:** Stage L (a real board over USB serial);
   that the built `.hex` files boot on real V1/V2 boards; the exported board on a
   real phone/touch screen; the by-ear/by-eye checks in
   `docs/RELEASE_QA_CHECKLIST.md` §11a (`docs/OPEN_WORK_2026-10-29.md` C1–C4).

10. **`docs/AUTO_UPDATE_PLAN.md` — updating the released executables. U1–U11
    DONE (shipped in 1.7.0; Install is on); only U12, real-machine QA, open.**
    *(Revised 2026-12-13; this entry used to say nothing was built.)* An
    "update available" bar on every platform; on Windows and Linux, Install
    downloads, checks the SHA-256, self-tests the new build, swaps it in
    (keeping `.old`), restarts, and removes `.old` once the new build has run
    10 s. Rehearsed for real: Linux (dev box, 1.6.3 → 1.6.4-rc.1) and Windows 11
    with the `.exe` in Downloads (1.7.0 → 1.7.1-rc.1), both passed
    (`tools/rehearse_update.py`, workflow `update-rehearsal.yml`, QA §18b).
    **Open:** Windows with the `.exe` on the Desktop and in a read-only folder,
    the Debian 12 classroom image (and a reset-at-logout account), an offline
    machine, the school proxy, and a run between two published `-rc`
    pre-releases (needs the owner's go-ahead to publish). The wiki FAQ entry
    "How does Install work?" (EN + FR) is written but not published.

11. **`docs/BACKGROUND_EDITOR_PLAN.md` — a paint editor for backgrounds. DONE
    2026-12-11 (U1–U4).** Backgrounds open in a real paint editor (the sprite
    editor's tools on one image) with the tiling flags and the tileset grid
    (shown over the canvas) in its side panel; translated in all 11 languages.
    **Open:** nobody has used it by hand in the IDE yet.

---

## Plan index (added 2026-12-13)

Every plan/registry doc in `docs/` written after the September cleanup, and
whether it is closed. "Stale boxes" means the work landed (checked against the
code on 2026-12-13) but the doc's checkboxes were never ticked.

**Closed:**
`BACKGROUND_EDITOR_PLAN.md` · `BLOCKLY_BLOCK_AUDIT_2026-10-08.md` ·
`BLOCKLY_REMAINING_CATEGORY_ISSUES_PLAN.md` · `BLOCKLY_SCRATCH_PARITY_PLAN.md`
(human-eyes check left) · `BLOCKLY_TOOLBOX_GATING_PLAN.md` ·
`BLOCK_WORLD_CRAFTING_PLAN.md` · `CORE_NAMES_I18N_PLAN.md` ·
`FULL_AUDIT_2026-09-07.md` (39/39) · `KID_UI_SIMPLIFICATION_PLAN.md` (leftovers
in `TODO.md`) · `MAZE_2_5D_TUTORIAL_PLAN.md` · `MAZE_3_COURSE_PLAN.md` ·
`MAZE_3_BLOCKLY_COURSE_PLAN.md` · `MICROBIT_STAGE_X_PLAN.md` ·
`MICROBIT_V2_HEX_PLAN.md` · `MICROBIT_STAGE_P_PLAN.md` ·
`MICROBIT_FOLLOWUPS_PLAN.md` · `RAYCAST_STAIRS_PLAN.md` ·
`RAYCAST_CEILINGS_TELEPORT_PLAN.md` · `RAYCAST_ELEVATORS_PLAN.md` ·
`RAYCAST_TUTORIALS_PLAN.md` · `THYMIO_PANEL_I18N_PLAN.md` ·
`TUTORIAL_16_FRUIT_BASKET_PLAN.md` · `TUTORIAL_HANDOUTS_PLAN.md` ·
`OPEN_WORK_2026-11-22.md` (all ticked) · `POLISH_I18N_PLAN.md` (P2.4 done
2026-12-25) ·
`WIKI_TUTORIAL_SCREENSHOTS_PLAN.md`.

**Closed, stale boxes:**
- `TUTORIAL_15_FRUIT_FUSION_PLAN.md` — U1 is unticked "in progress", but
  `build_t15` is in `tools/tutorial_reference_projects.py`, covered by
  `tests/test_tutorial_reference_projects.py`, and its checkpoint zip is in
  `wiki/downloads/solutions/`.
- `TUTORIAL_BLOCKLY_WORDING_AUDIT_2026-10-16.md` — the 32 unticked file boxes
  are Part B's list, which its own Part B section marks DONE (no "Create
  Event" left in the English or French lessons). Part D (the re-scan) is closed
  too: its own last section, "CLOSED (2026-10-16)", took it from 896 flagged
  mock blocks to 55, all checked and left as they are. (Checked 2026-12-30: no
  Portuguese lesson says "Create Event" any more; the pretend blocks of all ten
  lesson languages are guarded by `tests/test_tutorial_names_match_ide.py`.)

**Open:**
- `OPEN_WORK_2026-10-29.md` — C1–C5, all hardware.
- `DESKTOP_WEB_STYLE_PLAN.md` — a Preferences option that makes the desktop look and behave like the web
  editor (☰ menu, the web's toolbar, + in the tree, objects opening on Blocks). Written and built 2027-01-01:
  U0–U5 done; only U6, a classroom check by a person, is left. The wiki section was published 2027-01-01.
- `DESKTOP_PHONE_PREVIEW_PLAN.md` — ☰ → Preview as Tablet / Phone: the Web-style desktop takes a
  device's size and follows the web editor's phone rules. Written, accepted and built 2027-01-01 (P0–P9).
  Wiki paragraph published 2027-01-01 (live wiki `8883dae`). Open: P10 only, a person's classroom check
  beside a real phone (also `RELEASE_QA_CHECKLIST.md` §12b).
- `AUTO_UPDATE_PLAN.md` — U12 (item 10).
- `MULTIPLAYER_LAN_V2_PLAN.md`, `MULTIPLAYER_FILE_EXCHANGE_PLAN.md` — real
  two-machine QA only (items 1 and 7).
- `NOW_PLAN_2026-09-06.md` — A3.3 (Block World fps, on hold) and B1–B6 (manual
  checks, all also in `RELEASE_QA_CHECKLIST.md`).
- `BLOCK_WORLD_PERF_PLAN.md` — Phase 2 finished (2.1 rejected, 2.2 done); its follow-up is
  `BLOCK_WORLD_SPEED_PLAN_2026-12.md`, closed 2026-12-30 (frame reuse shipped; block_world_1 and 3
  back at 10 / 160, block_world_2 stays at 8 / 128).
- `RELEASE_QA_CHECKLIST.md` — the standing manual pass (55 unticked).
- `WEB_IDE_LITE_PLAN.md` — a browser-only editor for juniors/beginners (`web/`). W0–W13 done
  2026-12-14 (editors, Play, export, lessons 1–4, ten languages, tutorial round-trip, hosting docs).
  **Published 2026-12-15** at https://gabe1290.github.io/pythongm/ (wiki pushed too); next W0b
  (real Google Sites embed, a human step). Its "Where to pick up" lists the next candidates (updated 2026-12-28).
- `WEB_LESSONS_PLAN.md` — lessons 1–4 rewritten for the web editor (EN + FR). L1–L2 done 2026-12-15
  (rewritten for the new layout by WEB_DESKTOP_LOOK U7); L3 (Pong), L4 (Parent setting), L5 (Breakout) and L6 (wrap-up) done 2026-12-16 -- **closed**;
  published 2026-12-16 (Pages run 49920592155, live wiki `02bf32f`).
- `WEB_PAINT_EDITORS_PLAN.md` — drawing sprites and backgrounds in the web editor. **All units done and published 2026-12-21**: plan agreed
  2026-12-21, P0 (two bug fixes), P1 (exact pixels: `web/src/png.js`), P2 (tools and undo), P3 (the canvas and its panel), P4 (the sprite editor), P5 (frames) P6 (backgrounds: create, import, draw, rename), P7 (their tiling and tilesheet settings) P8 (a background in a room) and P9 (languages, small screens, keyboard, themes), P10 (round trip with the desktop) and P11 (lessons and wiki, EN + FR) done. Left: a person drawing on a real tablet.
- `WEB_OFFLINE_PLAN.md` — the web editor without a connection (service worker, updates, install,
  Python games offline). Agreed 2026-12-21 (recommendations taken on O1–O3); OF0 (spike), OF1 (the offline list) and OF2 (the service worker) done the same day, OF3 (the update notice), OF4 (saying where it stands), OF5 (installable), OF6 (Python games offline; fixed two HTML5 Python bugs) and OF7 (docs) 2026-12-22: **all done, published 2026-12-22**.
- `WEB_DESKTOP_LOOK_PLAN.md` — the web editor laid out like the desktop IDE. **U0–U8 done 2026-12-16**
  (toolbar with the desktop's names, asset tree, Properties pane, tabs, Default/Light/Dark themes,
  small-screen drawers, lessons 1–2 and the wiki page updated). **Published 2026-12-16** (Pages run 49833961940,
  live wiki `1c4dbba`).
- `WEB_MOBILE_LAYOUT_PLAN.md` — the web editor on a phone (one-row toolbar with a ☰ for the rest, blocks
  that fill the screen, the lesson as a sheet, drawing strips, finger scrolling in rooms, sideways phones).
  **U0–U9 done 2026-12-28, published the same day** (Pages run 52381142475, live wiki `aca569a`). Left: a
  person on a real phone (the "On a phone" section of `WEB_EDITOR_TEST_CHECKLIST.md`).

## What was deleted, and why it's safe

57 files removed 2026-09-02 (all confirmed closed against their own body
+ current code before deletion). Grouped by area — this is the
permanent record of what used to be tracked, in case anyone goes looking
for "wasn't there a doc about X":

- **Meta surveys**: the previous two "everything remaining" registries
  (`DEFERRED_ITEMS_PLAN.md` — all 13 items done; `DEFERRED_GAPS_2026_PLAN.md`
  — all 7 tiers done; `REMAINING_WORK_2026-08-15.md` — the prior version
  of this doc, all its named plans done or superseded by the entries
  above).
- **Code audits** (three successive generations — `CODE_AUDIT.md`,
  `LATENT_BUG_AUDIT_2026-06-03.md`, `FULL_AUDIT_2026-06-11.md` — plus
  `EXPORT_AUDIT_2026-07.md` and `EYEBALL_FIXES_2026-08-16.md`): every
  confirmed finding fixed and tested; `CLAUDE.md`'s "Audit-cleanup
  history" section keeps the methodology notes worth reusing.
  `FULL_AUDIT_2026-06-11.md` was the definitive 111/111-closed pass.
- **Export system**: `EXPORT_SYSTEM_STATUS.md`, `EXPORT_POLISH_PLAN.md`
  (done except a deliberately-skipped auto-updater),
  `GMK_IMPORTER_HARDENING_PLAN.md` (`treasure`/`maze_4` both back in the
  bundled samples), `web_port_plan.md` (2026-04-30, speculative
  "browser-native IDE port" sketch, never started — its core premise,
  closing the `engine.js`/desktop parity gap, is now moot per
  `tests/test_export_feature_matrix.py`).
- **Extensions**: `VOXEL_WORLD_PLAN.md` (the origin plan for what
  shipped as Block World), `BLOCK_WORLD_EDITOR_PLAN.md`,
  `BLOCK_WORLD_INFINITE_TERRAIN_PLAN.md`, the whole raycast/2.5D arc
  (`RAYCAST_2_5D_PLAN.md`, `RAYCAST_2_SAMPLE_PLAN.md`,
  `RAYCAST_HUD_PLAN.md`, `RAYCAST_DOOM_HUD_PLAN.md`,
  `RAYCAST_MINIMAP_PLAN.md`, `RAYCAST_EXTENSION_PLAN.md`,
  `RAYCAST_TUTORIALS_PLAN.md` — the 4-lesson in-app 2.5D tutorial series,
  Lessons 11-14, EN+FR, closed 2026-09-19),
  `extension_compat_2_0/PLAN.md` (+ its `compat_demo.py`/
  `project_2_0.json` fixtures — format guard shipped as v1.1.2),
  `MULTIPLAYER_LAN_PLAN.md` (the v1 spectator-only plan; v2 above is
  the live doc).
- **Asset/project management**: `ASSET_MANAGER_PLAN.md`,
  `CLEAN_PROJECT_PLAN.md` — both done, all tiers, including the shared
  Trash mechanism.
- **i18n / translations**: `I18N_CLEANUP_2026-08-06.md`,
  `I18N_UNFINISHED_2026-08-10.md`, `JA_ZH_I18N_PLAN.md`,
  `I18N_SAMPLE_GUIDES_2026-07-15.md`,
  `TRANSLATION_CATALOG_CORRUPTION_2026-08-08.md`,
  `TUTORIALS_I18N_PLAN.md`, `AI_SLOP_CLEANUP_2026-08-06.md`,
  `WIKI_COMPLETENESS_PLAN_2026-08-11.md` — all closed (pt/ja/zh at
  1369/1369 strings, 1101 previously-empty translations filled across
  de/es/fr/it/ru/sl/uk, the wiki screenshot/split/accuracy pass done).
- **Views/camera**: `VIEWS_SAMPLES_PLAN.md` — done, all 3 export
  targets.
- **Early implementation-completion reports** (2026-01-11 to
  2026-01-14, predate this repo's "plan doc + TODO.md registry"
  convention entirely — one-off "✅ COMPLETED" reports superseded as a
  *reference* by the generated wiki action pages,
  `tools/gen_action_reference.py`): `ALARM_SYSTEM_IMPLEMENTATION.md`,
  `CONTROL_FLOW_ACTIONS_IMPLEMENTATION.md`,
  `DRAWING_ACTIONS_IMPLEMENTATION.md`,
  `DRAW_LINE_SPRITE_IMPLEMENTATION.md`, `KIVY_EXPORTER_COMPLETION.md`,
  `MOVEMENT_ACTIONS_IMPLEMENTATION.md`,
  `ROOM_CONFIGURATION_IMPLEMENTATION.md`,
  `ROOM_LIFECYCLE_IMPLEMENTATION.md`, `THYMIO_ACTIONS.md`,
  `THYMIO_COMPLETE.md`, `THYMIO_EVENTS.md`,
  `THYMIO_GAMERUNNER_INTEGRATION.md`, `THYMIO_IMPLEMENTATION_STATUS.md`,
  `THYMIO_PHASE_2_COMPLETE.md`, `THYMIO_PHASE_4_COMPLETE.md`,
  `THYMIO_SIMULATOR.md`.
- **GMK-import playtest records** (historical, tied to the closed
  importer-hardening pass): `maze_1_testing_pass.md`,
  `maze_2_testing_pass.md`, `maze_3_testing_pass.md`,
  `maze_4_testing_pass.md`, `treasure_testing_pass.md`.

---

## Not part of this cleanup — living reference material, not plans

Left untouched; these aren't trackers, they're current documentation:
`README.md`, `ARCHITECTURE.md`, `CHANGELOG.md`, `CLAUDE.md` (the session
log — historical narrative; its own stale doc-path mentions inside past
session notes weren't rewritten, same reasoning as the code-comment
trade-off above), `docs/BUILDING.md`, `docs/ANDROID_EXPORT.md`,
`docs/EXPORT_TESTING_GUIDE.md`, `docs/ASSET_LICENSES.md`,
`docs/RELEASE_QA_CHECKLIST.md` (the master manual-test checklist — it
replaced the older split set `test_checklist.md` / `TESTING_CHECKLIST.md`
/ `TESTING_PRESET_CHECKLIST.md` / `blockly_editor_test_checklist.md` /
`PLATFORM_DISPLAY_CHECKLIST.md`, all removed 2026-09-11), the
`docs/USER_MANUAL*.md` / `docs/FLYER*.md` language sets, and
`docs/session-notes/*.md` + `docs/SESSION_NOTES.md` (the append-only
session log).

`TODO.md` stays the registry for small, feature-level deferred items —
this doc is for the handful of larger initiatives and for knowing, at a
glance, what's live vs. done.

## Discipline for future doc-writing

A plan doc's top-of-file Status line is a claim, not ground truth —
three were found stale during this audit (saying "not started" on work
that had actually shipped) before being deleted. When a plan doc is
truly finished: fold anything worth keeping into `TODO.md`,
`CHANGELOG.md`, or a `CLAUDE.md` session note, then delete the plan doc
rather than letting it sit as unverified "maybe still relevant" clutter.
Only keep a doc alive past its own completion if it's genuinely living
reference material (see the section above), not a snapshot of one
session's work.
