# TODO — Deferred Features

Features that are planned but not yet implemented. Anything listed here used to
either show a "Not Implemented" placeholder dialog or be a stub the user could
click and reach a dead end. To keep the IDE honest, the menu items / buttons
have been removed; the work is tracked here instead.

Add new entries at the top of each section. When you start implementing one,
move it to a feature branch and remove the entry once the feature ships.

**For the larger picture — which of the ~50 other docs in `docs/` are
still live vs. closed, and the handful of genuinely open large
initiatives (multiplayer, the 4-file split, wiki screenshots, crafting)
— see `docs/PROJECT_STATUS.md`.** This file (`TODO.md`) stays scoped to
smaller, feature-level deferred items specifically.

**2026-07-15: a now-removed plan doc triaged and sequenced this
whole registry** (small-and-ready items first, then moderate-effort ones,
then larger multi-session efforts, then explicitly-not-now items) — read
it before picking an item to work on. (That doc is itself fully done —
see `docs/PROJECT_STATUS.md`.)

---

## IDE features

### ~~Object editor: no field for an object's depth~~ (DONE 2026-12-23)

**Done:** a **Depth** spin box next to Parent in the object editor (`editors/object_editor/object_properties_panel.py`,
range -1,000,000 to 1,000,000, tooltip says a lower depth is drawn in front), translated in all eleven languages. A save
writes `depth` only when it is set or the object already had one, so other object files stay unchanged. The maze_3 and
maze_3_blockly teacher notes (lesson 6 + overview) now point to the field, and the Sokoban teacher note offers it as a
second fix for targets drawn over crates. Guard: `tests/test_object_editor_depth.py`. Original note:

Found 2026-12-06 while writing the maze_3 course (lesson 6). Objects carry
a `depth` (the runtime draws lower depths in front: maze_3's explosion is
−10, its bomb 10), it survives load/save and GMK import, but nothing in the
IDE shows or edits it: the object editor has Sprite, Solid, Visible,
Persistent and Parent, and no Depth. A student can neither see why the
explosion covers the walls nor change it. The course's teacher guide and
overview state this limit; drop that note when a Depth spin box lands
(object editor properties, written to the object JSON like `solid`).

### ~~Blockly blocks don't show or edit an action's "Applies to"~~ (DONE 2026-12-23)

Done: a generated block of an action with `supports_applies_to` (Change
Instance) ends with **Applies to:** Self / Other / Object (+ an object
drop-down, shown only for Object), saved as `target` / `target_object`
exactly as the Event List dialog does; an action with no target saves no
target keys. Lesson 6 reads it on the block. `tests/test_blockly_applies_to.py`.
Destroy keeps its hand-written self / other / object blocks.

Found 2026-12-06 while writing the maze_3 Blockly course (lesson 6). An
action's **Applies to** (`target` / `target_object`, e.g. maze_3's plate
runs *Change Instance* on **Object:** `obj_bomb`) has no field on its
Blockly block. The block KEEPS it (round trip through the real page: editing
another field or saving leaves it unchanged), but a student can neither see
nor change it there, and a block taken fresh from the toolbox applies to
Self. The lesson sends students to the Event List tab to see it. Drop that
note when blocks get an Applies-to field (Self / Other / Object drop-down).

### ~~Simplify the whole interface for 8-9 year old students~~ (DONE 2026-10-16)

`docs/KID_UI_SIMPLIFICATION_PLAN.md`'s full 5-phase proposal shipped: a
new "junior" edition tier (visual restyling, Code Editor tab hidden);
Phase 1 (Object Editor tabs curated to Blockly-only); Phase 2.5 (a
high-contrast theme, bigger default font and toolbar icons); Phase 2
(all 61 main-menu actions sorted into keep/hide, HTML5-only export,
Export Game dialog hidden); Phase 3 (a junior-sized Blockly preset,
`BlocklyConfig.JUNIOR_BLOCKS` — 46 blocks derived from the junior
tutorials, not just a subset of `get_beginner()`); Phase 4 (Blockly
workspace chrome — 11 right-click entries unregistered). Also shipped
alongside it: a "Create Sprite" action (Assets menu, all editions) and
a full junior student/teacher handout set (EN+FR, `docs/junior/`, with
editable `.odt` files; wiki pages built into `wiki/` by
`scripts/build_junior_wiki.py`; published to the live wiki since (re-checked 2026-12-25: the Junior pages
are in every wiki push from December, in all nine languages since `c6164a27`).
Fixed after first real use: the object editor's Blockly tab never
initialised when the other two tabs were removed, and the Preferences
dialog is now capped at 75% of the IDE window height.

**Still open from this work:**
- ~~A systematic screenshot pass for the bigger default font clipping
  hardcoded-pixel dialog layouts~~ **DONE 2026-11-22**: every dialog a junior
  user reaches, plus the action form of every action, built at the junior
  theme + 13 pt on a 1366x768 screen in EN and FR, with a mechanical check
  that no text widget is smaller than its text. Fixed: Create (fixed 400x150,
  unreadable), Rename (fixed 400x180), the If-condition editor (opened at 2/3
  of the screen height, rows crushed), the Show Message "Translations..." and
  If Can Push "Configure..." buttons (capped at 120 px), the Preferences
  "Browse..." button, the French Tutorials line
  (`tests/test_junior_dialog_clipping.py`). The Block World / raycast / particle
  action forms (850-900 px tall, taller than a 768 px laptop) now scroll inside
  the dialog with OK/Cancel always visible, every form capped at 90% of the
  screen (`tests/test_action_dialog_fits_screen.py`, 2026-11-22).
- The object editor's left "Standard" events panel is still shown in
  junior; deliberately left for now (user decision 2026-10-16).
- ~~The new Assets > Create Sprite menu entry is translated only in fr and
  pl~~ -- fixed 2026-11-21 with the mixin translations (all eleven languages).
- Junior handout/guide wiki pages exist in EN + FR only; the other seven
  wiki languages have none.
- Waiting on the user's review of `docs/junior/*.odt`, then fold edits
  back into the `.md` sources (`docs/TUTORIAL_HANDOUT_WORKFLOW.md`).
  Checked 2026-11-22: the only committed hand edit (`fe1d7ff9`,
  `lessons/maze2/student.fr.odt`) changed layout only -- its text is identical
  to the draft before it -- and that page-split problem was then fixed in the
  generator (`9b761d86`), so nothing is waiting to be folded back.

(Thread B, the Blockly tutorial-wording audit,
`docs/TUTORIAL_BLOCKLY_WORDING_AUDIT_2026-10-16.md`, closed the same
day — both decisions the user made there are implemented, tested, and
pushed, 896 → 55 unmatched spans, 18 commits.)

### ~~Dead config: Preferences' "UI Scale" setting is saved but never applied~~ (DONE 2026-10-18)

Found while wiring up the junior edition's visual defaults
(`docs/KID_UI_SIMPLIFICATION_PLAN.md` Phase 2.5) — unrelated to that
work, not fixed there. `dialogs/preferences_dialog.py`'s "UI Scale"
spinner wrote `appearance.ui_scale` via `Config.set_appearance_config
(ui_scale=...)`, and `Config.get_appearance_config()` read it back with
a real default (`1.0`) — but nothing in the app ever called
`get_appearance_config()['ui_scale']` and did anything with it.

**Decision: wire it up for real**, scoped narrower than "scaling fonts/
icons/spacing proportionally app-wide" (that would mean touching every
hardcoded-pixel dialog layout and toolbar icon, a much bigger and
riskier job than this spinner's own 0.5x-2.0x range implies). Instead,
reused the exact mechanism `main.py` already applies font family/size
through at startup (`app.setFont(...)`): the resolved base font point
size (junior-edition default or the user's own Font Size setting) is
now scaled by `ui_scale` before being handed to `QFont`, via a new pure
`utils.config.resolve_scaled_font_size(base_size, ui_scale)` (clamped to
a 6pt floor so an extreme 0.5x-on-8pt combination can't produce an
unusably tiny app font). Qt widget layouts generally size off the
application font, so this makes the spinner do something real without
independently rescaling toolbar icons or hardcoded-pixel layouts — an
honest, narrower scope, documented in a tooltip on the spinner itself.
Follows font family/size's own existing "takes effect after restart"
convention (never live-applied in `apply_settings()` either); only
`theme` is special-cased to apply immediately.

Caught and fixed a real bug in the first draft: the new module-level
helper function was pasted into the middle of the `Config` class body,
dedenting and silently truncating it — `get_advanced_config`/
`set_advanced_config`/`get_project_ui_state`/`update_project_ui_state`
all ended up outside the class (still syntactically valid — a bare
`@classmethod`-decorated top-level function compiles fine, so
`py_compile` didn't catch it), breaking `Config.get_advanced_config()`
and crashing the Preferences dialog's `load_current_settings()` outright.
Caught immediately by the full `test_allow_multiple_instances_setting.py`
suite (12 failures), not by the new targeted tests — same lesson as the
multiplayer `connection_lost` landmine documented elsewhere in this repo's
session notes: run the whole suite after any edit to a large class-based
module, not just the tests aimed at the change.

`tests/test_ui_scale_preference.py` (10 tests): the scaling helper's
behavior incl. the floor clamp, an AST-based check that `main.py`
actually calls it (mutation-resistant — a commented-out call wouldn't
satisfy a plain string-presence assertion), and a mocked-`save()`
round-trip through `Config`. Full suite: 6268 passed, 0 failed.

### ~~Blockly: generated/custom blocks never localize, in any non-English language~~ (DONE 2026-10-18, French only — see follow-up below)

Found while re-investigating `docs/TUTORIAL_BLOCKLY_WORDING_AUDIT_2026-10-16.md`'s
C1 (confirmed empirically, not inferred): every action in `GENERATED_ACTION_NAMES`
(`if_collision`, `test_instance_count`, `start_block`, `end_block`,
`else_action`, `restart_game`, every Drawing/Game/Particles/Views action
from this week's category-mismatch work — 79 entries) rendered with
identical, English-only block text regardless of the IDE's selected
language. Root cause: `editors/object_editor/blockly_widget.py`'s
`_register_custom_blocks()` pushed each `ActionType.display_name`/
`description`/parameter `display_name` straight from the Python
`ACTION_TYPES` dict (always English, no language parameter anywhere in
the call) to `blockly_workspace.html`'s `registerCustomBlocks()`, which
builds every block's label and field text directly from those raw
strings — zero `getBlockMessage()`/`BLOCKLY_LANG` lookups anywhere in
that function. Separate table/surface from `config/blockly_translations.py`
(the "Configure Action Blocks" dialog, fixed earlier the same day) —
the two translate the same action name independently.

**Decision: direction (a)**, a per-language table — reusing the existing
generic `registerCustomBlocks()` pipeline (no new JS, no per-block
duplication) by substituting translated strings into the same JSON
fields on the Python side before sending; `blockly_workspace.html`
needed zero changes. New `config/blockly_generated_block_i18n.py`
(`ACTION_TRANSLATIONS`, `PARAM_LABEL_TRANSLATIONS`, English-falling-back
lookup functions), wired into `_register_custom_blocks()`.

**Scoped to French only this pass**, matching this project's established
"French first, English-fallback the rest" precedent. The action-level
`display_name`/`description` text (79 actions) cost nothing fresh — every
one already had a real French translation in either
`config.blockly_translations.BLOCK_TRANSLATIONS` (31, from the Configure
dialog fix — Game/Views/Particles/Timing actions are both dialog-listed
*and* canvas-generated) or `tools/action_ref_i18n.py`'s `ACTIONS_FR` (the
other 48, the wiki action reference) — ported mechanically, not
retranslated. Parameter FIELD labels had no existing source anywhere, but
collapsed from 181 per-action-param instances to 119 DISTINCT English
strings (many actions share "Speed"/"Object"/"X"/"Y" etc.), making fresh
translation tractable in one sitting.

**Since done (checked 2026-12-25):** generated blocks are translated in all eleven languages
(`BLOCKLY_WORKSPACE_LANGUAGES`, falling back to `config/ui_names`; e.g. de *Geschwindigkeit setzen*,
ja *速さを設定*); the paragraph below is the original note.

**Follow-up, not done here:** the other 9+ shipped languages (de/uk/ru/
it/es/pt/sl can mechanically reuse their own `tools/action_ref_i18n.py`
`ACTIONS_<LANG>` table for the action-level half exactly as fr did here —
zero fresh cost there; ja/zh/pl have no existing action-reference
translation at all, so even that half would be fresh work for those
three). Every language's 119 param labels need fresh translation
regardless — there is no existing source for them in any language yet.
Budget per language roughly like the param-label set here (tractable in
one sitting) plus however many of the 79 action-level pairs that
language's own `tools/action_ref_i18n.py` table is missing (check via
the same 3-way cross-reference script this session used: `BLOCK_
TRANSLATIONS` → `ACTIONS_<LANG>` → fresh).

`tests/test_blockly_generated_block_i18n.py` (8 tests): 100% coverage of
the 79 actions / 119 param labels, English/unknown-language fallback, a
real `BlocklyWidget` driven with French active asserting the actual JSON
payload `_register_custom_blocks()` sends contains translated text, and
a confirmation hand-written blocks (already correctly localized via
`BLOCK_MESSAGES`) are unaffected. Full suite: 6276 passed, 0 failed.

### ~~Blockly toolbox: "Particles" and "Views" are stray categories too~~ (DONE 2026-10-16)

Done as `docs/BLOCKLY_REMAINING_CATEGORY_ISSUES_PLAN.md` Issue A: both
promoted from stray, uncolored, category-gating-exempt dynamic categories
to real, colored ones, same mechanism as "Game". 7 of 10 presets needed
the new categories added to `enabled_categories` to avoid losing
visibility; see the plan doc for the full writeup.

### ~~Blockly presets: generated blocks silently hidden by a missing category~~ (DONE 2026-10-16)

Done as `docs/BLOCKLY_REMAINING_CATEGORY_ISSUES_PLAN.md` Issue B. The
repo-wide audit found 6 `BlocklyConfig` presets plus the plugin-loaded
`"thymio"` preset missing `"Control"`/`"Timing"`/`"Score/Lives/Health"`
despite enabling their blocks (`get_platformer` was only the first one
noticed, not the only one) — fixed in all 7; see the plan doc for the
full catalogue and the permanent regression test that now audits every
preset × every category unscoped.

### ~~Blockly toolbox: `text`/`text_join` value blocks are unreachable~~ (DONE 2026-10-16)

Done as part of `docs/BLOCKLY_CATEGORY_MISMATCH_2026-10-15.md` "Resolution,
part 2": given their own always-on "Text" category (`#4FA8A8`), the same
precedent as the unconditionally-appended `Math`/`Logic` categories, added
to both the generated `categories` dict and the static pre-load toolbox.

### ~~Consolidate the two export UIs~~ (DONE 2026-07-12)
- Done: File → Export Project… (Ctrl+E) and Build → Export Game… both
  open the single registry-driven dialog. ExportProjectDialog (and the
  never-referenced BuildProjectDialog) were retired; its distinct
  targets became registry entries (`kivy_project`, `source_zip`), its
  Export Options checkboxes moved into the unified dialog (and now
  reach the desktop/Android runner shells, which had L9's hardcoded
  dict), and its host-OS desktop routing moved to
  `export.registry.desktop_exporter_for_host`. The M13/L8/L9 audit
  tests were migrated to the consolidated path
  (`test_export_dialog_routing/options.py`,
  `test_audit_project_dialogs.py`, `test_desktop_export_host_routing.py`).

### ~~Find / Find and Replace~~ (DONE 2026-07-16, code editor scope)
- Done (deferred-items plan tier 2, item 5): `Edit → Find...` (Ctrl+F) and
  `Edit → Find and Replace...` (Ctrl+H) restored, wired exactly where the
  rc.11 cleanup (`77e9dbf`) removed them. New `dialogs/find_replace_dialog.py`
  (`FindReplaceDialog`) is a non-modal find/replace bar — case-sensitive and
  whole-word toggles, wraparound Find Next/Previous, Replace (only acts on a
  selection that's a live search match, then advances), Replace All (uses the
  standard Qt `while edit.find(text): cursor = edit.textCursor();
  cursor.insertText(replacement)` idiom, which can't loop forever even when
  the replacement text contains the search text, e.g. `cat` → `cats cat`).
  `core/ide_window.py`'s new `_find_target_text_edit`/`_show_find_dialog`
  reuse the existing `_active_editor()` dispatch (same one Undo/Redo/Cut/
  Copy/Paste/Duplicate already use) and reuse a single dialog instance
  across repeated Ctrl+F presses, rebinding its target each time. Regression:
  `tests/test_find_replace.py` (20 tests) — the dialog's search/replace logic
  against a real `QPlainTextEdit`, plus the IDE-level dispatch via the
  established `PyGameMakerIDE.method(stub, ...)` unbound-call pattern.
- **Scoped narrower than the original note, intentionally — then extended
  2026-10-18.** Initially only `editors/script_editor.py`'s `QPlainTextEdit`
  was wired up. ~~"Room editor scripts, event scripts" (the `execute_code`
  action's `QTextEdit`... a modal per-action dialog, not an editor tab
  `_active_editor()` can see)~~ **DONE.** Investigation found the lead was
  partly stale: the dialog a regular (non-Thymio) object's execute_code/
  execute_script action actually opens is `events/action_editor.py`'s
  `ActionConfigDialog` (via `events/conditional_editor.py`'s
  `create_action_dialog`), not `GM80ActionDialog` — that one is Thymio-
  extension-only (`editors/object_editor/gm80_action_dialog.py`). Both are
  real, separate modal `QDialog`s with a bare `QTextEdit` for "code" (and,
  for `ActionConfigDialog`, "text") parameters, and both have the identical
  problem: being modal (`exec()`/`setModal(True)`), the main IDE window's
  Edit > Find... action (`Qt.WindowShortcut` context) can never fire while
  either is open, no matter how `_active_editor()` were extended — a
  dialog-owned `QShortcut` is the only way to reach it. Fixed both: each
  now installs its own Ctrl+F/Ctrl+H `QShortcut` (`_install_find_replace_
  shortcuts`), targeting whichever of its own multi-line param widgets
  currently has focus (falling back to the first one), reusing the exact
  same `dialogs/find_replace_dialog.py` `FindReplaceDialog` the script
  editor does — no changes needed to that dialog itself, since both
  `QTextEdit` and `QPlainTextEdit` already share the same `find()`/
  `textCursor()` interface it relies on. `tests/
  test_find_replace_action_dialogs.py` (12 tests) covers both dialogs:
  target resolution (code param present/absent, focus preference across
  more than one multi-line param), the shortcut actually firing, a
  no-target no-op (not a crash), and dialog-instance reuse across repeated
  presses. ~~**Still not covered: project-wide search (asset names,
  identifiers)**~~ **DONE 2026-10-22.** `Edit → Find in Project...`
  (Ctrl+Shift+F, `core/ide/_edit_actions.py`'s `find_in_project`) — a new,
  separate search surface (not a Find/Replace extension) covering every
  asset name, object field (sprite/parent/mask, collision target), action
  name and parameter (including inside nested `then_actions`/
  `else_actions`/`sub_actions` and the `keyboard`/`keyboard_press`/
  `keyboard_release` container events), room field (background, instance,
  tile), and script code (line-numbered) across the whole project.
  `utils/project_search.py`'s `search_project()` is the pure walker (a
  deliberately separate tree-walk from `utils/asset_usage.py`'s typed
  exact-match lookups, to avoid risking that module's tested behaviour);
  `dialogs/project_search_dialog.py` is a non-modal, rebound-on-each-show
  dialog (same pattern as `FindReplaceDialog`) with a 250ms debounced live
  results list and double-click-to-open via the existing
  `on_asset_double_clicked` dispatch. Known limitation, inherent to static
  analysis: a reference built up at runtime inside `execute_code`/
  `execute_script` (string concatenation, a variable) can't be found, only
  literal text. `tests/test_project_search.py` (26 tests).

### ~~Asset Manager~~ (DONE 2026-08-09, all 4 tiers)
- Was: `Tools → Asset Manager...`.
- Scope: bulk operations on assets (rename, move, delete in batch), search and
  filter, usage tracking ("which rooms / objects use this sprite?"), and
  unused-asset cleanup.
- **"Move" scoped out**: the app's asset model has no folder hierarchy (each
  category is a flat list), so there's nothing a bulk move would relocate
  between — dropped rather than inventing a folder system to give it meaning.
  ~~Batch rename deferred as its own separately-schedulable feature (a
  different UI shape than delete's uniform "remove all of these").~~
  **DONE 2026-10-18.** New `widgets/asset_tree/asset_dialogs.py`'s
  `BatchRenameDialog`: one editable "New Name" row per selected asset,
  pre-filled with its current name, plus an optional "Find/Replace in
  names" helper that rewrites every row at once — covers both "type each
  new name by hand" and "substitute a common substring across many"
  without forcing a choice, which is what made this a genuinely different
  UI shape from delete's uniform confirmation. Live validation (per-name
  format, no two rows landing on the same new name, no collision with an
  unchanged batch row or with an asset outside the batch) disables OK
  until clean. `AssetTreeWidget.bulk_rename_selected` wires it into the
  same reduced multi-select context menu `bulk_delete_selected` already
  uses, and applies each changed row through the identical
  `AssetOperations` rename path (`perform_asset_rename`/
  `get_updated_asset_data`/`refresh_asset_item_after_rename`) a single
  rename uses — a single selected item still falls through to the
  ordinary single-asset rename dialog. **Documented limitation, by
  design, not a bug:** a chain/swap rename within one batch (row A's new
  name equal to row B's CURRENT name, where B is itself being renamed
  away) is rejected as a plain external-name collision rather than
  silently mis-applied — supporting it correctly needs a two-phase apply
  (temporary names first), which the common case (parallel renames, e.g.
  a shared-prefix substitution) doesn't need; do two separate batch
  passes for that instead. `tests/test_asset_tree_bulk_rename.py` (17
  tests): the dialog's validation/find-replace logic in isolation (no
  live project needed, `name_exists_fn` injected), the documented
  chain-rename rejection, and a real `AssetTreeWidget` + `ProjectManager`/
  `AssetManager` round-trip against a real temp project (single-selection
  fallback, multi-selection apply, cancel-does-nothing).
- Shipped: `utils/asset_usage.py` usage tracking, wired into the delete
  confirmation (Tier 1); `AssetTreeWidget.apply_asset_filter` name-substring
  filter box (Tier 2); `ExtendedSelection` multi-select + one combined
  confirmation for bulk delete (Tier 3); `UnusedAssetsDialog` / Tools → Find
  Unused Assets… (Tier 4). Every delete (single or bulk) is trash-backed
  (item 10.5 in the deferred-items queue).

### ~~Clean Project~~ (DONE 2026-08-09, all 3 tiers)
- Was: `Tools → Clean Project`.
- Scope: remove temporary files, delete unused assets, clean build artifacts,
  shrink project size. Investigation found rollback-snapshot cleanup already
  happens automatically (`ProjectManager._sweep_orphan_snapshots`, on every
  load) and the `__pycache__`/`.pyc` workaround this entry used to describe
  cleans *this dev repo*, not a saved game project (project code lives as
  strings inside `project.json`, never as importable `.py` files under a
  project directory — doesn't apply to a shipped project at all).
- Shipped: `utils/project_cleanup.py`'s `.tmp`-orphan sweep (Tools → Clean
  Project, permanent removal — never routed through the asset system in the
  first place); `find_orphaned_physical_files`, the inverse of Asset
  Manager's unused-*entry* detection (files on disk with no `project.json`
  entry); `OrphanedFilesDialog` / Tools → Find Orphaned Files…, trashed via
  its own separate `.trash_orphaned_files/` store (not the asset Trash —
  these files have no asset entry for `AssetManager.delete_asset`'s restore
  path to operate on safely).

### ~~Standalone executable build (Build Game / Build and Run)~~ (DONE
2026-07-16, deferred-items plan tier 2, item 7 — closes tier 2)
- Done: `Build → Build Game...` (F7) and `Build → Build and Run` (F8)
  restored, exactly where the rc.11 cleanup (`77e9dbf`) removed them
  (menu entries, actions, and the `has_project` enable/disable wiring).
  Confirmed the plan's prediction — "wiring a menu action + progress UI
  around an existing capability, not new export infrastructure": both
  are thin shells (`build_game`/`build_and_run` → shared `_build_desktop`)
  around the exact same `export.registry.desktop_exporter_for_host` +
  `_run_export_with_progress` machinery the Export Game dialog's Windows/
  macOS/Linux entries already use — same PyInstaller-based exporter
  classes, same progress dialog, same host-OS artifact selection (exe /
  ELF binary / `.app`, since PyInstaller can't cross-compile). `Build and
  Run` additionally launches the freshly-built artifact, via one new
  optional `on_success` callback parameter added to
  `_run_export_with_progress` (called after a successful build,
  regardless of the "open output folder?" answer; `None` for every
  existing caller, so no behaviour change there) — `_launch_built_game`
  locates the artifact by re-deriving its exact filename from the same
  `re.sub(r'[^A-Za-z0-9_]', '_', project_name)` sanitizer each exporter's
  `_create_spec_file` already uses, rather than scanning the output
  directory. Regression: `tests/test_build_game.py` (16 tests) — routing
  (`_build_desktop` picks the right exporter class, threads output dir/
  checkbox options through, no-op on no-project/cancelled-dialog),
  `_launch_built_game`'s per-platform path construction against real
  temp files, and a from-scratch `on_success` integration test that
  exercises the real `_run_export_with_progress` with a fake exporter
  (a real `QThread`-driven version would be non-deterministic in a test,
  so `ExportThread` is swapped for a `QTimer.singleShot(0, ...)`-based
  stand-in that preserves the real "thread starts, then exec() blocks
  until the completion signal arrives" ordering — completing the signal
  before `exec()` starts would hide an unshown dialog and hang the
  subsequent `exec()` forever, a real trap worth documenting for anyone
  else testing this method).
- Kept out of scope, per the original note: Android `.apk` (handled
  separately by `export_android_apk`/the Kivy export path, already a
  dedicated Export Game dialog entry) and iOS.

### ~~Object test runner ("Play Object" button)~~ (DONE 2026-07-15)
- Done (deferred-items plan tier 1): a "▶ Play Object" toolbar button in the
  Object Editor (`editors/object_editor/object_editor_main.py`) emits
  `test_object_requested(name, data)`; `core/ide_window.py`'s
  `PyGameMakerIDE.test_object` builds a throwaway temp project (just the
  object + its sprite, if any, copied alongside it + one small test room)
  and launches it through the *same* subprocess-supervision path Test
  Game uses (`_run_project_json`, factored out of `test_game` so both
  share it rather than duplicating the Popen/stderr-capture/QTimer-polling
  logic) — the real runtime, not a simulation. The temp dir is cleaned up
  in `_drain_game_stderr` (which both the normal-exit and manual-stop
  paths already call), so a Play Object run can't leak a temp directory
  either way. Tests the editor's live in-memory state, not a saved
  project — no save/validate step, matching a "quick preview" workflow.
  Other object types the tested object references (e.g. a collision
  event against `obj_enemy`) won't exist in the throwaway project, so
  those specific events won't fire — an accepted isolation limitation,
  not a bug.
- Regression: `tests/test_play_object.py` (guards, temp-project building,
  sprite copying, missing-sprite-file degradation, cleanup). The
  `test_game`/`_run_project_json` split required updating 3 pre-existing
  tests' lightweight stubs (`test_audit_ide_window_leaks.py`,
  `test_test_game_editor_sync.py`, `test_open_editors_composite_key.py`)
  to also provide the newly-factored-out method — same "give the stub
  every attribute the real method body touches" convention those tests
  already used for `_drain_game_stderr` etc.

### ~~Generic asset-type editor fallback~~ (DONE 2026-07-15)
- Done: `sounds`, `backgrounds`, and `fonts` now have minimal form editors
  (`editors/sound_editor.py`, `editors/background_editor.py`,
  `editors/font_editor.py`), following the `scripts` editor's template —
  a thin `BaseEditor` form, not a re-import surface. Sound adds a Play/Stop
  preview button (`pygame.mixer`); background adds a read-only image
  preview (since 2026-12-11 a full paint editor, `editors/background_editor/`,
  docs/BACKGROUND_EDITOR_PLAN.md); font adds a live sample label. Wired into
  `on_asset_double_clicked`'s dispatch and `_canonical_category` (the
  singular→plural rename-signal mapping — missing this would silently
  break the open-tab-on-rename path). Round-trip + no-dirty-on-load
  regression tests: `tests/test_asset_type_editors.py`.
- ~~New finding, not fixed: nothing reads a font asset's `font_name`/
  `size`/`bold`/`italic` back~~ **DONE 2026-07-16.** `GameInstance` gained
  `_resolve_draw_font` (looks `self.draw_font` up in
  `project_data['assets']['fonts']`, builds/caches a real
  `pygame.font.Font`/`SysFont` honoring family/size/bold/italic, falls
  back to the old hardcoded 24pt default when unset or missing) and
  `_align_text_pos` (shifts the blit position per `draw_halign`/
  `draw_valign`, which were also being stored and never read).
  `_font_cache` is now keyed by `(family, size, bold, italic)` instead of
  just `size`. `_draw_text`/`_draw_scaled_text` call both. Regression:
  `tests/test_draw_font_rendering.py` (14 tests) — end-to-end cases render
  onto a real `pygame.Surface` and inspect actual pixel bounding boxes
  (`Surface.blit` can't be monkeypatched), confirming alignment shifts and
  that a bigger font asset genuinely produces wider glyphs.
- ~~Formalizing the registration so a future new asset type fails loudly at
  startup (instead of silently at click time)~~ **DONE 2026-09-09.** New
  `ASSET_TYPE_REGISTRY` (`widgets/asset_tree/asset_utils.py`) is the single
  source for all 8 asset types (plural key -> singular + editor method) —
  it replaces three lists that had already drifted independently:
  `on_asset_double_clicked`'s if/elif chain, `_canonical_category`'s own
  singular->plural dict, and `get_asset_categories` (which turned out to be
  missing "playgrounds" entirely and, checked via grep, was never actually
  called by anything). `on_asset_double_clicked` (`core/ide/_assets.py`)
  and `_canonical_category` (`core/ide/_editor_lifecycle.py`) both now
  derive from the registry instead of keeping their own copy.
  `PyGameMakerIDE.__init__` calls the new
  `AssetsMixin._verify_asset_editor_registry()` first thing, which raises
  `RuntimeError` naming any registered `editor_method` that doesn't exist
  on the class — a typo'd or forgotten editor method now crashes the IDE
  at startup instead of a new asset type silently doing nothing on its
  first double-click. `tests/test_asset_type_registry.py` (9 tests,
  including a direct mutation-style proof the startup check actually
  raises); two of `tests/test_asset_type_editors.py`'s pre-existing tests
  updated off stale source-string matching onto the registry itself.
- The create-asset fallback in `widgets/asset_tree/asset_tree_widget.py`
  (logs and returns silently when no `create_asset` handler is reachable)
  is a different kind of gap — a missing Qt ancestor-widget wiring, not a
  per-asset-type registration miss, since `create_asset` already works
  generically for any category via `create_asset_data_template`. Left as
  a warning log; not the same bug class as the fix above.

### ~~UI metadata coverage for runtime actions~~ (DONE 2026-08-15, re-verified 2026-09-02 — all 5 named items closed)
- The runtime knows ~207 actions (executor `execute_*_action` methods +
  modular handlers in `runtime/action_handlers/`); the UI-side
  `events/action_types.py` registry covers them progressively. After the
  rc.12 bulk-add + the 2026-06-05 "safe bucket" sweep, the *executor*
  handlers split as: covered (or aliased) vs. intentionally deferred.
- **2026-06-05 sweep (for 1.0):** added the "safe & worth it" bucket —
  30 working actions that lacked metadata (draw_text/lives/set_draw_font
  first, then draw primitives rectangle/circle/line/ellipse/arrow/sprite/
  background/variable/health_bar, set_alpha/color/image_index/image_speed,
  start/stop_animation, the test_*/check_* conditionals, stop_sound,
  move_towards_point, open_webpage, show_info, set_room_caption). All
  verified against their runtime handlers' params; edit dialogs round-trip.
- **2026-08-14 — the functional check, done.** Investigated each of the five
  items this entry named, per its own instruction:
  - **`execute_script` — already DONE, this entry was stale.** It's been
    registered in `events/action_types.py` (line ~1517) all along, with a
    real end-to-end path: the Asset Tree already treats `scripts` as a
    creatable asset type, `editors/script_editor.py`'s `ScriptEditor` edits
    a named script's code, and `execute_execute_script_action` runs it via
    a real `exec()` with `self`/`game`/`argument0-4`/`keyboard` bound —
    functional, and per this repo's session notes, already ported to Kivy
    export too (`execute_script` got the same exec()-based rewrite
    `execute_code` did, 2026-08-09). Nothing to do; corrected here so this
    entry stops claiming otherwise.
  - **`save_game`/`load_game` — DONE 2026-08-14, now registered.** Both
    handlers were already substantially real (real JSON save/restore of
    room/score/lives/health/global vars/instances, matched by
    `object_name` with a real fix for the N-same-object-instances collapse
    bug). One genuine dead path found and fixed: loading a save whose room
    differed from the current room set `instance._load_room_name`/
    `_load_instances`, attributes `runtime/game_runner.py` never read —
    confirmed by grep, so a cross-room load silently did nothing beyond a
    log line. Fixed by routing through the same deferred
    `instance.goto_room_target` flag every other room-changing action
    already uses (`GameRunner.update()`'s existing branch, which calls
    `change_room` synchronously); a new `_pending_load_instances` rides
    alongside it and is restored right after `change_room` returns. Now
    registered in `events/action_types.py` (category "Game", one
    `filename` string param, matching `open_webpage`/`set_room_caption`).
    Desktop-runtime-only for now (same as many already-registered
    actions) — no Kivy/HTML5 export codegen exists yet, and no bundled
    sample uses either action, so this doesn't regress the export
    feature-parity matrix; picking up export codegen is ordinary
    "long-tail action coverage" work, not a blocker for UI registration.
    `tests/test_save_load_game.py` (6 tests) drives a REAL `GameRunner`
    through actual frames (same discipline as
    `test_room_background_scroll_actions.py`'s maze_3 proof) — same-room
    restore, the previously-dead cross-room restore, a nonexistent-room
    save (must not crash), and score/lives/health/global-variable
    round-trip. Suite 2897 → 2903 passed, 0 failed.
  - ~~**Particle system and timelines — confirmed still genuinely
    non-functional...**~~ **DONE 2026-08-15** (Tier 5 of a now-removed
    plan doc, all 3 phases, re-verified against current code 2026-09-02 —
    this entry was stale). `runtime/game_runner.py` now has a real
    `GameInstance.update_particle_system()`/`update_timeline()`/
    `render_particles()`, called from the main loop every frame; all 14
    particle/timeline actions are registered in `events/action_types.py`
    (categories "Particles" + "Timing"); both export targets have codegen.
    `tests/test_particle_timeline_engine.py` +
    `tests/test_particle_timeline_action_registration.py`.
  - ~~**`show_video` — confirmed still genuinely incomplete...**~~ **DONE
    2026-08-15** (Tier 2.4, re-verified 2026-09-02). Registered in
    `events/action_types.py` with an honest description ("opens in your
    system's video player, not in-engine playback");
    `splash_show_video`/`splash_show_webpage` folded into
    `show_video`/`open_webpage` via `ActionExecutor.ACTION_ALIASES`.
    `tests/test_show_video_action.py`.
- **Room-background/scrolling actions (set_background*, set_room_speed,
  set_room_persistent) — DONE 2026-08-09.** All four registered in
  `events/action_types.py` (category "Room"), each actually finished
  first: `set_room_speed` was already fully functional (just unregistered);
  `set_background_color`'s `show_color` and `set_background`'s `foreground`
  were accepted-and-discarded params, now wired onto new `GameRoom`
  attributes (`show_background_color`, `background_foreground`) with real
  rendering support; `set_room_persistent` set a flag nothing ever read
  (`GameRoom.persistent`) — `GameRunner.change_room` reused
  `self.rooms[room_name]` forever, so every room was accidentally
  persistent regardless of the flag. Fixed with real GameMaker semantics:
  a room now rebuilds fresh from its authored layout on every revisit
  unless explicitly marked `persistent: true` (deliberately NOT applied to
  `restart_game`, which already unconditionally rebuilds every room — a
  full restart stays a hard reset). This surfaced a real regression in
  `maze_3`/`maze_4` (the only samples with real backtracking via
  `previous_room`/`next_room`): their `obj_diamond` collectibles would
  have respawned on backtrack. Fixed by marking every room in both
  samples `persistent: true`. See the deferred-items-plan-style
  planning in the session notes for the full design tradeoffs (an
  `EnterPlanMode` session, including a Plan-agent validation pass that
  traced the actual `change_room` body and audited every sample for
  revisit paths). Coverage: `tests/test_room_background_scroll_actions.py`
  (15 tests, including an end-to-end proof driving a real `GameRunner`
  through the actual `maze_3` sample — collect a diamond, backtrack via
  `previous_room`, return via `next_room`, assert it's still gone).
  **Kivy/HTML5 export codegen for these 4 actions — DONE 2026-08-10**
  (was deliberately deferred, matching the `goto_room` `fade`-transition
  precedent, until picked back up in a follow-on session). Kivy: two
  commits — `set_room_speed`/`set_background_color`/`set_room_persistent`
  first (`Scene.room_speed` replaces the hardcoded 60.0 baseline
  `GameObject._process_movement` scales hspeed/vspeed by; `GameApp`
  gained a `_room_cache` so a persistent room's scene instance is reused
  across a revisit — Kivy previously always rebuilt every room, the
  opposite default from what desktop's fix established), then
  `set_background` on its own (a dedicated `_bg_image_group`
  `InstructionGroup`, independent of the room's baked background,
  supporting dynamic image swap/tiling/scroll/foreground). HTML5: one
  commit for all four (no per-project codegen step there at all — the
  whole project JSON is embedded as `gameData` and `engine.js`'s
  `executeAction` reads params generically at runtime, so the work is
  entirely inside `engine.js`; HTML5 had the OPPOSITE persistent-room bug
  from Kivy, reusing every room forever, fixed with the same
  visited+persistent reuse contract). Both targets' `restart_room` forces
  a fresh rebuild of the current room specifically (needed since its
  target IS the current room, which the normal cache-then-reuse flow
  would otherwise immediately re-cache); HTML5's `restart_game` needed no
  change (`window.location.reload()` already discards everything).
  `set_room_speed` means something different per target — desktop/Kivy
  scale real movement velocity (dt-scaled on Kivy, direct step-rate on
  desktop); HTML5's loop isn't dt-scaled at all, so it scales hspeed/
  vspeed's final per-tick delta by `roomSpeed/60` instead, a documented
  approximation rather than a full step-rate throttle. Coverage:
  `tests/test_kivy_room_actions.py` (26 tests, incl. a real headless
  execution of the generated `main.py`'s `GameApp` for the room-cache
  reuse logic) and `tests/test_html5_room_actions.py` (16 tests,
  structural + a real export round-trip — no Node.js in CI). Full suite
  2451 → 2493 passed, 0 failed across the three commits.
- ~~**Views/camera**~~ **DONE (2026-07-15, residual limitation closed
  2026-08-15).** (Its own now-removed plan doc's status line had
  said "done, Phase 1+2 complete" since 2026-07-15 — this entry's stale "IN
  PROGRESS" header was never updated to match). Done: HTML5 8-view camera
  (`552a9bc`, Chromium-verified); `enable_views`/`set_view` **registered** in
  `events/action_types.py` (category "Views"); 3-target parity test
  (`df0a3e9`); the `views_1` sample (`fc37aea`). State by target: **desktop ✅,
  HTML5 ✅ (multi-view: per-view clip+translate), Kivy/Android ✅ (multi-view:
  the room renders into an Fbo and each visible view blits its region into its
  screen port via tex_coords; the OS window is sized to the view, not the room,
  so the camera shows a true scrolling slice).** Non-views Kivy rooms keep the
  original child-widget path untouched. `tests/test_kivy_views.py` covers
  single- and multi-view. The `enable_views`/`set_view` actions are now emitted
  by the Kivy code generator too (via `scene.set_views_enabled`/`apply_set_view`),
  so runtime camera reconfiguration works. The former residual limitation (the
  Fbo render target was built only at room construction, so enabling views
  purely via a runtime action on a non-views room silently never rendered) is
  now fixed — `_ensure_views_fbo()` lazily builds it from `set_views_enabled`
  too; see the 2026-08-15 session notes and
  `tests/test_kivy_views_fbo_retrofit.py`. Both `views_1` (single scrolling
  camera) and `views_2` (split-screen multi-view) samples ship.
- Recipe for adding more: see the comments at the bottom of
  `events/action_types.py` and the survey script that lived briefly at
  `.scratch_find_missing_actions.py` (removed after the bulk pass).
- ~~A future cleanup might generalise `get_action_type` to fall back
  through `ActionExecutor.ACTION_ALIASES` so legacy/alternate action
  names resolve to a single ActionType without duplicate entries.~~
  Scheduled: Tier 1.2 of a now-removed plan doc.

### GMK importer hardening (post-1.0) — ✅ DONE 2026-07-16
- **Closed.** `treasure` and `maze_4` are back in the bundled set after a
  full user playtest: 15 findings, 12 real bugs fixed with regression tests
  (GM "Applies to" targeting never imported, sprite Transparent flag, GM
  Sleep mis-mapped to a conditional, question-chain conditional scoping,
  nokey-before-step event order, destroy_at_position bbox containment,
  execute_script editor UI, HUD relative draws, change_instance motion,
  collision-context targeting, room_order-vs-IDE-reorder), 2 faithful
  imports of the original game's own quirks, 1 self-inflicted regression
  reverted. maze_4 carries one documented `snap_to_grid` wall hand-patch;
  treasure none. Historical notes
  below retained for context.
- During rc.12 user-testing the **`treasure.gmk`** and **`maze_4.gmk`**
  samples both exposed importer issues the IDE could only partially
  round-trip — the imported projects loaded but had bad action
  parameters, sprite issues, and half-converted events that produced
  confused state and save errors in the editor surface. Both samples
  were dropped from the bundled set (treasure in commit d3fd71a,
  maze_4 in the commit that adds this entry); they can be
  reintroduced once the importer is hardened.
- **2026-07-16 update:** both `.gmk` sources recovered from git history
  (they were committed once, then untracked when native project folders
  became the shipping format — never actually lost) and re-imported
  fresh. Result: **zero unmapped-action stubs, expected asset counts,
  for both** — a strong sign the importer has closed most of its gaps
  since rc.12 (from general `GM_ACTION_MAP` work over the following
  months, not anything specific to these two samples). Pinned by
  `tests/test_gmk_treasure_maze4_import.py`. *(Superseded: both were
  re-added on 2026-07-16 after the playtest above; re-checked 2026-11-22 --
  tests, asset references, a 900-frame scripted play with no errors, HTML5 and
  Kivy exports all clean.)* ~~**Not yet re-added to the
  bundled set**~~ — a clean unmapped-action result isn't proof of full
  correctness; still needs a visual playtest / test-game smoke run /
  asset-reference check before shipping. See the plan doc for detail.
- The earlier hypothesis that only treasure was affected (because
  it's the only one using project-level scripts) was wrong: maze_4
  has no scripts but still imports with significant gaps. The
  importer issue is broader than first scoped — likely action-
  parameter parsing across a wider feature set than the smaller
  maze_1..3 samples happen to exercise.
- TODO once we have time for it:
  - Regenerate `examples/treasure/` and `examples/maze_4/` from the
    `.gmk` originals (regen path documented in `examples/README.md`).
  - For each, compare against the in-game behaviour of the original
    `.gmk` — e.g. via GameMaker 8.x if available, or by inspecting
    the `.gmk` binary structure with `importers/gmk_parser.py`.
  - Catalog every action whose parameters didn't survive the
    conversion. Likely categories:
      * Action parameter keys renamed (GameMaker had positional
        args; pygm2 expects named) — most-likely root cause
      * Sprite / object references renamed silently when assets had
        case-conflicting or whitespace-bearing names
      * Project-level scripts (`treasure` only) — code that
        references GameMaker built-ins not implemented in the pygm2
        runtime
      * Draw events using `draw_self`, `draw_sprite_ext`, etc.
        without matching UI metadata (the metadata gap is tracked
        separately above)
  - Each finding gets a separate fix in `importers/gmk_*.py` and a
    regression test under `tests/test_importers/`.
  - Consider building a side-by-side diff tool: import a `.gmk`
    twice (once raw, once after each fix) and diff the resulting
    `project.json` trees so regressions in the importer surface as
    review-blocking diffs in CI.
- The maze_1..3 samples shipped clean enough for rc.12 user
  testing — the issue compounds with project complexity
  (room/object count, action variety), so the smaller samples may
  hide the same bugs rather than truly being unaffected. Worth
  re-validating the maze_1..3 imports as part of the eventual
  hardening pass.
- **Concrete findings from rc.12 maze_1 testing pass — RE-VERIFIED
  2026-07-16, both are original-game data, not importer bugs (see
  the raw-byte verification method used to close it):**
  - ~~The importer mistranslated `if_previous_room_exists` into
    `if_next_room_exists`...~~ **Not an importer bug.** Dumped the raw
    parsed `GmkAction` records directly (bypassing the converter): the
    `.gmk` binary itself encodes `id=226` (`if_next_room_exists`) for
    *all three* of `obj_goal`'s events, including the `p`
    (previous-room) keypress — `GM_ACTION_MAP`'s `(1,226)`/`(1,227)`
    entries are correct and the converter faithfully reproduces what's
    actually in the source file. Reads as a copy-paste bug in the
    *original GameMaker 8 game* (collision event's action block reused
    verbatim in both keypress events). The shipped `examples/maze_1/`
    hand patch (`if_previous_room_exists` for the `p` key) is a
    deliberate gameplay fix layered on top of a faithful import, not a
    fidelity restoration — if `maze_1` is ever re-imported from scratch,
    expect the original bug back and re-apply the same hand patch.
  - ~~The importer set `visible: false` on `obj_goal`...~~ **Not an
    importer bug**, same verification method: `obj_wall`/`obj_person`
    both parse as `visible=True` (so the parser's field order isn't
    systematically wrong), but `obj_goal` genuinely parses as
    `visible=False` from the raw byte stream, and has no `draw` event to
    compensate. The original `.gmk` really does mark `obj_goal` invisible
    with no manual draw workaround. Same conclusion: genuine original-game
    bug, faithfully imported; the shipped sample's `visible: true` is a
    deliberate fix layered on top, not fidelity restoration.
  - Bundled maze_1 was patched manually in the IDE after these
    findings; the corrected `examples/maze_1/` is back in git.
- **Concrete findings from rc.12 maze_3 testing pass — RE-VERIFIED
  2026-07-16, all already fixed (fresh `maze_3.gmk` re-import produces
  zero unmapped-action stubs and matches the shipped sample
  byte-for-byte on every action checked; see
  its now-removed plan doc):**
  - `examples/maze_3/objects/monster_all.json` originally contained
    pairs of `(set_score value=hspeed relative=true)` +
    `(comment "Unmapped GM action: lib=1, id=425, kind=4")` between
    each `set_direction_speed`. The kind=4 comment was the GameMaker
    `exit_event` action — the converter only dispatched on
    `(library_id, action_id)` and missed it. Fixed by adding
    `_GMK_KIND_TO_ACTION` in `importers/gmk_converter.py` so all
    action_kind values 1/2/3/4/5 produce the canonical control-flow
    action regardless of which library/id the GMK file used.
  - ~~The companion `set_score(value=hspeed, relative=true)` lines...~~
    **Also fixed** — a fresh re-import now correctly produces
    `check_empty(x=hspeed, y=vspeed, objects=solid, relative=true)`
    where the old mis-import produced `set_score`, and the shipped
    `examples/maze_3/objects/monster_all.json` already matches that fresh
    import byte-for-byte (the "hand-stripped, deterministic +90° turn"
    workaround described below is stale — the sample was already
    regenerated with the real test-each-candidate-direction logic at
    some point after this note was written, just never updated in this
    doc).
  - `start_moving_direction`'s `directions` parameter accepts a list
    (e.g. `["down", "up"]` for a random-pick monster) but the events
    panel has no multi-select widget for list-typed action params.
    The field falls back to a `QLineEdit`, which serialises a list
    via `str([...])` — so opening + re-saving a list-typed action
    in the editor permanently converts it to the string
    `"['down', 'up']"`. Runtime now tolerates this stringified form
    (`ast.literal_eval` fallback in `execute_start_moving_direction_action`)
    so existing data keeps working, but a proper fix would be a
    `multi_choice` param_type backed by a row of QCheckBox widgets.
    Same gap likely affects other list-typed action params if any
    exist; check for other `isinstance(directions, list)` consumers.
  - ~~The GMK importer mis-maps `action_play_sound`... to `set_sprite`~~
    **Fixed — re-verified 2026-07-16.** A fresh `maze_3.gmk` re-import
    now correctly produces `play_sound` with the right sound name at all
    five originally-affected locations (`controller_main.json`,
    `obj_person.json` ×3, `obj_block.json`, `obj_hole.json`,
    `obj trigger.json`). `GM_ACTION_MAP` already has `(1, 212)` and
    `(1, 551)` mapped to `play_sound`; whichever of those two is the
    actual id in this file, it's covered now.
  - ~~The GMK importer was missing the `(1, 223)` mapping...~~ **Fixed —
    re-verified 2026-07-16.** `GM_ACTION_MAP` has `(1, 223):
    "restart_room"` (`importers/gmk_mappings.py:379`) with the matching
    `["transition"]` param row; a fresh re-import produces no unmapped-id-223
    comment stubs.

---

## ~~Runtime action handlers (stubs that just log and return)~~ (DONE 2026-08-15, re-verified 2026-09-02 — every item below closed)

In `runtime/action_handlers/extra_handlers.py`:

- ~~**Splash text / image / video / webpage**~~ **DONE 2026-08-15**
  (Tier 2.4/2.5, re-verified 2026-09-02 — the old placeholder functions in
  `runtime/action_handlers/extra_handlers.py` are gone). `splash_show_text`/
  `splash_show_image` have real registered implementations;
  `splash_show_video`/`splash_show_webpage` are aliased onto `show_video`/
  `open_webpage`.
- ~~**Execute file** / **Execute shell command**~~ (lines 84, 90) —
  **decision confirmed 2026-08-14: stay disabled.** Asked the user directly
  given the security stakes for this audience (children, per the
  `extension_compat_2_0` plan's own framing); explicit choice was to leave
  both as log-and-return placeholders rather than build a sandboxed opt-in
  model. Neither has an `events/action_types.py` entry, so there is no
  dead-end UI path — this is an internal placeholder only, not a "lying to
  users" case. Don't re-propose implementing these without a fresh explicit
  ask.

Other:

- ~~**Script execution action** — `runtime/action_handlers/control_handlers.py:239` —
  stub only. Decide on the script language (Python? a sandboxed mini-DSL?)
  before implementing.~~ **Investigated 2026-08-14: this is dead code, not
  an undecided feature.** `handle_script`/`handle_code` register under
  action names `"script"`/`"code"` — neither has an `events/action_types.py`
  entry and no sample/importer ever emits either name, so this stub is
  unreachable from any real project; the "decide on a script language"
  framing was stale, since the language question was already answered
  elsewhere. The actually-working, UI-registered, exported feature is the
  **separately-named** `execute_script`/`execute_code` (real `exec()`-based,
  `action_executor.py`), not this. **Removed** (Tier 1.1, re-verified
  2026-09-02 — `handle_script`/`handle_code` no longer exist in
  `runtime/action_handlers/control_handlers.py`).
- ~~**Thymio "play sound"**~~ **DONE 2026-08-15** (Tier 2.3, re-verified
  2026-09-02). Real hardware has no sampled-audio capability at all (only
  tone primitives) — `export/Aseba/aseba_exporter.py` already emits the
  robot's authentic system-sound melody for real hardware; the simulator's
  single-tone approximation is now disclosed in
  `thymio_play_system_sound`'s description instead of silently misleading.
  `tests/test_thymio_sound_honesty.py`. **Audible since 2026-11-03:** tones and the
  factory-sound jingles play through the computer's speaker (`extensions/thymio/audio.py`, M mutes);
  still synthesised, not the robot's recordings. `tests/test_thymio_sound.py`.

## ~~Runtime features called out in code~~ (DONE — both items closed; Kivy/HTML5 fade-transition export parity DONE 2026-10-18, see below)

- ~~**Background auto-scroll on `set_background`**~~ (DONE 2026-07-16,
  deferred-items plan tier 2, item 6) — `execute_set_background_action`
  (`runtime/action_executor.py`) now writes its `hspeed`/`vspeed`
  parameters onto `game_runner.current_room.bg_hspeed`/`bg_vspeed`
  (coerced to float, falling back to 0 on a bad value) alongside the
  existing `tile_horizontal`/`tile_vertical` wiring. `GameRoom` already
  had a fully working `bg_hspeed`/`bg_vspeed`-driven scroll renderer
  (`_render_legacy_background` — accumulates and wraps the scroll offset,
  auto-tiles once either speed is nonzero) serving room-config-authored
  backgrounds and `set_view`; the gap really was just this one action
  never writing to it, confirming the plan's re-scoping note ("smaller
  than it looked"). Regression: `tests/test_background_scroll.py` (6
  tests) plus an end-to-end case that calls the real
  `GameRoom._render_legacy_background` across several frames and checks
  the scroll offset actually accumulates and wraps.
  ~~`foreground` stays acknowledged-but-not-applied — the legacy
  single-background path has no draw-in-front-of-instances support at
  all~~ **this note was ALREADY STALE when written here on 2026-07-16 —
  corrected 2026-10-18, no code change needed.** A separate, later
  commit (`6ddc0e2d`, 2026-08-09, "finish the room-background/scrolling
  actions") wired `foreground` onto `GameRoom.background_foreground`
  and taught `_render_room` to call `_render_legacy_background` either
  before or after the instance-draw pass depending on it (`runtime/
  room.py`) — real support, on all three render targets, confirmed by
  re-reading the code and re-running the existing coverage rather than
  trusting this note: desktop has a dedicated, already-passing
  `TestBackgroundForeground` class in `tests/
  test_room_background_scroll_actions.py` (`test_background_behind_
  instances_by_default` / `test_background_in_front_of_instances_when_
  foreground`, pixel-sampling proof); Kivy has `_bg_image_group` moved
  between `canvas.before`/`canvas.after` (`tests/
  test_kivy_room_actions.py::test_set_background_foreground_moves_
  group_to_canvas_after`); HTML5 dispatches `_drawDynamicBackground`
  before or after the instance pass based on `dynamicBgForeground`
  (`export/HTML5/templates/engine.js`). This was the third stale-TODO-
  note correction found this session (after the GMK-importer `multi_
  choice` one) — the `6ddc0e2d` fix simply post-dated this note and
  nobody removed the now-wrong caveat afterward.
- ~~**Room transition effects**~~ (DONE 2026-07-15, deferred-items plan
  tier 1) — `goto_room`'s `transition` parameter now supports `'fade'`
  (fade to black, switch, fade back in — `GameRunner.change_room`/
  `_fade_overlay`, `runtime/game_runner.py`). Any other value (including
  the default `'none'`) stays instant, unchanged. Caught a real bug in
  its own first draft: the fade-in/fade-out alpha ramp was inverted
  (screen went black and stayed black) until
  `tests/test_room_transition_fade.py`'s pixel-sampling test (plus a
  10-frame visual montage) caught it.
  - ~~**Desktop pygame runtime only** — Kivy/HTML5 exports still switch
    instantly~~ **DONE 2026-10-18.** HTML5: `Game.changeRoom` keeps its
    signature/behaviour for `transition='none'` (now delegating to a new
    `_changeRoomImmediate`, the renamed original body) and, for
    `'fade'`, starts a non-blocking state machine (`this._fadeTransition`)
    ticked and drawn from `gameLoop`'s existing render phase — a browser
    can't block the main thread the way desktop's pygame sub-loop does,
    so the switch itself happens at the fade-out/fade-in midpoint instead
    of inside a blocking call. Kivy: `GameApp._start_fade_out`/
    `_fade_tick`, driven by `Clock.schedule_interval` at ~60fps
    (`_FADE_FRAMES=15` steps per phase, not wall-clock time, so a slow
    frame just takes one more tick rather than skipping visible steps);
    a pre-created `_FadeOverlay` widget (same "always exists, only
    `Color.a` changes" pattern as the existing `_MsgOverlay`) is
    explicitly re-raised to the top of the widget tree after every
    widget-tree change the fade touches, since Kivy renders the
    most-recently-added child on top and `_do_room_switch`'s own
    `add_widget(new_scene)` would otherwise bury it mid-transition. Both
    targets: only `goto_room`'s own explicit `transition` param can
    request a fade — `next_room`/`previous_room`/`restart_room`/
    `restart_game` never do, matching desktop's
    `execute_goto_room_action`/`change_room` scope exactly.
    `tests/test_html5_room_transition_fade.py` (10 tests: source-level
    assertions, no Node.js in CI, plus a real `HTML5Exporter` round-trip)
    and `tests/test_kivy_room_transition_fade.py` (11 tests: codegen,
    compile-check, and a real headless execution of the generated
    `main.py`'s `GameApp` driving `_fade_tick` frame by frame — the fade
    phase transitions, the midpoint room switch, the overlay staying on
    top of the newly switched scene, and that `next_room`/`restart_room`
    are unaffected). Full suite: 6305 passed, 0 failed.

## Mouse picker and asset tree: two translation gaps (found 2026-12-24)

The mouse events themselves were fixed on 2026-12-25 (desktop `6a4a806b`, HTML5 `7b92303d`,
Kivy `143b55d7`): button events run over the instance, Global ones anywhere, and every event
the picker offers now fires. **Kivy hit box DONE 2026-12-25:** a click hits the sprite's collision
box (the opaque part of its first frame, or the sprite's own bbox_*), worked out at export like the
desktop's and checked point by point against `point_over_instance` (`tests/test_kivy_click_box.py`).
~~Still not applied on Kivy, anywhere: the sprite ORIGIN, the instance's scale~~ **DONE 2026-12-25**
(`docs/KIVY_ORIGIN_SCALE_PLAN.md`, K1-K9, checked step by step against the desktop by
`tools/compare_kivy_desktop.py`); a precise sprite's pixel mask was done the same day. Nobody has
turned a real wheel or dragged on a real phone in an export.

Two translation gaps found the same day, same area:

- ~~**The mouse picker is English in every language**~~ (DONE 2026-12-25): names, descriptions and
  tabs come from `config/ui_names` (`core.mouse_event`, `core.mouse_event_description`,
  `core.mouse_category`, keyed by event key) in all eleven tables, and the events tree translates a
  mouse event's stored English name too. Guard: `tests/test_mouse_picker_i18n.py`. No native speaker
  has read them.
- ~~**The asset tree's "➕ Create New {0}..." fills {0} with the ENGLISH type**~~ (DONE 2026-12-25):
  "Create New", "Import" and "Import ... Package" are one whole string per type in all eleven
  catalogues (un nouvel objet, une nouvelle salle). An extension's category (Thymio's playgrounds)
  still uses the generic string with its own name. Guard: `tests/test_asset_tree_create_new_i18n.py`.

## ~~Export dialog: the "Include Assets" check box does nothing~~ (DONE 2026-12-25; found 2026-12-24)

Removed: no exporter read it, and a game exported without its pictures and sounds could not run.
The dialog has two check boxes now (Optimize for Release, Include Debug Info); the Exporting-Games
wiki page says so in all nine languages. Guard: `tests/test_export_dialog_options.py`.

## Tutorials

### ~~Breakout lesson names the wrong toolbox categories~~ (DONE 2026-12-18 for en, fr, de, es, pl, pt; found 2026-12-14, W12 of WEB_IDE_LITE_PLAN)

Fixed in `Tutorials/<lang>/04_breakout/` pages 03, 05 and 07 (guard: `tests/test_breakout_lesson_categories.py`). **Every other lesson checked 2026-12-25** (Tutorials/ in all ten languages, the web lessons, the handouts): only Lunar Lander page 4 in French ("Score", "Dessin") and Polish ("Wynik", "Rysowanie") still named merged categories; fixed. `tests/test_lesson_drawer_names.py` now checks every lesson against the real drawer names. (The Italian, Russian, Slovenian and Ukrainian Breakout lessons, once the older 8-page Execute Code version, are the seven-page Blockly lesson too and are guarded by the same test file; checked 2026-12-24.) Original note:

`Tutorials/04_breakout/07_game_controller.html` (and its translations, at least `es/` and `pt/`) says
*Show High-Score Table* and *End Game* are "from *Game*". The toolbox has them under *Score/Lives/Health*
(`show_highscore`) and *Room* (`game_end`) since the 2026-10 category clean-ups
(`docs/BLOCKLY_CATEGORY_MISMATCH_2026-10-15.md`, the 2026-10-08 Score/Lives/Health merge). Fix the English page,
then every translated copy (and the generated web lesson data: `python tools/gen_web_data.py`). Other lessons
were not checked for the same drift.

## ~~Beginner toolbox: no Previous Room block~~ (DONE 2026-12-17)

`maze_1`–`maze_4` use `previous_room` in a key event. `collect_project_action_names` used to read only an
event's top-level actions, so the Beginner preset's missing Previous Room block went unseen; it now reads
keyboard / mouse sub-events too, which exposed it. The Beginner preset now enables `room_goto_previous`
(`config/blockly_config.py`, listed in `HAND_WRITTEN_GAPS_CLOSED` in
`tests/test_blockly_preset_generated_actions.py`).

## Translations / i18n

### ~~Four sample titles are French in `examples/index.json`~~ (found and DONE 2026-12-25: English titles "Network — Shared Room" etc., translated in all eleven catalogues; `tests/test_sample_titles_translated.py` covers them and fails on a French title in the manifest)

`reseau_1`–`reseau_4` are titled "Réseau — Salle partagée", "Réseau — Quiz de classe", "Réseau — Récolte en
équipe" and "Réseau — Salle partagée (Test Game)": the Welcome tab shows that French text in every language,
English included. Fix: English titles in the manifest plus a French (and other) translation under `WelcomeTab`;
`tests/test_sample_titles_translated.py` then covers them (it skips the `Réseau` ones today). The other sample
titles were completed in every language the same day.

### Thymio events panel / action list, and core action & event names, mostly untranslated (found 2026-11-22)

Action and event names are data passed to `tr()`, which only works when the catalogue happens to hold
that text in that class's context. Measured live: in the Standard events panel French translates 49 of
186 action names and 7 of 73 event names (German 49 and 0); the Thymio tab shows only English and does
not call `tr()` at all. **Thymio half DONE 2026-11-22** (`docs/THYMIO_PANEL_I18N_PLAN.md`, U0-U5):
`core/ui_names.py` (`ui_name(kind, english)`, filled by an extension's `PLUGIN_UI_TRANSLATIONS`) now
names every Thymio action, event, parameter, choice and category in all eleven languages; the Thymio
tab, both pickers and the action configure dialog use it, choices still save the English label (the
exporter and simulator read its number). The French activity sheets use the French names. No native
speaker has read the new text. **Core half DONE in the editor 2026-11-22**
(`docs/CORE_NAMES_I18N_PLAN.md` U0-U7): `config/ui_names/<lang>.py` names every core action, event,
parameter label, drop-down word and category in all ten languages, and the Standard events panel, its
menus, the action dialog and the If editor show them (drop-downs still save the English value). The wiki
generators read the same tables, so the wiki and the editor cannot drift. **Documents (U8) done 2026-11-22:** in-app
tutorials, handouts and wiki pages name things as the screen they describe shows them (see U8 in the
plan for the rule and what was left on purpose). **The panel's parameter summary column DONE
2026-12-23** (`object_actions_formatter.py`): it reads `Label: value` in every language, English
included (it showed raw keys, `alarm_number=0`), yes/no settings as ✓ / ✗, no empty values, and
**Applies to** as on the block; `tests/test_action_summary_i18n.py`. No native speaker has read any of it.

### ~~In-app lessons 02-08: German and Spanish brought up to date; Italian, Russian, Slovenian, Ukrainian still the older curriculum~~ (found 2026-11-22, DONE 2026-12-24)

**DONE 2026-12-24 for it / uk / ru / sl** (`docs/OPEN_WORK_2026-11-22.md` U9-U12): lessons 02_first_game,
03_pong, 06_maze (with the 2.5D bonus page), 07_platformer and 08_lunar_lander re-translated from the
current English lessons, one commit per lesson and language, page for page the English structure (same
block groups, block lines, pictures and headings). Every pretend block is written as that language's
Blockly workspace shows it, and `it`, `ru`, `sl`, `uk` are in `MOCK_LANGS`
(`tests/test_tutorial_names_match_ide.py::test_pretend_blocks_are_not_english`). Lessons 04, 05 and 09
had their remaining English block names translated the same day. No native speaker has read any of it.
The note below is the original.


**German and Spanish DONE 2026-11-22:** lessons 02_first_game .. 08_lunar_lander re-translated from the
current English lessons (one commit per lesson and language). They were built segment by segment from
the English HTML (each paragraph, list item, heading and table cell translated with its inline markup),
so the pages are structurally identical to the English ones. The mock blocks follow what each
workspace shows: German Blockly labels in German (the German workspace is translated), the English
block and toolbox names in Spanish (the Spanish workspace is not). Index page lists updated, old page
files removed.

~~**Still open:**~~ **(No longer open: done 2026-12-24, see the DONE paragraph at the top of this section;
checked again 2026-12-26 -- every it/ru/sl/uk lesson 02-08 has the English lesson's page count.)**
`Tutorials/it`, `Tutorials/ru`, `Tutorials/sl` and `Tutorials/uk` lessons 02-08 were the
same older curriculum (seven or eight pages with GameMaker-style steps, some describing actions that no
longer exist). They also named actions in English: the U8 conversion of
`docs/CORE_NAMES_I18N_PLAN.md` only covered the de/es/fr in-app folders (a later check found the other
four). Re-translating them from the current English is the real fix -- the same way, about 1,100
segments per language; the Italian and Ukrainian workspaces are translated (mock blocks then follow
their Blockly labels), the Russian and Slovenian ones are not. Portuguese and Polish are already current.


### ~~Lesson translations a step behind the English~~ (found 2026-12-24, DONE 2026-12-24)

**Done:** the Portuguese maze was rebuilt (step 3B + bonus page); lesson 9 page 3's "bring missed coins
back" section was added in de/es/pt/it/uk/ru/sl; Portuguese Pong page 4 and lander pages 3-4 got the
September fixes (white draw colour, gravity off after landing); Polish lesson 9 page 5 uses the real
Test Instance Count + Start/End Block; Italian and Ukrainian lesson 1 pages 2-3 were rewritten from the
current English (they also lacked the New Project step and Key Menus); French lessons 5-8 page 2 lost the
"Appliquer vos blocs" heading English dropped. `tests/test_tutorial_translation_parity.py` now fails when
a lesson 01-09 page in any language lists different pages or has a different number of block groups,
block lines, pictures or headings from the English. Original note:

A page-by-page count of block groups, block lines, pictures and headings against the English lessons
(lessons 01-09) found, besides the five lessons just redone:

- **Portuguese maze** (`Tutorials/pt/06_maze`) is the older 4-page lesson: no step 3B (a picture per
  direction with *Definir sprite para*), no `05_bonus_2_5d.html` and no challenge pointing to it. Every
  other lesson language has them. Rebuild it from the current English like the it/uk/ru/sl lessons.
- **Lesson 9 page 3** (`09_catch_the_coins/03_coins_and_enemy.html`) has one block group and two block
  lines fewer than English in de, es, pt, it, uk, ru and sl.
- **Portuguese** Pong page 4 and lunar lander pages 3 and 4 have one block line fewer than English each;
  Polish lesson 9 page 5 two fewer.
- Italian and Ukrainian lesson 1 pages 2-3 put their headings on a different page from English (likely
  harmless).

Lessons 10-17 exist in every language that has a `Tutorials/<lang>/` folder: en, fr, de, es, it, pt, uk,
ru, sl and pl (all added 2026-12-24 except en / fr and Polish 10-14; `docs/LESSONS_10_17_DE_ES_PLAN.md`,
`docs/LESSONS_10_17_MORE_LANGS_PLAN.md`). ja and zh have all 17 lessons too (2026-12-25,
`docs/LESSONS_JA_ZH_PLAN.md`); a lesson missing from a language folder falls back to English lesson by
lesson. No native speaker has read the new pages (nor any ja / zh lesson). The
parity test now covers every lesson a language has, not only 01-09.

### ~~Blockly generated blocks stay English where the workspace is translated~~ (DONE 2026-11-22)

**Done:** `config/blockly_generated_block_i18n.py` falls back to `config/ui_names` for fr / pl / de / it / uk
(`BLOCKLY_WORKSPACE_LANGUAGES`), names and field labels; the French Blockly lessons, French handouts and
German lesson 09 were converted to match. The visual-programming wiki pages were left alone: they discuss
which blocks exist by their English names. Original note:


In fr / de / it / pl / uk the hand-written Blockly blocks are translated, but auto-generated blocks
(extension actions such as File Exchange, the raycast actions, and their field labels) show English,
while the events panel now shows them translated (`config/ui_names`). `config/blockly_generated_block_i18n.py`
could fall back to `config/ui_names` for those languages; the French Blockly lessons and handouts, which
name these blocks in English to match the screen, would then need the same conversion.

### ~~The Blockly WORKSPACE is translated in only 5 of the 11 languages~~ (found 2026-11-22, DONE 2026-12-24)

**DONE 2026-12-24: all 11** -- Russian (2026-11-23), Slovenian (2026-12-13), Spanish (2026-12-23),
Portuguese, Japanese and Chinese (2026-12-24) were added (`docs/OPEN_WORK_2026-11-22.md` U3-U8). None
of the six has been read by a native speaker. The note below is the original.

`editors/object_editor/blockly/blockly_i18n.js`'s `BLOCK_MESSAGES` / `CATEGORY_MESSAGES` /
`BLOCKLY_MSG_TRANSLATIONS` (and now `THYMIO_BLOCK_MESSAGES`) have fr, pl, de, it and uk only. In
**es, ru, sl, pt, ja and zh every block in the Blockly workspace -- core and Thymio -- showed
English**, while the rest of the IDE (menus, dialogs, the Configure Blocks dialog) is translated.
Sizeable: `BLOCK_MESSAGES` alone is ~260 keys per language (pl was built from fr's key set, see
`tests/test_blockly_i18n_pl.py`, which shows how to pin parity). Not started.

### ~~`ide.tr()` / `self.ide.tr()` / `panel.tr()` strings: ~27-38 per language untranslated~~ (found and FIXED 2026-11-21)

**Fixed.** `scripts/i18n_catchup.py` has a `RECEIVERS` table (ide / self.ide ->
PyGameMakerIDE, panel -> ObjectEventsPanel); the scan files those calls there and no longer
under the class that merely contains them, and `test_every_tr_receiver_is_known` fails on a
new, unlisted receiver. 25 strings translated in de/es/it/ja/pt/ru/sl/uk/zh (Send to Thymio,
Kivy export, two context-menu items), 36 in Polish (the micro:bit export dialogs), 1 in
French. Also replaced French "Export réussi" still shown in ru/sl. Original note:


175 calls translate through ANOTHER object's `tr()` -- `ide.tr(...)` in extension menu
functions (Thymio, micro:bit), `self.ide.tr(...)` in `core/ide_exporters.py`, `panel.tr(...)`
in the object-editor context menu and Thymio panel menus -- so they run under
`PyGameMakerIDE` / `ObjectEventsPanel`. `scripts/i18n_catchup.py`'s scan only counts
`self.tr` (and files a nested receiver under the enclosing class), so neither the catch-up
nor the guards see them. Measured at runtime (147 distinct strings): untranslated fr 2,
de/it/ja/pt/ru/sl/uk/zh 27-28, es 29, **pl 38** (35 of them the micro:bit export dialogs).
Largest: `extensions/thymio` 18 (the "Send to Thymio robot" dialogs: fr + pl only), 
`core/ide_exporters.py` 7-8. Fix: teach the scan these receivers (ide / self.ide ->
PyGameMakerIDE, panel -> ObjectEventsPanel), translate the gap, and let both guards check it.

### ~~Mixin / base-class strings never translate at runtime, in ANY language~~ (found and FIXED 2026-11-21)

**Fixed.** `scripts/i18n_catchup.py` now files each mixin/base-class `tr()` string under
every concrete class that runs it (`runtime_contexts()`, resolving bases through imports --
two unrelated `InputMixin` classes exist); `propagate` copied the 121 translations that
existed under the mixin names, and 88 strings with no translation anywhere were written
(10 of them in French too). Every inherited string now resolves in all 11 languages;
`tests/test_i18n_catchup.py::test_every_inherited_string_shows_translated` fails on the old
catalogues with 129 (fr) to 209 (it/ru/uk) untranslated, 0 now. Both guards use the same
scan. Also found: a duplicate live "Build Failed" in French (removed; new guard), and
French "Event Exists" in ru/sl (replaced). Original note:


Qt's `self.tr()` takes its context from the CONCRETE runtime class, so a string in a mixin
or shared base class is looked up as e.g. `SpriteEditor` or `PyGameMakerIDE`, never under the
mixin's own name. Catalogues file many of them under the mixin/base name
(`FloatableEditorMixin`, `BaseEditor`, `BaseBlockConfigDialog`, the `core/ide/_*.py` mixins,
the Thymio playground mixins...), so they are dead. Measured: ~483 (concrete class, string)
pairs; untranslated at runtime **146 in fr**, 150 pl, 196 es/ja, 224 de (largest:
PyGameMakerIDE 52 -- Assets > Create Sprite, "Name Already Used" -- ThymioPlaygroundWindow
28, each editor's shared toolbar 15-16 x 6 editors, BlocklyConfigDialog/ThymioConfigDialog
10). Verified live: `translate("SpriteEditor", "🪟 Float")` is English in German while the
`FloatableEditorMixin` copy says "🪟 Abdocken". **The 2026-11-21 catch-up (U6) and both
guards (`test_dead_translations.py`, `test_i18n_catchup.py`) share this blind spot**: their
code scan files a mixin's strings under the mixin name. Fix: teach `code_usage()` to map
each mixin/base `tr()` to its concrete subclasses, copy existing translations to those
contexts, translate the rest, and let both guards check the concrete contexts.
(`GameRunner`'s InputMixin strings: check first whether that path uses Qt at all.)

### ~~Dead translations: 202 per language in de / it / ru / sl / uk~~ (found and FIXED 2026-11-21)

Real, human-written translations marked `type="vanished"` in the split
catalogues, for strings the code STILL uses in the same class (Qt context).
`lrelease` drops vanished entries, so they never reach the app: those parts of
the UI are English in German, Italian, Russian, Slovenian and Ukrainian.
Measured precisely -- (class, string) pairs from every `self.tr("...")` in the
code, vanished entries with non-empty text, and no live copy of the same
(context, string) in any of that language's files: **202 each** (uk 202,
de/it/ru/sl 202). Biggest groups: `SpriteEditor` 57, `ConditionalActionEditor`
48, `ThymioPlaygroundWindow` 36, `ThymioEventsPanel` 14, `ThymioActionSelector`
10, `MultiActionEditor` 9. es / fr / pt / ja / zh: 0.
- Same trap as the 2026-08 notes in `CLAUDE.md` (Play Sound, the Thymio
  playground f-strings). The fix is mechanical: remove `type="vanished"` IN
  PLACE (a second, live copy of the same source in one context does not
  resolve), only where the translation is non-empty, then recompile.
- Done for one dialog already: `ActionConfigDialog` (17 per language,
  `3b17da9d`), with a test that resolves every string of that class through
  the real LanguageManager -- the pattern to copy per context.
- **Being fixed (2026-11-21), one context per commit.** Shared guard:
  `tests/test_dead_translations.py` (`FIXED_CONTEXTS` grows with each commit;
  per language it checks nothing used is left vanished and every used string
  resolves through the real LanguageManager). Counts are per language
  (de/it/ru/sl/uk each):
  - [x] SpriteEditor (57)
  - [x] ConditionalActionEditor (48)
  - [x] ThymioPlaygroundWindow (36)
  - [x] ThymioEventsPanel (14)
  - [x] ThymioActionSelector (10)
  - [x] MultiActionEditor (9)
  - [x] ThymioEventSelector (9)
  - [x] ThymioConfigDialog (8)
  - [x] ResizeCanvasDialog (8)
  - [x] MessageTranslationsDialog (3)
  - [x] Finally: the guard covers EVERY context the code uses, in all ten
    shipped languages (21 tests); a planted vanished entry in es and in a
    de split file both fail it. **Done 2026-11-21: 0 dead translations.**

### ~~Configure Action Blocks dialog: "Control"/"Game"/"Views" shown in English~~ (DONE 2026-10-18)

User report: "the Configure Action Blocks dialog still shows some labels
(like 'Control', 'Set Variable') in English even in a non-English IDE."
Root cause was wider than the two named labels: `config/
blockly_translations.py`'s `CATEGORY_TRANSLATIONS` had NO entry for the
"Control"/"Game"/"Views" categories in any of the 7 languages (de/es/fr/
it/ru/sl/uk) -- not a missing-block gap, the category label itself fell
back to English -- and `BLOCK_TRANSLATIONS` had no entry for any of their
20 child blocks either (9 Control + 9 Game + 2 Views), so every block
inside those 3 categories showed raw English regardless of active
language. This reverses a deliberate scope decision made in
`docs/BLOCKLY_CATEGORY_MISMATCH_2026-10-15.md`/`docs/
BLOCKLY_REMAINING_CATEGORY_ISSUES_PLAN.md` ("Game"/"Views" left
untranslated on purpose, part 2) -- that call predated this bug report and
is superseded by it. Fixed: all 3 categories + their 20 blocks now have
real name/description translations in all 7 languages.
`tests/test_blockly_config_dialog_control_game_views_i18n.py` (incl. a
live `BlocklyConfigDialog` driven with French active); the old
`test_views_untranslated_is_a_deliberate_choice_not_a_gap` in
`tests/test_blockly_category_mismatch_fix.py` was rewritten to assert the
opposite, with a note explaining the reversal.

**~~Narrower, milder gap still open~~ — FIXED 2026-11-21:** all 32 blocks below now have a
name and description in de/es/fr/it/ru/sl/uk (`config/blockly_translations.py`
`_MORE_BLOCKS`); `tests/test_blockly_config_dialog_all_blocks_i18n.py` keeps EVERY
registered block translated, also through the real dialog. **Still open, found the same
day: pl, pt, ja and zh have no entry at all in `CATEGORY_TRANSLATIONS` /
`BLOCK_TRANSLATIONS`, so for them the whole Configure Blocks dialog (13 categories, 131
blocks) is English** -- the Blockly workspace itself (`blockly_i18n.js`) is a separate table.
**FIXED 2026-11-22** (`docs/BLOCKLY_DIALOG_I18N_2026-11-22.md`): `config/blockly_block_i18n_{pl,pt,ja,zh}.py`,
merged via `MODULE_LANGUAGES`; the guard covers all eleven languages and builds the real dialog
in each. Thymio's own Configure dialog: its 8 category names now exist in all eleven languages
(2026-11-22, `tests/test_thymio_block_category_i18n.py`). **Its 42 block/event names were then
translated too, at the owner's decision** (`docs/THYMIO_BLOCKS_I18N_2026-11-22.md`): the dialog in all
eleven languages, and the 28 Thymio blocks in the Blockly workspace in the five languages the
workspace supports (fr/de/it/pl/uk). The Thymio events panel and action list keep their English
names (the French activity sheets rely on them).
Original note: 32 more blocks lack a
translation, but inside categories whose own label IS already translated
(so the dialog mostly reads correctly, just a handful of individual block
names/descriptions inside it fall back to English) --
Events (`event_other`), Movement (`move_free`, `set_speed`,
`set_direction`, `grid_move`, `bounce`, `wrap_around_room`,
`move_to_contact`, `test_alignment`), Drawing (`execute_code`,
`draw_arrow`, `draw_background`, `draw_ellipse`, `draw_line`,
`draw_scaled_text`, `draw_sprite`, `fill_color`, `set_color`,
`set_draw_color`, `set_draw_font`), Score/Lives/Health (`test_health`,
`test_score`, `test_lives`, `show_highscore`, `clear_highscore`), Instance
(`instance_destroy_object`, `instance_change`, `if_can_push`), Room
(`room_goto_previous`, `room_if_next_exists`, `room_if_previous_exists`,
`game_end`). Same mechanism (`BLOCK_TRANSLATIONS` entries, 7 languages ×
32 blocks × 2 fields), just a bigger batch, deliberately deferred rather
than rushed. Re-run the gap check before picking this up:
```python
from config.blockly_config import BLOCK_REGISTRY
from config.blockly_translations import BLOCK_TRANSLATIONS
missing = {cat: [b["type"] for b in blocks if b["type"] not in BLOCK_TRANSLATIONS]
           for cat, blocks in BLOCK_REGISTRY.items()}
missing = {k: v for k, v in missing.items() if v}
```
This is separate from, and much narrower than, the "Blockly: generated/
custom blocks never localize" entry above -- that one is about the LIVE
Blockly workspace canvas (`blockly_workspace.html`/`blockly_i18n.js`); this
one is about the Configure Action Blocks dialog only
(`config/blockly_translations.py`, consumed by `dialogs/
_block_config_dialog_base.py`) -- two separate i18n tables for two
separate UI surfaces.

### ~~pt/ja/zh (and es/pt/`de`-split) have drifted behind `fr` by 11 contexts / hundreds of messages~~ (DONE 2026-11-21)

**Closed by `docs/I18N_CATCHUP_2026-11-21.md`.** Re-measured against what the code
really uses (French also holds stale entries, so the counts below overstated it): 238
strings each in de/it/ru/sl/uk, 112-119 in es/ja/pt/zh, 10 in pl, ~270 distinct sources
on 32 screens. All translated (`scripts/i18n_catchup.py report` shows 0 missing in every
language); `tests/test_i18n_catchup.py` keeps it at zero and also fails if a language
shows French text instead of its own -- which had happened: reviving vanished entries in
the dead-translation fix above put ~60 FRENCH strings into ru and sl (those old vanished
copies held French), plus 5 older ones in es; all replaced. **No native speaker has read
any of the new text.** Original note:


Found 2026-10-07 while planning the Polish translation (`docs/POLISH_I18N_PLAN.md`):
`pygm2_pt.ts`/`_ja.ts`/`_zh.ts` were completed 2026-08-09/10 at 1488 active
messages / 62 contexts and never backfilled since. `pygm2_fr.ts` (the
original, continuously-maintained language) is now at **1849 / 73** —
11 whole dialogs added after pt/ja/zh shipped exist only in `fr`:
`AboutDialog`, `BackgroundEditor`, `BlockWorldEditorWindow`,
`EventActionWidget`, `FindReplaceDialog`, `FontEditor`, `GM80EventsPanel`,
`OrphanedFilesDialog`, `SoundEditor`, `TrashDialog`, `UnusedAssetsDialog` —
plus large gaps within shared contexts (`PyGameMakerIDE` 361 vs 310,
`ActionConfigDialog` 151 vs 64, `ObjectEventsPanel` 196 vs 106). `es`
(1514/65) and the `de` split set (1151/53, summed) are behind `fr` too,
by smaller margins. Net effect: those 11 dialogs currently show English
text in pt/ja/zh/es/de/it/ru/sl/uk regardless of the app's selected
language. Not fixed here — real scope of its own (closing the gap for up
to 9 languages at once, likely via `gen_translation_ts.py` reusing `fr`
as source for just the delta), logged as a candidate for a future session,
not bundled into the Polish plan.

### ~~Wiki: `Tutorial-Platformer` / `Tutorial-LunarLander` translations are ~half the English length~~ (DONE 2026-09-10)

Surfaced while adding per-step screenshots to the wiki tutorials
(`docs/WIKI_TUTORIAL_SCREENSHOTS_PLAN.md`). The English pages for these
two tutorials had been substantially expanded at some point (detailed
step-by-step instructions, an Enhancements section, split coin/spike/flag
steps, a dedicated "Create the Game Controller" step) and none of their
**16 translated variants** (`_de/_es/_fr/_it/_pt/_ru/_sl/_uk` × 2) had
been updated — Platformer translations ~150–250 lines vs English's 446;
LunarLander ~205 vs 452.

**Fixed same day:** all 16 rewritten as full translations of the current
English (reusing existing prose where a section already existed), giving
each the same 17-/15-section structure; then the per-step screenshots
embedded like the other 32 translated tutorials, and published to the
live wiki. Conventions: technical identifiers stay English, prose/tables/
diagram labels translated, accents/diacritics throughout. Commits
`5a977665` (Platformer ×8) and `73243df3` (LunarLander ×8).

### ~~`tools/action_ref_i18n.py` missing entries for 4 room actions~~ (DONE 2026-08-12)
Found 2026-08-11 while splitting the reference pages: `set_room_speed`,
`set_background_color`, `set_background`, `set_room_persistent` (added
2026-08-09) had no `action.display`/`action.desc`/`note:*` entries in any
of the 8 non-English tables in `tools/action_ref_i18n.py`, so
`tools/gen_action_reference.py` fell back to English for them on every
translated page. Fixed: added real translations for all 19 strings (4
display names + 4 descriptions + 11 parameter notes) across all 8
languages, reusing already-established app terminology (the real
"Background Color"/"Persistent" strings from `pygm2_<lang>.ts`) where it
existed. Regenerated; 0 untranslated strings reported now.

### ~~Migrate ja / pt / zh off the legacy translation set~~ (DONE 2026-08-09)
- Done: `pygm2_pt.ts`/`pygm2_ja.ts`/`pygm2_zh.ts` were built from scratch
  against the current string catalog (1369 real distinct messages / 61
  contexts each — pt sourced from `pygm2_de.ts`, then ja/zh sourced from
  the corrected `pygm2_pt.ts`, via the committed `scripts/
  gen_translation_ts.py` tool), fully translated, compiled to
  `.qm`, and confirmed reachable in `LanguageManager._discover_languages()`.
  The legacy `translations/pygamemaker_{ja,pt,zh}.ts` files (the ones this
  entry described as abandoned/stale) are all deleted. All three now match
  the six previously-maintained locales' coverage. Two real dead-
  translation bugs were found and fixed along the way (a wrong Qt
  translation *context* name, and `self.tr(f"...")` f-strings that could
  never match a literal `<source>` template) — see `CLAUDE.md`'s
  2026-08-08/09 session notes for detail.
- **Partially addressed 2026-08-10**: an offscreen-QApplication screenshot
  spike (`QWidget.grab()` under `QT_QPA_PLATFORM=offscreen`, no real
  display needed) rendered the Preferences dialog in every one of the 10
  shipped languages and found a real bug this way — see the "extension
  system UI" entry below. Still not a substitute for a full click-through:
  only the Preferences dialog has been screenshotted+visually reviewed,
  not the whole IDE (main window, every other dialog, in-canvas editors).
  Every *string* is still only programmatically verified to resolve via a
  live `QTranslator` (plus the in-app Tutorials curriculum's real-widget-
  driven headless test); nobody has looked at most of the app's actual
  pixels. Not tracked as a scheduled TODO item — pick up opportunistically
  by screenshotting more dialogs the same way, budget permitting.
- ~~**Found 2026-08-11: `pygm2_pt.ts`'s `WelcomeTab` context is missing 26
  of 48 messages**~~ **DONE 2026-08-15** — Tier 2.1 of a now-removed
  plan doc investigated this and found the "26 of 48" figure was a miscount
  (48 counted vanished/duplicate `<location>` entries too); the real gap
  was 1 missing `WelcomeTab` string (the `"📖  Sample guides"` button) plus
  a whole missing `SampleDocsDialog` context (3 messages) — present in
  pt, ja, **and** zh alike. Both fixed, with real (not copied) translations
  per language, verified via a live `QTranslator`.
  `tests/test_sample_docs_dialog_translations.py`.

## Extensions

### Raycast ceilings and seamless teleport (2026-11-23) -- DONE on all three targets
`docs/RAYCAST_CEILINGS_TELEPORT_PLAN.md` (C0-C8, T1-T2, D5 and docs all ticked). Set Ceiling Height, textured
lowered ceilings with lintels, billboards clipped by lintels, `raycast_ceiling_z` and the view limit; Go to
Room Seamlessly with the arrival applied before the first drawn frame; sample `raycast_6`. **Still open:** a
human playing `raycast_6` (does the jump feel seamless? on a phone too -- QA checklist, raycast_6); ~~the wiki `3D-View` page has the new section in English and French only~~ (done since: all nine languages have
the stairs and ceilings sections, checked 2026-12-25); the new action text has had no native-speaker read; Kivy: a PERSISTENT room reused from the cache
now draws its first frame at once (fixed 2026-12-24, `test_reused_persistent_room_draws_its_overlay_frame_at_once`); HTML5: the pre-change snapshot
is now stretched to the new canvas, so rooms of different sizes no longer flash (fixed 2026-12-24, `test_a_wider_new_room_shows_the_old_frame_across_the_whole_canvas`). The held arrow keys are carried
across the jump on every target (without that a player holding Up stops at the junction).

### Thymio — send straight to the robot (2026-11-02)
`File -> Send to Thymio robot...` (extensions/thymio/export/device.py) **works against a real Thymio II**: all six
`thymio_hw_test` programs were sent and ran correctly (developer, 2026-11-02). Still open: the interface text is translated
in all eleven languages since 2026-11-21 (it had been French and Polish only: those calls go through `ide.tr()`, which the
i18n scan did not see); the exported source's header now names both Send to Thymio and Aseba Studio (fixed 2026-11-22); **File -> Stop Thymio robot** now exists (2026-11-22: sends a program that sets the motors to 0 and turns LEDs and sound off -- halting the VM alone would leave the robot driving; usable with no project open; not yet tried on a real robot); nobody has clicked the menu item by hand (the flow is tested
with dialogs stubbed, and the device layer against the robot); not tried: the wireless dongle, a second robot at once,
Linux / macOS, and loading an exported `.aesl` in Aseba Studio by hand.

### Thymio — first run on a real robot (2026-11-02)
`examples/thymio_hw_test` exists to find out what the Aseba export does on a **real Thymio II**. **Done 2026-11-02 for one
robot**: all six programs behaved as expected, and the three guesses (`call sound.freq(0, -1)` stops sound, `count++`,
button events on press AND release) and the thresholds (2000 / 300) and speeds (200 / 80) were right; the guide and
`docs/RELEASE_QA_CHECKLIST.md` §11b record it. Program 4 was improved on the robot (drives on by itself once the obstacle is
gone). Also found while building it, both **fixed 2026-11-02** (`tests/test_thymio_button_release_and_draw.py`): the
simulator fired a button's event only on press (the real robot runs it on press AND release; both input paths now
do, plus `thymio_any_button`), and a `draw` event on a Thymio-named object drew nothing because the room's render loop
skipped `custom_rendered` instances entirely (their draw event now runs; the sample still keeps its labels in a
separate object, which works the same).

### micro:bit extension — follow-ups (2026-10-26)
The simulator is done (`docs/MICROBIT_EXTENSION_PLAN.md`, Stage S). Open, in
rough order of value:
- **Stage L — live link:** drive the simulator from a real micro:bit over USB
  serial (bridge program + `pyserial`). Needs a physical board.
- ~~**Stage X — MicroPython export**~~ **done, 2026-10-27**
  (`docs/MICROBIT_STAGE_X_PLAN.md` X0-X8, then `docs/MICROBIT_V2_HEX_PLAN.md`
  H0-H7): File menu -> "Export micro:bit (MicroPython) code..." generates a
  `main.py` per micro:bit object; copies it onto a board already running
  MicroPython via `microfs`; and builds a ready-to-flash `.hex` for a
  factory-fresh board: **V1**, **V2** (the file system, found through the
  firmware's Flash Regions Table), or **one Universal Hex for both** (limited by
  V1's 8 KB slot: 8,187 bytes). **Still open for it:** (a) needs a real board:
  the actual `microfs` write, that each built `.hex` boots and runs, that a
  Universal Hex flashes on both a V1 and a V2 (QA checklist s11a); (b)
  ~~a cross-check against the JavaScript reference `microbit-fs`~~ and (c) ~~the older Universal
  Hex "blocks" layout~~ -- both **done 2026-10-30**, without running Node: the file-system chunk
  format equals bytes captured from a real micro:bit, the Universal Hex writers equal the reference's golden
  files byte for byte, and `hex_to_blocks` exists (not in the dialog) -- see `docs/MICROBIT_V2_HEX_PLAN.md`,
  `tools/verify_microbit_hex_against_reference.py`. (The Stage X dialog strings are
  now translated in all 10 shipped languages; `tests/test_microbit_export_ui_translations.py`.)
- ~~**Stage P — export parity**~~ **done, 2026-10-29** (HTML5 H1-H6, Kivy
  K1-K6; `docs/MICROBIT_STAGE_P_PLAN.md`). **Still open for it:** nobody has
  used it on a real touch screen or heard the beep.
- **Block colour and event labels:** ~~the micro:bit's generated Blockly blocks
  draw in the default grey~~ -- **colour done 2026-11-01** (`PLUGIN_BLOCK_CATEGORY_COLORS`,
  `docs/MICROBIT_FOLLOWUPS_PLAN.md` M1; a human still has to look at the toolbox, QA §11a).
  The extension-event drop-down labels are translated to French too (**M2 done 2026-11-01**,
  36 events); **M3 done 2026-11-01 for all nine other languages** (de, es, it, pt, ru, uk, sl, ja, zh;
  `extensions/microbit/translations_<lang>.py`). None has been read by a native speaker -- a teacher
  per language should skim it before release.
- **Translations:** ~~the generated-block text is French only~~ -- **blocks done 2026-11-01** (M3):
  `extensions/microbit/translations_<lang>.py` give block labels, tooltips, parameter labels and
  event labels in all ten languages. ~~**Still open:** the wiki's
  `Full-Action-Reference-Microbit-Actions_<lang>.md` pages keep the English action
  descriptions~~ -- **done since** (checked 2026-12-25: the descriptions are translated in all eight
  languages, e.g. de *Alle LEDs ausschalten und alles Wartende verwerfen*).
- **A "New micro:bit project" template** was dropped (templates are core, see
  the plan's "Decided in S10"); revisit if teachers ask.
- **Views:** ~~a room with a scrolling view would misplace the board~~ -- **not a bug, settled
  2026-11-01 (M4):** the board is a screen overlay on all three targets by design (like `draw_gui`),
  documented in the extension README and pinned by `tests/test_microbit_scrolling_view.py`.
  ~~The speaker channel is shared, so two boards sounding at once interrupt each other~~ --
  **done 2026-11-01 (M5):** a voice per board (index among the room's boards, up to 4) on desktop,
  HTML5 and Kivy; voice 0 is the old behaviour.
- **Needs a human:** hear the beep (volume was a guess), look at the Blockly
  toolbox with the extension active, and look at the Welcome-tab entry in
  French — all in `docs/RELEASE_QA_CHECKLIST.md` §11a. **Also needs a real
  board:** Stage X's actual `microfs` serial write onto a real device
  (everything else is tested with `microfs` mocked), and the V1/V2 export
  dialog + the exported `main.py` actually run as expected on both board
  revisions.

### ~~2.0 extension system — compatibility guarantees~~ (DONE 2026-08-09)
- Goal: a project using extensions (Thymio robotics, a future 3D extension)
  must never crash or silently corrupt when opened by an editor that
  doesn't have those extensions installed — audience is children on mixed
  hardware running different app versions.
- (Full plan doc and its companion fixtures removed 2026-09-02, closed.)
- Done: format-version guard (`core/project_format.py`, shipped v1.1.2,
  `tests/test_project_format_guard.py`); the confirmed
  `requires_extensions` resave-wipe bug fixed in
  `_prepare_project_data_for_save` (`tests/test_extension_manifest_preservation.py`);
  unrecognized-action tree items render amber with the owning extension
  named when known instead of looking like a normal action, and
  double-clicking one explains why instead of silently doing nothing
  (`events/plugin_loader.extension_for_action`,
  `tests/test_extension_action_ui.py`).
- **Settings UI for toggling an extension on/off — DONE 2026-08-09**
  (separate, later, `EnterPlanMode`-scoped session). New "Extensions" tab
  in `dialogs/preferences_dialog.py`'s `PreferencesDialog` (its existing
  5-tab pattern) calls `events/plugin_loader.set_extension_enabled()` —
  the backend needed zero changes, this was pure UI. Checkbox state is
  buffered and only persisted on Apply/OK (`_apply_extension_settings()`),
  matching every other tab's Cancel-doesn't-persist behavior; no new
  restart mechanism needed (the dialog's existing generic "requires
  restarting the IDE" footer already covers it) and none was built for
  the Kivy/HTML5 exporters either, since they already re-check `enabled`
  live at export time — only the in-IDE action registry needs the
  restart. `_warn_missing_extensions()`'s warning dialog got its "enable
  it" pointer restored now that something real exists to point at.
  `tests/test_preferences_extensions_tab.py` (8 tests).
- **The extension-system UI's translations — DONE 2026-08-10.** This
  whole feature (the Extensions tab above, the unrecognized-action amber
  tree items, the missing/not-installed extension warnings) shipped with
  zero i18n coverage — 15 `self.tr()` strings across 3 contexts, present
  in NONE of the 10 shipped languages. Found via an offscreen screenshot
  spike (see the i18n entry above); fixed for all 10 languages in one
  pass, terminology cross-checked against each language's translated
  `wiki/Extensions_<lang>.md`. `tests/test_extension_ui_translations.py`.
  Surfaced a separate finding, since fixed: de's shipped catalogs carried
  151 never-completed `type="unfinished"` entries (e.g. the Preferences
  dialog's own "General" tab label had never been translated to German) —
  a pre-existing gap in the "organically maintained" languages (as
  opposed to pt/ja/zh, verified 100% complete in the 2026-08-09 i18n arc).
  **DONE 2026-08-10** — scoped and closed across all seven affected
  languages (de/es/fr/it/ru/sl/uk), 1101 entries total, es alone
  contributing 309 (largest, mostly independent gap). One real bug
  found along the way: 4 of de's own translations landed double-escaped
  (passed `lrelease` silently, resolved to literal `&lt;h3&gt;` text at
  runtime), fixed separately. Full writeup, per-language notes, and the
  regression-test registry (removed 2026-09-02, closed).

### Block World renderer — occlusion culling for the first-person view (DONE 2026-08-21, finished 2026-12-28)
**2026-12-28: finished, and a drawing bug fixed.** Rendering 600 random worlds with and without the
culling showed it was not pixel-identical after all: a cell was dropped once its opaque walls were
hidden, so a transparent block in it (glass, water, grass) vanished and the sky showed through (15 of
300 scenes, 2-156 pixels). Now `_stack_draw_flags` decides per block, walls and top/bottom faces, and
the tops of opaque blocks count as cover too; all 600 scenes match the renderer with no culling.
Speed is unchanged within the noise on all three samples (the far cells of open terrain sit nearer
the horizon than the near ones, so little is hidden there). Tests:
`TestOcclusionCullingSkipsHiddenCells` (glass case, top-face cover).

**2026-11-22: block_world_1 WALKING now meets 30 fps** (13-14 -> ~32.7 fps on this machine,
pixel-identical; `docs/BLOCK_WORLD_PERF_PLAN.md` top section): a wall right in front of the
camera was scaled to ~133,000 px for a 480 px window. **All three samples now meet 30 fps**
(2026-11-22): at the owner's request their Enable Block World View uses render_distance 8 and
columns 128 (a smaller, hazier view; numbers in `docs/BLOCK_WORLD_PERF_PLAN.md`). Faster
without changing the picture would need a renderer rewrite. The notes below are the history.

- Investigated after a report that movement in the bundled block_world
  samples "feels quite slow." Measured, not assumed: `block_world_1` ran at
  ~8.0 fps and `block_world_2` at ~4.35 fps against their project-configured
  30fps room speed (headless, real `GameRunner.run()` timing) — movement
  itself (`move_and_collide`) is correct; the renderer
  (`extensions/block_world/renderer.py`) can't keep up, so held-key movement
  only advances once per actual rendered frame — far less often than the
  sample authors intended (~3x slower than the designed speed on
  `block_world_1`).
- Root cause (profiled): `render_block_world_view`'s per-column DDA march
  draws a `_draw_wall_strip`/`_draw_horizontal_face_textured` pygame Surface
  op for every occupied cell the ray crosses, including cells entirely
  hidden behind nearer opaque geometry — painter's-algorithm overdraw with
  no occlusion culling at all.
- Fix: `_stack_opaque_spans`/`_merge_covered`/`_is_covered` track cumulative
  screen-row coverage from nearer, already-collected opaque blocks as the
  march proceeds near-to-far; a farther cell whose whole projected span is
  already covered is dropped before it costs a single draw call. Proven
  PIXEL-IDENTICAL against the pre-fix renderer across 72 (seed, camera
  angle) combinations spanning open floor, walls, and gaps (three rounds,
  across two design revisions) — this only removes provably-invisible
  draws, never changes what's on screen. `tests/test_block_world_layers.py`
  `TestCumulativeCoverage` + `TestOcclusionCullingSkipsHiddenCells`.
- **Real, measured trade-off, not a clean win — known and accepted, not a
  bug in the implementation.** `block_world_1` (maze-like, lots of walls)
  improved ~+20% (~8.0 → ~9.6 fps); `block_world_2` (procedurally-generated
  open terrain) got ~-12% WORSE (~4.35 → ~3.85 fps). Walled/maze-style
  worlds get long sightlines that terminate against solid geometry, where
  the coverage bookkeeping pays for itself many times over; open rolling
  terrain rarely has anything that fully occludes, so every column pays the
  bookkeeping cost without triggering enough skips to offset it. Two design
  revisions were tried (whole-stack-only spans, cheaper but weaker; a
  no-genexpr per-block variant) — the trade-off held in both, so it's
  structural to the approach, not an implementation bug to fix further.
  Shipped anyway (explicit user decision, 2026-08-21) since walled/
  structured worlds are the more common authored style for this feature,
  and neither sample is anywhere near its 30fps target regardless.
- ~~**Still open — neither sample reaches its target fps.**~~ **Closed 2026-11-22** (render distance 8 and
  128 columns in the samples, `docs/BLOCK_WORLD_PERF_PLAN.md`): all three samples are over 30 fps static
  and walking (re-measured 2026-12-25 on the Linux box: 32-48 fps). Original note: The deeper
  bottleneck is per-draw-call Surface-allocation overhead itself
  (`pygame.transform.scale`/`subsurface`/`blit`, ~10,700 calls/frame on
  `block_world_1` even after this fix) — occlusion culling only avoids
  calls that were entirely wasted; it doesn't make a genuinely-visible draw
  any cheaper. A real fix needs either batching per-column draws into fewer
  Surface operations, a lower default `columns`/`render_distance` (a
  visible quality/speed tradeoff, not free), or a different rendering
  approach entirely (e.g. numpy-vectorized column compositing) — a larger,
  riskier effort than this session's scope. **Update 2026-09-06: numpy is
  ruled OUT by explicit decision** (see `docs/BLOCK_WORLD_PERF_PLAN.md`
  Phase 3) — it is absent from this project entirely and would become a hard
  dependency of every exported game, so this sentence's suggestion is closed,
  not pending.
- **RE-MEASURED 2026-09-06 (A3.1), and the picture changed in two ways.**
  Harness is now committed: `tools/measure_block_world_fps.py` (real
  `GameRunner.run()`, headless, no-sleep clock, warmup discarded, conditions
  interleaved, `PYGM_ROOT` to point it at a worktree).
  1. **The renderer has NOT changed since August.** `git diff 25983640 HEAD --
     extensions/block_world examples/block_world_1 examples/block_world_2` is
     empty. The "~9.6 / ~3.85 fps" figures above are not stale code, they are
     a **different, slower machine** — measured on the Windows box at that
     exact commit via a worktree, the same samples give ~19.1 / ~8.1 fps.
     **So don't compare an fps number here against one taken elsewhere.** The
     August trade-off itself reproduces cleanly on this box: block_world_1
     16.4 → 19.1 (+17%, claimed +20%), block_world_2 9.1 → 8.1 (−11%, claimed
     −12%), measured across `25983640^` vs `25983640` worktrees.
  2. **A single fps per sample was hiding the worst case.** The number depends
     far more on where the camera stands than on which sample it is.
     `block_world_1` runs at **19.3 fps standing still but 3.8 fps while
     walking** — a 5x collapse, and 7.8x under its 30fps target, precisely
     when the player is moving and smoothness matters most. `block_world_2` is
     flat at ~8.2 either way.
- **Profiling lead for the optimisation work, measured not guessed.** Counting
  `pygame.transform.scale` calls and the pixel area they produce shows **two
  different cost regimes**, which is why one fix will not cover both:
  - `block_world_1` walking makes **fewer** scale calls than standing still
    (6,073 vs 7,649 per frame) but scales **40x more pixels** (23.5M vs 579K).
    Walking up to a wall means near blocks whose projected strips are
    full-screen height, so cost is dominated by **scaled pixel area**, not by
    how many cells the DDA crosses. Occlusion culling cannot help here — these
    strips are genuinely visible.
  - `block_world_2` (open terrain) is the opposite: ~21,800 scale calls/frame
    for only 1.3M pixels, so it is dominated by **per-call overhead** — the
    bottleneck the note above already identified.
  Batching a column into fewer Surface ops attacks the second regime; the
  first needs the strip scaling itself to get cheaper (or fewer columns).
- **PROFILED 2026-09-06 (A3.2)** — `tools/measure_block_world_fps.py
  --profile`, cProfile sorted by tottime. Each regime has one named culprit:
  - **Walking: 48.9% of the whole frame is one `Surface.fill`** —
    `renderer.py:706`, the distance-shading `BLEND_RGB_MULT` in
    `_draw_wall_strip`. It runs *after* the 1px texture column has been scaled
    up to strip height, so a near wall shades a full-screen-height strip:
    **23.5M px/frame**. Shading the 1px SOURCE column first would touch 319K —
    a measured **73.7x reduction**. `transform.scale` is next at 14.2%.
  - **Open terrain: no single hot spot.** `_draw_wall_strip` 21.5% over 18,023
    calls/frame, `render_block_world_view` 12.4%, and **`min()`+`max()` 10.6%
    across ~272,000 calls per frame** (~7.5 clamps per wall strip), then
    `_texel` 4.4%, `fill` 4.3%, `scale` 4.0%, `blit` 3.4%, `subsurface` 3.0%.
    Python-level per-column overhead: it needs FEWER, WIDER operations, not
    cheaper ones.
  - **The source-column shading swap is proven safe before writing it.** It is
    valid only if a per-pixel multiply commutes with `pygame.transform.scale`,
    i.e. only if that scale is a nearest-neighbour copy. Verified
    **byte-identical across 2,464 combinations** of src height / dest height /
    strip width / shade value. Note it rests on `scale` specifically —
    `smoothscale` interpolates and would NOT commute, so this optimisation
    must not be carried over if the renderer ever switches.
- **A3.3 unit 1 SHIPPED 2026-09-06 — walking is 3.4x faster, nothing else
  moved.** `_draw_wall_strip` now shades the 1px source column instead of the
  scaled strip, and `_draw_horizontal_face_textured` shades its sampled column
  instead of the strip (which is what its docstring always claimed).
  Interleaved A/B against a worktree of the pre-change commit, twice:
  `block_world_1` walking **3.45/3.50 → 11.64/12.00 fps**, worst frame
  **390ms → 106ms**; the other three conditions flat within ±1.5%.
  - **The threshold `_SHADE_AT_SOURCE_ABOVE` is load-bearing, not tidiness.**
    Shading at source *unconditionally* was 8% SLOWER on `block_world_2`
    (6.77/6.87 vs 7.34/7.40) and slower even on the case it was meant to help
    (10.75 vs 11.37): a distant block's strip is a few pixels tall, so the
    Surface copy costs more than the shading it saves. Both orders are
    pixel-identical, so the branch is purely a cost choice.
  - **The `.copy()` before shading at source is load-bearing too:** the column
    is a subsurface of the CACHED texture, so shading it in place would darken
    that texture permanently and compound on every later draw. Pinned by
    `tests/test_block_world_shading.py`, which drives the real function down
    both branches and compares pixels; both mutations (dropping the copy,
    switching to smoothscale) fail it.
  - **Measurement lesson, again:** the "before" numbers taken 30 minutes
    earlier (19.29/3.83/8.23/8.15) made this change look like a regression
    everywhere but walking. Re-measured from a worktree in the same minutes,
    the baseline was 17.31/3.45/7.43/7.40 — the machine had simply got ~10%
    slower. **Always A/B against a worktree in the same sitting**, never
    against a number from earlier in the session.
- **A3.3 units 2a + 2b SHIPPED 2026-09-06 — both samples are now ~2x their
  August speed, and block_world_1 finally MEETS its 30fps target standing
  still.**
  - **2a, invisible: hoist the per-column clamps.** min()/max() were 10.6% of a
    frame across ~272,000 calls; rewritten as conditionals in
    `_draw_wall_strip`, `_draw_horizontal_face_textured` and its `_texel`
    closure. **+10% on every case**, pixel-identical.
  - **2b, visible and authorised: `DEFAULT_COLUMNS` 320 -> 160.** Cost is per
    column and almost nothing else, so halving them nearly doubles the frame
    rate: `block_world_1` static **18.80 -> 34.17 fps (target met)**, walking
    11.80 -> 16.80; `block_world_2` **8.10 -> 14.92** static, 8.15 -> 15.04
    walking. Worst frame 138ms -> 85ms.
    - **What it costs visually is very little.** 4px-wide strips instead of 2px
      on the standard 640px window. Block textures are 16px Minecraft-style
      already, so only the diagonal edges of blocks get chunkier; side by side
      at 320/213/160/128 the pictures are hard to tell apart, and it reads as
      style rather than as a defect in a voxel game. Any project can raise it
      on Enable Block World View, which already documents the dial.
    - **Six copies of that number existed** across desktop, `export_html5.js`
      and `export_kivy.py`. Desktop now shares `state.DEFAULT_COLUMNS` (put in
      `state.py`, not `renderer.py`, so the pygame-free modules can import it);
      the two ports still carry it by hand, so
      `tests/test_block_world_default_columns.py` pins all three together — a
      divergence would mean an exported game renders at a different resolution
      than Test Game. That test also caught a stale "at 320 columns" in a
      `state.py` docstring.
  - **Cumulative across A3.3** (from the pre-unit-1 baseline, same machine):
    `block_world_1` static 17.31 -> 34.17 (~2x), walking **3.45 -> 16.80
    (~4.9x)**; `block_world_2` 7.43 -> 14.92 and 7.40 -> 15.04 (~2x each).
    `block_world_2` is still 2x under target, so the open-terrain regime is
    improved but not solved; merging adjacent columns that share a face into
    one wider scale+blit remains the untried idea.
- **A3.3 unit 2c, and the END of the planned optimisation queue: merging
  adjacent columns is DEAD, measured.** The plan's last remaining idea was to
  merge adjacent columns that hit the same face into one wider scale+blit.
  Measured the run lengths before building it: **mean run of identical
  adjacent columns is 1.05-1.12** (block_world_2 1.05, block_world_1 1.12),
  i.e. essentially every column differs from its neighbour, because each has
  its own distance and therefore its own strip height and shade. Loosening the
  test to "within 1px" changes nothing. The only long runs are a couple of
  dozen per frame at silhouette edges. So the merge machinery would add
  per-column bookkeeping to collapse ~5% of strips at best -- the same trade
  that made occlusion culling a net LOSS on open terrain. **Do not build it.**
  (`scratchpad measurement, reproducible: spy on _draw_wall_strip, group by
  x0, compare adjacent columns' strip lists.`)
- **What shipped instead as 2c: shaving the per-strip path, ~+5%,
  pixel-identical.** `screen.get_height()` ran ~20,600 times a frame for a
  value the caller already had (now passed in, default kept for other
  callers); `_has_neighbor` was a Python call twice per strip (~18,000/frame,
  inlined at the one hot call site, function kept and still tested);
  `wall_shade`/`face_shade` and the per-cell near/far got the same
  min/max-to-conditional treatment as 2a. `block_world_1` static 34.0/34.4 ->
  35.7/35.9, `block_world_2` 15.0 -> 15.7 both conditions; `block_world_1`
  walking flat, which is consistent with the two-regime model -- its cost is
  near-wall pixel work, not per-strip overhead.
- **Scoped for a future session: `docs/BLOCK_WORLD_PERF_PLAN.md`** (written
  2026-09-06). It contradicts the "needs a different rendering approach"
  guess below, with measurements: drawing is 51 ms of a 65 ms frame (marching
  and the loop are only 13.5), the draw count is dominated by distance, and
  `render_distance` 10 already measures **32.8 fps -- the target met** -- if
  distance fog is added first so a shorter view reads as haze instead of the
  hard brown cut it produces today. Phase 1 is a rendering change, not a
  rewrite; numpy (the old suggestion) turns out to be absent from this project
  entirely and would be a new hard dependency for every exported game.
- **Where Block World stands now.** `block_world_1` **meets its 30fps target
  standing still (35.9)** and runs at ~16.5 walking; `block_world_2` is at
  ~15.7, still 1.9x under. Every idea in the A3.2 profile has now been either
  shipped or measured and rejected. Going further on open terrain needs a
  DIFFERENT rendering approach (numpy-vectorised column compositing, or
  batching the whole frame into one surface op), not another micro-pass --
  that is a new plan, not a continuation of this one.
- **Follow-up decision, same day: the block_world extension's further work
  is set aside** (not deleted — `extensions/block_world/`, both samples,
  and all their tests remain and stay green) in favor of a cheaper vertical
  shooter, `examples/sky_strike_1` (see its own README for the design and a
  real spawn-off-screen `outside_room` bug this session's authoring hit).
  `block_world_1`/`block_world_2` were removed from the Welcome tab's
  `SAMPLE_PROJECTS` list (`widgets/welcome_tab.py`); the beginner edition's
  sample whitelist (`config/editions.py`) was unaffected, since both
  already sat outside it via the `_advanced_prefixes` filter
  (`tests/test_edition_sample_filter.py`) — `sky_strike_1` was added to
  that whitelist instead, being simple enough for a beginner. Re-add the
  two Welcome tab tuples to bring block_world back into view if work on it
  resumes later.
- **Update 2026-09-09: `docs/BLOCK_WORLD_PERF_PLAN.md` Phase 1 shipped
  (2026-09-07, one day after the "set aside" note above) as a deliberate,
  narrow exception — it's a visual fix (kills the hard brown horizon cut)
  as much as a speed one. Re-measured fresh on an explicit user ask to pick
  the fps item back up: `block_world_2` now 26.5/27.3 fps (static/walking,
  30fps target) — only ~1.1x under, down from ~2x. `block_world_1` meets
  target standing still; walking (16.2, 1.8x under) is untouched by fog —
  an enclosed maze, never render-distance-bound. Asked the user whether to
  chase Phase 2 (block_world_2's last ~10%, est. ~+5%) or the untouched
  block_world_1-walking regime; **decided to stop here**, matching the
  plan doc's own recommendation not to start Phase 2/3 without a clear
  need. The "set aside"/Welcome-tab decision above still stands — this was
  a re-measurement, not a reversal. Full detail in
  `docs/PROJECT_STATUS.md` item 5.
### ~~`set_block_reward` missing on the Kivy export target~~ (DONE 2026-09-11)
- Found while porting Tier 8 crafting to Kivy (2026-09-09), logged rather
  than fixed there (a different action, out of that plan's own Unit 2
  scope) — picked up on an explicit ask to work through the open-items
  list. `_bw_set_block_reward` (scene method, mirroring
  `_bw_set_block_protection`'s validation shape exactly) +
  `_cg_set_block_reward` (codegen, mirroring `_cg_set_block_protection`)
  added to `extensions/block_world/export_kivy.py`, plus a `rewards`
  payout check in `_bw_break_block` calling `from main import set_score;
  set_score(int(points), relative=True)` — the same lazy-import pattern
  every other score/lives/health action on this export target already
  uses, matching desktop's own `game_runner.score += int(points)`
  semantics.
  `tests/test_kivy_block_world_reward.py` (11 tests: codegen, a
  compile-check, and real execution against `_blank_scene` covering the
  same registration/payout/protection-wins-first/accumulation scenarios
  `tests/test_block_world_reward.py` already covers on desktop) +
  `tests/test_block_world_reward_export_parity.py` (4 tests: desktop vs.
  Kivy outcome equality — the registered reward value and the total
  points paid out for a given break sequence match across both engines,
  even though the payout *mechanism* differs by design, mirroring
  `test_block_world_crafting_export_parity.py`'s own two-tier approach).
  Mutation-tested for real (temporarily disabled the Kivy payout —
  4 of the 15 new tests failed exactly as expected, reverted after).
  `tests/test_kivy_block_world.py`'s shared `_stub_kivy_env` harness
  gained a `set_score`/`score_calls` stub on its fake `main` module
  (used by every sibling Kivy Block World test file, not just this one).
  Full suite: 4804 passed, 0 failed, 11 skipped.

## Kivy export: variable NAMES and VALUES (fixed 2026-09-06)

Found while making `global.X` work on Kivy (A4), fixed straight after. Both
were silent -- the export built and ran, it just did the wrong thing -- and
both affected `set_variable` and `test_variable` alike.

- **The scope prefix on a NAME was ignored.** The generator prepended `self.`
  to whatever it was handed, so `self.coins` wrote to `self.self.coins`,
  `other.hp` to `self.other.hp`, and `global.coins` emitted
  `self.global.coins` -- a SyntaxError, `global` being reserved. On the read
  side `test_variable` did `getattr(self, 'global.coins', 0)`, which raises
  nothing and simply answers 0 forever, so the condition was quietly dead.
  `_variable_read_code` is now the single shared reader for both actions, so
  the two cannot disagree about where a name lives; `other` resolves only
  inside a collision handler (None everywhere else, as the rest of this
  generator already assumes) and a write through it is dropped rather than
  raising.
- **A VALUE expression was emitted as a string literal.** `set_variable coins =
  coins + 1` became `self.coins = 'coins + 1'`, so the most ordinary counter a
  student writes assigned text instead of incrementing. `_value_code` now
  mirrors the desktop runtime's `_parse_value` routing: an arithmetic
  operator, a GML function call or a scoped reference means expression;
  anything else stays text; quoted text keeps its content and loses its quotes
  (desktop strips them, this used to keep them); and an expression that does
  not parse falls back to the literal, which is safer than desktop, where
  operator-looking prose evaluates to 0.

`tests/test_kivy_global_variables.py` covers both by EXECUTING the generated
lines rather than matching their text.

## Project format / persistence

### ~~Manifest-ify objects & sprites in project.json~~ (DONE 2026-08-14 objects, DONE 2026-08-15 sprites)
- **Do this carefully, with a round-trip test, just before the final
  validation pass before the 1.0 release.** It changes the on-disk save
  format for every project, so it is deliberately scheduled late.
- Today the modular split is half-done. `_prepare_project_data_for_save`
  (`core/project_manager.py`) strips **rooms** (instances) and **playgrounds**
  (walls/robots/colors) out of `project.json`, leaving only a metadata stub +
  `_external_file` pointer — clean single-source-of-truth. **Objects and
  sprites never got that treatment:** they are written *both* as full bodies in
  `project.json` *and* to `objects/*.json` / `sprites/*.json`. That dual storage
  is why editing an asset means editing both files in lockstep or they drift
  (the loader hides the drift because `merge_object_file` lets the modular file
  win). Big `project.json`, unreviewable diffs, and Dropbox/git conflict
  surface are the cost — see the rc.12 plateforme_3 cleanup where obj_power had
  to be removed from both places.
- TODO: extend the rooms/playgrounds pattern to objects and sprites — on save,
  store only a reference/manifest entry in `project.json` (asset name +
  `_external_file`, like rooms do) and keep the body solely in the per-asset
  file. The loader already tolerates string-reference entries (`isinstance(
  object_data, str)` branches in `_load_objects_from_files` /
  `_load_sprites_from_files`), so the read path mostly works already.
- **2026-08-14 investigation (audit-is-a-lead correction — re-verified before
  touching anything, per this doc's own discipline; blast radius is bigger
  than this entry originally described, so scope changed rather than the risk
  being absorbed silently):**
  - **Sprites carry no real "heavy" payload worth stripping.** Sprite pixel
    data lives in a sibling `.png`, never in the JSON; `sprites/<name>.json`
    is already small (~350-450 bytes in `examples/maze_1`, all scalar
    metadata — width/height/origin/frame count/animation params). Manifest-
    ifying sprites would require adding sprite-file loading (currently
    **absent entirely**) to `export/base_exporter.py` (exe/macos/linux),
    `export/android/android_exporter.py`, and `export/ios/ios_exporter.py` —
    real new code in three untestable-here export paths, for near-zero size
    benefit. **Scope narrowed: sprites are staying dual-stored.** The
    actual size/diff/conflict pain the top of this entry describes is
    entirely an **objects** problem (event/action trees, not sprite
    metadata) — `obj_person` in `examples/maze_1` is 1474 bytes serialized
    (2 events) vs. its sprite's 404.
    **Reopened 2026-08-14 (explicit ask):** scheduled as
    a now-removed plan doc's Tier 6, following the objects
    precedent (this section) exactly, sequenced after the plan's Block World
    texture tier since both touch the same three export-loader files.
  - **Objects: stripping only `events` (not the full body) is the safe cut.**
    Every one of the six known loaders (`core/project_manager.py`,
    `runtime/game_runner.py`, `export/base_exporter.py`,
    `export/HTML5/html5_exporter.py`, `export/android/android_exporter.py`'s
    own hand-rolled merge, `export/ios/ios_exporter.py`'s own hand-rolled
    merge) already correctly restores `events` from `objects/<name>.json` —
    confirmed by reading each one, not assumed. The other object fields
    (`sprite`/`visible`/`solid`/`persistent`/`depth`/`parent`/`mask`/dates)
    can stay embedded as lightweight browsable metadata, mirroring how
    rooms keep `width`/`height`/`background_color` embedded and only
    `instances` moves out.
  - **But two MORE independent readers exist that bypass all six loaders
    entirely, load `project.json` straight off disk, and read `events`
    with no merge step at all — found by grep, not in the six-loader
    survey above, which is exactly why this needed a full sweep before
    coding:**
    1. `export/Aseba/aseba_exporter.py` — `AsebaExporter.export()` is
       handed a raw `project.json` **path** by
       `core/ide_window.py:export_aseba_code` (not the live merged
       `current_project_data`) and never reads `objects/*.json` at all.
       Stripping `events` would silently export **empty** Thymio/Aseba
       robot programs.
    2. `utils/resource_packager.py`'s `ResourcePackager.export_object`
       (Tools → Export Object / single-asset sharing, `.gmobj` packages)
       also reads `project.json` straight off disk with no object-file
       merge — `export_room` right next to it already DOES merge
       `rooms/<name>.json` (proof this exact class of bug is real and
       already had to be fixed once, for rooms, in this same file).
       Stripping `events` would ship `.gmobj` packages with no events —
       silently broken object sharing.
  - **The 7 fallback call sites — all individually cleared (2026-08-14),
    2 were real bugs, fixed:**
    - `widgets/asset_tree/asset_tree_item.py` — only reads a sprite's
      `file_path` (sprites untouched). Safe as-is.
    - `widgets/asset_tree/asset_tree_widget.py` — its `objects` category
      only routes to the already-fixed `ResourcePackager.export_object`/
      `import_object`; its own direct read (`get_room_list`) only touches
      room names. Safe as-is.
    - `editors/base_editor.py` (`load_project_data()`) — its one real
      caller (`object_editor_main.py`, next) only reads `sprites`/
      `settings`. Safe as-is.
    - `editors/object_editor/object_editor_main.py` — `load_project_assets`
      reads only the sprite list + Blockly preset for the sprite combo and
      "Parent" object dropdown (`object_data.keys()`/`.sprite` only, never
      `.events`). Safe as-is.
    - `editors/room_editor/__init__.py` (`load_available_objects`) — the
      object palette only reads `object_data.get('sprite')` for icons.
      Safe as-is.
    - `editors/object_editor/blockly_widget.py` — both hits only touch
      `settings.blockly_preset`, never `assets.objects`. Safe as-is.
    - `extensions/thymio/editor/__init__.py` (`_refresh_linkable_objects`)
      — **real bug, fixed.** Detected Thymio objects via
      `event_name.startswith('thymio_')` reading straight off the
      unmerged disk copy; an object identifiable as Thymio only by its
      events (no `thymio`-prefixed name, no explicit `is_thymio` flag)
      would have silently vanished from the "linkable objects" list. Now
      reuses `run_playground`'s own `_load_external_objects` merge helper
      (right below it in the same file, which already did this correctly)
      instead of a second, incomplete copy of the same logic.
      `tests/test_playground_linkable_objects_merge.py` (2 tests,
      confirmed to fail without the fix).
  - **A third real bug found beyond the original 9-site list, also fixed:**
    `widgets/asset_tree/asset_operations.py`'s `remove_asset_from_project`
    legacy fallback (no `project_manager` attached to the tree) read
    `assets[asset_category][asset_name]` straight off disk and handed it
    to `trash_asset` — whose own docstring requires "the FULL project.json
    entry... recorded verbatim so restore_asset can hand it straight
    back." **This exact bug already existed for rooms today**, independent
    of this change (rooms have been manifest-ified all along) — extending
    the same treatment to objects just made it apply there too. Fixed by
    merging the `<type>/<name>.json` side file into the snapshot before
    trashing, for both rooms and objects.
    `tests/test_audit_asset_operations_sidefiles.py::
    test_legacy_fallback_delete_merges_side_file_before_trashing`
    (confirmed to fail without the fix — a genuine pre-existing gap, not
    speculative).
  - **Implemented.** `core/project_manager.py`'s `_prepare_project_data_for_save`
    now takes the target `save_path` and, when `<save_path>/objects/`
    exists (mirroring `_save_objects_to_files`'s own gate — by this point
    it has already written every object's full body there this save), sets
    `events: {}` + `_external_file` on each object's project.json entry.
    A project with no `objects/` dir (legacy/embedded-only) is left fully
    embedded, unchanged. Sprites are untouched (see above).
  - **Round-trip test, done** (mandatory per the note below):
    `tests/test_manifest_ify_objects_round_trip.py` (7 tests) — a fresh
    project (save strips `events` to the side file; full load→save→reload
    cycle proves `current_project_data` gets every field back, not just
    `events`; a second save/load cycle is stable/idempotent), a legacy
    embedded-only project (no `objects/` dir — save leaves `events` fully
    embedded, byte-for-byte unchanged from before this feature existed),
    a `.zip` export/import round-trip, and a real bundled sample
    (`examples/maze_1`, copied to a temp dir first — `_save_to_folder`
    itself refuses to write into `examples/`) proving every real object's
    actual events survive a save→reload cycle, not just a synthetic
    fixture's. Full suite 2903 → 2913 passed, 0 failed across this
    session's commits.
- Round-trip test is mandatory: load a representative project → save → reload,
  and assert the in-memory `current_project_data` is byte-for-byte equivalent
  (no events/sprite-frames/params lost), for both a fresh project and a legacy
  embedded-only one. Prove it against pre-refactor HEAD per the audit
  methodology. Also verify `.zip` export/import still round-trips.
- Why it matters long-term: smaller `project.json`, clean per-asset git diffs,
  and far less Dropbox "conflicted copy" / merge risk across the multi-machine
  workflow.
- **2026-08-15 — sprites done too** (Tier 6 of a now-removed plan doc).
  The 2026-08-14 "scope narrowed: sprites are staying dual-stored" call above
  was **reopened by explicit ask**, not overturned on the merits — the actual
  implementation strips the *whole* sprite body (not just one field, since
  sprites have no single risky subfield the way objects have `events`) to a
  `{name, asset_type, _external_file}` stub in `_prepare_project_data_for_save`,
  gated on `sprites/` existing (same pattern as objects). A fresh survey (not
  the stale 2026-08-14 one, which never got past "would need new code, scope
  narrowed") found **6 real gaps**, all fixed with regression tests:
  1. `export/HTML5/html5_exporter.py` had **zero** sprite-file merge at all —
     new `_load_sprite_files` (mirrors `_load_object_files`), called before
     both `encode_sprites` and the `gameData` embed (engine.js reads sprite
     metadata straight from that embed at browser runtime, not just at
     export-encode time — this was the biggest of the six).
  2. `export/base_exporter.py`'s `BaseKivyExporter._load_project` (covers
     exe/linux/macos **and** Android via inheritance — Android overrides the
     room/object loaders but not this one) and `export/ios/ios_exporter.py`'s
     own hand-rolled loader both had zero sprite merge; both got one, using
     `utils/project_file_merge.merge_sprite_file`.
  3. `editors/room_editor/__init__.py::load_available_objects`'s disk fallback
     (detached/floated room editor with no reachable `current_project_data`)
     fed the object palette an unmerged stub — new `_merge_sprite_files_into`
     helper.
  4. `widgets/asset_tree/asset_tree_item.py::load_object_sprite_thumbnail`'s
     own separate disk-fallback (distinct from the sprite-category thumbnail
     path, which was already safe) — merged inline.
  5. `utils/resource_packager.py`'s `export_object`/`export_room` had zero
     sprite merge (object *events* were already merged here from the 2026-08-14
     work; sprites got no equivalent) — a shared `.gmobj`/`.gmroom` package
     would ship (and an importing project would permanently receive) a bare
     stub with no `file_path`/dimensions/frames/origin. New
     `_merge_sprite_files` static helper, called in both export functions.
  6. The trash/rollback gate: `core/asset_manager.py::delete_asset` (preferred
     path) and `widgets/asset_tree/asset_operations.py::remove_asset_from_project`
     (legacy fallback) only recorded a `<type>/<name>.json` side file for
     `("rooms", "objects", "playgrounds")` — `"sprites"` was missing from both,
     so deleting a sprite left `sprites/<name>.json` orphaned on disk instead
     of moving it to `.trash/` (same hazard class as the already-fixed M59).
  Also added `thumbnail`/`image_file` to `utils/project_file_merge.py`'s
  `_SPRITE_FILE_KEYS` whitelist — both appear in real sprite dicts
  (`thumbnail` is read by `core/asset_manager.py`/`utils/asset_trash.py`) but
  were missing from the merge, which would have silently dropped them on the
  very first stub round-trip. Round-trip tests:
  `tests/test_manifest_ify_sprites_round_trip.py` (10 tests, mirrors the
  objects suite exactly — fresh/legacy/zip/real-sample) and
  `tests/test_manifest_ify_sprites_export_paths.py` (10 tests, one per fixed
  gap above). Full suite 3036 passed, 0 failed, 7 skipped (env-dependent).

## Export

- ~~**The desktop applies an instance's scale inconsistently**~~ **DONE 2026-12-26** (`docs/FOLLOWUPS_2026-12-26_PLAN.md` A0-A5): the desktop, HTML5, Android/iOS and the room editor now draw, collide and click a scaled instance about its origin, and a negative scale mirrors. The room preview thumbnail (`utils/room_preview_generator.py`) followed on 2026-12-27 (`tests/test_room_preview_origin.py`). Original note: (found 2026-12-25 while porting it to Kivy,
  K8): `render()` draws the scaled picture with its TOP-LEFT at the unscaled x - origin (so a centred
  sprite scaled up grows right and down, not about its origin); collisions use the UNSCALED box
  (`runtime/collision.py` `_bbox_in_world`); the mouse box IS scaled, about the origin
  (`runtime/input_handler.py` `point_over_instance`). So a sprite drawn twice as big collides at its old
  size and is clickable where it is not drawn. Kivy now copies all three rules exactly (K8); HTML5 not
  checked. GameMaker scales all three about the origin. Changing it would move existing games -- decide first.
- ~~**No target runs Intersect Boundary.**~~ **DONE 2026-12-26** on all three targets
  (`docs/FOLLOWUPS_2026-12-26_PLAN.md` B0-B4): fires once on the step the picture starts crossing a room
  edge, just before Outside Room; `tests/test_intersect_boundary.py`. Found 2026-12-25 (K6b).
- ~~**HTML5's Outside Room ignores the sprite origin**~~ **DONE 2026-12-28** (found 2026-12-26, plan B0):
  `engine.js` step 5b now tests the picture at `x - origin_x` / `y - origin_y`, as the desktop and Kivy do,
  so a centred sprite's Outside Room no longer fires half a sprite late on one side and early on the other
  in a browser; `tests/test_html5_outside_room_origin.py` (cases checked against the desktop's own answer).
- ~~**A falling instance hangs up to a pixel above the floor**~~ **DONE 2026-12-26** (`docs/FOLLOWUPS_2026-12-26_PLAN.md`
  C0-C3): the blocked-move slide now finishes the last fraction on the desktop, Kivy and HTML5 (which had no slide at
  all), so the collision box rests exactly on the floor; `tests/test_landing_flush.py`. Found with it and fixed: the
  Kivy export dropped EMPTY collision events, so a solid never blocked such a pair on Android/iOS (all twelve raycast
  examples' player has empty wall events).
- ~~**An instance resting on a floor with gravity still on falls through it after a while**~~ **DOCUMENTED, not
  changed, 2026-12-28** (wiki Tutorial-Platformer "Troubleshooting", all nine languages: keep Stop Movement or Set
  Vertical Speed 0 in the collision with the ground, never an empty event; `tests/test_gravity_resting_on_floor.py`
  pins it, and also that a solid floor stops a mover only if the mover has a collision event for it). Original note
  (found 2026-12-26, older behaviour, not changed): a blocked move does not reset vspeed, so gravity keeps adding to it, and once vspeed is larger
  than the floor is thick the move tests only the far side and jumps past. Platformers avoid it by setting gravity 0 /
  vspeed 0 when grounded (plateforme_3 does). GameMaker leaves vspeed to the author too; a cap or a swept test would
  change every game, so decide first.
- ~~**Kivy vs desktop: one `obj_monstre` in `plateforme_3` turns 8 px apart**~~ **DONE 2026-12-27**: the Kivy export
  ignored parents entirely. A collision event aimed at a parent never fired for its children (the monster walked through
  the invisible `obj_marqueur`, a child of `obj_brique`, that turns it), and a child with no events of its own did nothing.
  Each object is now generated from `resolve_parent_inheritance` (the desktop's own function), and the scene looks for a
  handler by the other object's name and then its parents', most specific first. Affects `maze_2`-`4`,
  `plateforme_2`/`3` and `treasure`; `tests/test_kivy_desktop_trace.py::test_parents_collide_and_inherit_as_on_the_desktop`.
  Found with it: in `treasure` the Kivy export drew `bonus` at its room position for the first frame, and its
  `monster`s differed from step 1 -- both **DONE 2026-12-28**: the picture now follows a Create event's move at once;
  and the monsters' `adapt_direction` script failed `hspeed == 0` (Kivy left cos 90 deg = 6e-17, the desktop rounds it
  to 0), asked `game.check_collision_at_position` at a mirrored height with `"any"`/`"all"` swapped, and read/wrote
  `self.x` at the picture's edge, not the origin. `treasure` now agrees over 300 steps at several seeds;
  `tests/test_kivy_desktop_trace.py::test_scripts_see_the_world_as_on_the_desktop`.
- ~~**Kivy vs desktop: two older differences**~~ **DONE 2026-12-28** (found the same day running
  `tools/compare_kivy_desktop.py` over every example). `sky_strike_1`: the export never ran **Game Start, Room Start or
  Room End** at all (the methods were generated, nothing called them), so the enemy alarms set in Game Start never rang
  and no enemy ever came on a phone; they now run in the desktop's order (`tests/test_kivy_lifecycle_events.py`). Then a
  created instance ran its Create event at the END of the step and did not move on it; it now runs right after the event
  that made it and moves on that step, so two alarms on one step draw their random numbers in the desktop's order.
  `views_2`: not a visible difference -- step 0 is before the desktop has placed any view, while the export places them
  as it draws its first frame; the trace tool now compares views from step 1. **Game End** never runs on the desktop
  either (the event exists, nothing fires it), so the export does not run it. Every example now agrees over 100 steps.
- ~~**HTML5 and Kivy: 60 game steps a second whatever the room speed.**~~ **DONE 2026-12-24**: the desktop's
  clock ticks `settings.room_speed` times a second; both exports stepped 60 times and rescaled only movement, so
  alarms, Step-event counters and gravity timing ran 60/room_speed too fast (raycast_8's lift twice as fast at
  room speed 30), and Kivy also ignored `settings.room_speed` entirely. Now `engine.js` steps `roomSpeed` times a
  second with nothing rescaled, Kivy bakes the speed in and schedules each scene's update at it, and
  `set_room_speed` holds for the rest of the game on both, as on the desktop. Tests:
  `tests/test_html5_fixed_step_loop.py` (30 steps/s at 60/120/144 Hz), `tests/test_kivy_room_actions.py`.
- ~~**Kivy: sprite animation runs on seconds, not steps**~~ (found 2026-12-24, **DONE 2026-12-25**, `d43fe470`):
  `_advance_animation` added `image_speed * dt`, and `set_sprite` reset `image_speed` to the sprite's own speed
  (frames per second), a field the desktop never reads. It now adds `image_speed` subimages per step and leaves
  `image_speed` alone on a sprite change, as the desktop and HTML5 do; the scene steps at the room speed, so it
  matches Test Game step for step (`tests/test_kivy_animation_steps.py`, against `GameInstance.step`). Every
  Kivy sample with a strip now animates at its Test Game rate (most were slower before); nobody has watched one
  on a phone.
- ~~**HTML5: *Precise collision* on a sprite has no effect.**~~ **DONE 2026-12-22**: `engine.js` refines a box hit
  with per-frame pixel masks (alpha > 127, as pygame) in collision events and the place-free checks, only when both
  sprites are precise, never rotated/scaled -- the desktop's `_precise_refine` rules; the solid-wall stop stays on the
  rectangle on both. Pinned position by position against the desktop: `tests/test_html5_precise_and_bg_stretch.py`.
  **Kivy DONE 2026-12-25** (`69c5a2f3`): a precise sprite's masks ship in `sprite_meta` (`masks`, one int per
  row) and `GameObject._precise_overlap` refines collision events and `check_collision_at` (If Collision, Check
  Empty, pushing) when both sprites are precise; the solid-wall stop, `_check_wall_ahead` and Jump to Random stay
  on the rectangle. Pinned offset by offset against pygame's `Mask.overlap` (`tests/test_kivy_precise_collision.py`).
  Kivy still places pictures by their corner (no origin), so this matches the desktop for top-left-origin sprites.
- ~~**HTML5: an older room with `bg_stretch: false` still shows its background stretched.**~~ **DONE 2026-12-22**
  (same test file). **Kivy DONE 2026-12-25:** it always stretched; with `bg_stretch` false the picture is now drawn
  at its own size from the room's top-left (`tests/test_kivy_bg_stretch.py`, including a real Kivy frame).
- ~~**HTML5: a sprite with no explicit collision box uses the whole frame.**~~ Overstated when written: both exporters
  already write the automatic box into the game data. The real difference, **fixed 2026-12-22**: they counted every
  pixel not fully clear, the desktop only alpha above 127, so a faint edge made the web box bigger
  (`tests/test_html5_precise_and_bg_stretch.py`).

### ~~Kivy export: "Destroy all instances of <object>" destroys the caller instead~~ (DONE 2026-11-19)
- Found 2026-11-06 building the Junior "Treasure Maze" lesson
  (`docs/junior/lessons/maze2/`): a key that runs `destroy_instance` with
  `target: "object"` / `target_object: "obj_door"`. Desktop handles it
  (`runtime/action_spawn.py`); **HTML5 did not either and is fixed**
  (`export/HTML5/templates/engine.js`, `case 'destroy_instance'`, verified in
  headless Chromium: doors 3 -> 0 after the key, previously only the key vanished).
- ~~**Still open on Kivy (Android/iOS):** `destroy_instance` only knew `self` and
  `other`, so the same action generated `self.destroy()` and the doors stayed.~~
  Fixed in `c7a1071e`, see the next bullet.
- **Fixed 2026-11-19.** `code_generator.py`'s `destroy_instance` branch now emits
  `[_o.destroy() for _o in list(self.scene.instances) if getattr(_o, 'object_name',
  _o.__class__.__name__) == '<object>']` for `target: "object"` (a bare
  `pass` when no object is named; `self`/`other` unchanged). `tests/
  test_kivy_destroy_all_of_object.py` executes the generated line against a
  stand-in scene and compiles a real export of the Treasure Maze. **Not run on a
  device or under real Kivy.**

### ~~HTML5 export: the game loop is not clocked, so it runs faster on 90/120 Hz screens~~ (DONE 2026-11-19)
- Found 2026-11-03 while building the Junior "My First Maze" lesson
  (`docs/junior/lessons/maze/`). `Game.gameLoop()` in
  `export/HTML5/templates/engine.js` takes one step per
  `requestAnimationFrame`, with no time step or frame cap (its own comment calls
  the rate "uncapped (~60fps)"). Desktop runs at `room_speed` steps/second. On a
  phone or monitor refreshing at 90 or 120 Hz the exported game therefore runs
  up to twice as fast (a hero at speed 4 moves 8 px per 60th of a second). **Read
  from the code, not measured on a high-refresh device.** Headless Chromium at
  60 Hz moved the maze hero 248 px in 1 s, as designed.
- Fix would be a fixed-step accumulator in `gameLoop` (run `room_speed` steps per
  real second, render once per frame). Not done: it changes every exported game's
  timing, and CI has no JS engine, so it wants a real-browser check
  (Playwright works on the dev box) at 60 and a forced higher refresh rate.
- The lesson's teacher guide states the limit honestly instead.
- **Fixed 2026-11-19.** `Game.gameLoop(frameTime)` is now a fixed-step
  accumulator: 60 LOGIC steps per real second (`_logicStep`: input, extension
  per-step hooks, `room.step`), one render per animation frame. 60 was chosen
  because every per-step quantity in the engine (the `roomSpeed/60` factor,
  gravity, alarms, micro:bit `dt`) already assumed a 60 Hz step, so exports on a
  60 Hz screen behave exactly as before. A 2 ms tolerance absorbs vsync jitter
  (no skipped/doubled steps at 60 Hz); a hidden tab (>250 ms gap) or a stall
  drops the backlog instead of fast-forwarding. Verified in real Chromium with a
  fake animation-frame clock at 30/50/60/75/90/120/144 Hz: 120 steps in 2 s every
  time (`tests/test_html5_fixed_step_loop.py`, browser half skips without
  Playwright). **Not measured on a real high-refresh phone.** Old exported files
  keep the old behaviour until re-exported. The Kivy export has its own
  (already dt-based) loop and was never affected.

### ~~HTML5 export has no `remember_destroyed` support either~~ (DONE 2026-09-09)
- Found 2026-09-08 while fixing L17 of `docs/FULL_AUDIT_2026-09-07.md`
  ("Kivy export has no `remember_destroyed` support"). That finding's own
  rationale claimed "(desktop + HTML5 honour it)" — verified false by
  direct grep: `grep remember_destroyed export/HTML5` is empty too, same
  as Kivy was. So an object flagged `remember_destroyed` respawned on
  every room restart/revisit on the HTML5 target as well, not just
  Android/iOS. Kivy already had real support (ported from the desktop
  runtime's `GameRunner._destroyed_memory` — see
  `export/Kivy/kivy_exporter.py`'s `GameApp._destroyed_memory` /
  `Scene.room_name` / the per-object `remember_destroyed` flag,
  `tests/test_kivy_remember_destroyed.py`); scoped out of L17 deliberately
  (that finding's own verify command only checked Kivy) rather than
  silently expanding it. **Fixed 2026-09-09** (`fae60e23`): ported the
  same mechanism to `engine.js`'s `GameObject`/`Game`/`GameRoom` (bakes
  `remember_destroyed`, a `_destroyedMemory` map, the cleanup pass
  records it, `buildRoom` prunes it, `restart_game` clears it).
  `tests/test_html5_remember_destroyed.py` (6 tests).

### ~~iOS exporter has no app icon~~ (DONE 2026-08-14)
- Done: `iOSExporter.export_settings['icon_path']` (same key `exe_exporter.py`/
  `macos_exporter.py` already use) is resized into every AppIcon.appiconset
  slot via Pillow (`_generate_appiconset_from_image`, flattened onto opaque
  white first — Apple rejects an alpha-carrying app icon), or, with no
  `icon_path` set, `resources/ios/AppIcon.appiconset/` is copied in wholesale
  as PyGameMaker's own default (`_populate_appiconset`) so an export is never
  icon-less. `_install_app_icon` (new Step 7b, after the Xcode project is
  created, before `xcodebuild` archives) locates the appiconset kivy-ios's
  template already ships via `rglob` — robust to the exact folder name/depth
  rather than hardcoding `Assets.xcassets` — falling back to the conventional
  `<app>/Images.xcassets/AppIcon.appiconset` location if the template ships
  none. Deliberately never fails the whole export: a bad/missing `icon_path`
  or an unexpected project layout logs a warning and falls back, since an
  icon-less build (the pre-existing behaviour) is still a successful one.
- No macOS/Xcode/kivy-ios available to run the real IPA build end-to-end
  (matches this module's pre-existing zero test coverage) — verified instead
  with pure filesystem + Pillow tests that don't need either: exact pixel
  dimensions per manifest slot, RGB (no alpha) output, white-flattened
  transparency, graceful fallback on a missing/corrupt source image, and
  `_find_appiconset_dir`/`_install_app_icon` against hand-built fake project
  trees. `tests/test_ios_exporter_icon.py` (11 tests). Suite 2872 → 2883
  passed, 0 failed.

### ~~Kivy/Android export — remaining parity gaps~~ (DONE — every listed gap closed; the one remaining item is an environment ceiling, not neglected work, see below)
- Found while validating the `match3_1` bundled sample (2026-07-03) for
  Android. The two blocking gaps were **fixed the same day** in
  `export/Kivy/kivy_exporter.py` (regression tests:
  `tests/test_kivy_draw_queue_mouse_export.py`, which also runs the exported
  match3_1 game headlessly against stub kivy modules — the first
  execute-the-generated-code export test):
  - ✅ **`draw` events now run.** The exported `GameObject` initializes
    `self._draw_queue` / `mouse_x` / `mouse_y`; the scene loop's step 8
    calls `on_draw` then `_render_draw_queue`, which renders the IDE
    runtime's command schema (rectangle / circle / ellipse / line / text /
    scaled_text, room coords y-down → Kivy y-up) into an InstructionGroup
    on `canvas.after`.
  - ✅ **Left-mouse events now export.** `mouse_left_press`/`_button`/`_down`
    → `on_mouse_left_press`, `mouse_left_release` → `on_mouse_left_release`;
    the scene's `on_touch_down`/`on_touch_up` invert the Android container
    transform (or the desktop DPI window scale), set room-coordinate
    `mouse_x`/`mouse_y`, and dispatch to every instance with the handler
    (IDE-runtime semantics: no hit-test). *Superseded 2026-12-25:* a button event now runs only over the
    instance (its collision box) and Global ones anywhere, as the desktop does (`143b55d7`, `3a687934`).
  - ✅ The Android virtual D-pad is now generated only when the project has
    keyboard events (`NEEDS_DPAD`), so touch-only games don't get a corner
    overlay that swallows taps.
- **Still open** (deferred, none block `match3_1`):
  - ~~Draw-queue types `background` / `health_bar` are not rendered~~
    **DONE 2026-07-15** (deferred-items plan tier 1): both now render —
    `background` resolves by name via a new `BACKGROUND_PATHS` map
    (backgrounds copy to `assets/images/` alongside sprites but get their
    own map, not merged into `SPRITE_PATHS`, so a same-named sprite and
    background can't collide) with tiling support; `health_bar` is two
    rectangles + a border. All four draw-queue types (`sprite`/`lives`/
    `background`/`health_bar`) are now implemented on Kivy. Regression:
    `tests/test_draw_queue_background_health_bar.py` (includes a headless
    stub-kivy run that actually renders both and checks the resulting
    Rectangle sizes, not just source-level checks).
  - ~~New finding, not fixed: structured `draw_rectangle`/`circle`/
    `ellipse`/`line`/`arrow`/`variable`/`health_bar`/`background`
    *actions* have no codegen case~~ **DONE 2026-07-16.** All 8 action
    types now have a `process_action` branch in
    `export/Kivy/code_generator.py`, each emitting a
    `self._draw_queue.append(dict(type=..., ...))` matching the runtime's
    `execute_draw_*_action` schemas exactly: rectangle/ellipse/circle/line
    are direct param translations; `draw_arrow` precomputes the two tip
    segments at run time via inlined `atan2`/`cos`/`sin` (mirroring
    `execute_draw_arrow_action`'s geometry, since the draw-queue renderer
    only knows how to draw pre-computed line segments, not "arrows");
    `draw_variable` routes its expression through the existing
    `_resolve_instance_names` global-name resolver (`score` →
    `get_score()`, etc.); `draw_health_bar` reads the app's live
    `get_game_app().health`; `draw_background` resolves through a new
    `background_paths` map threaded into `ActionCodeGenerator.__init__`
    and all 4 export call sites, emitting an honest `pass  # ... not
    found in export` comment for an unresolvable name instead of a silent
    no-op. **Surfaced a genuine desktop-runtime bug along the way:**
    `runtime/game_runner.py`'s `_DRAW_HANDLERS` dispatch table had no
    `'arrow'` entry at all, so `draw_arrow` silently drew nothing even on
    the pygame desktop runtime, not just on export — fixed by adding the
    entry plus a new `_draw_arrow` method (shaft + two tip line segments).
    HTML5 got the matching 8 `case` blocks in `engine.js`'s
    `executeAction` switch (reusing `parseNumParam` for numeric params and
    `gmExpressionValue` for `draw_variable`'s expression, matching the
    existing `draw_text`/`draw_score` cases' conventions) plus a new
    `'arrow'` case in `renderDrawCommands` (the draw-queue *renderer*, a
    separate switch from `executeAction`) to actually paint the segments
    on the canvas. Regression: `tests/test_draw_action_codegen.py` (25
    tests) — Kivy side calls `ActionCodeGenerator.process_action` directly
    and `compile()`-checks the emitted source (matching
    `test_kivy_more_actions_export.py`'s established pattern); HTML5 side
    is static regex/substring assertions against `engine.js` source
    (Node isn't a CI dep, matching `test_draw_queue_background_health_bar.py`'s
    pattern); the desktop `_draw_arrow` fix gets both a `_DRAW_HANDLERS`
    lookup test and a real-pixel render test.
  - ~~Right/middle mouse events have no touch equivalent and stay
    unexported~~ **DONE 2026-08-14.** `on_touch_down`/`on_touch_up` now key
    off `touch.button` ('left'/'right'/'middle', set by Kivy's mouse
    motion provider for real mouse input; absent — defaults to 'left' —
    for a genuine touchscreen tap, unchanged Android behavior), dispatching
    to the matching `on_mouse_{button}_press`/`_release` method. New flat
    event keys (`mouse_right_press`/`_button`/`_down`/`_release`, same for
    `middle`) added to `_get_event_method_name`'s map, mirroring
    `_FLAT_MOUSE_KEY_ALIASES`. Verified with a real headless click-dispatch
    run (not just source assertions) via a small synthetic project with an
    object recording which button fired it.
    `tests/test_kivy_html5_right_middle_mouse_export.py`.
  - **`execute_code` env parity — DONE 2026-08-09** (commits `c977f1c`,
    later same day). `game` is bound (a `_ScriptGameProxy` exposing
    score/lives/health as plain read/write values, reusing
    `execute_script`'s existing `_script_game()` helper), errors are
    caught and logged instead of propagating uncaught, `other` is bound
    to the real collision-handler parameter (`None` outside a collision
    event), and — the piece that needed its own design pass — bare
    locals now get copied back onto the instance after the block runs.
    Kivy's codegen switched from inlining the code as literal Python to
    embedding it as a string and running it through a real `exec()` call
    at runtime (Kivy runs on real CPython, so this is available), the
    exact mechanism desktop/HTML5 already use — chosen over an
    export-time AST rewrite of bare assignments, which would need to
    correctly replicate every binding form CPython's real `exec()`
    covers (for-loop targets, `with...as`, tuple unpacking, augmented
    assignment) to get full parity. See item 9 of a now-removed plan
    doc.
  - **Last two desktop differences closed 2026-11-19.** Kivy's `execute_code`/
    `execute_script` now bind `sel` (GameMaker's name for the instance), and an
    `execute_code` whose whole body is a project script's name runs that script
    (desktop's `stripped.isidentifier() and stripped in scripts` delegation) --
    both only matter for imported GameMaker projects. Done by routing such code
    through the `execute_script` branch of `code_generator.py`
    (`_script_call_name`). `tests/test_kivy_execute_code_sel_and_script_call.py`.
  - **Both adjacent follow-up gaps also DONE, same day.** `keyboard` is
    now bound in Kivy's `execute_code`/`execute_script` namespaces via a
    new `GameObject._check_key(key)` method (`kivy_exporter.py`'s
    `_generate_base_object`): resolves a key name to a Kivy keycode
    (arrows/space/enter/escape/backspace/tab by name, single letters/
    digits via `ord()`) and checks it against `self.scene.keys_pressed`
    (keyed by raw keycode int — different from desktop's per-instance
    set of lowercase name strings, so this is a real adapter, not a
    ported copy). The name→keycode table is single-sourced from
    `code_generator.py`'s `_KIVY_KEY_NAME_TO_CODE` (also now what
    `if_key_pressed`'s condition codegen uses, replacing its own inline
    copy) and embedded into the generated file via a `.format()` value
    substitution, not hand-duplicated. `execute_script` got the identical
    exec()-based rewrite `execute_code` did, plus the `other`/`keyboard`
    bindings it was missing entirely. A real bug surfaced and was fixed
    along the way: the new template comment explaining the `.format()`
    substitution originally *wrote the placeholder name in brace form*,
    and `.format()` replaced that occurrence too, garbling the emitted
    comment — caught by reading the actual generated output, not by any
    test (now documented as a landmine in the comment itself). Coverage:
    `tests/test_kivy_execute_script_export.py` (new, 12 tests, mirrors
    `test_kivy_execute_code_export.py`'s real-execution pattern) plus
    additions to `test_kivy_execute_code_export.py` and
    `test_kivy_execute_code_game_proxy.py` (the latter execs the REAL
    generated `_check_key`/`_KIVY_KEY_NAME_TO_CODE` from an actual
    export, not a re-implemented stub). Full suite 2411 → 2425 passed,
    0 failed.
  - A real on-device/buildozer end-to-end test still doesn't exist
    (`test_android_export_cleanup.py` mocks the build); the stub-kivy
    execution test above covers logic, not the actual Kivy/GL layer.

### ~~HTML5 export — Python bridge follow-ups~~ (DONE 2026-09-02 — every listed item closed)
- 2026-07-10, while validating "HTML export works" for the classroom: the
  JS engine gained a Pyodide-backed execute_code bridge (IDE exec
  semantics: persistent `self`, locals copy-back, keyboard shim),
  mouse/touch dispatch (IDE no-hit-test semantics, room coords),
  draw-queue canvas rendering, create-before-first-step ordering, the
  object-side-file merge in the exporter (embedded project.json copies go
  stale), and the maze movement actions (`test_alignment`,
  `start_moving_direction`). Verified in headless Chromium for maze_1 and
  match3_1 (`tests/test_html5_python_export.py` pins the codegen; the
  Playwright harness lives in the session notes).
- Still open:
  - ~~Pyodide loads from the jsDelivr CDN — a Python-using game needs
    internet on first open~~ **DONE 2026-08-14, embedded rather than
    "shipped next to the .html"** — the user's explicit requirement was
    that HTML5 export stay a single self-contained file (no sibling
    files), so this embeds Pyodide's core files as base64 directly in the
    .html instead of the originally-sketched "ship files alongside it"
    approach.
    - **Bonus fix found along the way: `pako.min.js` (gzip decompression
      for game_data/sprites_data/sounds_data — needed by EVERY export,
      Python or not) was ALSO CDN-loaded** (`cdnjs.cloudflare.com`),
      meaning even a pure-action game wasn't actually the fully
      self-contained/offline-capable file this doc's own "Pure-action
      games are unaffected" line assumed. Fixed unconditionally (not
      gated behind any option): `resources/vendor/pako.min.js` (MIT+Zlib,
      ~47 KB, license comment preserved) is now vendored and always
      embedded inline (`game_template.html`'s `<script src=...>` →
      `<script>{pako_code}</script>`). Every HTML5 export is now
      genuinely offline-capable by default; Pyodide is the only opt-in
      part, since it's the only piece with a real size cost (~17 MB).
    - **Design, verified against Pyodide's actual source (not
      guessed)**: `loadPyodide()` already supports everything needed
      without protocol-level hacks — `stdLibURL`/`lockFileURL` accept
      `data:` URIs directly (fetch() supports `data:` natively); if
      `_createPyodideModule` already exists globally, `loadPyodide()`
      skips its own `pyodide.asm.js` fetch entirely (its own source
      comment: "If the pyodide.asm.js script has been imported, we can
      skip the dynamic import") — so embedding `pyodide.js`/
      `pyodide.asm.js` as inline `<script>` tags removes those two
      network requests outright. Only `pyodide.asm.wasm` has no direct
      option (computed internally as `indexURL + 'pyodide.asm.wasm'`,
      fetched via plain `fetch()` in browser mode — confirmed by reading
      `compat.ts`'s `browser_getBinaryResponse`, not XHR as a stray
      grep first suggested) — `engine.js`'s `PythonBridge._initEmbedded`
      temporarily overrides `window.fetch` to serve the embedded bytes
      for that one request, restored in a `finally` regardless of
      success/failure.
    - `export/HTML5/pyodide_bundle.py`: downloads (once) and caches
      Pyodide's 5 core files (`pyodide.js`/`pyodide.asm.js`/
      `pyodide.asm.wasm`/`pyodide-lock.json`/`python_stdlib.zip` — NOT
      the full distribution with numpy/pandas/etc.; `PY_BOOTSTRAP` only
      ever imports stdlib json/math/random) under
      `~/.pygamemaker/pyodide_cache/<version>/`, not vendored into git
      (unlike pako's ~47 KB, these are multi-MB third-party binaries).
    - `HTML5Exporter`: new `export_settings={'offline_pyodide': True}` +
      `progress_callback` params (both optional, default off — every
      existing `.export(path, path)` call keeps working unchanged).
      `project_needs_python()` (a Python port of `engine.js`'s
      `PythonBridge.projectNeedsPython`, kept in exact sync) gates
      whether the ~17 MB is worth embedding at all — a pure-action game
      gets the unchanged default output even with the option checked.
      Text files (`pyodide.js`/`pyodide.asm.js`) are gzip-then-base64
      (compress well, matching the existing game_data/sprites_data
      pattern); the three already-compressed binary formats
      (`pyodide.asm.wasm`/`pyodide-lock.json`/`python_stdlib.zip`) are
      plain base64 — the latter two double as the literal payload of a
      `data:...;base64,<this>` URI, so gzipping them would need an
      extra JS-side inflate-then-re-base64 step (chunked, to dodge
      `String.fromCharCode(...)` spread limits on multi-MB arrays) for
      near-zero benefit on data that barely compresses further anyway.
      `last_error_message` (new): `export()`'s outer try/except is
      intentionally broad (catches anything, logs, returns `False`) —
      this preserves pyodide_bundle's specific, actionable failure
      message (e.g. "no internet — uncheck the option or check your
      connection") for the UI instead of it being lost to the console.
    - UI: `core/ide_exporters.py`'s `_ask_offline_pyodide()` — a
      Yes/No prompt shown ONLY when `project_needs_python()` is true (a
      pure-action game isn't asked at all), defaulting to No (so
      Enter/Esc never silently commits +17 MB the user didn't choose).
    - **Verified as thoroughly as possible without a real browser**
      (matches this codebase's established "no Node.js in CI" ceiling —
      except this session, uniquely, had a portable Node available, so
      the bar was raised): `tests/test_html5_offline_pyodide_js_execution.py`
      REALLY EXECUTES the extracted `PythonBridge` class under Node
      (skips cleanly if `node` isn't on PATH — never a hard CI
      dependency) against small fake "pyodide" fixtures, proving script
      injection genuinely runs, the wasm fetch-intercept serves the
      exact embedded bytes, `window.fetch` is restored byte-identical
      afterward (a real bug — `.bind(window)` produced a
      non-identical-but-functionally-equivalent wrapper — caught and
      fixed by this exact test before it ever shipped), the `data:` URIs
      are byte-exact, and the CDN-vs-embedded branch selection is
      correct. A one-off manual check (not committed — same category as
      the ad hoc Playwright verification other sessions have done) then
      round-tripped the REAL downloaded ~13.6 MB Pyodide v0.26.4 files
      through the exact same encode path this exporter uses and
      confirmed byte-for-byte fidelity + valid JS syntax post-decompress
      for all three non-trivial files. **What remains genuinely
      unverified: an actual browser calling the real `loadPyodide()`
      against this embedded bundle end-to-end.** Node.js has its own
      `IN_NODE` environment-detection branch inside pyodide.js itself
      that takes a materially different (fs/require-based) code path
      than a real browser's `fetch()`-based one — confirmed by hitting
      it directly (a `ReferenceError: require is not defined` when the
      real `loadPyodide()` was actually called under Node), which is
      exactly why this doc doesn't claim Node execution as proof of the
      browser path and stops at the boundary where only a real browser
      would tell the difference.
    - `tests/test_pyodide_bundle.py` (11 tests — download/cache logic,
      no real network), `tests/test_html5_offline_pyodide_export.py`
      (17 tests — `project_needs_python`, pako embedding, the full
      export→embed pipeline with mocked downloads, error propagation),
      `tests/test_ide_exporters_offline_pyodide_prompt.py` (5 tests —
      the UI gate). Suite 2953 passed / 7 skipped-without-Node, 0
      failed.
  - ~~The Python env exposes `self`/`math`/`random`/`keyboard` but `game`
    is None — no score/lives bridge~~ **DONE 2026-08-09.** `game` is now
    a fresh `_Game(score, lives, health)` snapshot built each
    `execute_code` call from values synced in from the live JS `game`
    object, diffed back out through the same JSON patch mechanism
    `self.x`/`self.y` already use — no shared crossing-detection refactor
    needed after all (a raw `game.lives = X` from `execute_code` is a
    plain write on every target, matching desktop's real semantics; only
    the `set_lives`/`set_health` ACTIONS trigger `no_more_lives`/
    `no_more_health`). `tests/test_html5_execute_code_game_binding.py`.
    See item 9 of a now-removed plan doc.
  - ~~**Follow-up limitation on the item above, found 2026-08-21, not yet
    fixed**~~ **DONE 2026-09-02.** `_get_game` now caches the `_Game`
    instance at module scope (mirroring `_get_inst`'s existing per-instance
    `self` cache), syncing score/lives/health into it from the fresh
    JS-provided values on every call rather than reconstructing it outright
    — those three fields behave exactly as before (always resynced, never
    stale), but any other attribute an author sets now persists across
    calls and across different instances', matching desktop's real
    "literal live GameRunner" semantics.
    `tests/test_html5_execute_code_game_binding.py` (2 new tests: same-
    instance persistence across calls, cross-instance visibility). Still
    **not scoped for Kivy** — its `_ScriptGameProxy` (`export/Kivy/
    kivy_exporter.py`) is also constructed fresh per call, which LOOKS
    like the same shape of gap, but wasn't traced through to confirm
    (whether a custom attribute set on it actually gets lost, and whether
    the fix would look the same, given Kivy's proxy is a real live object
    with a `_game_app` reference rather than a synced-value snapshot) —
    untouched, not investigated this session.
  - ~~Draw-queue `background`/`health_bar` commands... not implemented~~
    **DONE 2026-07-15** — `case 'background'` (reuses the `game.sprites`
    map backgrounds already share with sprites, per `encode_sprites`) and
    `case 'health_bar'` added to `engine.js`. All four draw-queue types
    now implemented on both HTML5 and Kivy.
  - ~~structured draw_* actions have no codegen on either target~~
    **DONE 2026-07-16** — see the matching Kivy entry above; `engine.js`'s
    `executeAction` switch gained the same 8 `case` blocks and
    `renderDrawCommands` gained an `'arrow'` case.
  - ~~Right/middle mouse events are not implemented~~ **DONE 2026-08-14.**
    `setupMouse()`'s `mousedown`/`mouseup` listeners now branch on DOM
    `MouseEvent.button` (0/1/2 = left/middle/right) into three key-alias
    arrays (mirroring the existing left-button one), plus a `contextmenu`
    listener that calls `preventDefault()` so a right-click reaches the
    game instead of opening the browser's menu. Touch input (no `.button`
    concept) is unaffected — still always left, matching Kivy/Android's
    equivalent fallback. See the matching Kivy entry above; both share
    `tests/test_kivy_html5_right_middle_mouse_export.py`.

- ~~**Kivy export — long-tail action coverage**~~ **DONE 2026-08-15**
  (Tier 3, all 23 in one commit; re-verified 2026-09-02 against the actual
  `code_generator.py` source — `bounce`, `save_game`/`load_game`, and
  `test_question` each ship with a documented, narrower-than-desktop scope
  rather than a silent gap; see the plan doc for the exact tradeoffs).
  `_UNSUPPORTED_ACTIONS` remains as a safety net for any FUTURE action that
  falls through unhandled — a regression, not a known gap, if it's ever
  non-empty on a real export. `tests/test_kivy_tier3_actions_export.py`.
  - **Re-measured 2026-11-19** by running every registered action (185, all
    extensions on) through `ActionCodeGenerator`: 25 fell through as
    unsupported -- 22 Network actions (deliberate: a phone cannot host/join the
    LAN session; reported honestly rather than silently dropped) and **3 real
    gaps, closed the same day**: `play_music`, `stop_music`, `set_volume`.
    Music assets share the sounds dict, so the existing sound path map resolves
    them; `main.py` gained `play_music(path, loop, volume)` (one track at a time,
    like pygame.mixer.music), `stop_music()` and `set_volume(v)` (applies to the
    music and every loaded effect, as on desktop). `tests/
    test_kivy_music_volume_actions.py` executes the generated helpers against a
    fake `SoundLoader`. **Not heard on a device.** The remaining 22 are the
    only unsupported actions left: any other name appearing there is a
    regression.
  - **Network actions on Kivy -- DONE 2026-11-19** (a phone is now a LAN
    client; see the addendum in `docs/MULTIPLAYER_LAN_V2_PLAN.md`). Of the 22
    left above, the 15 `multiplayer_lan` ones are handled: 5 do real work (join,
    leave, shared vars, messages) and 8 warn once as phone-impossible (host,
    start, spawn, sync, ownership, input binding, sync rate); the two guards are
    false/true as described. **The other 7 (the shared-folder extension's
    `end_turn` and `*_files` actions) were then DONE too, same day**: that
    session is plain file I/O, so a phone can host AND join
    (`extensions/multiplayer_files/export_kivy.py`, `mp_files` package,
    `tests/test_kivy_multiplayer_files_client.py`); only the lobby screen and
    `folder="auto"` stay desktop-only, and which folders a phone can reach is the
    real limit. **The Kivy generator now reports ZERO unsupported actions across
    all 185.** Wiki: `FileExchange` en/fr updated; the other seven languages of
    that page do not exist. The wiki `Network` pages are updated in all nine languages
    (the seven non-fr translations have had **no native-speaker read**).

### HTML5/Kivy: network actions follow-ups (2026-11-19)
- **HTML5 DONE:** a browser player now controls the avatar the host assigns it (own/input
  frames, `is_instance_owner`, `bind_network_input`, `set_sync_rate`, host-loss keeps the
  avatar), and `if_condition` `key_pressed` was ported to `engine.js` (it never worked on
  that target; `mouse_check` was not ported then -- it was the next day, see "HTML5 `mouse_check`
  DONE 2026-11-20" below; re-verified 2026-11-22: `tests/test_html5_mouse_check.py` 10/10 in Chromium).
  See the addendum in `docs/MULTIPLAYER_LAN_V2_PLAN.md`.
- **Kivy DONE (same day):** the owned avatar was ported to `kivy_glue.py` (promotion, `own` /
  `input` frames paced for fast displays, `bind_network_input`, `set_sync_rate`, host-loss keeps
  the avatar). It exposed the same generic gap as HTML5: the Kivy generator's `if_condition` turned
  every `condition_type` except `instance_count`/`expression` into `if True:`; `key_pressed`,
  `random_chance` and `variable_compare` are generated now.
- **Kivy `position_check` / `collision_check` DONE 2026-11-19** (`tests/test_kivy_if_condition_types.py`):
  `position_check` compares x, or the author's y-down y (converted from Kivy's y-up bottom
  anchor); `collision_check` asks `check_collision_at` at the offset with the same y flip as
  `if_collision`, and translates desktop's `any` (= solid only) / `all` (= any overlap), which
  Kivy's helper names the other way round. Not run on a device.
- **Kivy `mouse_check` DONE 2026-11-20** (`tests/test_kivy_mouse_check.py`): the scene's
  `_track_mouse` (called from `on_touch_down/up/move`) remembers the held buttons and the last
  pointer position in room coordinates; `GameObject._mouse_check` answers the left/middle/right
  options and "Over object" (the author's y-down box; false for a spriteless instance) as the
  desktop does, and "In region" is never true (it has no region parameters). A touchscreen touch is
  the left button and the pointer stays where the finger last was. **Hover tracking added the same
  day:** the scene binds `Window.mouse_pos` (with its keyboard handlers, released on a room switch and
  re-bound for a persistent room) so "Over object" follows a desktop mouse with no button down; a
  touchscreen has no hover, so there it still reflects the last touch. Verified with real touch calls
  and a real `Window.mouse_pos` change under real Kivy; not on a device.
- **HTML5 `mouse_check` DONE 2026-11-20** (`tests/test_html5_mouse_check.py`): the engine keeps
  `game.mouseButtons` (DOM button 0/1/2 = left/middle/right, a touch is the left button, any release
  or a window blur ends the hold) beside the `game.pointer` it already tracked, and `if_condition`
  answers the three button options and "Over object" (the instance's frame box, pointer translated
  by the new `GameRoom.screenToRoom`, a mirror of `runtime/room.py`'s `screen_to_room`; false for a
  spriteless instance); "In region" is never true. Unlike Kivy this DOES track the pointer on hover
  (canvas `mousemove`). Verified with real mouse events in Chromium (dev box) -- not on a phone.
  **Mouse EVENTS in a views room, DONE 2026-11-20:** the press/release dispatcher
  now maps the canvas pixel through `screenToRoom` too, so `mouse_x`/`mouse_y` are ROOM coordinates
  (they were the raw canvas pixel, off by the camera's scroll -- a click at canvas (200, 150) with the
  camera at (400, 100) read 200, 150 instead of 600, 250). No views: the identity, unchanged.
  Verified with a real click on `views_1` in Chromium. The extension input hooks still get screen
  coordinates, as on desktop.
- **if_condition parity audit DONE 2026-11-20** (`tests/test_if_condition_parity.py`, 125 tests):
  all eight condition types now have an implementation on both exports (that was already true), so the
  remaining gaps were in their ANSWERS. A differential matrix (the desktop's `_evaluate_if_condition` as the
  reference, the Kivy generator's code executed, the real HTML5 engine in Chromium) found and fixed:
  Kivy read `y` / `self.y` / `other.y` in Kivy's y-up space instead of the author's y-down one (the
  platformer stomp test `y < other.y + 8` compared the wrong way round; now via `GameObject._gm_y()`);
  a malformed or empty `expression` (also `test_expression`) was pasted into the generated file and was
  a SyntaxError that stopped the WHOLE object module importing, and a failing one raised instead of being
  false (now `GameObject._cond(lambda: ...)`, False as on desktop); Kivy `instance_count` with an empty object
  name was TRUE and took its operator/value unvalidated; `variable_compare` compared against the TEXT of a
  name or sum (`hp`, `2 + 3`) on BOTH exports; HTML5 `random_chance` 0 happened half the time (`|| 50`)
  and its legacy "Left Arrow" key spelling never matched; the HTML5 evaluator quietly accepted `&&`/`||`/`!`
  (desktop: false + a warning). Not changed: an instance variable named `name` collides with the HTML5
  engine's own `inst.name` (the object's name).
- **Kivy `set_variable` on `y` DONE 2026-11-20** (`tests/test_kivy_set_variable_y.py`): the author's y is
  down from the sprite's top, Kivy's is up from its bottom, so `y = y - 4` (the `reseau` avatar's "up" key)
  moved the avatar DOWN on Android/iOS and an absolute `y = 100` landed 100 px from the bottom. A write to
  `y` (`self.y`, `y`, `other.y`) is now relative `self.y -= v` or absolute `GameObject._set_gm_y(v)`, and a
  read of `y` inside ANY `set_variable` value is the author's (`hp = y`, `x = y`); x is untouched. The
  differential test runs 14 cases against the desktop's `execute_set_variable_action`, and the real-Kivy
  `reseau_1` test holds UP and checks the Kivy y rises while the wire y falls. Verified under real Kivy; not on
  a device.
- **Kivy `y` in every other action DONE 2026-11-20** (`tests/test_kivy_y_in_actions.py`, 26 tests): the same
  author-space rule now covers the rest. Every author expression reads `y` (`y`, `self.y`, `other.y`, and
  a variable named `y` in `test_variable`) as the author's -- `_resolve_instance_names`/`_num_code`/
  `_value_code` default to `gm=True`, so `set_hspeed y / 10` and `draw_text` at `y + 8` are right too --
  and every action that TAKES a position converts it: `create_instance` and `create_random_instance`
  (new `GameObject._create_gm`: build, place with `_set_gm_y`, make that the spawn point),
  `jump_to_position` (relative +y is DOWN), `destroy_at_position` (author space for both the centre and
  each candidate), `move_towards_point`, `check_empty` (an absolute y; a missing one is "where I am").
  Differential against the desktop handlers where they run on a stand-in. Also fixed: the legacy
  `move_towards` action emitted an `if` whose body was not re-indented -- an IndentationError that stopped
  the whole object module importing; it now delegates to `move_towards_point`. **Particle emitters need no conversion** (traced and pinned the same day, `tests/test_kivy_particle_y.py`): the simulation is already in the author's space on both targets -- y grows downward, direction 90 is up -- and `render_particles` is the one place that flips to Kivy's y-up, so an emitter at `y = 200` really is 200 from the top; only a `y` READ inside an emitter expression (`create_emitter` at `y + 200`) was Kivy's, fixed by the `gm=True` default above. **`execute_code` / `execute_script` DONE the same day** (`tests/test_kivy_execute_code_y.py`, 25 tests): the author's Python is handed `GameObject._gm_view()` -- a `_GmView` that reads/writes `y` as down-from-the-top and `vspeed` as positive DOWN (a platformer's `self.vspeed = -8` jump went DOWN on Kivy) and passes everything else through; `other` in a collision, `sel`, `instance`, and the bare-local copy-back go through it too. Differential against the desktop's `execute_execute_code_action`. A method called through the view gets REAL instances (views in its arguments are unwrapped), but an instance a method RETURNS is raw (Kivy's y). **`set_variable` / `test_variable` scope DONE 2026-11-20** (`tests/test_kivy_variable_scope.py`, 33 tests): the generator read neither the `scope` parameter (self / other / global) nor GameMaker's "Applies to" (`target`: self / other / object + `target_object`, emitted by the GMK importer), so a variable set with scope "global" or "other" was written to THIS instance's attribute -- a global never changed. Now resolved as the desktop does (`_applies_to`: global wins, then `target`, then `scope`; a `global.`/`other.`/`self.` NAME prefix stays explicit); an object target applies to every live instance (`GameObject._set_var_all`) and a test reads the first (`_var_of`, NaN when there is none, which no comparison satisfies). Also fixed: `set_variable` on `vspeed` wrote the author's value (positive DOWN) into Kivy's (positive UP), so a jump written `vspeed = -8` went DOWN; reads of `other.y` / `other.vspeed` are the author's. Differential against both desktop handlers. **Nothing is left unconverted from this audit.** Verified by executing the generated
  code; not on a device. Desktop's own `set_variable` does not strip a
  `self.` prefix (it sets an attribute literally named `self.y`); Kivy strips it, as the action's description
  promises.
- **HTML5 y and scope audit DONE 2026-11-20** (`tests/test_html5_variable_scope.py`, 38 tests;
  `tests/test_html5_y_in_actions.py`, 20; both run in the real engine in Chromium against the desktop handlers,
  dev box only). The HTML5 engine keeps the author's space natively (y down from the top, vspeed positive down),
  so there was no y CONVERSION to do -- the gaps were in who and what an action reads: **`set_variable` /
  `test_variable` ignored GameMaker's "Applies to"** (`target`: self / other / object + `target_object`, emitted by
  the GMK importer) and a `global.` / `self.` / `other.` prefix in the variable NAME (new `gmVariableHolders`,
  shared; a relative value is added per holder); a test about `other` with no collision partner compared against
  0 instead of being false (Kivy had the same: an operator-proof false now, also for an object with no instance);
  **`move_towards_point`, the REGISTERED action, had no case in the engine at all** (only the legacy
  `move_towards`, which took the raw parameter text) so it did nothing in a browser; `jump_to_position` did not
  resolve a bare name (`x + 5`, `y`, `hp`). Verified equal to the desktop for `jump_to_position`,
  `move_towards_point`, `create_instance` (absolute / relative / y reads) and `destroy_at_position`.
- **HTML5 `execute_code` state sync DONE 2026-11-20** (`tests/test_html5_execute_code_state_sync.py`, 22 tests, incl.
  real Pyodide in Chromium on the dev box): the author's Python ran against a stand-in that only exchanged x, y,
  visible, the mouse, held keys and score/lives/health, so `self.hspeed = 4`, `self.vspeed = -8` or `self.hp = 9`
  stayed inside Python and never reached the instance the engine moves, tests and draws, and Python never saw the
  page's motion or variables. Now the motion attributes (`hspeed vspeed speed direction gravity gravity_direction
  friction image_index image_speed`) and the instance's plain variables (number / text / boolean) are packed in
  before the code runs and any change is diffed back out (a bare local copied onto the instance included); in a
  collision event `other` is the partner (it was always `None`), synced the same way. Python can never overwrite the
  engine's own attributes: the deny-list is built from a real `GameObject` and its prototype, and only plain values
  cross. Python-only attributes that are not plain (a list, a dict) still persist in Python between calls.
  Compared with the desktop's `execute_execute_code_action`. Not on a phone's browser.
- **Kivy `sync_instance` / `set_instance_owner` DONE 2026-11-20** (`tests/test_kivy_multiplayer_client.py`, 9 new
  tests with a real desktop host): a phone now takes part in an instance PLACED IN THE ROOM. `sync_instance`
  registers it under the desktop's own id scheme (`<object>#<ordinal>`, counted per room per object in call order,
  so every machine that loads the room agrees with no negotiation); it follows the host's interpolated copy (y
  flipped, frame, visibility, and ONLY the variables the author listed) and the room's own instance stands in for
  it (no duplicate ghost); if the host gave it to this player it runs here and is reported up with its listed
  variables. `set_instance_owner` is the host's decision, so on a phone it only sets the local `_net_owner`, which
  the next snapshot overrides -- exactly the desktop client's behaviour. Like desktop, `sync_instance` with no session
  registers nothing (join first, then enter the room), and a new room starts its own registry. **HTML5 DONE the same day** (`tests/test_html5_multiplayer_sync_instance.py`, 11 tests against a real desktop host in Chromium): the browser client registers a room-placed instance under the same `<object>#<ordinal>` id, the instance stands in for the puppet (also when a snapshot arrived first and a puppet was already spawned), follows the host's copy, and runs in the page and is reported up when the host gave it to this player; `set_instance_owner` only sets the local owner. Hardened on the way: a replicated variable is now applied only under an AUTHOR's name (never the engine's own attributes -- a hostile or buggy host row could set `events` or `toDestroy`), and for a room-placed instance only the names the author listed. **A phone can HOST too (2026-11-20, `tests/test_kivy_multiplayer_host.py`, 21 tests against real desktop peers, incl. a real-Kivy run):** `host_game`, `start_networked_game`, `network_spawn`, host-owned `sync_instance`, `set_instance_owner`, `remote_input` and the older `set_network_mode` spectator mode run the desktop's own host session from `mp_lan.glue` (a device can listen on a socket); the Kivy generator now reports ZERO unsupported network actions. **LAN discovery works on a phone too (2026-11-20, `tests/test_kivy_multiplayer_discovery.py`, real desktop beacon/listener):** a hosting phone broadcasts the desktop's own UDP beacon (game name from `host_game`), and `join_game` with host `auto` listens and joins the first host with a free slot (no picker screen; gives up with one warning after 20 s). **The waiting room works too (2026-11-20, `tests/test_kivy_multiplayer_lobby.py`, real Kivy on a hidden window):** `show_lobby` opens an overlay on the game's root layout (French, like the desktop screen) that pauses the game loop, shows the address and the players who have joined, and has Démarrer (starts the game for everyone) and Annuler (leaves); the game can still read the global `host_address` (`ip:port`). Not run on a real device, and without Kivy it degrades to one warning and hosts at once. Phones on a school guest Wi-Fi are often isolated from each other. **Genuinely impossible, so unchanged: the HTML5 export cannot host (a browser page cannot accept connections) and cannot use a shared folder, so `host_game`, `start_networked_game`, `network_spawn` and the seven `*_files` / `end_turn` actions stay warnings there (each warns once). `set_network_mode` in client mode IS a join on HTML5 (2026-11-20, `tests/test_html5_multiplayer_network_mode.py`; before, it logged "Unknown action" on every call); host mode warns once. `join_game` with host `auto` stays unavailable: a page has no UDP discovery.**
  read).

### ~~Kivy export — `draw_text` doesn't resolve a bare `global.X` reference~~ (DONE 2026-09-06, stale entry corrected 2026-09-09)
- Found 2026-09-02 while closing `docs/MULTIPLAYER_LAN_V2_PLAN.md` Phase
  7.3. This entry said Kivy had "no global-variable storage at all to
  route a real read to" and was left open pending that. It was actually
  fixed four days later, 2026-09-06, by commit `2cf3680b` ("global.X
  variables actually work on a Kivy export (A4)") — Kivy gained a real
  global-variable store (`main.get_global`/`set_global`), and
  `draw_text`'s bare-`global.X` case now reads the live value instead of
  drawing the literal text (`export/Kivy/code_generator.py`'s
  `_GLOBAL_REF_RE.fullmatch` special case). That commit's own summary
  (`## Kivy export: variable NAMES and VALUES` above) documented the two
  adjacent bugs it also found and fixed the same day, but never removed
  *this* entry — corrected now, verified against current code and a
  passing `tests/test_kivy_global_variables.py::TestDrawText::
  test_a_bare_global_draws_its_value`, which executes the generated
  code and asserts the drawn text is the real value, not the literal
  string.

### ~~Export feature-parity matrix~~ (CLOSED 2026-07-11, re-verified live 2026-09-02 — all 6 registry tests pass, still empty)
- `tests/test_export_feature_matrix.py` cross-references every action and
  event the bundled samples use against what each export target
  implements — the systematic check the code audits structurally couldn't
  do (audits review code that exists; they can't see integrations that
  don't). Current state, pinned in the test's KNOWN_*_GAPS registries:
  - **Runtime:** complete for all 9 samples (enforced — hard failure).
  - **maze_1 + match3_1:** fully covered on HTML5 AND Kivy (enforced —
    these are the verified classroom demonstrators; gaps may not be
    "registered" for them, only fixed).
  - **HTML5:** maze_2 and plateforme_1 were closed 2026-07-10
    (browser-verified; the pass also replaced the engine's structurally
    wrong branch-scan conditional logic with the runtime's GM80 flat
    skip-next semantics, fixed exit_event to abort the whole event, made
    nested then/else branches actually execute, accepted the legacy
    'object' instance key plateforme rooms use, and fired destroy
    events). plateforme_2 and plateforme_3 followed the same day
    (browser-verified): embedded base64 sounds + play_sound/
    stop_all_sounds, set_sprite, change_instance, sleep (non-blocking
    step suspension), game_start, and runtime-parity no_more_lives
    (fires once on the >0→<=0 crossing, on every listening instance).
    **The HTML5 matrix is CLOSED (2026-07-11):** every action and event
    used by every bundled sample is implemented and browser-verified —
    the final subsystem was sprite-strip animation (frame slicing,
    image_index/image_speed GM semantics, animation_end on wrap,
    frame-sized collision boxes, set_sprite subimage/speed honored),
    proven by maze_3's spawned explosion playing its 16 frames and
    destroying itself via its authored animation_end. 54 browser checks
    green across all 9 samples. Keep the registries empty — a new entry
    means a regression or a new sample outgrowing the engine; fix the
    engine instead. Note: some GMK-imported sample scripts (bare GML
    `vspeed`, `view_xview`) error identically in the IDE runtime —
    sample-data debt, not exporter gaps.
  - **Kivy: CLOSED 2026-07-11** — the parity batch (draw family via the
    draw queue, creation cluster, test_score, set_direction_speed,
    destroy_at_position/jump_to_random base helpers, animation_end on
    wrap, no_more_lives on the set_lives crossing) emptied the Kivy
    registries too. The pass also fixed two pre-existing exporter
    breakers the action survey couldn't see: orphaned else_action
    (GMK mis-import) generated a bare `else:` SyntaxError — the
    plateforme_4/5 Kivy exports never compiled; and maze_3's
    "obj trigger" (space in the name) generated invalid class/module
    identifiers — the maze_3 Kivy export never compiled.
    `tests/test_kivy_parity_batch.py` now compile-gates every module of
    every sample's Kivy export.
- **All four registries are EMPTY — the matrix is fully closed on both
  targets.** The test fails on any NEW gap (a future sample using a
  feature an exporter lacks — the match3_1 lesson) and on stale entries
  after a fix, so the registries can't rot in either direction. What the
  matrix does NOT cover: on-device behavior (a real APK install / a
  phone-browser session) and per-action semantic parity beyond what the
  behavioral tests pin.

---

## Done since the last review (don't re-add)

- **About dialog license info** — surfaced MIT (code) + CC BY 4.0 (docs) in
  the About PyGameMaker dialog with French translation.
- **macOS App-menu Preferences hijack** — explicit `setMenuRole` calls now
  pin Preferences to `PreferencesRole` and prevent `Configure Thymio Blocks...`
  from being auto-promoted to the App menu.
- **Blockly visual ↔ events sync** — automatic, no manual button needed. See
  `SyncCoordinator` in `editors/object_editor/object_editor_main.py`.

## ~~start_moving_direction: `direction_expr` ignored on HTML5 and Kivy~~ (DONE 2026-10-01)

Found 2026-09-19. The desktop runtime honours `direction_expr` (a degrees
number/expression; plain-number bug fixed 2026-09-19); `export/HTML5/
templates/engine.js` and the Kivy codegen read only `directions`, so a
ball made with "Direction Expression = 45" (Tutorial 3 style) moved on
desktop but not after export.

Both targets now check `direction_expr` first (overriding `directions`
entirely when non-empty, matching `execute_start_moving_direction_action`'s
own priority order): a known direction name (incl. "stop") resolves the
same as the directions picker; a plain number is degrees; anything else is
evaluated as an expression — `gmExpressionValue` on HTML5 (self/other/
global-aware, already used by several other actions), `_num_code` on Kivy
(binds bare instance names to `self.<name>`, already used by
`set_direction_speed` etc.). `move_fixed` has no `direction_expr` param, so
it's unaffected either way.

A residual gap was logged at the time (`choose()`/`random()`/`irandom()`
inside a `direction_expr` expression) — **closed the same way, same day**,
see the entry right below.

`tests/test_start_moving_direction_expr_export.py` (22 tests): desktop
reference behaviour (the existing baseline), Kivy codegen + real execution
for a plain number/direction name/"stop"/an expression, a regression guard
that an absent/empty `direction_expr` leaves the existing `directions`
behaviour untouched, a desktop-vs-Kivy angle-parity check across 5
representative inputs, and HTML5 structural checks (the override is read,
checked before the `directions` fallback, "stop"/"none" short-circuit, a
known name resolves via the angles map, the plain-number/expression
fallback is present, brace-balanced). Full suite 5619 → 5641 passed, 0
failed.

## ~~GameMaker's random()/irandom()/choose() unsupported in a free expression on HTML5~~ (DONE 2026-10-04)

Logged as a residual when `direction_expr` export parity was fixed, above.
HTML5's general-purpose expression evaluator (`gmExpressionValue`) lacked
these three GameMaker functions for EVERY action that takes a free
expression — a custom variable's value, an `if_condition` expression,
`direction_expr`, etc. — not just `start_moving_direction`. Desktop has
always supported them via `_evaluate_expression`'s own `gm_random`/
`gm_irandom`/`gm_choose` substitution.

**Checked Kivy for the same gap before assuming it existed there too — it
doesn't.** `_resolve_instance_names`'s ordinary default path already
rewrites a bare `random`/`irandom`/`choose` call to `self.random`/
`self.irandom`/`self.choose` (they're absent from `_EXPR_LEAVE_BARE`, same
as any other GameMaker builtin meant to resolve onto the object), and
`GameObject` (`base_object.py`) already ships real `random`/`irandom`/
`choose` methods matching GameMaker's exact semantics — confirmed present
well before this fix. So only HTML5 needed a change:

- **HTML5** (`gmExpressionValue`): added `random`/`irandom`/`choose`
  directly to the evaluator's scope object (`random: (n) => Math.random()
  * n`, `irandom(n)` via `Math.floor`, `choose` indexing into its own
  `...args`) — a plain JS object used as a `new Function(...)` argument
  list, no AST step involved.
- **Kivy**: no change. `GameObject.random`/`.irandom`/`.choose` already
  worked and still do.

`tests/test_gm_random_functions_export.py` (19 tests): desktop reference
behaviour/value ranges (the baseline both targets match), Kivy's existing
bare-name resolution onto `self.random`/`.irandom`/`.choose`, Kivy codegen
+ compile checks, a REAL execution proof against the actual exported
`base_object.py`'s `GameObject` class (not just source text — built via a
real `KivyExporter` export of `examples/plateforme_2`, matching
`test_kivy_vertical_convention.py`'s own established harness) locking in
the pre-existing methods' value ranges (nothing exercised those at
runtime before), an end-to-end `direction_expr="choose(...)"` run against
that real instance, and HTML5 structural checks. Full suite 5641 → 5660
passed, 0 failed.
