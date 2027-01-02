# CLAUDE.md

Working notes for Claude / agent sessions on pygm2. Lives in-repo so the
context follows across machines.

**Looking for what's still open?** `docs/PROJECT_STATUS.md` (written
2026-09-02) is the map: the handful of genuinely open large initiatives,
plus an index of which of the ~50 other docs in `docs/` are closed vs.
live, so you don't have to re-derive that from scratch. `TODO.md` stays
the registry for smaller, feature-level deferred items.

## Running tests

From the repo root:

- **Linux/macOS:** `python3 -m pytest tests/ -q` (Python 3.11+, PySide6 6.9.2).
- **Windows:** `py -3.12 -m pytest tests/ -q`. Do **not** use bare `python3` —
  it resolves to `pythoncore-3.14`, which is outside the supported 3.10–3.13
  range (commit `faa8f00`) and lacks pygame on this box, producing ~34 errors
  / 7 failures that aren't real regressions. The `venv/` directory at repo
  root is a Linux artifact synced via Dropbox and is unusable from Windows.

- **Baseline:** the pass count grows as tests are added and the skip count is
  env-dependent, so treat **any non-zero _failure_ count as a real
  regression** rather than chasing an exact pass number. Recent green
  snapshots: **532 passed, 21 skipped, 0 failed** on this Linux box
  (Python 3.11.2 + pygame 2.6.1, 2026-06-03); **670 passed, 0 skipped** on
  Python 3.12 + pygame 2.6.1 + PySide6 6.10.1 (2026-06-07, the Windows box —
  tests have grown since). The old "536 passed" / "486 passed" figures are
  stale snapshots.
- **`pytest-qt` is required to RUN the widget tests, and CI runs them.** Without
  it (the default on the Linux box) ~41 tests that use the `qapp` fixture
  **error** (not skip) and are effectively *not run locally* — so a regression
  in a GUI path passes locally and only fails in CI. Install it
  (`pip install pytest-qt`) and run `QT_QPA_PLATFORM=offscreen python3 -m pytest
  tests/ -q` to reproduce CI exactly. CI-equivalent green snapshot: **1162
  passed, 0 failed, 0 skipped** (2026-06-15, Linux 3.11 + pytest-qt). Audit
  regression tests deliberately use a hand-rolled offscreen QApplication
  (no `qapp` fixture) so they run even without pytest-qt.
- `pyflakes` is **not** installed; substitute `py_compile` + import sanity for
  static checks.
- For headless / offscreen Qt: `QT_QPA_PLATFORM=offscreen` (`conftest.py`
  already sets `SDL_VIDEODRIVER=dummy` / `SDL_AUDIODRIVER=dummy` for pygame).
- Skip `-x`; tests are independent and the full count is the signal.
- **RAM caveat — machine-specific, NOT a project rule.** The dev machines
  differ widely (RAM, OS, CPU); the default is to run the whole suite in one
  process (`python3 -m pytest tests/ -q`) and that's what CI does. On a
  **small-RAM box (~8 GB)**, running all ~4200 tests in one long-lived pytest
  process accumulates enough PySide6/pygame state to exhaust RAM+swap while a
  desktop session (VS Code, a browser) is open — the kernel OOM-killer then
  kills those apps, not pytest. On such a box only: run targeted files
  individually during iteration; the `test_[a-g]*` / `[h-p]` / `[q-z]` batch
  split still peaks ~2 000 tests per process and has still OOM-killed the
  desktop mid-run here, so **prefer letting GitHub CI (`tests.yml`, which runs
  on every push to `main`) be the full-suite gate** and keep local runs to the
  handful of files a change actually touches. Split batches only for an
  offline / pre-push gate when the desktop is closed. On a machine with
  comfortable RAM, ignore all of this and run the suite normally.
- **CI's Integration job is the only CI job that runs the whole suite** (the Unit /
  Widget / Windows jobs run ~650 tests between them). **From 2026-11-22 to 2026-12-08
  it segfaulted part-way in almost every run and still showed green** -- the workflow
  treated any exit 139 as "a Qt cleanup crash" -- so ~70% of the suite never ran in CI
  for two weeks and five stale tests went unnoticed. Since `3ff319fd`
  (2026-12-08) it runs the suite in **4 pytest processes**, accepts 139 only after a
  clean final summary, and sets `PYGM_PYTEST_HARD_EXIT=1` (`tests/conftest.py`: exit
  right after the summary, skipping a QtWebEngine teardown that otherwise hung 41 min);
  ~15 min, ~10,800 tests. When you rely on CI as the gate, **check that all 4 chunks
  printed a summary**, not just that the run is green. **Also from 2026-12-08 to
  2026-12-13 a FAILING test still showed green**: `pytest ... | tee log || code=$?`
  took tee's status (GitHub's default `bash -e` has no pipefail); both jobs now read
  `${PIPESTATUS[0]}`, guarded by `tests/test_ci_pipe_exit_status.py`. Landmines found on the way:
  in one long process the widgets tests leave behind can make `app.allWidgets()` hand
  PySide a freed widget and segfault (any test that switches language) -- so dispose a
  test's widgets for real (`conftest.dispose_qt_widget`, not a bare `deleteLater()`);
  never `emit()` an app-wide signal like `aboutToQuit` in a test (it runs every slot
  earlier tests connected); a timer that outlives its window needs a context object
  (`QTimer.singleShot(ms, widget, fn)`).
- **`test_raycast_view.py` smoke tests are timing/perf-sensitive** — they run a
  real `GameRunner` loop against a frame budget and can spuriously fail on a
  loaded or slow machine (e.g. one already thrashing swap). Re-run any such
  failure in isolation before treating it as a regression; it is not one if it
  passes alone.

## Audit-cleanup history (§1–§3 closed)

`docs/CODE_AUDIT.md` tracks a pre-1.0 audit/dedup effort across §0–§4.
**§1–§3 are all closed** as of 2026-05-19 (see the `Single-source X` commit
series — dfee042, 19ca7a1, 43cae83, ee853d8, b408b1f, 39f6f38, 36b4a14).

Methodology for any future audit work (§4, follow-ups, or new audits):

- The audit is **a lead, not ground truth.** Re-verify every duplication
  claim with an AST/byte check before extracting. Multiple §3 items were
  materially wrong (overstated copy counts, divergent code labeled
  "identical", inert `pass` stubs labeled "duplicate"). When the audit
  overstates, correct `docs/CODE_AUDIT.md` rather than forcing a
  behaviour-changing "consolidation."
- Every consolidation must be **behaviour-preserving and proven against
  pre-refactor HEAD** via a throwaway offscreen-Qt harness (snapshot HEAD
  with `git show HEAD:path`, exercise old vs. new across an exhaustive /
  representative input matrix, diff observable state). Document the proof in
  the commit body.
- Translation safety for base-class / mixin extraction: PySide6 `self.tr()`
  takes its context from the **concrete runtime class**, so moving `tr()`
  into a shared base / mixin is runtime-safe; keep divergent strings
  lexically in subclass hooks. (Repo uses `lrelease` only — no `lupdate`.)
- Work in audit order, one cluster per commit on `main`.

## TODO.md is the deferred-features registry

Anything that was a "Not Implemented" placeholder or click-then-dead-end
stub was removed in rc.11 and tracked in `TODO.md` instead. **Don't propose
adding "Not Implemented" dialogs back** — that's the exact pattern rc.11
cleaned up (commit 77e9dbf: *"stop lying to users"*). Items still listed
in `TODO.md` include room scrolling (`runtime/action_executor.py:3781`),
room transitions (`runtime/action_executor.py:5111`), and Thymio
sampled-audio playback (`runtime/thymio_action_handlers.py`).
Pixel-perfect collision was implemented in Phase 2a (2026-05-22) and is
no longer in `TODO.md` as a stub — what remains is the IDE-UI follow-up
for toggling `precise` on a native sprite asset.

## Standing preferences & landmines (ported from machine-local agent memory, 2026-07-13)

These lived only in the Linux box's local agent memory and were ported here
before that machine was reformatted. They apply on every machine.

- **French text must always carry proper accents** (é, è, ê, à, ç, ù, î, ô…).
  This is educational software for French-speaking students and teachers;
  missing accents are unacceptable. Double-check any generated or translated
  French — UI strings, docs, flyers.
- **Commit and push directly to `main` — no feature branches.** The user works
  across several computers that all converge on `main` (GitHub is the sync);
  a feature branch fragments that single line of history. Group changes into
  logical commits and push.
- **`git sync` is a global alias (installed per-machine, not in this repo)
  for updating `main` after a history rewrite.** Added 2026-10-08 after a
  repo-wide author-identity rewrite (`git filter-repo`, fixing 190 commits
  wrongly attributed to `edu-thulleng@localhost.localdomain`) changed the
  hash of every commit from 2026-05-19 onward, which left every other
  machine's `main` diverged from `origin/main` despite having identical
  content. `git pull` itself **cannot** be aliased to handle this — git
  resolves built-in command names before consulting `alias.*` at all
  (verified empirically; `alias.pull`/`alias.status` are silently never
  consulted), so `git sync` is a *new* command, not an override of `pull`.
  It fetches, then: no-ops if already current; fast-forwards normally for
  ordinary new commits; if history diverged but the tree hash is identical
  to `origin/main` (a pure identity/metadata rewrite, not a real content
  change), resets safely; otherwise refuses and prints the two `git log`
  commands to inspect the real divergence by hand. Never acts with
  uncommitted changes present. Install on a new machine by pasting this
  once (works the moment you're inside any git repo afterward — no
  repo-specific setup):
  ```bash
  git config --global alias.sync '!f() {
    set -e
    if ! upstream=$(git rev-parse --abbrev-ref --symbolic-full-name '"'"'@{u}'"'"' 2>/dev/null); then
      echo "No upstream configured for the current branch -- nothing to do."; exit 1
    fi
    remote=${upstream%%/*}
    if [ -n "$(git status --porcelain)" ]; then
      echo "Uncommitted changes present -- commit, stash, or discard them first, then sync again."; exit 1
    fi
    git fetch --prune --tags "$remote"
    local_head=$(git rev-parse HEAD)
    remote_head=$(git rev-parse "$upstream")
    if [ "$local_head" = "$remote_head" ]; then
      echo "Already up to date."; exit 0
    elif git merge-base --is-ancestor "$local_head" "$remote_head" 2>/dev/null; then
      echo "Fast-forwarding to $upstream."
      git merge --ff-only "$upstream"
    elif [ "$(git rev-parse "$local_head^{tree}")" = "$(git rev-parse "$remote_head^{tree}")" ]; then
      echo "History was rewritten upstream (e.g. an author-identity fix) but the content is byte-identical -- updating the local ref safely."
      git reset --hard "$upstream"
    else
      echo "Local and $upstream have really diverged (different content, not just a rewrite)."
      echo "Refusing to auto-merge or reset. Inspect manually:"
      echo "  git log HEAD..$upstream   # what upstream has that you do not"
      echo "  git log $upstream..HEAD   # what you have that upstream does not"
      exit 1
    fi
  }; f
  '
  ```
- **Size every task to the account's session limit — no multi-agent
  workflows.** The account's usage limit is small; fan-out (not total work)
  exhausts it. Empirically (2026-07 export audit) multi-agent `Workflow`s
  (15–28 parallel agents) hit the limit and blocked the account **three
  times**, always mid-run; single `Agent` finders and main-thread work
  stayed fine. So: **one task ≈ one commit** (a fix + its regression test +
  verification); **don't launch multi-agent `Workflow`s** — if parallel
  investigation is needed, run ONE `Agent` at a time and **verify findings by
  reading code on the main thread**, not with verifier subagents; for a big
  job (audit/migration) write the plan/registry to a file and **commit it
  first**, then work a queue of finder→verify→fix units one at a time,
  **committing and pushing after each** so a mid-session limit loses nothing
  and the next session resumes from clean `main`. Checkbox registries (e.g.
  `docs/EXPORT_AUDIT_2026-07.md`) are the resume state.
- **On-screen text in a project must be QUOTED or it gets evaluated.**
  `ActionExecutor._parse_value` routes any string containing `* + - / %` to the
  expression evaluator, so a `draw_text` reading `W A S D - Move` renders as
  `0`. Wrapping it in double quotes inside the JSON (`"\"W A S D - Move\""`)
  makes `_parse_value` return it verbatim — that check is explicitly
  `not value_str.startswith('"')`. Existing sample text only ever escaped this
  by accident (`Lives:` and `M = map` use `:` and `=`, which are not
  operators); block_world_1's help overlay was the first sample text to
  contain a dash and the first to break. Guarded now by
  `tests/test_sample_visible_text.py`, which fails on any displayed string
  `_parse_value` would evaluate.

- **Audio actions are plugin-owned.** `play_sound`/`stop_sound`/`play_music`/
  `stop_music`/`set_volume` live in `plugins/audio_actions.py` (category
  "Audio"), NOT in the static `ACTION_TYPES` dict in `events/action_types.py`;
  `events/plugin_loader.py` merges them at app runtime, so
  `get_action_type('play_sound')` returning `None` in CLI/test imports is
  expected, not a bug. **Landmine:** `plugin_loader._load_actions` skips any
  plugin action whose name already exists in `ACTION_TYPES`, so adding a
  static duplicate silently shadows the plugin version (real regression
  `f85e1ec`, fixed in `1ae8fbd`). To add/modify an audio action, edit the
  plugin; don't add it to `BLOCKLY_TO_ACTION_MAP`/`actionToBlockType` or the
  hardcoded Blockly "Sound" toolbox category (basic audio is intentionally
  ungated and auto-generates its Blockly blocks into an always-visible
  "Audio" category; the legacy `sound_play`/`music_play`/`music_stop` block
  defs exist only to load old saved workspaces).
- **numpy is not a dependency (decided 2026-09-06, reaffirmed 2027-01-02).** Don't
  add it, and don't propose it again, for Block World speed or anything else
  (`pygame.surfarray`/`sndarray` need it too). It would be a hard dependency for the IDE
  and every exported desktop game (~15-20 MB per bundle, `PyGameMaker.spec` excludes
  it), against the export-dependency decision below, and it would speed up only the
  desktop while HTML5 and Kivy must stay alike. Consequence accepted: block_world_2
  stays at view distance 8 / 128 columns. Reasoning and measurements:
  `docs/BLOCK_WORLD_PERF_PLAN.md` ("DECIDED") and `docs/BLOCK_WORLD_SPEED_PLAN_2026-12.md` (S3, S5).
- **Export dependency strategy (decided 2026-06-26): keep pip-based deps.**
  Native desktop/mobile export needs kivy + pyinstaller + pillow in the same
  Python that runs the IDE. A second "everything bundled" download was
  discussed and **deferred** (PyInstaller can't run inside a frozen app, so
  it would mean shipping a portable Python env — hundreds of MB, ~double
  release work, macOS signing pain). Don't re-propose it unless asked. The
  supported low-friction paths: `pip install --user <pkg>` (no admin) or the
  zero-install HTML5 export; `export/base_exporter.py`
  `_missing_dependency_message` already surfaces both.

## Recent agent-session notes

**2026-05-22 — Copilot rate-limit handoff.** A Copilot session at
`~/.copilot/session-state/4ce8797d-a274-4586-b049-1361fcf18a53/` produced a
plan claiming "Phase 1 ✅ COMPLETE" (README badge updated,
`FeatureStatusDialog` created, 10+ exception handlers narrowed, JSON schema
validation added). **Most of that was hallucinated** — no commits landed,
the worktree was an empty root-owned stub, `FeatureStatusDialog` never
existed, the README badge was still `rc.6`, and the exception handlers were
untouched. `_validate_project_data` in `core/project_manager.py` already
existed since 2025-10-26.

The Phase-1 items genuinely worth doing were folded into the post-rc.11
polish commits (README badge fix, `set_hspeed`/`set_vspeed` consolidation,
honest Thymio docstring).

**2026-05-22 — Phase 2 reversal.** The user approved Phase-2 work
(viewport scrolling + pixel-perfect collision) for inclusion in 1.0, with
the rc.11 release window slipping accordingly. Phase 2a (pixel-perfect
collision) has landed: static-only, opt-in per sprite via
`sprite_data['precise']`, GMK importer captures the source flag, AABB
fallback for rotated/scaled instances. Phase 2b–2c (views/camera system)
is next on the queue. The general "stability over features" principle
still applies to *other* work in the repo — this is a scoped exception
limited to the two named features.

**2026-06-03 — Latent-bug audit.** A multi-agent audit confirmed 30
logic-level bugs; the registry (with file:line, suggested fixes, and
checkboxes) lives in `docs/LATENT_BUG_AUDIT_2026-06-03.md`. The **7 highs
are fixed** (commits `d60f41b`, `67c91e4`) with regression coverage in
`tests/test_audit_regressions.py`. **14 medium + 9 low remain open** —
pick up from that doc and flip checkboxes as you fix. Re-running the
"latent-bug-audit" workflow re-derives findings from current code.

**2026-06-07 — IDE bug-fix batch (sprites, room restart, instance ids).**
A run of user-reported fixes, each pushed to `main` with regression tests:
- `84bafd5` "Stay destroyed" opt-in object flag (`remember_destroyed`): a
  destroyed instance won't respawn on a room *restart* (or re-entry); cleared
  on a full game restart; child-only inheritance like `persistent`. Engine
  keeps the set in `GameRunner._destroyed_memory` keyed by
  `(object_name, xstart, ystart)`. `tests/test_remember_destroyed.py`.
- `5f09b1d` the `game_start` event is now actually fired (it had *no* trigger
  anywhere, so authored startup setup — score/lives/window caption — never
  ran; lives only appeared after the first death because `set_lives`
  auto-enables the caption). Also: collision processing now stops once a
  handler queues a room change/restart, so one death can't deduct a life per
  overlapping monster. `tests/test_event_lifecycle_fixes.py`.
- `e950e4c` object editor shows imported-but-unsaved sprites — prefers the
  IDE's live in-memory project data over the on-disk `project.json` read, plus
  a push model for floated editors. (Imports copy the file + update memory but
  don't rewrite `project.json` until save.)
- `c9ca13a` sprite editor: moving a *selection* no longer blanks the sprite —
  `SelectTool.on_release` now commits the floating layer (it cleared the
  source region but only re-stamped on the next click, so the frame sync baked
  a transparent hole); `save()` also flattens any floating selection.
- `aee596f` the red "(not imported)" badge self-heals on save via
  `AssetManager.revalidate_asset_import_state` (it's set only at load when the
  image file is absent, and a guard kept it stuck). `file_missing`/`imported`
  are display-only — runtime/export ignore them.
- `5b14c13` + `76209af` + `5e61605` room editor stops baking `id(self)`
  memory-address `instance_id`s into room JSON (dead metadata — read nowhere;
  the runtime grid keys off the live `id(instance)`). Swept **all** samples
  clean (1147 ephemeral ids removed across maze_1/2/3 + plateforme_2). User
  has since re-saved maze_1 (`01587c9`) and maze_2 (`1567565`) with new sprite
  art; maze_3 still pending.

**2026-07-15 — Platformer stomp-test fixed.** The `plateforme_3` follow-up
noted above (`obj_pingus`'s `collision_with_obj_monstre`/`_volant` fragile
stomp test) is applied: `vspeed > 0 and y < other.y+8` →
`vspeed > 0 and y - vspeed < other.y+8` (checks the pre-move position, so a
fast fall no longer overshoots the 8px window and costs an unearned life) in
both `examples/plateforme_3/objects/obj_pingus.json` and the embedded copy in
`examples/plateforme_3/project.json`. The sample's own README documented this
as a "Things to tweak" teaching point; it's been reworded to describe the fix
rather than pose it as an open exercise.

**2026-06-09 — Audit follow-through (dead code + save rollback).** Acted on a
re-audit by verifying each claim against code first (several were overstated).
Two landed:
- Removed the dead `runtime/collision_system.py` module entirely
  (`CollisionMixin` plus the unused `get_bounding_box`/`boxes_overlap`) — it
  was only referenced by `runtime/__init__.py`; `GameRunner` never inherited
  it and has its own same-named collision methods. Cleaned the `__init__.py`
  import/`__all__`/docstring and the ARCHITECTURE.md §6 + tree references.
- Gave the **folder** save the cross-file backup/rollback the **zip** save
  already had. `_save_to_folder` now snapshots the save-managed paths
  (`rooms/`, `objects/`, `sprites/`, `playgrounds/`, `project.json`) via
  `_snapshot_for_rollback` before the multi-file write and restores them on
  any exception via `_restore_from_snapshot` (discarded on success). Per-file
  atomicity (`_atomic_write_json`) was already there; this adds the
  *across-file* transaction so a failure on file N can't leave files 1..N-1
  committed. Regression coverage: `tests/test_save_rollback.py` (4 tests).
  Baseline 647→651 passed, 0 failed.

Then closed the two narrow Test-Game subprocess gaps (the audit's "spawn and
forget" was overstated — there was already a 100ms `QTimer` poll +
terminate/kill on stop):
- `run_game` now captures the child's stderr to a temp **file** (not
  `subprocess.PIPE`, which can deadlock the child when the unread buffer
  fills — the hazard the old "don't capture output" comment dodged). New
  `_drain_game_stderr` logs the captured traceback on a non-zero exit (a
  crashing game no longer fails silently) and always deletes the temp file;
  called from both `_check_game_process` (normal exit) and `stop_game`.
- `closeEvent` now calls `stop_game()` (past the cancel paths, so a cancelled
  close leaves the game running) — previously closing the IDE mid-run orphaned
  the subprocess. Regression coverage: `tests/test_game_subprocess_supervision.py`
  (7 tests). Suite 651→658 passed, 0 failed.

Audit claims deliberately **not** acted on: the "7-file action" and
"manual sync is fragile" items are real but low-churn / already pinned by
`tests/test_state_container_sync.py`, and reworking them conflicts with the
stability-over-features stance.

**2026-06-09 — Archive path-traversal (Zip Slip) hardening.** An audit flagged
`ProjectCompressor.decompress_project`'s `zipf.extractall` as HIGH-severity Zip
Slip with an "overwrite /etc/passwd" PoC. **Severity was overstated** — modern
CPython's `extractall` already strips `..` components (verified on 3.11: a
`../../../tmp/x` member lands at `out/tmp/x`, not `/tmp/x`), so the PoC doesn't
work on any supported Python (3.10–3.13). Added the explicit per-member
`is_relative_to(base)` guard anyway as defense-in-depth + to fail loudly
instead of silently flattening. The **real** (and exploitable) traversal the
audit missed: `utils/resource_packager.py` `import_object`/`import_room` build
destinations from untrusted `package.json` asset names and write via
`zipf.open` (which, unlike `extractall`, does NOT sanitize) — a sprite/bg named
`../../../x` escaped the project dir. Fixed with a shared
`ResourcePackager._safe_join` guard at all three write sites. Note the guard
correctly *allows* in-bounds normalization (`sprites/../player.png` →
`base/player.png`); only paths that climb above base are rejected. Coverage:
`tests/test_zip_slip.py` (10 tests). Suite 658→668 passed, 0 failed.

**2026-06-09 — Project-loading path-traversal: audit finding rejected, real
analog fixed.** An audit flagged `load_project` as MEDIUM path traversal and
proposed whitelisting project roots (`VALID_PROJECT_ROOTS = [~/PyGameMaker
Projects, cwd]`). **Rejected as a false positive** — every path reaching
`load_project` is user-chosen (`QFileDialog` defaulting to `~`), from the
user's own recent list, or app-generated (examples/exports); there's no
untrusted channel and the process runs as the user, so there's no sandbox to
escape. The whitelist would break the intended "open a project from anywhere"
feature for zero security gain. (The audit also mis-cited `utils/__init__.py`'s
`load_project`, a static helper with no non-test callers; the live loader is
`core/project_manager.py`.) The **real** analog, same class as the
resource_packager bug: asset *names* (dict keys from a project.json) are used
directly as filenames — `rooms_dir / f"{name}.json"` etc. — on both load (read)
and save (write), so a malicious *shared* project with a key like `../../../x`
could traverse. Added `_safe_asset_path` (module-level in `project_manager.py`)
and routed all 10 sites through it (4 load, 4 save, 2 migrate); unsafe names are
skipped with a warning, legitimate identifiers pass untouched. Coverage:
`tests/test_asset_name_traversal.py` (9 tests, incl. a load test that plants a
file at the traversal target and confirms no leak). Suite 668→677 passed, 0
failed.

**2026-06-09 — "Unbounded sprite cache": audit finding rejected, one real cache
gap fixed.** An audit called `RoomCanvas.sprite_cache`/`origin_cache`
"unlimited growth → OOM" and proposed `@lru_cache(maxsize=100)`. **Rejected.**
Both caches are keyed by asset *name*, so they're bounded by the project's asset
count (a plateau, not unbounded-over-time), sprites are capped ≤64px, and both
are already cleared on project change in `set_project_info`. The proposed
`@lru_cache` on an *instance method* would be actively harmful — it keys on
`self`, pinning the whole widget in memory (a real leak), needs `self`
hashable, can't clear per-project, and a cap of 100 below typical project sizes
forces sprite re-decode every repaint. The **one genuine gap**:
`tile_pixmap_cache` (keyed by `(background_name, tile_x, tile_y, w, h)`) is
project-scoped like its two siblings but was the only one never cleared, so it
accumulated stale tile crops across project switches. Fixed by clearing it (and
the pre-composited `_tile_layer_cache`) in `set_project_info` alongside the
others. Coverage: `tests/test_room_canvas_cache_clear.py` (constructs a real
offscreen QApplication, no pytest-qt needed, so it runs on 3.11 too). Suite
677→678 passed, 0 failed.

**2026-06-15 — Audit fixes landed in bulk: 107/111 closed.** Drove the
open findings down via a parallel worktree fix-workflow (one agent per
file, re-verify + behaviour-preserving fix + offscreen-QApplication
regression test). H12 was already fixed (stale checkbox; shared `3d60e14`
with H10) — corrected. 75 open → 69 fixed + 3 already-fixed + 0 refuted +
5 deferred-cross-file. Landed from worktree diffs after a full-suite gate
that caught two cross-fix regressions (eyedropper M25 vs canvas-no-op L16,
reconciled with a new `SpriteCanvas.gesture_finished` signal; Kivy M34
call-site over-reach, reverted to absolute coords). Suite **1076 passed,
0 failed** (41 pre-existing pytest-qt `qapp` errors on 3.11). 11
per-subsystem commits `b6b27da`..`4d76181`. The 4 deferred-cross-file items
(M31, M34, L5, L8) were then ALL closed in the same session with their
coordinated second-file edits + tests. **The full 2026-06-11 audit is now
111/111 closed** (suite 1091 passed, 0 failed). Two untracked (not registry
items) remainders were noted here and both are now resolved: **L4**
(`WA_DeleteOnClose` on `PlaygroundRunnerWindow`) was already fixed by commit
`f389035` — both `PlaygroundRunnerWindow` and `ThymioPlaygroundWindow` set
`Qt.WA_DeleteOnClose`; verified 2026-07-15. **M30** (belt-and-braces runtime
alias/`'state'` field in `action_executor.py`) turned out to be
`events/conditional_editor.py`'s `key_pressed` condition widget: a "Is:"
dropdown (`self.key_state`) that offered exactly one always-selected choice
("Pressed (held down)") and saved a `"state"` parameter the runtime's
`key_pressed` handler (`action_executor.py`) never read — real dead weight,
not a bug, since there was only ever one selectable value. Removed the
dropdown and the `"state"` field entirely (2026-07-21); `key` is now the only
`key_pressed` parameter. `tests/test_audit_regressions.py`'s
`test_key_pressed_subfields_are_canonical` updated to assert `"state" not in
out` instead of `out["state"] == "pressed"`.

**2026-06-11 — Full-codebase audit (18 finders, adversarially verified):
111 confirmed findings.** Unlike the earlier single-batch audits, every
finding here survived adversarial verification against the actual code
(and highs got 2 extra refutation votes), with the known-rejected list
baked into the finder prompts. Registry with checkboxes:
`docs/FULL_AUDIT_2026-06-11.md` — 15 high / 61 medium / 35 low. Work in
audit order; re-verify each claim before fixing (leads, not ground truth)
and land each fix with a regression test. This supersedes the "14 medium
+ 9 low remain open" note above — the 2026-06-03 registry is fully closed
(all 30 checkboxes flipped).

**2026-06-12 — All 15 highs from the 2026-06-11 audit fixed.** One
session on the Windows box, one commit per finding (H13+H14 and H6+H7
share commits — same root cause), each with a dedicated regression test
file and the registry checkbox flipped with the commit hash. Suite went
724 → 808 passed, 0 failed. Highlights: the Kivy export generator now
implements the runtime's GM skip-next conditional scoping and handles
test_instance_count/test_variable (H6/H7), and the Mobile (Kivy) dialog
path works at all (H9); mouse events fire from the flat keys writers
actually emit (H11); zip-backed save state resets on project switch (H2);
emptied rooms stay empty via `_rooms_loaded_this_session` registration at
all authoritative-memory points plus orphan side-file cleanup on
delete/rename (H3); asset delete and sprite-animation config operate on
the live model and `force_project_refresh` no longer reloads from disk
(H13/H14); the code editor fills paired-attribute identity values (H4)
and preserves Thymio if/else verbatim instead of dropping the else (H5).
**61 medium / 35 low remain open** — pick up from the registry, top of
the Medium section. Box-specific gotcha: commit messages containing
double quotes must go through `git commit -F <file>` here (PowerShell 5.1
mangles inline quoting).

**2026-06-13 — First 20 mediums (M1–M20) from the 2026-06-11 audit fixed.**
One Windows-box session, one commit per finding (M3/M4/M5 share a commit —
same rename path; M9/M10 share one — duplicate findings; M17 was already
resolved by H11), each with a regression test and the registry checkbox
flipped (`77974b2`..`5c9418b`). Suite 808 → 890 passed, 0 failed.
Highlights: Thymio choice params recover their index from the saved
label so sensors/sounds aren't all 0 (M1); replace_sprite_image copies +
validates before deleting the old art (M2); asset rename keeps room order
and updates references inside then/else branches and 8-layer backgrounds
(M3/M4/M5); Auto-Save settings persist to the editor config startup reads
(M6); zip projects reopen from Recent (M7); Test Game and project-switch/
close now sync detached + modified editors (M8/M12); the export progress
dialog can't be Esc-dismissed into a GUI-thread freeze (M9/M10);
re-opening a dirty asset focuses its editor instead of duplicating it
(M11); export targets route by stable id not translated text (M13);
ThymioConfigDialog marks the config custom so restrictions stick (M14);
editor Ctrl+S/F5 no longer collide with the IDE menu (M15); Blockly
workspace XML is cached so the layout saves (M16); plain assignments
aren't misclassified as Thymio variables and the handler preserves value
types (M18); conditionals always render a body — no bodiless if/for (M19);
execute_code binds `self` and a `keyboard.check()` shim (M20).
Reminder: do NOT round-trip docs/FULL_AUDIT through PowerShell
Get-Content/Set-Content (it mangles the em-dashes to mojibake) — edit the
registry only with the Edit tool.

**2026-06-14 — Mediums M21–M40 from the 2026-06-11 audit fixed.** One
Windows-box session, commits grouped by shared file/root-cause (`17dcec2`
M21+M22 playground ports/redo; `ac49bfd` M23+M24 room Clear/Shift-All undo
+ already_added redo; `67d39e0` M25+M26 eyedropper drag + frame undo;
`e2f7482` M27 set_sprite `<self>`; `7b008ee` M28 room nav sentinels in
goto/check_room; `547d024` M29 test_health operators; `e9f4897` M30+M31
key_pressed arrow names + mouse_check; `c3650ca` M32+M33 aseba .aesl XML
envelope + stray `end`; `097c7b1` M34 Kivy check_collision_at;
`98ba8b2` M35+M36+M37 Kivy keyboard_release / grid heuristic / dup-method
merge; `7891d7c` M38+M39 desktop export name-sanitize + copy-failure
reporting; `2002957` M40 GMK image-dimension clamp). Each finding has a
dedicated regression test file and the registry checkbox flipped. Suite
890 → 958 passed, 0 failed. Notes worth carrying forward: the M30 fix
changed the key_pressed canonical values to lowercase runtime names and
dropped the misleading Held/Released states (updated
`tests/test_audit_regressions.py` accordingly); the M34 fix changed the
Kivy collision codegen to offset-from-self (updated `tests/test_exporters.py`).
The Kivy GameObject/Scene templates are `.format()` strings — literal `{`/`}`
must be doubled; the base-object template ends with `code.format(grid_size=…)`.

**2026-06-14 — Mediums M41–M61 fixed; the entire Medium section (M1–M61) is
now closed.** One Windows-box session, commits grouped by file/root-cause:
`c3ea583` M41+M42 (gmk zlib-bomb cap, Roberta LED red/green/blue keys);
`900050f` M43 (exit_event propagates through nested lists via
`_execute_action_list_inner` — also fixed a discovered if_condition
then/else **double-run**); `ad0eb54` M44+M45 (Blockly `sub_actions` honored in
the generic conditional dispatch; `other` bound in execute_code/script — M45's
`self` was already done in `82f9b04`); `f267939` M46+M47 (create_random/moving
set `_depth_dirty`; create_moving resolves parent inheritance); `6d090e4`
M48+M49 (room_speed→fps; per-frame loops iterate `list()` snapshots);
`2eff238` M50 (push_back_instance works in bbox-world coords); `a469669`
M51+M52+M53 (restart_room carries persistent instances; restart_game rebuilds
every visited room; **create event guarded once-per-instance via
`_create_fired` inside `execute_event`** — this is the single chokepoint, don't
re-add per-call guards); `aa8ae31` M54 (modal dialogs clear held keys on KEYUP
via `_release_held_key_silent`); `aa15976` M55+M56 (Thymio ground sensors
sample forward; differential-drive rotation sign flipped for the y-down frame);
`51a9884` M57 (`compile_translations.should_compile` skips split .ts without a
split set); `7276a09` M58 (resource_packager honors real file extensions via
`_asset_archive_path`); `96264ed` M59 (playground side-file cleanup on
delete/rename — rooms/objects already done by H3); `6667fc6` M60+M61
(force_project_refresh already fixed by H13/H14 + guard test; properties-panel
object edits write through to the live model when no editor is open). Suite
958 → 1015 passed, 0 failed. Re-verification caught three findings already
resolved by prior work (M45, M60, and M59-for-rooms) — confirming the
audit-is-a-lead discipline. **All 61 mediums closed.**
Box gotcha: the Edit tool's atomic write leaves `*.tmp.<pid>.<hash>` artifacts
on the Dropbox folder that `git add -A` will grab — committed two by accident
this session, then added `*.tmp.*` to `.gitignore`; prefer targeted `git add`.

**2026-06-15 — Lows L1–L35 fixed; the entire 2026-06-11 audit is now closed.**
One session, commits grouped by area: `413e39f` L25/L26/L27 (keymap numpad/
punctuation, BMP dim cap, Roberta RGB guard); `723c748` L20/L21/L22 (kivy ASCII
package name, show_message repr, bg filename); `26c8c71` L10 (code-parser string
escaping); `c141572` L15/L16/L17 (sprite floor-pixel, no-op gesture, pause
playback); `b9f3505` L12/L13 (room scaled hit-test, duplicate clipboard);
`b637c4d` L18/L19 (check_empty dropdown, render unknown actions); `8358738`
L28/L29/L30/L31 (inherited create lookup, collision-context clear, outside_room
origin, thymio sim-None guard); `c17f8c1` L8/L9 (new-project description,
export-option checkboxes); `986ed06` L23/L24 (android cleanup-on-failure, cancel
sentinel); `e053d2b` L14 (script editor undo→document); `7125c7a` L11 (playground
props refresh on undo); `0f4824b` L32 (sprite-delete ref cleanup — guard test;
resolved by live delete path + M60); `9b563fe` L6 (single-sourced sprite-file
merge whitelist); `f389035` L2/L3/L4/L7 (import save-flush, test_game stderr
leak, playground-window WA_DeleteOnClose, zip temp cleanup on quit); `8b20517`
L33/L34/L35 (theme foreground, atomic project.json save, tutorial setOpenLinks);
`2a74aa4` L1 (tutorial empty-index placeholder); `03453c2` L5 (open_editors
keyed by composite "<category>:<name>"). Re-verification found several already
resolved by earlier high/medium work (L32, L7-project-switch, L29-adjacent). The
L5 fix touched core editor lifecycle (open/close/float/reattach/rename/delete);
editors now carry `_open_editor_key` and `_canonical_category` normalizes the
singular/plural asset-type vocabulary that differs between the rename and delete
signals. Suite 1015 → 1080 passed, 0 failed. **All 111 audit findings (15 high /
61 medium / 35 low) are closed.**

**2026-06-09 — Runtime-core audit (Batch A): most rejected, room-dimension
bounds added.** A 9-finding audit of `game_runner.py` / `action_executor.py` /
`constants.py`. Verified each against code first (the established
audit-is-a-lead methodology); only finding #6 survived. **Do not re-raise the
rejected items** — this is the 5th audit in this class:
- **`eval()` "HIGH" (action_executor.py:2014) — rejected.** Already double-gated:
  `{"__builtins__": {}}` *and* a regex whitelist
  `^[\d\s\+\-\*\/\%\(\)\.\,a-zA-Z_]+$`. The audit's PoC
  `__import__('os').system('rm -rf ~')` contains `'` and `~`, fails the regex,
  and returns 0 — it cannot run. Swapping in an AST evaluator would also break
  the intentionally-supported `random()`/`irandom()`/`choose()` calls. (A second
  eval at :4219 is the GML-expression path, also `__builtins__`-stripped.)
- **`exec()` "HIGH" (action_executor.py:2882, :2966) — rejected.** This is the
  deliberate `execute_code`/`execute_script` power-user feature; GMK imports
  route script calls through it. Clamping `__builtins__` to a safe subset would
  break legitimate imported scripts. Threat model ("malicious *shared* project")
  is the same one rejected for `load_project` above — projects are user-authored
  / samples / self-exported; no untrusted channel, runs as the user.
- **#3 "infinite slide loop" (game_runner.py:3142) — rejected.** `while moved +
  1.0 <= remaining` increments `moved` unconditionally each pass; it terminates
  in `ceil(|speed|)` steps. Not infinite. Its only real edge (a pathological
  speed) is data, not a loop bug.
- **#4 "unbounded caches" — rejected**, same reasoning as the 2026-06-09 sprite-
  cache rejection above (room/project-scoped, bounded by asset/room count).
- **#5 "dialog speed-restore leak" (game_runner.py:4585) — already correct.** The
  restore loop already iterates live instances under `if id(instance) in
  saved_speeds`, exactly the audit's proposed fix.
- **#7 rate-limiting / #8 div-by-zero — non-issues** (audit itself marks #8 ✅).
- **#9 "split the 6.5k/8k-line files" — declined** per stability-over-features.
- **#6 room-dimension validation — ACTED.** A `GameRoom` surface is allocated at
  `width x height`, so a corrupt/hostile project.json setting 0, negative,
  non-numeric, or absurd dimensions would crash pygame or exhaust memory at room
  build. Added module-level `_sane_room_dimension` + `ROOM_MIN_DIMENSION` (64) /
  `ROOM_MAX_DIMENSION` (16384) in `game_runner.py`; `GameRoom.__init__` routes
  `width`/`height` through it (coerce to int, fall back to default on
  `TypeError`/`ValueError`/`OverflowError` incl. NaN/inf, then clamp). Coverage:
  `tests/test_room_dimension_bounds.py` (12 tests). Suite 678→690 passed, 0
  failed.

**2026-07-17 — Raycast (`raycast_1`) bug hunt: two real rendering bugs
found and fixed, plus billboard sprites shipped.** Follow-on to the
2026-07-16 "complete rethink" (thin edge-walls) session-notes entry —
after that rearchitecture landed, the user reported (with screenshots,
running via IDE Test Game) "press Down from spawn, end up outside the
map." Both bugs were purely in `_render_raycast_view`/`_cast_ray`
(`runtime/game_runner.py`) — the player's logical position and the wall
topology were re-verified correct at every step; nothing here touched
collision.
- **Bug 1 (`5284cb7`): miss-column phantom wall sliver.** `_cast_ray`
  returned a distance/side pair even when the DDA loop reached
  `render_distance` without hitting a registered wall edge (a legitimate
  case — any column facing an opening wider than render distance). The
  render loop drew a wall strip anyway (`dist==max_cells`, a thin sliver
  right at the horizon since strip height is inversely proportional to
  distance), shaded by whatever `side` the last *non-hit* DDA step
  happened to leave set — flips per column, producing the reported
  alternating dark-red/black stripe band. Fixed: `_cast_ray` now returns
  a third `hit: bool`; the render loop skips the strip on a miss.
- **Bug 2 (`8772e53`): camera ray origin was the sprite's top-left
  corner, not its center.** Every instance in a grid maze — walls and
  the player alike — sits at exact multiples of `cell_size`, so a player
  at rest against a wall (constant in a corridor maze) has a raw `(x,
  y)` landing exactly on a wall-bearing grid line. DDA rays cast from
  precisely on that line hit it almost immediately and inconsistently by
  angle, reading as "a wall fills my screen" when the real corridor
  ahead was wide open. Fixed by offsetting the ray origin to the
  occupied cell's center (`+ half the camera's cached sprite
  width/height`). **General lesson, worth remembering for any future
  raycast/grid-geometry work**: this class of exact-grid-line coincidence
  is a real, recurring hazard in this DDA implementation — anything that
  casts a ray from a position/computes geometry using raw instance `x/y`
  in a grid-aligned map is at risk of it, not just the camera. The
  billboard occlusion check below reuses `_cast_ray` and inherits the
  same theoretical exposure (accepted as-is; realistic float positions
  essentially never land exactly on a grid corner in practice).
- Both bugs were hard to reproduce in a hand-built minimal test — a
  `GameRunner`'s rooms are loaded straight from JSON and **instances
  don't get `_cached_object_data`/sprite-derived `_cached_width/height`
  resolved until `set_sprites_for_instances` runs** (normally inside
  `run()`'s real startup); a partially-initialized room silently
  produces an empty or wrongly-shaped wall set and makes a naive test
  pass for the wrong reason. Both regression tests ended up going
  through the real `GameRunner.run()` loop (matching the existing
  `TestRaycast1SampleSmoke` harness pattern: `pygame.event.post` +
  `_FakeClock` + a tick-hook), not a hand-initialized room. Also:
  pixel-sampling the rendered output can't distinguish some pre/post-fix
  states, because wall-strip height caps at full screen height for any
  distance <= `cell_size` — a ~3px pre-fix reading and a ~30px post-fix
  reading render pixel-identically. Where that mattered, the test
  intercepts the real `_cast_ray` call args instead of sampling pixels
  or reimplementing the fix's own math inline.
- **Feature (`2c14c67`): billboard sprites.** Once the two bugs were
  fixed, the user noted `obj_goal` was invisible in the first-person
  view — expected, since `_render_raycast_view` only ever drew *solid*
  instances as wall strips; non-solid sprited instances (goals, pickups,
  monsters) had no representation at all. Added a scoped-down first cut
  of the plan doc's Phase 6 (originally sequenced last/optional): every
  visible, non-solid, sprited instance now draws as a camera-facing
  billboard, scaled by the same fisheye-corrected-distance formula wall
  strips use, with **real per-column occlusion** (reuses `col_wall_dist`,
  the corrected distances the wall pass already computes that frame —
  not a single approximating ray) and farthest-first painter's-algorithm
  sorting for overlaps. `docs/RAYCAST_2_5D_PLAN.md`'s Phase 6 section and
  `examples/raycast_1/README.md` both updated; not done (deliberately):
  sprite rotation/facing, alpha blending.
- Suite 1858 → 1859 → 1864 passed, 0 failed across the three commits.
  Full root-cause detail and the exact reproduction numbers are in
  `docs/RAYCAST_2_5D_PLAN.md`'s "Miss-column render artifact" and
  "Follow-up" sections. **Next up on this feature** (per the plan doc,
  still open): flat textures for walls/floor/ceiling, then an outdoor
  sky/horizon, then HTML5/Kivy export parity — this session's fixes and
  the billboard cut were both reactive (user-reported), not scheduled
  roadmap work, so the phase order in the plan doc is otherwise
  unchanged.

**2026-07-19 — Raycast HTML5 + Kivy export parity: the first-person view
now renders on all three targets.** Executed the `docs/RAYCAST_2_5D_PLAN.md`
Phase 2/3 unit sequence, one commit+push per unit (session-limit
discipline). The three renderers share NO code (three hand-written copies:
desktop `runtime/game_runner.py`, HTML5 `export/HTML5/templates/engine.js`,
Kivy `export/Kivy/kivy_exporter.py`), so a parity test locks the DDA core.
- Unit 1 `d74ca33`: registered `set_facing_angle` + `enable_raycast_view`
  actions (`events/action_types.py`, category "3D View").
- Unit 2 `fed4894` + 3a `2180662`: HTML5 walls, then sky + billboards in
  engine.js (`test_html5_raycast.py`).
- Unit 4a `e4fa670`: Kivy movement/action parity — `facing_angle` on the base
  object, `raycast_camera` on the scene; codegen for `set_direction_speed`
  (the Kivy generator dropped it, so the FPS player never moved),
  `set_facing_angle`, `enable_raycast_view`.
- Unit 4b `9c37cfd`: Kivy wall renderer (`_build_raycast_walls`/`_cast_ray`/
  `_render_raycast` ported into the scene, opaque `InstructionGroup` overlay
  on `canvas.after`). **Key y-flip decision: run the ENTIRE DDA in GM y-down
  space** — convert each Kivy y-up instance back via
  `room_height - y - image_height` — so wall-keys/tex_u/facing_angle match
  desktop verbatim; only the final draw flips, and wall strips are vertically
  symmetric so just the ceiling/floor fills swap halves. Textured strips reuse
  the sprite animator's `texture.get_region(tex_x,0,1,h)` column-slice (no
  hand-set `tex_coords`).
- Unit 5a `4a9493a`: Kivy sky panorama + billboards (per-ray-column occlusion
  via a `col_wall_dist` array).
- Unit 6 `b0d8da0`: `tests/test_raycast_export_parity.py` — desktop
  `GameRoom._cast_ray` vs the Kivy scene `_cast_ray`, fed identical wall edges,
  **exact** (<1e-9) over a 260-ray matrix; HTML5 gets structural parity (no JS
  engine in CI); + a facing-angle-convention pin across all three sources.
- README `293206d`: dropped the "desktop-only" caveat.
- Suite 1864 → **1912 passed, 0 failed**. New tests: `test_kivy_raycast.py`
  (14, incl. a stub-kivy headless harness that drives the real generated
  renderer via `cls.__new__` + controlled geometry), `test_raycast_export_parity.py` (3).
- ~~**DEFERRED, both blocked on the same thing — a per-target GL/browser
  timing spike for the low-res per-pixel floor cast, which can't be measured
  headlessly:** unit 3b (HTML5 floor, JS `ImageData`) and 5b (Kivy floor,
  `blit_buffer`). Until then HTML5/Kivy fall back to the flat `floor_color`
  fill (walls, sky, billboards are all real there). Everything else in the
  plan doc is closed; those two are the only open raycast items.~~ **DONE,
  same day (2026-07-19).** The throwaway timing spike (`70f0d0de`) cleared
  the concern; unit 3b landed in `031cc1e1` (HTML5, `castFloorPlane()` /
  `ImageData`) and unit 5b in `796daea9` (Kivy, `_floor_buffer()` /
  `blit_buffer`), both same-day follow-ons to this note, which was written
  mid-session before they landed and never updated afterward — a stale-doc
  gap, not a real regression. `4021c95d` dropped `raycast_1`'s README
  "floor is desktop-only" caveat once both landed. Confirmed still current as
  of 2026-08-14: both are tested (`tests/test_html5_raycast.py`,
  `tests/test_kivy_raycast.py`, `tests/test_raycast_view.py::TestFloorCasting`)
  and exercised by every bundled raycast sample (`floor_texture` is set on
  every camera object in `raycast_1`–`4`) — the flat `floor_color` fill that
  remains in both exporters is only the fallback for a camera with no
  `floor_texture` configured, not the default path. The raycast 2.5D arc has
  no open items.
- Landmine confirmed: the Kivy scene class is a `.format()` template
  (`kivy_exporter.py` ~line 1430-1990) — every literal `{`/`}` in added code
  must be doubled. Commit messages with double-quotes/parens must go through
  `git commit -F <file>` (PowerShell 5.1 here-strings mangle them).

**2026-07-19 — Audit cleanup, GMK fixes, and the `raycast_2` sample.** One long
Windows-box session, one commit per unit, all pushed.
- **Audit registries all closed.** `EXPORT_AUDIT_2026-07.md` and
  `GMK_IMPORTER_HARDENING_PLAN.md` are now fully closed; `EXPORT_SYSTEM_STATUS.md`
  was reconciled (a stale Jan-2026 snapshot — corrected line counts, non-existent
  modules, bucketed its checkboxes into done/feature/QA/docs). Real fixes landed:
  `multi_choice` param widget for list-valued action params (`32396d5`,
  `start_moving_direction` directions now a 3×3 checkbox picker);
  draw-action UI metadata `relative`/`image` alias (`5e209b7`); GM Set-Font
  `align`→`halign` in the importer + runtime fallback (`6cafe7b`); PyInstaller
  `.spec` path escaping across exe/linux/macos (`c4dd07b` — apostrophe/`\U`
  crashes; the regression test caught a macos icon bug the finder missed); Kivy
  asset same-basename clobber → name-keyed export filenames (`c496ef8`).
- **`raycast_2` sample — COMPLETE (Units 1–6, plan `docs/RAYCAST_2_SAMPLE_PLAN.md`).**
  A two-level Doom-style game built with **zero engine changes** (all authoring
  on the finished raycast engine): hand-built recursive-backtracker mazes run
  through raycast_1's edge-wall formulas; collectible gems + score; a patrolling
  billboard monster + lives; a `test_instance_count` gem-gated exit; a second
  crystal-cavern room via **per-room camera controllers** (`enable_raycast_view`
  with an explicit `camera_object='obj_person'` — moved off `obj_person` so each
  room's controller can carry its own texture theme). Shipped: Welcome-tab entry
  + translations ("Lancer de rayons — Niveau 2"), smoke runner, 3-target
  playtest. Commits `848f774`(1) `15ed197`(2) `d2fd437`(3) `790945e`(4)
  `e80fbdf`(5) `b957891`(6). Suite ended **1961 passed, 0 failed**.
  - **Sample-authoring landmine (cost a real bug):** `create` **re-runs on
    `restart_room`**, so score/lives init belongs in **`game_start`** (fires
    once, survives a room restart) — `set_lives` in `create` reset lives to full
    on every death. `enable_raycast_view` must stay in `create` (the camera
    re-arms per room entry; `restart_room` builds a fresh room with
    `raycast_camera=None`).
  - **`test_instance_count` param key is `number`, not `count`** — the desktop
    runtime reads `number` (maze_3's `count` works only by the 0-default
    coincidence); all three targets read `number`.
- **Open engine follow-up (NOT started):** in-view HUD compositing —
  `draw_score`/`draw_lives` over the raycast view (3 targets). Right now
  `_render_room` early-returns after `_render_raycast_view`, so raycast games
  show score/lives only in the desktop window caption (invisible on HTML5/Kivy
  exports). Plan: `docs/RAYCAST_HUD_PLAN.md`; tracked in `RAYCAST_2_5D_PLAN.md`.

**2026-07-20 — Sample guides: French translations complete (15/15).** The
decision behind this: sample *messages* stay **English** — they're written with
ordinary `show_message` actions, so students author them in their own language;
auto-translating them would be translating the student's own content. What gets
translated is the **guides**, and the raycast samples' guides explain the
messages. Infra (`b1ef0c2`): `SampleDocsDialog.guide_path()` resolves
`README.<lang>.md` next to `README.md` with an **English fallback**, so a
missing translation degrades gracefully — translations can land per-sample,
per-language, with no partial-rollout risk. `_guide_language()` must go through
the `get_language_manager()` **singleton** (it's an instance method — calling it
on the class silently pins every guide to English; pinned by a test).
- Commits: `b1ef0c2` (infra + raycast_2), `5b08ef9` (maze_1–4), plateforme_1,
  `70812f9` (plateforme_2, treasure, views_1), `4b373a0` (views_2,
  plateforme_3), `7cbb9dc` (raycast_1), `f056d3d` (match3_1/2), `792496e`
  (match3_3 + test fix). Suite **1971 passed, 0 failed**.
- **Landmine this exposed:** any test asserting English prose from a sample
  guide is language-dependent once a `README.fr.md` exists — on a
  French-configured box `guide_path()` correctly returns the French file and the
  test fails for the wrong reason. `test_renders_selected_readme` hit exactly
  this; fixed by monkeypatching `_guide_language` to `'en'`. Do the same for any
  new guide-rendering test.
- Convention used throughout: **technical identifiers stay in English**
  (object/file/action/attribute names, JSON keys, test paths, embedded Python)
  so the guide keeps matching what the IDE and repo actually show; only prose,
  table headers and diagram labels are translated. Welcome-tab display names
  match the existing `pygm2_fr.ts` strings.
- **Cost measured** (the user's stated reason for doing French first): one
  language ≈ **40% of a session** for all 15 guides (~13,500 English words).
  Budget accordingly before starting another; the English fallback means the
  other 6 IDE languages are safe to leave untranslated indefinitely, and
  translating only the languages students actually use is a legitimate choice.

**2026-07-20 — In-view HUD (3 targets) + the `raycast_3` sample.** Plan:
`docs/RAYCAST_HUD_PLAN.md`, Sessions A–D all closed; only **Session E (minimap)**
is open, and it's gated on writing `docs/RAYCAST_MINIMAP_PLAN.md` first (it needs
world-space projection, which the HUD work explicitly scoped out).
- **Engine — HUD compositing.** Every target drew the first-person view then
  returned before the per-instance draw pass, so raycast games showed score/lives
  only in the desktop window caption. Desktop `341f5c4` (`run_draw_event` split
  out of `GameInstance.render`; `_render_draw_events` after
  `_render_raycast_view`), HTML5 `d11550b`, Kivy `fd2402f`, parity + sample
  `7018e3a`. **Kivy had two traps, both real:** the HUD group must be
  *scene-level* on `canvas.after` (a child widget's group can never rise above
  the scene's opaque `_raycast_group`), and it must flip y against
  **`display_height`**, not `room_height` as `_render_draw_queue` does.
- **`380abd2` — two PRE-EXISTING export bugs found en route, both divergences
  from the desktop runtime.** (1) **Draw depth order**: engine.js sorted
  *ascending* (inverting sprite z-order) and the Kivy exporter **ignored `depth`
  entirely** — the word appeared nowhere in `export/Kivy/`. Four samples rendered
  wrong on those targets: `maze_3`, `maze_4`, `plateforme_3` (player depth −100
  drew *behind* the exit at 100), `treasure`. Kivy needed depth plumbed end to
  end; note widget order *is* z-order there and Kivy draws children in REVERSE,
  so the child path keeps `children` ascending while the Fbo path inserts
  descending. (2) **Draw-event visibility**: both targets ran an invisible
  instance's draw event; GameMaker doesn't. Fixing this made
  **`obj_hud` needing `visible: true` load-bearing** — a HUD on an invisible
  camera controller silently draws nothing.
- **`84707a4` — health was DISPLAY-ONLY on the exports.** `set_health` /
  `draw_health_bar` exported fine, but `test_health` and `test_lives` had no Kivy
  codegen and `no_more_health` existed on *neither* export target, so any
  conditional on health silently vanished and a "you died" handler never fired.
  The plan's "engine risk: none" claim was wrong because it only checked *draw*
  actions. **Lesson, now in the plan: when a sample introduces a mechanic, verify
  the conditionals and events it needs on every target, not just the actions that
  draw it.**
- **`raycast_3`** (`59cd8e6` `4dbe128` `f2c9967` `0587963`): two-level FPS where
  monsters cost **health** (−25, with a 45-step `alarm_0` invulnerability window)
  rather than a life; medkits +40; `no_more_health` → −1 life + refill + restart;
  HUD = score top-left / lives top-right / health bar bottom-left (**opposite
  corners** so a wide bar can't collide with a growing score). Room1 is the
  harder half (5 monsters, 2 medkits) with the ice theme via `obj_cam1`.
  **Its maze generator is committed** (`tools/gen_raycast_3_maze.py`) — unlike
  `raycast_2`'s throwaway script, so these rooms can be regenerated; a test pins
  room JSON against the generator. Seeds are *chosen*: `check_start()` asserts
  the spawn cell opens east (the player spawns facing east — a walled start means
  beginning nose-to-wall, which passed every structural test) and that all 225
  cells are reachable.
- **Runtime facts worth keeping:** collision events fire when instances **START**
  overlapping (`_active_collisions`), so a continuous overlap deals exactly one
  hit — pinning a player on a monster can never produce a second, which looked
  like a bug and wasn't. Alarms/collisions dispatch via `execute_action_list` /
  `execute_collision_event`, **not** `execute_event`, so a spy on the latter sees
  neither.
- **HUD layout decided (`f21dc80`): corner overlays, NOT a DOOM bottom bar.** The
  renderer always fills the window and hardcodes the horizon at `h/2`;
  `enable_raycast_view` has no viewport param. A bar either leaves the horizon at
  true screen centre while the visible centre moves up (permanent upward-tilt
  feel) or needs a viewport height threaded through every pass of three
  hand-written renderers. A `viewport_height` param remains a legitimate later
  feature, pairing naturally with the minimap.
- Suite **1971 → 2028 passed, 0 failed**; smoke **16/16**.
- **Open, needs human eyes:** nobody has *watched* `raycast_3` render in a
  browser or on Android, nor `plateforme_3` after the depth fix. Structure and
  codegen are verified; the visual playtest isn't.

**2026-07-20 — Minimap (`draw_minimap`), Session E.** Plan
`docs/RAYCAST_MINIMAP_PLAN.md`, **all 4 units closed**; the raycast HUD/minimap
arc is complete. Commits `0ff7edb` (plan) `a1784fc`+`cadc341` (desktop)
`71bbb99` (HTML5 + Kivy + parity + sample).
- **The design finding that shrank the work:** the HUD plan assumed each target
  needed a new minimap *renderer*. It didn't. All three already cache the same
  derived wall-edge sets and already render `rectangle`/`line` draw commands, and
  the action can reach the room at queue time. So `draw_minimap` is a **MACRO
  action** — it emits ordinary primitives, **no renderer changes anywhere**, and
  the parity surface is pure geometry (numerically comparable like `_cast_ray`).
  `build_minimap_commands()` in `runtime/action_executor.py` is THE single source
  the other two mirror.
- Design: **north-up** (rotation would widen the parity surface for no teaching
  value), **no fog of war** (needs per-room persisted state on 3 targets — scoped
  out, not forgotten), **walls + player only** (showing pickups trivialises a
  gem-gated maze), whole-map scale rather than a radar window.
- **Kivy needed the M34 two-halves pattern:** codegen emits single-line
  expressions, but a minimap needs loops — so the generator emits a CALL to
  `GameObject._draw_minimap`, generated into `base_object.py`. Verified the
  emitted call's arity matches the def (6/6) and both files compile.
- **Two bugs I shipped in Unit 1 and caught in `cadc341`** — both invisible to a
  test that only checked *that* walls were drawn: (1) **`_find_raycast_camera` is
  KIVY-ONLY**; desktop resolves the camera via `_find_first_instance`, so
  `getattr` returned None and no player marker was ever drawn; (2) the marker
  used the camera's raw x/y (sprite corner) instead of the **origin-aware cell
  centre the rays are cast from** (`game_runner.py:2053`), parking it half a
  sprite off. **Lesson: assert WHERE a marker lands, not that something drew.**
  Same shape as the room1-HUD test earlier the same day.
- Wall sets are unordered → all three targets **sort** before emitting, or a
  command-level parity diff flaps.
- Landmine for future sample tests: `raycast_3`'s `obj_hud` now ships a
  `draw_minimap`, so a test that *appends* another captures TWO minimaps and
  asserts the union of two squares. Re-point the existing action instead.
- Suite **2028 → 2046 passed, 0 failed**; smoke **16/16**.
- **Still needs human eyes** (unchanged): nobody has *watched* `raycast_3` render
  in a browser or on Android, nor `plateforme_3` after the depth fix. Also
  untested on real hardware: Kivy rebuilding ~250 `Line` instructions per frame
  for the minimap — the plan's `range` parameter is the escape hatch if it bites.

**2026-07-21 — DOOM status bar (viewport_height + draw_doom_hud) + `raycast_4`.**
Plan `docs/RAYCAST_DOOM_HUD_PLAN.md`, **all 6 units closed**. Reopened/reversed
the corner-overlay decision `RAYCAST_HUD_PLAN.md` made for raycast_3 — a
DOOM-style bottom bar for a NEW sample, raycast_1–3 untouched.
- **`viewport_height` letterbox** on `enable_raycast_view` (default 0 = full
  height, backward-compat asserted): shrinks the 3D view into the top band and
  reserves a black band below for the bar. Desktop `1d207db`, HTML5 `dc90cc1`,
  Kivy `896a228`. **Kivy is y-UP so the reserved band is at the BOTTOM
  (`[0, h-view_h)`), horizon at `h - view_h/2`, walls clamp their bottom to
  `view_bottom` not 0** — the mirror image of desktop/HTML5; `_floor_buffer`/
  `_render_floor_plane` each take their own `view_h`.
- **`draw_doom_hud`** `25e94e9`: a MACRO action like draw_minimap —
  `build_doom_hud_commands()` emits rectangle/line/text/sprite/lives only, no
  new draw-queue type. Health bar + number, health-reactive **face** portrait,
  score, lives, objective counter. Face frame = `doom_face_frame()` even-bucket
  map (0=healthiest), pinned identical across targets. Kivy codegen emits a
  BOUNDED inline `dict(...)` append block (not the minimap's call-out — no loop).
- **Unit 4a `e3280e1`:** the `sprite` draw-queue command ignored `subimage` on
  HTML5 + Kivy (drew the whole spritesheet); fixed to crop the frame — needed
  for the face icon, generically useful. A test compiles the generated Kivy
  base_object.py to catch the `{{}}` brace-doubling.
- **`raycast_4` `62f04bf`** (+ ship `527d7bd`): single-room FPS built AROUND the
  bar. **obj_person is BOTH the camera AND the HUD drawer** so the key counter
  is its own instance var (`keys`) — draw_doom_hud's objective expression then
  resolves to `self.keys` identically on all 3 targets, sidestepping
  global/cross-instance expression resolution. New art: 4-frame face strip
  (spr_face), gold key (spr_key). Maze DELEGATES to gen_raycast_3_maze.
- **Two real bugs Unit 6 surfaced, both fixed with tests:** (1) the export
  config-BUILDERS (Kivy codegen + HTML5 `case 'enable_raycast_view'`) never SET
  `viewport_height` in the camera dict, though Units 2/3 made the RENDERERS read
  it — so exports ignored the letterbox entirely. (2) **The runtime fires only
  ONE side of a collision pair's handlers** — obj_person.collision_with_obj_key
  fired but obj_key.collision_with_obj_person didn't, so a key counted but never
  destroyed/scored. Fix: put all pickup logic (count + score + destroy other) on
  the ONE reliably-firing handler; the collectible is passive.
- Suite **2052 → 2090 passed, 0 failed**; smoke **17/17**.
- **Open, needs human eyes:** nobody has WATCHED a shrunk viewport or the bar
  render on any target. raycast_4 is the first raycast sample whose *view shape*
  changes — most worth eyeballing in a browser + on Android. (Same standing
  caveat as raycast_3/plateforme_3, still unaddressed.)

**2026-07-23 — Raycast moved into an EXTENSION (RAYCAST_EXTENSION_PLAN Stage B
complete).** The 2.5D raycast feature is now a self-contained folder extension
(`extensions/raycast_2_5d/`) instead of being woven through core — the plan's
worked teaching example of extending the IDE. Five commits, each behaviour-
preserving with proof and a full-suite + smoke gate:
- **B2 (`b30b15f`) — the renderer.** `_render_raycast_view` + `_cast_ray` +
  `_build_raycast_walls` + `_cast_floor_plane` + `_wall_shade` + the RAYCAST_*
  constants (~547 lines of GameRoom methods) → `renderer.py`. Mechanical extract
  (`self` → an explicit `room` param, class consts → module consts), proven
  pixel-for-pixel vs pre-move HEAD before deleting the core copy. `GameRoom.
  _render_room`'s built-in raycast branch is GONE; raycast rooms draw through the
  Stage-B1 `extension_hooks` seam. New guard: `tests/test_raycast_extension.py`.
- **B3 (`8ca55c9`, `74e418b`, `fa9219f`) — the actions + builders.** All four
  "3D View" actions (set_facing_angle, enable_raycast_view, draw_minimap,
  draw_doom_hud): **schemas** → `actions.py` (`PLUGIN_ACTIONS`), **handlers** →
  `handlers.py` (`PluginExecutor`), HUD **builders** (build_minimap_commands,
  build_doom_hud_commands, doom_face_frame + MINIMAP consts) → `hud.py`. Core's
  static `ACTION_TYPES` now has NO 3D-View entry and `action_executor.py` no
  raycast handler/builder — only pointer comments.
- **B4 — `facing_angle` stays in core** (a general instance property; the
  expression parser references it by name). The action that writes it moved; the
  attribute didn't.
- **Landmines worth carrying forward** (also in the plan doc):
  1. A plugin handler runs on a `PluginExecutor`, not the `ActionExecutor`, so it
     reaches the engine via `instance.action_executor.game_runner` /
     `._parse_value` (the audio_actions pattern). Tests that used to call
     `executor.execute_*_action` directly now `load_all_plugins(ex)` and dispatch
     through `ex.action_handlers[...]`.
  2. Moved action **schemas** only appear in `ACTION_TYPES` AFTER
     `load_all_plugins()` runs (the loader merges `PLUGIN_ACTIONS`). A bare test
     import that queries `get_action_type("enable_raycast_view")` returns None
     unless it loads plugins first — same class as the long-standing
     `'play_sound' in ACTION_TYPES` gotcha.
  3. `load_all_plugins` re-registers room renderers on EVERY call (idempotent) —
     the hook registry is process-global state a test can clear.
  4. The loader imports a folder extension under a SYNTHETIC package name
     (`pygm_extension_<folder>`), so its submodules are DIFFERENT objects from
     `extensions.raycast_2_5d.*` imported the normal way. Harmless (no module-
     level mutable state), but a render-path spy must patch the LOADED copy — see
     `_loaded_renderer()` in `tests/test_raycast_viewport.py`.
- **B3b (done, same day) — the STATE moved too.** All per-room raycast state
  (the `camera` config + the derived wall-edge caches) now lives under
  `room.extension_state["raycast"]`, reached via `extensions/raycast_2_5d/
  state.py`'s `raycast_state(room)` (get-or-create) / `peek_camera(room)` (non-
  creating — the render hook runs on EVERY room and must not stamp raycast state
  onto non-raycast ones). `GameRoom.__init__` dropped all six raycast attributes;
  core carries **nothing** raycast-specific. The Kivy/HTML5 ports keep their own
  `self._raycast_*` scene attrs (unaffected — only desktop storage changed), so
  the parity test feeds each side its own way. Test sweep was broad (~50 sites:
  `room.raycast_camera` → `raycast_state(room)["camera"]`, `room._raycast_v_walls`
  → `["v_walls"]`, etc.); done with word-boundary regex so `scene._raycast_*` and
  `current_room` receivers weren't mangled.
- **Still open — just Stage C (optional):** move the HTML5/Kivy export renderers
  into the extension (build-system plumbing, low teaching value); the exports
  work as-is because they key off action names, not this code.
- Suite **2090 → 2147 passed, 0 failed** across the six commits; smoke **17/17**
  (all four raycast samples verified rendering *through the loaded extension*).

**2026-07-23 — Raycast EXTENSION Stage C: the EXPORT engines are now
extension-agnostic too (plan COMPLETE).** The HTML5 (`engine.js`) and Kivy
(`kivy_exporter.py` + `code_generator.py`) engines had NO extension mechanism —
so Stage C first BUILT a generic one on each, then moved the raycast port onto
it. Nine commits, each behaviour-preserving with a full-suite + smoke gate. End
state: `engine.js`, `kivy_exporter.py`, `code_generator.py` name **no** raycast
code; the ports live in `extensions/raycast_2_5d/export_html5.js` +
`export_kivy.py`, injected at export time.
- **HTML5 (`d66fdea` C1a, `4633bda` C1b, `994bb21` C1c).** engine.js gained a
  room-renderer registry (`renderExtensionRoom`, called first in `GameRoom.
  render`), an action registry (`registerExtensionAction`, consulted in
  `executeAction`'s `default`), and a `// __PYGM_EXTENSION_JS__` marker the
  `HTML5Exporter` fills from each enabled extension's `export_html5.js`. Then the
  RAYCAST_* consts + 5 render methods moved out as `Object.assign(GameRoom.
  prototype, {…})` (method sigs verbatim so parity regexes match), and the 4
  action `case`s became `registerExtensionAction(…)`. **Found + fixed a
  pre-existing browser bug:** `draw_doom_hud` read a bare `ctx` undefined in
  `executeAction` → now `game.canvas`.
- **Kivy (`1b47bb8` C2a, `d1ff9da` C2b, `4d518ed` C2c-1, `6a03c54` C2c-2).**
  Harder: each room is its OWN scene class in a `.format()` template. Added
  post-`.format()` injection markers (`__PYGM_EXTENSION_SCENE_CODE__`,
  `__PYGM_EXTENSION_BASE_CODE__`) so injected Python keeps single `{ }` (no
  brace-doubling), plus an `ACTION_CODEGEN` codegen hook in `code_generator`'s
  DEFAULT branch. Moved: the 565-line renderer → `export_kivy.py` `SCENE_CODE`
  (braces un-doubled `{{`→`{`), the `_draw_minimap` base method → `BASE_OBJECT_CODE`,
  the 4 action codegens → `ACTION_CODEGEN`. `__init__` state + dispatch became
  generic hooks (`_init_extensions` / `_render_extension_overlay`, template no-op
  defaults the injected `SCENE_CODE` overrides — LAST def wins, verified by method
  resolution).
- **Landmines worth carrying forward:**
  1. **No `node` in CI** for JS, and Kivy can't execute at all — so JS surgery
     was verified by **brace-balance counting** + real-export string checks, and
     Kivy by the **stub harness** (`test_kivy_raycast.py` execs the generated
     `_cast_ray`/`_render_raycast`) + generated-file compile. Un-doubling braces
     is only safe after proving the block has ZERO `.format()` fields (a script
     checks: strip `{{`/`}}`, assert no lone `{name}` remains).
  2. **Behaviour-identical codegen** was proven by capturing each action's
     generated string BEFORE the move and asserting byte-equality after through
     the hook — the strongest check available without executing Kivy.
  3. Tests read the **shipped** source (engine.js + export_html5.js as combined
     `ENGINE`; kivy_exporter + export_kivy as `KIVY`/`KG`), with the CORE files
     kept separable for the structural "which file owns this seam" assertions.
  4. `tests/test_export_raycast_ownership.py` is the completeness guard — it trips
     if raycast code ever re-inlines into an export engine.
- **C3 (`test_export_raycast_ownership.py` + README/plan/CLAUDE docs).** Suite
  **2147 → 2160 passed, 0 failed** across the nine commits; smoke **17/17**.
  `docs/RAYCAST_EXTENSION_PLAN.md` records the full staging; the whole A→B→C arc
  is the plan's worked teaching example — a folder that adds a new way to draw a
  room AND export it to web + Android.
- **Still needs human eyes** (unchanged standing caveat): nobody has WATCHED the
  exported raycast games render in a real browser or on Android after this move.
  Structure, codegen, parity numbers and generated-file compiles are all verified;
  the visual playtest of an actual export isn't.

**2026-07-29 — Full wiki accuracy + translation review across all 9 languages,
published to the live GitHub wiki.** A sweep of `wiki/` (en, fr, de, uk, ru, it,
es, pt, sl) for accuracy AND correct diacritics, ~52 `docs(wiki)` commits, all on
`main`, then published. 216 `wiki/*.md` pages total.
- **The localized action reference is GENERATED, not hand-maintained — don't edit
  `wiki/Full-Action-Reference*.md` by hand.** `tools/gen_action_reference.py`
  reads the live `ACTION_TYPES` (after `load_all_plugins()`, so it includes plugin
  + extension actions — 109 actions / 207 param notes) and merges per-language
  tables from `tools/action_ref_i18n.py` (`LANGS` dict: 8 translated langs keyed
  `fr/de/uk/ru/it/es/pt/sl`; `en` is pass-through). Run:
  `PYTHONUTF8=1 py -3.12 tools/gen_action_reference.py fr de uk ru it es pt sl`
  (bare = `en`; `PYTHONUTF8=1` is REQUIRED on the Windows console for emoji/Cyrillic
  or it dies on cp1252). Emits English fallback for any missing string + a
  missing-string report, and explicit `<a id="…">` anchors before each category
  header so `#3d-view`-style deep links survive translated headings. To fix a
  localized action string, edit the `ACTIONS_XX`/`NOTES_XX` table in
  `action_ref_i18n.py` and regenerate — never touch the output.
  **`.ts` files are useless for this** — all action strings are `type="vanished"`
  (repo runs `lrelease` only, never `lupdate`).
- **Diacritic-stripping bug fixed across every accented language.** Older
  translated pages had been saved with accents stripped (é→e, č→c, ã→a…) —
  unacceptable for this French/Latin/Slovenian educational content. Restored fr/de
  earlier, then it/es/pt/sl this pass. Strategy: hand-rewrite where a verb/word
  is ambiguous without the accent (Italian `e`/`é`, Portuguese), word-boundary
  regex for unambiguous cases (Spanish, Slovenian) — **always protect code
  identifiers** (`collision`, `--version`) via a placeholder swap before running a
  broad accent regex (a `-sión` rule once mangled `--version`→`--versión` inside a
  code block). Keep accented section headers in sync with ToC anchors: **GitHub's
  auto-slug KEEPS accented chars** (`## Časovni Dogodki` → `#časovni-dogodki`), so
  DON'T add an ASCII `<a id>` for an accented header — let the auto-slug match an
  accented ToC link.
- **New/updated pages:** added `3D-View` + `Extensions` pages (all langs); Home
  accuracy (109 actions not "40+", macOS export, 2.5D/3D + Extensions rows, honest
  preset counts, fixed broken internal links); Event-Reference +3 events
  (keyboard_no_key, draw_gui, animation_end); Intermediate-Preset
  `move_towards`→`move_towards_point`; export guides rewritten for accuracy (real
  menu paths, macOS `.app`, `.zip` project export; dropped fabricated
  py2app/AppImage/WebGL/Windows-cross-compile claims).
- **Publishing mechanics — `scripts/sync_wiki.sh {check|pull|push}`.** The live
  wiki is a SEPARATE repo (`Gabe1290/pythongm.wiki.git`, branch **`master`**).
  `push` clones it, `cp wiki/*.md` in, commits (inheriting `user.name/email` from
  the main repo), pushes. **It is additive/overwrite ONLY — copies `*.md`, never
  deletes or renames.** So a page renamed/obsoleted in `wiki/` leaves its stale
  copy live; reconcile those by hand. It also won't carry non-`.md` files (see the
  `.gitattributes` note below). Publishing is outward-facing — get explicit
  approval first.
- **Line-ending landmine (cost a long detour — READ THIS before touching wiki
  line endings).** `sync_wiki.sh check` does a byte-level `diff -rq`, so on a
  Windows box it perpetually reported "DRIFT" that was **pure CRLF-vs-LF, content
  byte-identical**. Fix: added `*.md text eol=lf` to `.gitattributes` in the main
  repo (`09a6ceb`) AND pushed a matching `.gitattributes` into the live wiki repo
  (its blobs were already LF; without the attribute a Windows checkout renders
  CRLF and always "drifts"). Both stores keep LF blobs; the attribute just fixes
  Windows checkout rendering. **The measurement gotcha that wasted the time: in the
  Bash tool, `grep -c $'\r'` is BROKEN** (the tool strips CR from the command
  string, so `$'\r'` collapses to an empty pattern that matches every line →
  false "95 CR" on LF files), and **Windows `py` can't read git-bash `/tmp/…`
  paths** (a Python byte-compare silently `os.path.exists`-skipped every cloned
  file and reported "0 differences" — comparing nothing). Trustworthy CR checks:
  git-bash-native `cmp` / `wc -c` / `diff <(tr -d '\r' a) <(tr -d '\r' b)`, or a
  Python one-liner reading the file with a **Windows** path.
- **Session-notes consolidation (`6b14f7f`).** The two uncommitted session-note
  transcripts were consecutive halves of the raycast-extension arc (884fd424 ended
  at Stage B2's "Want me to continue?"; 6753ac1a opened with "Continue with B2");
  merged 6753ac1a into `2026-07-03-884fd424.md` under a divider, deleted the
  standalone file, and added a `<!-- curated -->` marker so the auto-extractor
  won't overwrite the merge.
- **Still needs human eyes:** nobody has viewed the published pages rendered on
  github.com — worth spot-checking that accents render (not mojibake), the
  language-switcher banners resolve (no 404s), and accented-header ToC anchors +
  the `Full-Action-Reference#3d-view` deep links land correctly.

**2026-08-08 — pt Tutorials curriculum complete; Section H (pt/ja/zh UI
translation) underway; found + fixed a real dead-translation-context bug.**
Continuation of the `docs/I18N_CLEANUP_2026-08-06.md` queue across several
`/loop`-style "proceed" turns.
- **`Tutorials/pt/` built from scratch, all 9 lessons (Section L, Section 2).**
  Same workflow as the six other languages' `09_catch_the_coins` additions:
  read the CURRENT English lesson from the top-level `Tutorials/index.json` +
  actual files (several lessons' real page counts differed from what stale
  registry guesses assumed — e.g. `06_maze`/`07_platformer`/`08_lunar_lander`
  are 4 pages each, not 7/8/8), translate prose, keep Blockly block-LABEL
  mockups in English (pt has zero `BLOCK_MESSAGES`/`KEY_NAMES` coverage in
  `blockly_i18n.js`), translate quoted in-game block-TEXT content (e.g.
  "Você Venceu!"), keep asset paths pointing at the English folder. Verified
  folder-for-folder, page-count-for-page-count parity against
  `Tutorials/index.json` by script (zero mismatches) before the final commit.
  Final in-IDE verification (open the Tutorial panel with pt selected) is
  still gated on Section H, since pt isn't in the language menu yet.
- **Section H (pt UI translation) started — 438/1371 active messages done
  (51 of 65 contexts) as of this note, all pushed one context-batch per
  commit.** Source-string list decision: `pygm2_de.ts` (**monolithic**, 1371
  active messages / 65 contexts), NOT the split `pygm2_de_*.ts` set — the
  split set turned out to be a *narrower* subset of the same maintained
  content (1007 active messages), not a staler one (spot-checked: the
  raycast_2/3/4 `WelcomeTab` entries exist in both, added the same day per
  git log). `pygm2_pt.ts` is built **monolithic** to dodge
  `compile_translations.py`'s split-set bootstrap gate (`should_compile` only
  compiles `pygm2_<lang>_<group>.ts` once `pygm2_<lang>_core.qm` already
  exists — a chicken-and-egg problem for a brand-new split language). A
  session-local generator script reads a named context's active (has
  `<location>`, i.e. not `type="vanished"`) messages out of `pygm2_de.ts` and
  emits the same `<context>` block into `pygm2_pt.ts` with supplied
  Portuguese translations — mechanical XML generation to avoid hand-format
  errors across hundreds of entries. Per-batch verification that held for
  every commit: XML well-formedness, `scripts/compile_translations.py`
  compiles cleanly, a live `QTranslator` resolves sampled strings (incl.
  leading/trailing-space and `{0}`-placeholder cases — the same
  leading-space landmine as the `TRANSLATION_CATALOG_CORRUPTION_2026-08-08`
  fix), full suite green. Registry (`docs/I18N_CLEANUP_2026-08-06.md`,
  Section H) has a full per-context checklist with commit hashes — that's
  the resume state, not this note.
- **Real bug found and fixed: the "self.ide" translation context never
  applied at runtime, in EVERY shipped language.** While translating pt,
  noticed a context literally named `self.ide` in `pygm2_de.ts`. Root cause:
  `self.ide.tr(...)` calls in `core/ide_exporters.py` (`self.ide` is a
  `PyGameMakerIDE` instance, set via `self.ide = ide_window` in
  `core/ide_window.py`) resolve their Qt translation CONTEXT from the
  runtime class name (`"PyGameMakerIDE"`), not the `"self.ide"` call-site
  text — confirmed empirically with a live `QTranslator` + a `QMainWindow`
  subclass literally named `PyGameMakerIDE`: `self.tr("No Project")` fell
  back to English even with a `"self.ide"`-context translation loaded, and
  `QCoreApplication.translate("self.ide", ...)` was simply never consulted
  by the real call path. Of 24 such messages per language, 6 happened to
  already work (duplicated, correctly, under the real `PyGameMakerIDE`
  context via `ide_window.py`'s own `self.tr()` calls) — **the other 18
  were genuinely broken**, real human-translated text sitting in every
  language's `.ts` that could never reach the running app. Fixed for all 7
  already-shipped languages (commit `cfdb541`): moved the 18 into the real
  `PyGameMakerIDE` context of whichever file is actually shipped —
  `pygm2_<lang>_core.ts` for de/it/ru/sl/uk (split-shipping; `PyGameMakerIDE`
  already lives in `_core` for those), `pygm2_<lang>.ts` in place for es/fr
  (monolithic-shipping) — reusing each language's own already-correct
  translation text and real `core/ide_exporters.py` locations, then deleted
  the now-redundant `self.ide` context from the fixed file. Did **not**
  create a `self.ide` context for pt (would've been dead on arrival) —
  those 18 strings will fold into pt's own `PyGameMakerIDE` batch (287
  messages, not yet started) when that context is tackled. Regression
  coverage: `tests/test_self_ide_context_fix.py` (4 tests, hand-rolled
  offscreen `QApplication` per this repo's audit-test convention — no
  `qapp` fixture needed). Suite 2200→2204 passed, 0 failed.
- **Session-limit discipline held throughout:** every translation batch
  (typically 1-10 contexts / 10-80 strings) is its own commit+push, followed
  by a small separate registry-checkbox commit+push — so a mid-session
  usage-limit stop loses nothing and the next session resumes straight from
  `docs/I18N_CLEANUP_2026-08-06.md`'s checkboxes.
- **Second dead-translation bug found the same way, same session,
  different root cause: `self.tr(f"...")` f-strings.** While
  translating `ThymioPlaygroundWindow` (commit `19797f9`), found 7
  messages in `widgets/thymio_playground.py` written as
  `self.tr(f"Zoom: {int(self.zoom_level * 100)}%")` — an f-string is
  fully interpolated BEFORE reaching `tr()`, so Qt's `translate()` only
  ever saw the already-substituted runtime string (e.g. `"Zoom: 150%"`),
  never the literal template text every language's `.ts` had a real,
  complete human translation for. Same FAILURE MODE as `self.ide`
  (translated text that can never reach the running app), different
  CAUSE (broken source code, not a wrong context name) — worth
  remembering as its own pattern to grep for (`self\.tr\(f"` or
  `self\.tr\(f'`) if auditing other files for this class of bug; a
  repo-wide sweep for the same pattern was **not** done this session,
  scoped to just this one file. One extra wrinkle made this worse than
  `self.ide` for 5 of the 7 shipped languages: the split
  `pygm2_<lang>_misc.ts` files ACTUALLY SHIPPED for de/it/ru/sl/uk had
  these entries marked `type="vanished"` with no `<location>` —
  `lrelease` drops `type="vanished"` from the compiled `.qm` outright,
  so they were dead a SECOND, independent way there (confirmed
  empirically: a translation that clearly differs from its source
  still resolved to the untranslated English pre-fix). Fixed: converted
  all 8 call sites to `self.tr("Zoom: {0}%").format(...)` placeholder
  style, wrapped the two interpolated English state words
  (`"on"/"off"/"paused"/"running"`, never previously localized
  anywhere) in their own `self.tr()` calls, and re-filed every
  already-shipped language's real translation under the corrected
  source text (un-vanishing + adding real `<location>` tags where
  needed) rather than discarding good translation work. `pygm2_de.ts`
  (monolithic — this repo's documented Section H source-string
  reference) was synced to match. Regression:
  `tests/test_thymio_playground_fstring_tr_fix.py` (3 tests). Suite
  2204→2207 passed, 0 failed. pt's own `ThymioPlaygroundWindow`
  translation (75 messages, using the now-fixed source) landed in the
  same commit — 1061/1375 active pt messages done (63 of 65 contexts).
- **pt UI translation (Section H) finished the same session.** Closed
  the remaining `PyGameMakerIDE` context (287 messages — the main
  window menu bar/toolbar/status bar, by far the largest single
  context) in 5 batches, translated incrementally via a new
  `add_partial_context()` generator helper (appends into the same
  `<context>` block across runs — the ordinary `add_contexts()` helper
  required the whole context up front, unworkable at this size).
  Content: File/Edit/Assets/Build/Tools/Help menus + mnemonic
  accelerators, auto-save toggles, object/room/GameMaker-.gmk/Open-
  Roberta-XML import flows, project create/save/load, Test/Debug Game,
  the full Export Game dialog (every platform's availability string),
  the About dialog (features/tech-stack/license HTML blocks, verified
  the markup and the GitHub link/LICENSE code identifiers survive
  translation intact), Aseba (Thymio) export, and the 5 Thymio editor
  guard dialogs. Finished by folding `self.ide`'s 18 real-but-orphaned
  `ide_exporters.py` strings into the now-complete `PyGameMakerIDE`
  context (commit `c461528`) — the fix from the `self.ide` finding
  above. **Result: pygm2_pt.ts translates all 1369 real distinct UI
  strings in the current codebase (61 real contexts; 65 in the
  reference catalog minus 3 zero-active minus the dead `self.ide`
  context name itself).** Deleted the now-superseded
  `translations/pygamemaker_pt.ts` stub (289 entries, zero real
  translations, confirmed unreferenced). `pt` confirmed in
  `LanguageManager._discover_languages()`; every batch this session
  additionally spot-checked its own strings via a live `QTranslator`.
  **Not done: a human has not opened the running IDE with pt selected
  and eyeballed it** — every string is programmatically verified to
  resolve, but nobody has looked at the actual rendered UI. ja and zh
  are unstarted, same-shaped tiers — `docs/I18N_CLEANUP_2026-08-06.md`
  Section H is the resume state, with pt's full commit history as the
  worked example to follow (source-string-list decision, generator-
  script pattern, per-batch verification discipline, and the two real
  bugs — `self.ide` and the `self.tr(f"...")` f-strings — that were
  found and fixed along the way rather than silently replicated).

**2026-08-09 — ja UI translation (Section H) also finished, following
the plan exactly as written.** Picked up `docs/JA_ZH_I18N_PLAN.md` in a
fresh session and worked the full 61-context/1369-message ja tier to
completion across ~20 commits, using the committed `scripts/
gen_translation_ts.py` tool with `pygm2_pt.ts` as the source-string
reference (per the plan's own reasoning — pt is the corrected, de-
duplicated end state after the `self.ide` and f-string bug fixes, so
starting from it means ja never had to re-discover either bug).
**Result: `pygm2_ja.ts` translates all 1369 real distinct UI strings —
61 contexts, EXACTLY matching pt's final shape** (same context count,
same message count), which is itself a useful cross-check that the
reference-file approach generalizes correctly to a second language.
- **One new landmine, unique to ja, worth carrying into zh:** Qt/
  Windows menu mnemonics (`&File`) don't have a natural "letter
  position" once translated into a language with no Latin alphabet.
  Followed the standard Japanese Qt/Windows localization convention
  instead of embedding `&` in the translated word: keep the ORIGINAL
  English mnemonic letter in parentheses at the end of the translated
  label — `"&File"` → `"ファイル(&F)"`, `"&Edit"` → `"編集(&E)"`. This
  only came up in the large `PyGameMakerIDE` menu-bar context; none of
  the other 60 contexts have real menu mnemonics. zh likely needs the
  same convention (it's standard for CJK-localized Qt/Windows apps
  generally, not ja-specific) — check before assuming otherwise.
- The snake_case `ConditionalActionEditor` combo-box values
  (`instance_count` etc.) were translated to natural short Japanese
  labels (インスタンス数, 変数比較, ...) rather than literal snake_case
  — underscore-joining isn't idiomatic in Japanese UI text, unlike the
  Romance languages which mostly kept the joined-word style. Judgment
  call, not a hard rule; zh may want its own natural phrasing too
  rather than copying ja's exact choices.
- Every other pt-established landmine (leading/trailing-space sources,
  literal tab characters in the 5 Sprite Editor shortcut strings,
  `&quot;`/`&apos;`-escaped quotes, Qt `%1` placeholders, HTML markup
  preservation in the About dialog) reproduced identically — the
  `TranslationBuilder` tool and per-batch verification discipline
  (XML validity, `lrelease` compile, live `QTranslator` resolution,
  full suite green) caught all of them the same way pt's build did,
  with zero new process gaps.
- Deleted the now-superseded `translations/pygamemaker_ja.ts` stub (289
  entries, all `type="unfinished"`) once `pygm2_ja.ts` was complete —
  same treatment as `pygamemaker_pt.ts` earlier. `ja` (日本語 🇯🇵)
  confirmed in `LanguageManager._discover_languages()`. Full suite held
  at 2207 passed / 0 failed throughout (no application code changed
  this arc — pure translation-file + one doc/tooling commit at the
  start).
- **Two of three Section H languages (pt, ja) are now fully done.**
  Only zh remains — same plan doc, same tool, same `pygm2_pt.ts`
  reference, budget it the same as ja (NOT as cheap as pt, since
  Chinese doesn't get Romance-language pattern-matching either — the
  plan doc's original effort-expectation note already said this).
  `docs/I18N_CLEANUP_2026-08-06.md` Section H is the resume state.

**2026-08-09 — zh UI translation (Section H) finished; all three
languages (pt/ja/zh) now complete — Section H is CLOSED.** Same session
as the ja completion above (continued across several "proceed" check-ins
at rising usage percentages), worked the full 61-context/1369-message zh
tier to completion across ~11 commits using `scripts/
gen_translation_ts.py` with `pygm2_pt.ts` as source. **Result:
`pygm2_zh.ts` translates all 1369 real distinct UI strings — 61
contexts, EXACTLY matching pt's and ja's final shape** — a third
independent confirmation the reference-file approach generalizes.
- Followed ja's predicted CJK menu-mnemonic convention for the large
  `PyGameMakerIDE` context — original English letter kept in parentheses
  at the end (`"&File"` → `"文件(&F)"`), not embedded in the translated
  word.
- **New landmine, not hit by pt or ja, worth carrying into any future
  language:** `TranslationBuilder.add_contexts`/`add_partial_context`
  XML-escapes the translation VALUE for you (`xml.sax.saxutils.escape`,
  per the module's own docstring) — a translated value must use real
  unescaped characters (`>`, `<`, `&`), never the SOURCE's already-
  escaped `&gt;`/`&amp;&amp;`/`&lt;` form copied over by habit. Doing so
  double-escapes the output (`&amp;gt;`), which is syntactically valid
  XML and passes both `xml.dom.minidom` validation and `lrelease`
  compilation silently — the resulting `.qm` just displays literal
  `&gt;` text to the user instead of resolving to `>`. Caught once (in
  `ConditionalActionEditor`'s GML-expression-example string) only by a
  live `QTranslator` spot-check comparing actual output against the
  expected real character; fixed same session (commit `fb731c4`). Only
  the SOURCE dict *keys* need the escaped form (matched verbatim against
  existing `<source>` text) — this rule applies to translation *values*
  only.
- Every pt/ja-established landmine (entity-escaped `&apos;`/`&quot;`
  sources, `{0}`-style placeholders, literal tab characters, exact emoji
  codepoint matching via `\U000XXXXX` escapes verified against the
  source file before use, HTML markup preservation in the About/License
  dialog text) reproduced correctly with zero new process gaps beyond
  the one above.
- Deleted the now-superseded `translations/pygamemaker_zh.ts` stub (289
  entries, all `type="unfinished"`) — same treatment as the pt/ja stubs.
  `zh` (中文 🇨🇳) confirmed in `LanguageManager._discover_languages()`.
  Full suite held at 2207 passed / 0 failed throughout (one isolated
  flaky/timing-sensitive re-run of
  `test_raycast_view.py::TestFloorCasting::test_full_textured_pipeline_under_budget`,
  confirmed pre-existing and unrelated — passed clean in isolation).
- **Section H (`docs/I18N_CLEANUP_2026-08-06.md`) is now fully closed** —
  pt/ja/zh are all 1369/1369 (61/61 contexts). Only Section L (in-app
  Tutorials curriculum, its own deferred plan doc) remains open in that
  registry. **Not done for any of the three languages: a human opening
  the running IDE with pt/ja/zh selected and eyeballing the rendered
  UI** — every string is programmatically verified to resolve via a
  live `QTranslator`, but nobody has looked at the actual widgets.

**2026-08-09 — Section L (in-app Tutorials) closed; the entire
`docs/I18N_CLEANUP_2026-08-06.md` registry is now COMPLETE.** New
session, picked up the one remaining checkbox: the plan called for
opening the Tutorial panel in a running IDE with pt (and, by extension,
the six lesson-9 languages) selected and confirming every lesson
renders — impossible in this headless environment. Closed it
programmatically instead: `tests/test_tutorial_panel_i18n_verification.py`
(commit `33e4a0e`) drives the real `TutorialPanel` widget through the
exact code path a click-through exercises — `set_tutorials_path` →
`load_tutorial_list` → `open_tutorial_by_data` → `load_current_page` for
every page of every lesson — across every language with a
`Tutorials/<lang>/` folder (de/es/fr/it/pt/ru/sl/uk), asserting the
widget never falls into one of its own error/placeholder branches
("Tutorial not found", "No content", "Error loading page") and that
every page renders substantial content (>100 chars), plus a bonus test
confirming ja/zh (no dedicated folder yet — outside this plan's
original scope) fall back cleanly to the English root. Same judgment
call as Section H's live-`QTranslator` proxy for a GUI check: the
strongest automatable evidence available, not a literal substitute for
eyeballing pixels, and treated as closing the item.
- **Real discovery, not a bug:** the app's actual `DEFAULT_EDITION`
  ("beginner", `config/editions.py`) only surfaces tutorials 1-4 — a
  first draft of this test asserted the tutorial list always has all 9
  lessons and failed for every non-fr/de/it language that doesn't get a
  base-index-fallback rescue, because the beginner edition's
  `tutorial_folders` whitelist genuinely hides 5-9. Fixed by having the
  test fixture force `Config.set("edition", "development")`
  (`tutorial_folders=None`, i.e. show all) — this is a verification
  scoping fix, not an app fix; the beginner-edition gating is intended
  behavior (`filter_tutorials_for_edition`'s own docstring/tests already
  cover it).
- 25 new tests, all passing; full suite 2207 → 2232, 0 failed.
- **Registry status: Sections G/H/I/J/K/L are all now checked off —
  `docs/I18N_CLEANUP_2026-08-06.md` is fully complete.** Anything found
  after this point (a real GUI pass surfacing an actual rendering bug,
  a new language, ja/zh eventually getting their own
  `Tutorials/<lang>/` folders) is new work, not a resumption of this
  queue.

**2026-08-09 — Extension-compat design brief integrated from mobile;
1.1.2 released; `docs/DEFERRED_ITEMS_PLAN.md` Tier 3 fully worked
through.** New session, separate arc from the i18n work above. Four
phases:
1. **Integrated a mobile design session's brief for a 2.0 extension
   manifest system** (Thymio/future-3D compatibility guarantees) into
   `docs/extension_compat_2_0/PLAN.md`, fixing the mobile export's
   mojibake throughout (including French comment text that hit the
   exact double-encoding bug this doc's own "accents matter" rule
   warns about) and re-verifying its prototype's three claimed
   properties against the real bundled `examples/plateforme_3/
   project.json` rather than just trusting the phone session's own
   copy. Logged as a dated `docs/SESSION_NOTES.md` entry. Also cleaned
   a stale `TODO.md` entry ("migrate ja/pt/zh off the legacy
   translation set") that had already been fixed by the i18n arc above.
2. **Tier 0 (`docs/DEFERRED_ITEMS_PLAN.md`): a project-file format-
   version guard, shipped as v1.1.2** — `core/project_format.py`'s
   `check_project_format()`, called from `ProjectManager.load_project()`
   immediately after parsing, refuses (never crashes, never silently
   resaves over) a project newer than this build understands, with a
   specific `_show_load_failure_message` dialog rather than a generic
   one. `tests/test_project_format_guard.py` (13 tests) includes a
   byte-for-byte on-disk-unchanged assertion after a refused load.
3. **Tier 3, all four items closed** (done or scoped):
   - **Item 13 (2.0 extension system feature work) — done, much smaller
     than drafted.** Investigating before coding (this repo's standing
     discipline) found `events/plugin_loader.py` already implemented
     most of it — `requires_extensions`, auto-derived and saved every
     save, plus disabled/not-installed detection already wired to a
     warning dialog. Found and fixed a real, confirmed bug in the
     existing system: `ProjectManager._prepare_project_data_for_save`
     recomputed `requires_extensions` from scratch every save via
     `required_extensions_for_project()`, which can only name an
     extension whose manifest is present **on disk** — so an editor
     without a given extension installed silently wiped the dependency
     record on resave, even though the actual unrecognized actions
     survived untouched. Fixed by unioning the recomputation with any
     existing entry the current editor can't verify is stale. Also
     gave unrecognized action tree items a real visual state (amber,
     the owning extension named via new `plugin_loader.
     extension_for_action()`) and a real double-click message instead
     of a silent no-op (`editors/object_editor/object_events_panel.py`).
     Dropped a misleading "enable the extensions in your config" hint —
     investigation found no such config UI exists anywhere in the app
     (`set_extension_enabled()` is defined but never called from any UI
     code).
   - **Item 9 (Kivy `execute_code` environment parity) — score/lives/
     health half done, "locals copied back" half deliberately deferred
     as its own follow-up.** `execute_code` previously had no `game`
     name bound at all (`NameError` on any `game.*` reference) and no
     error wrapping. Fixed by reusing `execute_script`'s existing
     `_script_game()` helper for `execute_code` too, extended with a
     real `_ScriptGameProxy` class matching desktop's actual semantics
     exactly (a raw `game.lives = X` on desktop does **not** trigger a
     caption update or `no_more_lives` crossing check either — only the
     `set_lives`/`set_health` ACTIONS do that; the proxy intentionally
     doesn't add behavior desktop doesn't have). Caught a real bug via
     this repo's own stub-Kivy execution tests, not just codegen-string/
     compile checks: `_script_game()` referenced `_ScriptGameProxy`
     without importing it from `main` (where the class actually lives,
     per this exporter's established `from main import <name>` lazy-
     import pattern for `base_object.py` → `main.py` references) — would
     have been a `NameError` on every `execute_code`/`execute_script`
     call at runtime. Fixing it required updating 6 pre-existing test
     files' stub `main` modules (`test_kivy_draw_queue_mouse_export.py`,
     `test_kivy_match3_2_sound_sprite_export.py`,
     `test_draw_queue_background_health_bar.py`, `test_kivy_raycast.py`,
     `test_kivy_views.py`, `test_views_export_parity.py`) to also stub
     `_ScriptGameProxy`, since `execute_code` now unconditionally needs
     it. HTML5's matching `game: None` gap was investigated (its
     architecture — real Pyodide `exec()`, locals already copied back —
     is much closer to desktop's, likely a smaller fix) but left
     untouched: fixing it needs a JS refactor of `set_score`/
     `set_lives`/`set_health`'s crossing-detection logic to be shared
     between the action-codegen switch and a new patch-application path,
     and this repo has no way to execute JS in CI to verify a refactor
     like that.
   - **Item 10 (Asset Manager) — Tier 1 (usage tracking) done, Tiers
     2-4 scoped.** `docs/ASSET_MANAGER_PLAN.md` breaks the TODO's four
     bundled features into tiers after investigating what already
     existed (single-asset delete had **zero** usage-impact warning —
     the only auto-cleared reference was sprite→object). New
     `utils/asset_usage.py`'s `find_asset_usages`/`find_unused_assets`
     systematically walk every typed action parameter (using
     `ActionParameter.param_type` metadata rather than a hand-
     maintained action list), collision targets, room instances/
     backgrounds/tiles, and object sprite/parent fields; wired into the
     existing delete confirmation so deleting something still
     referenced elsewhere is no longer a silent surprise. **Caught a
     real correctness bug during development, not just at review:**
     `play_sound` and other plugin actions (`plugins/audio_actions.py`)
     are invisible to `get_action_type()` until `load_all_plugins()`
     runs — the exact landmine this doc already documents elsewhere —
     so without calling it internally, a project's actively-used sounds
     showed up as "unused." Fixed by calling `load_all_plugins()`
     inside the module rather than pushing that requirement onto every
     caller; verified against real sample data
     (`examples/plateforme_3`), not just a hand-built test case.
   - **Item 11 (Clean Project) — scoped, not implemented.**
     `docs/CLEAN_PROJECT_PLAN.md`. Investigation shrank the real scope:
     rollback-snapshot cleanup already happens automatically
     (`_sweep_orphan_snapshots`, every load), and the `__pycache__`/
     `.pyc` workaround in `TODO.md` describes cleaning this dev repo,
     not a saved game project (which never has importable `.py` files
     under it — project code lives as strings inside `project.json`).
     Real remaining scope (a `.tmp`-orphan sweep, an orphaned-physical-
     asset-file scan distinct from Tier 1's unused-*entry* detection,
     and deletion UI for both) was deliberately **not** implemented,
     including the safe read-only detection halves — the valuable parts
     are destructive operations against a user's real project files
     with no undo story yet, a question shared with Asset Manager
     Tier 3 worth resolving once rather than piecemeal.
4. **Cut the actual `v1.1.2` release** (tag + GitHub Release, not just
   the version-bump commit) once explicitly asked to — this is
   deliberately treated as a separate, more consequential step from
   committing/pushing code, per this doc's own risk-tiering; the
   CHANGELOG's `[1.1.2]` entry was completed to cover everything that
   actually shipped under that version (Tier 0 + item 13 + item 9, not
   just the first thing written when the entry was drafted) before
   tagging, so the release notes are accurate.
- Every unit of work this session was its own commit, pushed
  immediately (10 feature/fix + doc commits total) — full suite held
  at 2207 → 2286 passed, 0 failed throughout. `docs/DEFERRED_ITEMS_PLAN.md`
  Tier 3 is now fully worked through: every item is either done or has
  a written, ready-to-resume scoping doc. The two genuinely open
  threads for a future session are the Asset Manager Tier 3 / Clean
  Project bulk-delete-undo design question (shared between both plans)
  and HTML5's `execute_code` `game` binding.

**2026-08-09 — The bulk-delete-undo design question settled: a
soft-delete Trash, not `QUndoCommand` undo/redo.** New session, picked
up the one explicitly-flagged open thread from the note above. Real
investigation before deciding (this repo's standing discipline):
checked what undo infrastructure already exists — `editors/
room_undo_commands.py`, `extensions/thymio/editor/
playground_undo_commands.py`, the sprite editor — and found it's all
real Qt `QUndoStack`/`QUndoCommand`, but scoped entirely to live,
in-memory canvas edits with zero file I/O (moving a room instance,
say). That's architecturally the wrong tool for "undo a file deletion":
an in-memory undo stack is cleared on project switch or app restart,
exactly when "I didn't mean to delete that" tends to get noticed, and
asset deletion touches a `project.json` entry, a physical file, a
thumbnail, a side file, and cross-references cleared in *other*
assets — not one live object.
- **Decision: soft-delete Trash instead.** `utils/asset_trash.py`
  (pure file/manifest logic, no Qt) moves a deleted asset's files into
  `<project>/.trash/` and records a manifest entry rather than
  unlinking anything — `trash_asset`/`list_trash`/`restore_asset`/
  `empty_trash`. Restore refuses to overwrite on a name collision
  (a same-named asset created after the delete) rather than silently
  clobbering it, leaving the trash entry intact for a retry.
- **Found the REAL live-app delete path is `core/asset_manager.py`'s
  `AssetManager.delete_asset`, not the file I'd initially assumed.**
  `widgets/asset_tree/asset_operations.py`'s `remove_asset_from_project`
  has two paths: a "preferred" one that delegates to
  `project_manager.delete_asset()` → `asset_manager.delete_asset()`
  whenever a `project_manager` is attached (true in the real running
  IDE, always), and a "legacy fallback" (direct file round-trip) used
  only when it isn't. Wired the trash mechanism into **both** rather
  than just the one that looked more prominent in the file I happened
  to read first — the legacy fallback is real, exercised by
  `tests/test_audit_asset_operations_sidefiles.py`'s M59/L32 regression
  tests, and leaving it silently non-trash-backed would've been an
  inconsistent half-fix.
- **`AssetManager` gained `list_trash`/`restore_from_trash`/
  `empty_trash` wrapper methods.** `restore_from_trash` looks up
  asset_type/asset_name from the manifest *before* calling
  `utils.asset_trash.restore_asset` (which deletes the manifest entry on
  success) — otherwise that information would be unrecoverable
  afterward. Re-inserts into `assets_cache` and emits the existing
  `asset_imported` signal (confirmed safe to reuse — its only real
  listener, `ProjectManager.on_asset_changed`, just calls
  `mark_dirty()`) rather than inventing a new `asset_restored` signal.
  Deliberately did **not** add a parallel manual sync into
  `current_project_data` the way `ProjectManager.import_asset` does
  (a "CRITICAL FIX" comment there manually mirrors the cache into
  `current_project_data['assets']`) — traced through `save_project()`
  and confirmed it already calls `asset_manager.
  save_assets_to_project_data(current_project_data)` right before
  writing to disk, which is the same mechanism `delete_asset` already
  relies on (it doesn't touch `current_project_data` either). Matching
  the existing, simpler, already-correct pattern beat copying a second
  one that looked more thorough but was actually redundant.
- **Found and fixed a real, unrelated bug while checking whether trash
  could leak anywhere:** `utils/project_compression.py`'s
  `compress_project` walks the whole project directory
  (`project_path.rglob('*')`) with **zero exclusions** — before this
  fix, every soft-deleted asset would have been bundled straight back
  into every zip export/backup, defeating the entire point of deleting
  it. One `.trash` check fixes it; the save-rollback snapshot mechanism
  (`_snapshot_for_rollback`) was checked too but turned out to already
  be safe by construction (it copies an explicit allowlist of named
  paths, not an unfiltered walk).
- New "Tools → Restore Deleted Assets..." menu entry
  (`show_trash_dialog` in `core/ide_window.py`) opens `TrashDialog`
  (`widgets/asset_tree/asset_dialogs.py`): list, restore, delete
  permanently, empty trash, and a detail line naming any cross-
  references a delete cleared (e.g. an object's blanked `sprite`
  field) — informational only, never auto-relinked on restore, since
  guessing whether a reference should come back is exactly the kind of
  silent behavior this repo's "stop lying to users" preference warns
  against.
- `docs/ASSET_MANAGER_PLAN.md` and `docs/CLEAN_PROJECT_PLAN.md` updated:
  the shared blocker is resolved, so both plans' remaining tiers (Asset
  Manager's bulk multi-select UI and unused-asset cleanup dialog; Clean
  Project's `.tmp` sweep, orphaned-file scan, and their deletion UI) are
  now pure UI-building work with no open design questions — any of them
  is a reasonable next session's starting point.
- 46 new tests across `utils/asset_trash.py`'s mechanism,
  `AssetManager` integration, the legacy fallback path, the zip-export
  exclusion, and `TrashDialog`/`show_trash_dialog`. Full suite
  2286 → 2321, 0 failed.

**2026-08-09 — HTML5 `execute_code` `game` binding: item 9's last open
half, closed.** Same session, explicitly asked for after the summary
above flagged it as the one remaining thread. Re-derived the design from
the Kivy fix rather than the original (stale) plan: the plan's own note
said fixing this needed "factoring `set_score`/`set_lives`/
`set_health`'s crossing-detection logic into something both the action-
codegen switch and a new Python-patch-application path can call" — but
re-checking the Kivy fix's own decided semantics (a raw `game.lives = X`
from `execute_code` never triggers `no_more_lives` on any target, only
the `set_lives` ACTION does) made that refactor unnecessary. The fix is
just: build a fresh `_Game(score, lives, health)` snapshot each
`run_code` call from values synced in from the live JS `game` object,
diff any change back out through the exact same JSON patch mechanism
`self.x`/`self.y` already use. Smaller than planned, not bigger.
- **Verification method worth remembering.** The committed regression
  test uses an established pattern this session almost missed:
  `tests/test_sound_queue_primitive.py`'s `py_bootstrap_ns` fixture
  already `exec()`s `PY_BOOTSTRAP` (real embedded Python inside the JS
  template literal) directly in a Python namespace and calls `run_code`/
  `run_draw` for real — deterministic, no network, no JS engine, and
  *stronger* than the source-structure regex assertions this session
  first reached for out of habit (matching `test_draw_action_codegen.py`'s
  "Node isn't a CI dependency" HTML5 pattern). Wrote the structural
  checks first, found the exec-based fixture pattern by grepping for
  other tests touching `PY_BOOTSTRAP`, and rewrote around it — the
  lesson being: check for an existing execution-based harness before
  defaulting to string matching, even when the "no JS engine" constraint
  is real.
- **Additionally, installed `playwright` + downloaded a real headless
  Chromium ad hoc** (pip install + `playwright install chromium` both
  worked in this environment — network access and no `--with-deps`
  needed) to run `PY_BOOTSTRAP` against real Pyodide loaded from the
  actual CDN in an actual browser, the strongest possible proof for the
  hand-written half of this fix. Not a project dependency, not
  committed — this was a one-time development-time check, consistent
  with the repo's stance that Node/browser execution isn't a CI
  dependency for `engine.js`. It found one real (if purely cosmetic) bug
  the regression tests alone wouldn't have: the new `_Game` docstring
  used escaped backticks (`` \`game\` ``) copying the style of a
  pre-existing `#`-comment nearby, but inside a real Python docstring
  that produces a `SyntaxWarning: invalid escape sequence` — comments
  don't care about backslash escapes, string literals do. Fixed by
  dropping the backtick formatting in the docstring; worth remembering
  as a landmine for any future edit inside `PY_BOOTSTRAP`'s Python
  source specifically (not a concern anywhere else in `engine.js`,
  which is plain JS).
- `tests/test_html5_execute_code_game_binding.py` (12 tests). Full suite
  2321 → 2333, 0 failed. `docs/DEFERRED_ITEMS_PLAN.md` item 9 is now
  fully closed on both export targets — the only remaining gap noted
  there is Kivy's separately-deferred "locals copied back onto the
  instance" (HTML5 never had it, since Pyodide's real `exec()` already
  does that part).

**2026-08-10 — Kivy + HTML5 export codegen for the 4 room actions
(picked back up after being flagged as deliberately deferred).** The
2026-08-09 desktop-runtime session (`set_room_speed`/
`set_background_color`/`set_background`'s `foreground`/
`set_room_persistent`) explicitly left export codegen for both targets
unbuilt, since no sample used the actions yet. Closed in three commits,
one full-suite gate each.
- **Kivy.** `set_room_speed` couldn't just mirror desktop: Kivy's
  movement is already dt-scaled for frame-rate independence
  (`GameObject._process_movement` multiplies by a hardcoded `dt * 60.0`),
  the opposite architecture from desktop's raw per-step model. Replaced
  the `60.0` literal with a new `Scene.room_speed` (default 60,
  runtime-mutable), so changing it scales real-world velocity the same
  way changing desktop's FPS clock does. `set_room_persistent` needed
  actual new infrastructure, not just wiring: Kivy's `GameApp.
  _do_room_switch` always constructed a fresh scene on every switch
  (`room_class()`), so it already behaved like "always non-persistent" —
  the opposite starting point from desktop's old bug. Added a
  `_room_cache` (keyed by room index) populated on exit for a persistent
  room and consulted on revisit; `restart_room` needed a new
  `force_rebuild` param threaded through `_switch_to_room`/
  `_do_room_switch` (and the popup-deferred `_pending_room_switch`, now a
  tuple) since its target IS the current room index, so the normal
  cache-on-exit step would otherwise immediately re-cache-and-reuse the
  very instance being discarded; `restart_game` became a real `GameApp`
  method that clears the whole cache first. `set_background` (its own,
  larger commit) draws through a dedicated `_bg_image_group`
  `InstructionGroup` added once at construction rather than touching the
  existing baked `_draw_bg_image` codegen at all — repositionable
  (behind/foreground, via a *captured* Fbo insert index for a views room,
  not a hardcoded one, since a baked background adds its own instructions
  first) and rebuildable (image swap/tiling/scroll) at runtime; a room's
  baked background (if any) keeps rendering underneath, occluded by the
  dynamic one in the common opaque/stretched case. Verification landmine
  worth repeating: actually importing and executing the real generated
  `main.py`'s `GameApp` (not just asserting on its source) needed
  extending the stub-kivy-env with `kivy.app`/`kivy.config`/`kivy.clock`/
  `kivy.uix.*` stubs, `monkeypatch.chdir(tmp_path)` (its `_log()`
  unconditionally writes a crash log into the CWD on import — a stray
  `pygm_crash.log` landed in the repo root on the first run, caught before
  committing), and NOT pre-stubbing a fake `main` module the way
  `test_kivy_views.py` does for scene-only tests (it would permanently
  shadow the real one). `tests/test_kivy_room_actions.py` (26 tests).
  Suite 2451 → 2467 → 2477 passed, 0 failed.
- **HTML5.** Structurally nothing like Kivy: `html5_exporter.py` dumps
  the whole project straight into `gameData` as JSON with zero
  transformation, and `engine.js`'s `executeAction` is a single shared
  runtime interpreter reading `action.parameters` generically — so there
  is no separate per-action codegen step at all, the entire change lives
  in `engine.js`. Two real surprises versus Kivy: (1) HTML5's game loop
  is **not** dt-scaled at all (`this.x += this._hspeed`, no delta time),
  so `set_room_speed` scales hspeed/vspeed's *final* per-tick position
  delta by `roomSpeed/60` rather than the game loop's call rate (left
  untouched — `requestAnimationFrame`-driven, uncapped — to avoid risking
  a shared-loop change across every exported game); gravity/friction
  accumulation is deliberately left unscaled, a documented approximation
  rather than a full step-rate throttle. (2) HTML5 had the **opposite**
  persistent-room bug from Kivy: `changeRoom` reused `this.rooms
  [roomName]` forever (a dict built once at startup), so every room was
  already accidentally persistent — the same bug shape desktop had before
  its own fix, just on a different target. Fixed by extracting the
  per-room construction loop out of `loadGame` into a reusable `Game.
  buildRoom(roomName)`, and teaching `changeRoom` a `forceRebuild` param
  plus a `_visitedRooms` Set so a non-persistent room rebuilds fresh on
  revisit; `restart_room` passes `forceRebuild=true` for the same reason
  as Kivy's `force_rebuild`. `restart_game` needed **no** change at all —
  it's already `window.location.reload()`, a full page reload that
  trivially discards everything, more thorough than an explicit cache
  clear. All four actions' boolean params route through the same
  defensive true/false-*as-string* coercion `enable_views` already
  established (`v === false || v === 'false' || v === 0`), not a bare
  `!!params.x` — the string `"false"` straight from project JSON is
  truthy under `!!`, a real bug class this file already had the fix
  pattern for. Verified via this repo's established "no Node.js in CI"
  tier (source-structure regex assertions on `engine.js`, matched against
  `test_html5_views.py`'s precedent) plus a real `HTML5Exporter` export
  whose embedded `gameData` round-trips a project exercising all four
  actions; brace/paren balance of the whole file checked before and after
  (only the diff's own brackets — 14/14 — changed). `tests/
  test_html5_room_actions.py` (16 tests, all passing on the first run).
  Suite 2477 → 2493 passed, 0 failed.
- `TODO.md`'s room-background/scrolling entry updated to record both
  targets done; no sample was changed to exercise these actions (matching
  the desktop session's own note that none currently do).

**2026-08-10 — DEFERRED_ITEMS_PLAN.md/TODO.md re-verified fully drained;
picked up the "needs human eyes" thread instead, found and fixed a real
untranslated-UI bug.** Re-checked every tier/section in both docs against
current code before doing anything (the established audit-is-a-lead
discipline) — confirmed all of Tiers 0-3 and every numbered item (1-13,
10.5) are genuinely DONE, and the remaining TODO.md sections (Kivy
long-tail action coverage, right/middle mouse, the Pyodide offline
bundle, manifest-ifying objects/sprites) are explicitly filed as
"pick up opportunistically" / "just before 1.0 final," not ready items.
Rather than invent scope on the closed backlog, picked up the other
standing open thread: the "nobody has looked at the actual rendered UI"
caveat attached to every completed i18n arc.
- **New technique, worth reusing:** an offscreen `QApplication`
  (`QT_QPA_PLATFORM=offscreen`) can still `QWidget.grab()` a real,
  fully-laid-out widget into a `QPixmap` and save it as a PNG — no real
  display needed. Combined with `get_language_manager().set_language(x)`
  (installs the real compiled `.qm` into the running `QApplication`
  before constructing the widget, so `self.tr()` resolves for real) and
  Claude's own multimodal image reading, this is a genuine visual
  spot-check in a headless dev box — categorically stronger than the
  string-resolution tests this repo's i18n work has relied on until now,
  even though it's still not literally "a human looked at it." Ran it
  against `PreferencesDialog` (Tools → Preferences) for all 10 shipped
  languages, switching every tab.
- **Found a real bug on the very first screenshot.** pt/ja/zh's
  Preferences dialog rendered every tab correctly EXCEPT "Extensions"
  (the settings-UI tab from the item-13 follow-up work above), which was
  100% English — tab label, description text, section header, all of it.
  Traced the root cause: that whole feature arc (the tab, plus
  `ObjectEventsPanel`'s unrecognized-action amber tree items and
  `PyGameMakerIDE`'s missing/not-installed extension warning dialogs)
  added 15 `self.tr()`-wrapped strings across those 3 contexts, but the
  session that added them never touched a translation catalog at all —
  confirmed by grep: zero of the 15 sources existed in ANY of the 10
  shipped languages' `.ts` files, not just pt/ja/zh. A gap that predates
  and is independent of the 2026-08-09 pt/ja/zh completion arc; it would
  have hit de/es/fr/it/ru/sl/uk identically.
- **Fixed for all 10 languages in one commit**, not just the 3 that
  happened to be screenshotted. Wrote a one-off script (not committed,
  same category as `scripts/gen_translation_ts.py`'s own session-local
  predecessor before it got generalized) that appends new `<message>`
  entries directly — `TranslationBuilder`/`gen_translation_ts.py` couldn't
  be reused as-is here since it always pulls source text FROM an existing
  reference `.ts`'s `<context>` block, and none of the 10 files had these
  strings yet for it to pull from. Routed each context to the correct
  shipped file per this repo's split-vs-monolithic rule
  (`PreferencesDialog`/`PyGameMakerIDE` → `_core` for de/it/ru/sl/uk,
  `ObjectEventsPanel` → `_editors`; one monolithic file for es/fr/pt/ja/zh)
  — got this from re-deriving it via `grep -c "<name>X</name>"` across
  each split file rather than assuming. Terminology (the noun
  "extension," the enable/disable verb pair) was cross-checked against
  each language's own translated `wiki/Extensions_<lang>.md` page instead
  of invented fresh, so it matches vocabulary a reader may already have
  seen from the wiki. Compiled clean; re-ran the same screenshot spike
  post-fix and visually confirmed pt/ja/zh (full re-check) plus
  de/es/fr/it/ru/sl/uk (Extensions tab only) all render correctly now —
  no mojibake, no truncation, no leftover English. `tests/
  test_extension_ui_translations.py` (3 tests: every source present with
  a real translation in every shipped file; a live `QTranslator`
  resolving all 15 strings in all 10 languages — the actual runtime bug).
  One test-writing landmine: French's "Extensions" is a genuine cognate
  (confirmed against `wiki/Extensions_fr.md`'s own page title, "# Extensions")
  — a naive "translation must differ from the English source" assertion
  false-positived on it; carved out as an explicit, documented exception
  alongside "v{0}" (a legitimately-universal version-prefix string).
- **Found, but explicitly did NOT chase, a much bigger related gap.**
  While spot-checking why German's "General" tab label rendered in
  English, found `pygm2_de_core.ts`/`_editors.ts` alone carry 151
  `<translation type="unfinished"></translation>` entries (78 + 38, plus
  smaller counts in `_blockly`/`_actions`/`_misc`/`_dialogs`) — real
  strings that have simply never been translated, sitting quietly in an
  "already maintained" language's catalog. This is categorically
  different from the pt/ja/zh work (which built each catalog complete
  from a clean reference and got verified 1369/1369) — the six older
  "maintained" languages (de/es/fr/it/ru/sl/uk minus fr, which is
  monolithic) were never swept for 100% completeness the same way, so
  they likely carry similar-scale gaps too, just not counted. Logged in
  `TODO.md`'s Extensions section rather than fixed here — real scope, but
  unbounded until someone runs the same count across the other six
  languages and decides whether/how to prioritize filling them, which is
  a different, larger unit of work than "translate these 15 known
  strings."
- Suite 2493 → 2496 passed, 0 failed. Screenshot spike scripts were
  throwaway (scratchpad, not committed), matching this repo's established
  treatment of Playwright/ad hoc verification tooling.
- **Closed the same day, later in this session: `docs/I18N_UNFINISHED_2026-08-10.md`.**
  The "unbounded until someone runs the count" gap above was counted and
  fully fixed for all 7 languages (de/es/fr/it/ru/sl/uk), not just German —
  1101 real empty-`unfinished` entries across all seven, verified zero
  remain via `tests/test_i18n_unfinished_{de,es,fr,it,ru,sl,uk}.py` (every
  source has a real non-empty translation, resolves via a live
  `QTranslator`). **Re-confirmed still true 2026-08-15**
  (`docs/REMAINING_WORK_2026-08-15.md` Section E): zero empty
  `<translation type="unfinished">` entries anywhere in the 7 files as of
  that date. Don't re-flag this as an open gap without re-running the
  count first — the number above is fully historical.

**2026-08-17 — Desktop export now freezes the REAL pygame engine (was Kivy).
The single most important thing to know about `export/` going forward.**
Closes `docs/EYEBALL_FIXES_2026-08-16.md` Group A (issues 4–8) and Phase E.
The exe/linux/macos exporters used to bundle the **Kivy code generator** — a
second engine, self-described "80% GameMaker 7.0 compatible" — so an exported
`.exe` was never the game the author had just tested with Test Game. One manual
pass over the built files found five bugs at once (no tiles, a keyboard that
jammed at the first wall, no wall collision, a player drifting upward,
sub-images stuck on frame 0), with a green suite behind every one of them.
- **Architecture now:** `export/desktop/pygame_desktop_exporter.py` holds the
  whole pipeline; `export/{exe,linux,macos}/*.py` are thin subclasses carrying
  only what is genuinely platform-specific (`.exe` suffix + DPI manifest; the
  Linux executable bit; macOS onedir+`BUNDLE`, quarantine strip,
  symlink-resolving copy). **Kivy remains for Android/iOS only** — its four
  known gaps are unfixed there, which is the next priority.
- **The project is copied VERBATIM into the bundle.** Not regenerated. That is
  the invariant the whole rework rests on, so don't add a transformation step.
  Consequence worth remembering: authored `<param>_translations` are resolved
  at runtime via `GameRunner.language`, NOT baked in as HTML5/Kivy must —
  and baking here would silently fail anyway, because `GameRunner` re-merges
  `objects/*.json` over the embedded data.
- **Landmines, all of them cost real time this session:**
  1. `plugin_loader` must resolve `plugins/`/`extensions/` at `sys._MEIPASS`
     when frozen (`get_app_root()`, `555efd49`). Failure is **silent** — the
     glob finds nothing, "Loaded 0 plugin(s)", and a 2.5D game draws as a flat
     2D room.
  2. **Pillow is NOT optional**: `runtime/game_runner.py` imports PIL at module
     level, so excluding it builds cleanly then dies with `ModuleNotFoundError`
     on first launch. pygame is required; **Kivy is not** — don't reuse
     `_require_kivy_dependencies` here.
  3. The build directory must live OUTSIDE the project folder (it now holds a
     copy of the project, so inside it recurses into itself).
  4. `.trash` is excluded from the copy — shipping soft-deleted assets would
     undo the author's deletion.
  5. One-file bundles unpack to a temp dir deleted on exit, so the launcher
     redirects `highscores.json` next to the executable or every score is lost
     silently.
  6. Killing a one-file PyInstaller process is awkward — the bootloader spawns
     a child that keeps the pipes open, so `subprocess.run`'s post-timeout
     `communicate()` hangs forever. Use the frame budget below instead of a
     kill.
- **New engine hooks for verifying an export (both opt-in, env-var gated, zero
  cost to a player):** `PYGM_MAX_FRAMES=N` renders N frames, prints
  `PYGM_FRAMES_COMPLETED=N` and exits 0; `PYGM_SCREENSHOT=<path>` saves that
  final frame. They exist because a compiled binary **cannot** be measured the
  way `tools/smoke_run_samples.py` measures the samples (it imports
  `GameRunner` and installs a tick hook), and "still running after N seconds"
  cannot distinguish a running game from one stuck on a black screen before its
  first frame.
- **`tools/verify_desktop_export.py`** builds a real export for the host,
  launches it, and with `--compare` diffs its rendered frame against the engine
  the IDE runs. **Result: 5/5 samples verified on Windows, four
  pixel-identical.** plateforme_3's 1.74% is its own non-determinism — two
  source-engine runs differ by 2.14%, checked rather than assumed.
  `PYGM_E2E_EXPORT=1` enables the real-build test in
  `tests/test_desktop_export_end_to_end.py`.
- **Also fixed en route (unrelated, user-facing):** emoji in log messages
  crashed the log handler on a cp1252 Windows console, so an asset-import
  failure printed a logging traceback *instead of* the reason. New
  `core/logger.ConsoleSafeHandler` sanitizes in `format()` — `emit()` catches
  its own exceptions, so a subclass cannot intercept there. Text the console
  CAN encode passes through untouched, so French accents survive exactly.
- **Deliverable for the user:** the eyeball checklist (later folded, with
  the rest of the split checklist set, into `docs/RELEASE_QA_CHECKLIST.md`
  on 2026-09-11) — the
  eyes-only cross-platform pass, deliberately NOT an extension of
  `docs/test_checklist.md` (the exhaustive 1.0.0 feature list). It opens with
  the automated commands so no human time goes on what a script can check, and
  it records mobile/Kivy as known-broken so that isn't re-reported as new.
  `tests/test_platform_display_checklist.py` pins every concrete claim it makes
  (named tools exist, samples exist, views_1 really is 800×600 over 2400×800,
  the overlay really has 7 lines, 11 languages) — writing those tests caught two
  wrong claims in the first draft.
- **Testing lesson worth carrying:** a first draft asserted
  `"runner.language = LANGUAGE" in source`, which a mutation that **commented
  the line out** still satisfied — the text was right there in the comment.
  Launcher assertions now parse the AST. Mutation-test string-presence
  assertions; they are the easiest kind to write blind.
- Suite 3483 → **3558 passed, 0 failed**. All 19 items in
  `docs/EYEBALL_FIXES_2026-08-16.md` are closed. **Still needs human eyes:**
  nobody has *played* an exported build — the runs prove it renders the same
  frames, not that it feels right to hold a key down on.

**2026-09-02 — LAN multiplayer v2: the full student-facing API + connection
UX (Phases 4–6 + sample reseau_1).** v1 (`docs/MULTIPLAYER_LAN_PLAN.md`,
done 2026-08-15) was a spectator-only slice — host broadcasts
x/y/rotation/frame/visible, clients render them, client input never
sticks. v2 (`docs/MULTIPLAYER_LAN_V2_PLAN.md`, written + executed this
session) turns it into something students program multiplayer games with.
**22 commits, all pushed, full suite 4149 passed / 0 failed.** Still a
**folder extension with ZERO core changes** on top of v1's one
`register_frame_update` hook (Phase 4.4 decision — `global.*` reads + the
conditional-editor cover identity/ownership; widening the eval
safety-regex for `shared("literal")` wasn't worth it).

- **Tier A — shared blackboard** (`extensions/multiplayer_lan/session.py`
  `NetworkSession`, wired via `handlers.py`): `host_game` / `join_game` /
  `leave_game` / `start_networked_game` / `set_shared_var` /
  `get_shared_var` / `send_network_message`; `PLUGIN_EVENTS`
  `network_started` / `player_joined` / `player_left` / `network_message`
  / `network_game_started` / `connection_lost` (category **Réseau**);
  readable globals `is_host` / `player_id` / `player_count` /
  `network_role` / `network_connected` + every shared var mirrored as
  `global.<name>`. → quizzes, shared scoreboards, turn-based,
  draw-together.
- **Tier B — networked instances**: `network_spawn(object,x,y,owner)` →
  interpolated ghosts on every client; `sync_instance` (deterministic
  `<object>#<ordinal>` netids); `set_instance_owner` / `is_instance_owner`
  with **validated client-owned avatars** — the owning client simulates
  locally and reports up via an `own` frame; the host folds it in **only
  if the claiming client is the recorded owner** (forged claims refused,
  the snapshot's `own` field always wins on the client);
  `bind_network_input` / `remote_input` (named input; arrows+space
  auto-bound); `set_sync_rate`; replicated instance vars.
- **The identity model that actually works for per-player avatars**: the
  *host* spawns one avatar per player (`network_spawn` in `game_start` for
  itself + `player_joined` for joiners) and assigns a non-host slot via
  the `owner` param. `_apply_ghosts` then **promotes** a ghost whose
  `own` == this player into `synced_local` (local sim). A shared
  room-placed instance with `set_instance_owner(player_id())` in a create
  event **can't** work — one instance can't be owned by two machines.
  This is documented in `reseau_1`'s guide and the plan doc.
- **Wire protocol** (`state.py` vocab, `framing.py` codec/`FrameBuffer`/
  `RateLimiter`, `replication.py` `SnapshotBuilder`/`SnapshotApplier`,
  `network.py` bidirectional transport): TCP, newline-JSON,
  delta-compressed ~20 Hz snapshots, 100 ms interpolation, every inbound
  `data`/`value`/`vars` through `sanitize_value`, shared-var names through
  `is_valid_shared_name` (the `_parse_value` operator-in-name landmine).
  **Transport is single-threaded** — non-blocking sockets pumped from the
  two frame hooks; the only daemon thread is the discovery beacon/listener.
- **Connection UX** (Phase 6): `discovery.py` — hand-rolled UDP beacon +
  listener, **no zeroconf**, all fields clamped/sanitized.
  `connect_screen.py` — a **modal** French pygame screen (client
  server-browser + digit/`.`/`:`-filtered manual IP + "Cette machine :
  <ip>" + errors; host waiting-room + Démarrer; headless short-circuit).
  Every `host_game` starts a beacon (player count refreshed each frame,
  stopped by `leave_game`); `host_game show_lobby=true` shows the lobby;
  `join_game host="auto"` opens the client screen. Runner window caption
  gets `🌐 Hôte — N joueurs` / `🌐 Client — connecté` via
  `game_runner.window_caption` (which `update_caption` prepends+caches —
  no flicker), restored on `leave_game`. `PYGM_NET_AUTOHOST` /
  `PYGM_NET_AUTOJOIN=<ip>` env vars start a v2 session with zero
  authoring (for "Test Game (2 players)" and quick two-process iteration
  — the **IDE button itself is deferred**, not worth disturbing
  `ide_window.py`'s single-process Test-Game supervision).
- **`reseau_1`** (`examples/reseau_1/`, "Salle partagée") — Tier B shared
  room, arrow-key avatars, `README.md` + `README.fr.md`, in
  `welcome_tab` + smoke; `test_edition_sample_filter` prefix list gained
  `"reseau"` (beginner edition hides two-machine samples).
- **~270 new tests** — `test_multiplayer_lan_{protocol,framing,replication,
  session,discovery,connect_screen}.py` (pure/loopback) +
  `test_multiplayer_lan{,_tier_a,_ghosts}.py` &
  `test_reseau_1_sample.py` (real two-`GameRunner`-over-`127.0.0.1`
  coverage for every replication path). v1's spectator mode byte-for-byte
  unchanged and green throughout.
- **Landmine carried forward**: the loader imports the extension under a
  synthetic package (`pygm_extension_multiplayer_lan.*`), so a
  frame-hook / `_poll_held_inputs` / `_run_connect_flow` spy must patch
  the **loaded** module — `_loaded_handlers()` in
  `test_multiplayer_lan_ghosts.py` resolves it off the registered hook's
  `__module__`.
- **Open** (plan doc checklist): `reseau_2`–`4` samples (8.2–8.4),
  `tools/smoke_run_multiplayer.py` (8.5), Phase 7 (HTML5 export parity via
  a hand-rolled WebSocket listener on the desktop host). **Needs human
  eyes**: nobody has run two real machines on a wired school LAN, watched
  the connect screen, or hit a Windows firewall prompt — the two-process
  loopback tests prove the protocol converges, not that it feels right.

**2026-09-02/03 — LAN multiplayer v2 finished: Phase 7 (export parity) +
the rest of Phase 8, plan doc closed.** Continuation of the session above,
working straight through the plan's own checklist: 8.6 (graceful host-loss
teardown), a real core bugfix, 8.2/8.3 (`reseau_2`/`reseau_3`), 8.5 (the
two-subprocess smoke tool), Phase 7.1–7.4, then 8.7. **One commit per unit,
full suite green after each, pushed immediately** — suite went
4149 → 4247 passed, 0 failed across the arc. `docs/MULTIPLAYER_LAN_V2_PLAN.md`
is now closed (all phases done or explicitly, narrowly scoped as deferred
follow-up — see its own final status line).
- **Core bugfix, found before it could block anything downstream**:
  `global.X` inside an `if_condition` "expression" (or the Test Expression
  action) had been silently evaluating to `False` since the feature's
  inception — `global` is a reserved Python word, `_eval_bool_expression`'s
  raw `eval()` choked on it, the broad `except Exception` swallowed the
  `SyntaxError` and logged it, never surfacing. This directly contradicted
  the plan's own "Core changes: none" claim, since the whole "if
  `is_host()`: ..." authoring pattern is `global.is_host == 1`. Fixed with
  a regex substitution (`global.X` → `_global.get('X', 0)`) ahead of
  `eval()`; `tests/test_eval_bool_expression_global_vars.py` (10 tests).
- **8.6 — graceful host-loss teardown**: `connection_lost` now destroys
  every ghost puppet but leaves the client's own avatar and identity
  globals alone — "the game continues single-player", the same precedent
  `join_game host="auto"` cancel already set. **Landmine that cost a debug
  cycle**: a first draft inserted the new module-level teardown function in
  the *middle* of the `PluginExecutor` class body — Python accepted it with
  no `SyntaxError` but silently truncated the class, orphaning every method
  alphabetically after the insertion point (`network_spawn` and friends
  vanished from `action_handlers`). Caught only by the **full**-suite gate
  (23 unrelated failures), not by the new tests — reconfirms "run the whole
  suite after any edit to a large class-based module," not just the
  targeted tests.
- **`reseau_2`** ("Quiz de classe", Tier A) and **`reseau_3`** ("Récolte en
  équipe", Tier B) — two more playable bundled samples, built on
  `reseau_1`'s pattern. Two real authoring landmines worth remembering for
  any future sample: (1) `set_shared_var`'s `value` and `draw_text`'s
  `text` both route through `_parse_value`'s operator-triggered `eval()` —
  French text containing a hyphen (`"Quel port TCP ce jeu utilise-t-il ?"`)
  silently corrupts unless quoted; (2) `draw_text` can't concatenate a
  literal prefix with a `global.X` read in one expression (the
  quote-prefix check that protects literal text also blocks the global
  resolution) — compose the full string into a shared var at the host
  instead. Also a genuine **design** bug caught before it shipped: an early
  reseau_3 draft spawned every instance right after the *blocking*
  `host_game(show_lobby=true)` call, so avatars/monsters/gems all appeared
  before any player had even joined — moved to fire in
  `network_game_started` instead, matching `reseau_2`'s already-correct
  pattern.
- **8.5 — `tools/smoke_run_multiplayer.py`**: a real two-OS-process,
  real-socket smoke test (launches an actual host + client subprocess via
  `runtime/run_game.py`, not two in-process `GameRunner`s), scoped to
  `reseau_1` (the one sample launchable purely by env var, no keypress
  needed). New `GameRunner._print_net_status` prints a grep-able
  `PYGM_NET_STATUS=...` line an external harness can check for — the same
  "opt-in, observable from outside the process" shape `PYGM_FRAMES_COMPLETED`
  already established. Real timing bug found and fixed: giving the host and
  client equal frame budgets let the host's process (and its listening
  socket) exit before the client finished, which the client correctly read
  as `connection_lost` (8.6 working exactly as designed) right at the very
  end — fixed by giving the host double the client's budget.
- **Phase 7 — export parity, the largest remaining chunk, done in three
  layers**:
  - **7.1 — hand-rolled WebSocket listener** (`extensions/multiplayer_lan/
    ws_transport.py`): `WebSocketHost` (RFC 6455 handshake, unfragmented
    text-frame read/write) presents the *exact* `NetworkHost` surface, so
    `DualHost` (raw TCP + WS side by side, WS ids offset by
    `1_000_000_000`) drops into `session.py` with zero dispatch changes. WS
    binds `port+1`, or its own independent OS-assigned port when the raw
    side used the ephemeral `port=0` tests rely on (never `raw_bound_port +
    1`, which could just as easily already be taken). A WS bind failure
    disables browser support for that session rather than failing hosting
    outright. `tests/test_multiplayer_lan_ws_transport.py` (12 tests) pins
    the codec against RFC 6455's own published test vector and drives the
    server with an independently-written minimal WS client (its own
    masking/parsing, not reusing the server's helpers) — a real protocol
    conformance check, including an assertion the server never masks its
    own frames.
  - **7.2 — the HTML5 browser client** (`extensions/multiplayer_lan/
    export_html5.js`): client-only (a browser can't `accept()`
    connections) — `host_game`/`start_networked_game` warn and no-op. Full
    Tier A plus Tier B ghost **viewing** (a browser player can't yet
    register/own a synced instance itself — needs a periodic "own" report
    this pass didn't build, logged as a scoped, explicit limitation, not a
    silent gap). Needed one new piece of *generic* engine.js
    infrastructure: `registerFrameUpdate`/`runExtensionFrameUpdates`, a
    third extension registry (alongside Stage C's room-renderer/action
    registries) — the one thing a purely event-driven `WebSocket` client
    can't cover on its own is continuous interpolation between snapshots.
    **Landmine**: `tests/test_export_html5_extension_syntax.py`'s
    brace-balance guard strips `//` as a line comment with zero
    string-literal awareness, so a `` `ws://${host}:${port}` `` template
    literal desynced its bracket count for the *whole file* — fixed by
    building the URL through concatenation
    (`'ws:' + '/' + '/' + host + ':' + port`) so no two `/` ever sit
    adjacent in the raw source. `tests/test_html5_multiplayer_export.py`
    (18 tests).
  - **7.3 — Kivy parity, smaller than planned because testing beat
    assuming**: exported `reseau_1`–`3` and **compiled every generated
    `.py` file for real** before writing any code — the 15 network actions
    already fell through cleanly to the exporter's existing generic
    unsupported-action no-op (tracked + surfaced in a real warning; a
    bespoke silent placeholder would only have *hidden* the limitation).
    What actually crashed the export: `global` is a reserved word, so
    `if global.network_connected != 1:` (the same `global.X` pattern the
    core bugfix above fixed for desktop) reached the generated file as
    literal unparseable Python and killed the whole module's import — not
    multiplayer-specific, any project authoring a `global.X` condition hit
    this on Kivy. Fixed with a `_strip_global_refs` regex pre-pass
    (`global.X` → literal `0`) ahead of `_resolve_instance_names`'s
    `ast.parse` — semantically correct too, since every multiplayer
    identity global really is always 0/false on a target that can never
    network. `is_instance_owner`/`remote_input` (guard conditions) needed
    no fix: an unrecognized guard already defaults to `if True:`, which is
    also correct here (the one local Kivy player always owns their own
    instance). `tests/test_kivy_global_expression_export.py` (13 tests).
  - **7.4 — wiki docs, English + French only, 7 languages deliberately
    deferred** (same session-budget precedent as the ja/pt/zh UI-translation
    arc). New `wiki/Network.md`/`_fr.md` (the `3D-View.md` template),
    `Event-Reference`/`Extensions`/`Home` updates in both languages. The
    plan's own "regen picks up new actions automatically" was **wrong** —
    two real bugs, found by actually running it: (1)
    `extensions/multiplayer_lan/actions.py` is authored **French-first**
    (its `display_name`/`description` ARE the live French UI text — also a
    live-IDE i18n gap for non-French languages, logged in `TODO.md`, not
    fixed here), so `tools/gen_action_reference.py`'s English edition
    needed a brand-new `EN_OVERRIDES` table (`tools/action_ref_i18n.py`)
    rather than its usual English-source passthrough; (2) `FILE_KEY[cat]`
    was a bare dict subscript with no fallback, crashing the *entire*
    generator run the moment an unlisted category (Réseau, but also the
    unrelated pre-existing `Particles`) showed up — fixed with a safe
    ASCII-slug fallback. The regen itself was overdue independent of
    Réseau: it caught the action count from 113 to **159** (Block World's
    Tier 5+ particle/timeline actions had never made it into the reference
    at all).
- **Still needs human eyes** (unchanged from the note above): nobody has
  run two real machines on a wired school LAN, watched an exported HTML5
  game join a desktop host in a real browser, or hit a Windows firewall
  prompt.

**2026-09-04 — Docs/version housekeeping, File 2 refactor resumed +
paused mid-way, and `reseau_4` (a Test-Game-playable LAN sample) built
+ debugged through 4 real bugs via live hardware testing. SSH push
access set up for this machine (`SEMLOG-R33-GT`).** Long session, several
threads; all code is committed and pushed to `main` (HEAD `8528dc5d`) —
nothing is stashed or uncommitted. Picking this up on another machine:
`git pull` and everything below is already there.

- **Docs audit — closed.** `docs/FLYER.md`/`FLYER_FR.md` fact-checked
  against live code (140+ actions, 9 tutorials, 128 Blockly blocks/20
  categories, 11 languages, LAN multiplayer bullet) and re-accented in
  French; `scripts/generate_flyer_pdf.py` / `generate_flyer_odt.py` (new)
  produce `docs/FLYER{,_FR}.pdf` (gitignored, regenerate on demand) and
  `.odt` (committed).
- **Version bump 1.2.0 → 1.3.0 — closed.** The shipped version hadn't
  moved since the LAN multiplayer v2 feature arc landed. Bumped every
  reference (`__init__.py`, `utils/__init__.py`, `core/__init__.py`,
  `pyproject.toml`, `version_info.txt`, `README.md` badge **and** the
  prose "Download PyGameMaker 1.2" line a prior release's badge-only sed
  had missed, `PyGameMaker.spec`, `main.py`), added a real `[1.3.0]`
  CHANGELOG entry documenting the LAN v2 feature set. `git commit -F -`
  with a single-quoted heredoc is required for any message containing
  backticks — a literal `git commit -m "...`...`..."` lets bash execute
  the backticked text as a command substitution and silently mangles the
  message (hit once this session on a DialogsMixin commit).
- **GitHub SSH access set up for this machine.** This box previously had
  no way to push (`could not read Username for 'https://github.com'`);
  walked the user through generating an SSH key and adding it to GitHub,
  then switched the remote to `git@github.com:Gabe1290/pythongm.git`.
  Pushes now work directly from here. (This machine does **not** use the
  Dropbox-synced repo some other machines do — confirmed by the user,
  don't assume otherwise.)
- **`docs/POST_1_0_REFACTOR.md` File 2 split — resumed, PAUSED mid-way,
  not abandoned.** `core/ide_window.py` is down from 5316 to **3009
  lines** across a skeleton + 6 extracted mixins in `core/ide/`:
  `_samples.py`, `_edit_actions.py`, `_dialogs.py`, `_test_game.py`,
  `_project_actions.py`, `_assets.py`. **Remaining, not started:**
  `_editor_lifecycle`, `_export`, `_menu_builder` (menu builder
  deliberately last). New `tests/test_ide_mixins_resolve.py` — an
  AST scanner asserting every `Name` used in a `core/ide/_*.py` mixin
  resolves to an import/builtin/local binding — exists specifically
  because this cluster-by-cluster extraction has a **recurring landmine**:
  a moved method silently drops an import it needs (a bare `NameError`
  gets caught by some broad `except Exception` upstream and degrades
  silently rather than crashing loudly), see the `reseau_4` bug #1 below
  for a real instance. Also recurring: `Path(__file__).resolve()` climbs
  one directory too FEW after a method moves from `ide_window.py` (repo
  root's parent.parent) into `core/ide/_x.py` (needs `.parents[2]`) — hit
  in `_samples_dir`, `show_tutorials`, and `_run_project_json`'s
  `game_script` path, all fixed. **8GB-RAM caveat**: this box OOM-crashed
  VS Code repeatedly when the full local suite ran; per CLAUDE.md's
  Running-tests section this is machine-specific, not a project rule —
  rely on GitHub CI (`tests.yml`) as the full-suite gate here and keep
  local runs to the files a change actually touches.
- **`examples/reseau_4` — "Salle partagée LAN" — built because
  `multiplayer_lan_1` (v1, CLI-only via `PYGM_NET_AUTOHOST`/`AUTOJOIN`
  env vars) isn't launchable two-machine from Test Game.** `obj_ctrl`'s
  `h`/`j` keyboard sub-events call `host_game(show_lobby=true)` /
  `join_game(host="auto")` directly — no env vars, no CLI, just click
  Test Game on two machines and press H on one, J on the other. Found
  and fixed **four real bugs in sequence, each via the user's own
  real two-machine hardware testing, not just code review**:
  1. `580adb0d` — **Test Game was totally broken**, a regression from the
     File 2 refactor above: `core/ide/_project_actions.py`'s
     `on_project_loaded` called `GameRunner(...)` with no import; the
     `NameError` was swallowed by a broad `except`, silently leaving
     `self.game_runner = None`, so Test Game crashed with `'NoneType'
     object has no attribute 'test_game'`. Same commit fixed two sibling
     import gaps the new `test_ide_mixins_resolve.py` caught in the same
     sweep (`_test_game.py` missing `QTimer`, `_assets.py` missing
     `ImportAssetDialog`).
  2. `695db115` — **H/J did nothing.** Wired as `keyboard` (held) instead
     of `keyboard_press`; a quick tap's KEYDOWN+KEYUP could both land
     before the per-frame held-key check ran. Switched to
     `keyboard_press` (fires once, immediately, on KEYDOWN).
  3. `f7304c46` — **host_game/join_game failed completely silently** on a
     network error (port bind failure on host; unreachable host on
     client) — `execute_host_game_action` had no user feedback path at
     all, and `execute_join_game_action` outright ignored
     `_start_session`'s return value. Added a `_notify()` helper
     (`extensions/multiplayer_lan/handlers.py`) that shows a blocking
     `show_message_dialog` (or logs, headless) with a likely-cause
     message.
  4. `8528dc5d` — **unreadable contrast, black text on a dark room.**
     `execute_draw_text_action` never read a `color`/`colour` parameter
     at all — only the active `set_draw_color` (default black) — so
     every `draw_text` call across the reseau_* samples that specified
     `"color": "#ffffff"` was silently discarded. Fixed to honor an
     explicit `color`/`colour` param (backward-compatible: blank/absent
     still falls back to the old behavior); added `color` as a documented
     `ActionParameter` on `draw_text`.
  All four have regression tests (`tests/test_ide_mixins_resolve.py`,
  `tests/test_reseau_4_sample.py`'s `TestKeyDispatch`, and
  `tests/test_draw_text_color_param.py`).
- **OPEN, unresolved: a "grey blank window" the user hit launching
  `reseau_4` through the IDE's Test Game / Welcome tab specifically**
  (`python runtime/run_game.py examples/reseau_4/project.json` directly
  renders fine; going through the IDE — even after deleting stale
  promoted copies — showed a grey blank window instead of the menu).
  Investigated extensively this session, on this exact machine
  (`SEMLOG-R33-GT`), without reproducing it:
  - A raw `shutil.copytree` + direct `run_game.py` run on the copy
    rendered correctly (rules out simple file-copying).
  - A simulated `ProjectManager.load_project()` + `save_project()`
    round-trip (mirroring what `test_game()` does before launching)
    preserved all project data correctly and rendered fine afterward.
  - **The strongest test**: drove a real, non-offscreen `PyGameMakerIDE`
    on this machine's actual X11 display (`DISPLAY=:1`, confirmed
    reachable, real GLX direct rendering) — `ide.load_project(examples/
    reseau_4)` (exercising the real promotion-to-`~/Documents/
    PyGameMaker Projects/` copy) then the real `ide.test_game()` — and
    screenshotted the resulting game window with ImageMagick's `import`.
    It rendered correctly (readable menu text), via the real subprocess
    path (`Popen` → `run_game.py`, confirmed a real child process, not
    the in-process `is_packaged` fallback).
  - Two things found along the way, neither confirmed as the actual
    cause but both worth carrying into the next attempt: (a) `~/Documents`
    on this machine is a Kerberos CIFS network mount
    (`nasedu01.ge-pedago.etat-ge.ch`, `cache=loose`, `actimeo=1`) — real
    latency the direct-run comparison doesn't have, though it didn't
    stop this session's reproduction from rendering correctly; (b) **this
    machine was critically low on memory at investigation time** (`free
    -h`: ~420Mi free / ~770Mi available RAM, swap 3.8/4.0Gi used) — the
    same chronic 8GB-RAM instability already documented elsewhere in this
    file (VS Code crashed repeatedly this same session). A new Python+
    pygame subprocess starting under that pressure, competing with the
    already-running Qt IDE, is the leading hypothesis for a window that
    opens but is slow/stuck before its first paint (Mutter shows exactly
    a grey placeholder for an unresponsive not-yet-painted window).
  - **Deliberately not changed**: the `is_packaged` Nuitka/PyInstaller
    detection in `core/ide/_test_game.py` (the `not exe_exists` /
    `file_dir.startswith('/tmp/')` heuristics). This DID misfire once on
    this exact user's machine (that's what bug #1 above's crash proved —
    `self.game_runner.test_game(...)` is only reachable from that
    branch), but every heuristic in it is legitimately needed to detect a
    real Nuitka onefile packaged build (`scripts/build_nuitka.py` — the
    IDE itself, not just game exports, ships this way to students), and
    nothing found this session reproduces it misfiring on a normal
    source/venv run here. Ripping it out risks breaking Test Game in an
    actual packaged deployment for a theory that isn't confirmed. **Next
    session, if this recurs**: check free RAM first; if it recurs with
    RAM to spare, that rules out the leading hypothesis and the
    `is_packaged` branch (add a one-off debug print/log of which branch
    `_run_project_json` actually took) is the next thing to instrument.

**2026-09-07 — Full code audit (sequential, single-thread): 39 verified
findings.** Registry with checkboxes, file:line, repro and suggested fix:
`docs/FULL_AUDIT_2026-09-07.md` — 6 high / 13 medium / 20 low. Done as one
main-thread read of the whole codebase (no multi-agent fan-out, per the
session-limit rule), every finding re-verified against code before it went
in, the previously-rejected items (eval/exec, caches, load_project
whitelist, slide loop, dialog speed-restore) deliberately not re-raised,
and three candidates dropped during verification and recorded in the doc
so they aren't re-flagged. Highest-value leads: held-key set mutated during
iteration when a modal opens from a held-key event (game exits); desktop
exports never *load* high scores (launcher reassigns `highscore_file`
after `__init__` already loaded); multiplayer send-path `_kill` discards
`CONN_CLOSED` (phantom players) and the host applies client-owned rows /
`vars` keys unvalidated; Android/iOS exporters' hand-maintained key lists
drop tiles/views/object sprites (use the `merge_room_file`/
`merge_object_file` kernels); the Create-asset menu path skips
`validate_asset_name`. Work the queue top-down, one finding per commit
with a regression test, flip the checkbox with the hash. Baseline on this
Windows box (`py -3.12`, two halves because one process exceeds the agent
tool's 10-minute cap): see the registry's Baseline section.

**2026-09-17 — Tutorial-1 student handout round-trip (hand-edit an
.odt, fold it back into the real .md source) is now a documented
procedure.** `docs/TUTORIAL_HANDOUT_WORKFLOW.md` — read it before doing
this again, don't re-derive. Built `scripts/extract_odt_text.py` (real
ODF-DOM extraction via `odfpy`, not tag-stripping) and taught both
`generate_tutorial_handouts_{pdf,odt}.py` a `![alt](path.png)` markdown
image line. Two real bugs found and fixed in
`generate_tutorial_handouts_odt.py`: a malformed LibreOffice profile
`file://` URI that hung the whole conversion the moment an image also
needed real `file://` resolution, and an `<img src="file://...">` that
LibreOffice's HTML import links rather than embeds (broken relative
path the instant the `.odt` moves) — fixed by inlining images as base64
`data:` URIs instead. **Landmine that cost real data once:**
regenerating an `.odt` overwrites a human's in-progress hand-edit in
place with no undo; the workflow doc's steps 2 and 5 (commit the draft
before edits, back up before any regeneration) exist because that
happened for real on `TUTORIAL_01_STUDENT_HANDOUT_FR.odt` this session
— no content was lost (the diff into `.md` had already been done
carefully first), but the human's own file, as an artifact, was gone.
Don't skip those two steps next time.

**2026-09-20 — Teacher resources for all 14 tutorials (EN + FR), built but NOT yet
published to the live wiki.** Plan + settled decisions: `docs/TUTORIAL_HANDOUTS_PLAN.md`
(U0-U13 done; U14 = publish, needs explicit approval). Sources live in
`docs/handouts/<NN_slug>/{student,worksheet,teacher}.<en|fr>.md` (answer key + rubric are
inside the teacher guide); `scripts/build_teacher_wiki.py` generates the wiki pages,
PDFs/ODTs (`wiki/downloads/`) and checkpoint zips (`wiki/downloads/solutions/`, from
`tools/tutorial_reference_projects.py`, which the truth tests in
`tests/test_tutorial_reference_projects.py` also run through the real GameRunner).
`tests/test_teacher_resources.py` guards structure/parity/accents/freshness. **Never hand-edit
`wiki/Student-Handout-*`, `Worksheet-*`, `Teacher-Guide-*`, `Teacher-Resources*` or
`wiki/downloads/`** — regenerate (LibreOffice needed on PATH for new `.odt`; it never
overwrites an existing one). Building the reference projects found and fixed real tutorial
bugs (EN/FR): Tutorial 2 alarm timing; 3, 8, 10, 14 invisible black text on black rooms;
5 targets drawn over crates; 7 lives refilled by Create; 8 landing message repeating;
9 missed coins making the win check impossible; plus a runtime fix
(`direction_expr` "45"). HTML5/Kivy still ignore `direction_expr` (TODO.md).

**2026-09-25 — Tutorial 1 handouts finished by hand; hand-exported PDFs are now
fenced off from the generators.** The Tutorial 1 student handout (FR + EN) is
`docs/handouts/01_getting_started/student.<lang>.odt` edited in Writer, with the
PDF **exported by hand from the ODT** (drawn callouts the `.md` pipeline cannot
represent). `docs/handouts/hand_exported.txt` lists such handouts; for them the
PDF/ODT generators refuse to write (`--force` overrides) and
`build_teacher_wiki.py` never regenerates or overwrites the PDF in
`wiki/downloads/` (publish a new export with `--adopt-exports`). Tutorials 2–14
are still md-generated drafts. The rename-`room0` change (a new project already
contains `room0`; the game starts in the first room) landed in the handouts and
all nine in-app Tutorial 1 pages. Details: `docs/TUTORIAL_HANDOUT_WORKFLOW.md`.
**CI has no `fpdf2`** — a test that imports the PDF generator must stub it (see
`_load_generator` in `tests/test_hand_exported_handouts.py`).

**2026-10-26 — micro:bit simulator extension, Stage S (S0–S12) complete.**
`extensions/microbit/` (plan: `docs/MICROBIT_EXTENSION_PLAN.md`, the resume
state; README in the folder): a simulated BBC micro:bit drawn in the game
window — 16 actions, 24 flat `microbit_*` events, a clickable board + sensor
strip, square-wave sound, radio between boards, sample `microbit_1`
("Dice and Moods", beginner-visible), wiki `Microbit.md` + `_fr`. 24 commits,
one unit each, all on `main`; ~300 new tests; suite **6,840 passed, 0 failed** (it had been 6,836 with four unrelated
failures throughout, all fixed afterwards in `b9723bc8`: a test-order bug --
`GameRunner.cleanup()` calls `pygame.quit()`, so any test that ran a game loop
broke later files that only `pygame.init()` at import; `conftest.py` now
re-initialises pygame per test -- plus a PySide6 6.10 tuple-comes-back-as-list
change and two Linux-only `ldd` tests that were running on Windows).
- **Design:** the simulator is *pure and reports*; a click only sets state and
  the per-frame hook turns `update(dt)`'s report into events, so a same-frame
  down+up still registers. Radio is a per-room delivery pass, not a global bus.
  Only ONE new core seam (`register_generated_block_translations`); the rest
  used existing hooks. Blockly needed no hand-written blocks — actions
  auto-generate, events ride the generic extension-event block.
- **Landmines worth carrying:** (1) **never cache pygame `Font`/`Sound`/`Channel`
  across calls** — they dangle after `pygame.quit()` and crash the whole pytest
  process (access violation); only the full suite caught it, twice. Cache
  rendered Surfaces / raw PCM bytes. (2) **`provides_events` in the manifest is
  load-bearing** — without it core treats the events as plain core events (always
  offered, never in the extension event block). (3) A Kivy export **silently drops
  events it doesn't know**; it only warns about actions. (4) The bash tool
  mangles some nested-quote heredocs — write patch scripts with the Write tool.
  (5) **This machine's `~/.pygamemaker/config.json` disables block_world,
  multiplayer_files, multiplayer_lan and thymio**, so anything that enumerates
  extensions (the action-reference generator!) silently drops them: run it via a
  wrapper that forces them on for that process, never edit the user's config.
  (6) `tools/gen_action_reference.py` had crashed on the "Score/Lives/Health"
  category since the 2026-10-08 category merge, so the wiki reference was stale
  (161 → **184** actions); fixed + regenerated for all nine languages.
- **Verified:** a real Windows `.exe` of `microbit_1` renders 120 frames with
  0.00% pixel difference from the IDE engine (`tools/verify_desktop_export.py
  --compare microbit_1`); smoke 29/29.
- **Still needs human eyes/ears:** the beep's volume (a guess, ~15%), the Blockly
  toolbox with the extension active (grey blocks, English event labels), the
  French Welcome-tab entry — `docs/RELEASE_QA_CHECKLIST.md` §11a. **Open:**
  Stage L (live link, needs a board), X (MicroPython export), P (HTML5/Kivy
  parity) — `TODO.md` "micro:bit extension — follow-ups".

**2026-10-27 — micro:bit Stage X (MicroPython export) planned and its MVP
(X0–X7) built the same day.** `docs/MICROBIT_STAGE_X_PLAN.md` — a plan was
asked for first, de-risking the parent plan's own flagged research gap
(universal-hex licence/size, `microfs` vs. combined-hex, `main.py` auto-run
semantics) with real web research before any code: confirmed `microfs`
(MIT, wraps `pyserial`) copies a file onto a board *already running*
MicroPython with zero firmware-licensing exposure, while a combined/
universal `.hex` for a *factory-fresh* board needs vendoring compiled
firmware binaries whose licence terms are a separate, unresearched
question (deferred as X8/O5, not started). Then X0–X7 landed in one
session, one commit per unit, each gated by the full microbit+thymio
suite:
- **`extensions/microbit/export/micropython_exporter.py`** (X1–X6):
  finds `microbit*`/`is_microbit` objects (mirrors Thymio's
  `_find_thymio_objects`), emits one standalone `main.py` per object
  (`<output>/<object_name>/main.py` — a real board only auto-runs a file
  with that exact name, so two boards' programs can't share one flat
  output folder). All 16 actions translate to real MicroPython calls,
  with two genuine scale conversions found along the way: `set_brightness`
  is 0–255 in the schema/simulator but the device's `display.set_brightness()`
  takes 0–9 (converted at *runtime* via `round()`, not export time, so a
  variable value still works); `music.play()`'s `tempo` kwarg is a
  `(ticks, bpm)` tuple, not a bare bpm. Conditions/`set_variable`/
  `test_variable`/`comment`/block-structure translate too, including a
  small recursive-descent parser that turns the flat, GameMaker-style
  action list (`runtime/action_executor.py`'s own `_execute_action_list_inner`
  shape — a question guards exactly the next unit, one action or a whole
  `start_block`...`end_block` group, with `else_action` for the
  alternative) into real nested Python `if`/`else` once, rather than
  reimplementing a skip_next interpreter in generated code. `irandom`/
  `random`/`choose` (the three GameMaker builtins `_parse_value` itself
  calls "intentionally supported", and the ones `examples/microbit_1`'s
  dice-roll chain actually uses) rewrite onto Python's `random` module;
  anything else passes through unchanged, a documented, narrower-than-core
  limit. Event polling joins the loop body for every event type: buttons/
  gestures get edge-triggered device calls for (mostly) free, but the A+B
  combo needs level reads plus hand-rolled edge tracking anyway (pressing
  the second button while the first is held fires *both* the single and
  the combo event — `simulator.py`'s own `set_button` rule — which
  `was_pressed()` alone can't express without double-consuming the flag);
  pins/logo/loud-quiet-sound have no edge-triggered call on the device at
  all and get the same hand-rolled `_prev_x` pattern (loud/quiet reuses
  the simulator's own hysteresis thresholds verbatim, so a program behaves
  the same ported from the simulator to a real device); radio has no edge
  concept, just "did `radio.receive()` return something this pass."
  `microbit_display_done`/`microbit_sound_done` have no real-device
  equivalent at all (the device's own display/sound calls are already
  blocking) and are reported unsupported, never silently dropped — the
  same Kivy-warning precedent the parent plan names. `export_warnings`/
  `exported_files` surface the same per-object detail a caller would
  otherwise have to re-read out of each generated file. Verified end to
  end against the real `examples/microbit_1` project, not just synthetic
  fixtures — the exporter now produces a complete, compiling, behaviourally
  faithful program covering every one of that sample's authored events.
- **`extensions/microbit/export/device.py` + the File-menu wiring (X7)**:
  `copy_main_py()` wraps `microfs`, confirmed by reading its *installed*
  source that `put(filename, target=None, serial=None)` already
  auto-detects the board by USB VID:PID `0D28:0204` and manages the whole
  serial session — no manual `get_serial()`/open/close needed, much
  thinner than the sketch assumed. A new `PLUGIN_IDE_MENUS` hook (the
  extension had none yet) wires "Export micro:bit (MicroPython) code..."
  into the File menu exactly like Thymio's `_build_file_menu`/
  `export_aseba_action`, confirmed via a real `PyGameMakerIDE`, not just
  unit tests. `export_microbit_code(ide)` mirrors `export_aseba_code`'s
  whole shape (project-open check, output picker, try/except with a
  critical dialog, no-boards-found warning, a success dialog naming any
  `export_warnings`) plus a new V1/V2 picker (O6, settled as a per-export
  `QInputDialog` choice, not a per-project setting) and — only when
  exactly one object was exported, since which board to target is
  otherwise ambiguous — an offer to copy straight onto a connected
  device. `microfs`/`pyserial` added to `requirements.txt`, following
  this repo's existing convention of listing every export target's
  optional deps up front with `_missing_dependency_message`
  (`export/base_exporter.py`) as the runtime fallback for a partial
  install.
- **Testing tier, matching the plan's own stated strategy**: golden-output
  tests for every action/event mapping-table row (one assertion per
  translator), the real-sample end-to-end check, and the whole X7 UI flow
  with `microfs`/`QMessageBox`/`QInputDialog` mocked — the actual serial
  write onto real hardware is explicitly out of CI, the same standing
  exception Stage L's own sketch already accepts. ~140 new tests across
  the arc; full microbit+thymio suite green throughout (507+ passed, 0
  failed at X7).
- **Still open at this point**: X8 and Stages L/P — resolved/landed later
  the same session, see the follow-on entry below.

**2026-10-27 (same day, continued) — O5 resolved with real research;
X8 built, scoped to V1 only after a genuine finding mid-implementation.**
A background research agent resolved the O5 question the entry above
left open: both firmware source trees (V1 `bbcmicrobit/micropython`, V2
`microbit-foundation/micropython-microbit-v2`) are confirmed MIT straight
from their `LICENSE` files, with no SoftDevice/BLE blob entanglement
(`micropython-microbit-v2#51` — MicroPython doesn't support BLE from
Python on either revision), and sizes are modest (~700 KB single-variant,
~1.8 MB true Universal Hex). The real constraint turned out to be
**tooling, not licensing**: the Universal Hex multiplexed format has no
pure-Python implementation anywhere — only the JS `microbit-fs`/
`microbit-universal-hex` libraries implement it — and `uflash`'s last
release (2021) predates V2 entirely. Written up in
`docs/MICROBIT_STAGE_X_PLAN.md`'s O5 and `617fb9a2`. User asked to
implement X8 given it was now unblocked.
- **A second, bigger finding surfaced actually starting X8**, caught
  before any risky code was written: downloading the REAL official V2
  firmware release (`micropython-microbit-v2.1.1.hex`, verified via
  GitHub's release API, not assumed) and measuring its flash usage
  directly found it already occupies up to `0x68000` — past V1's fixed
  `SCRIPT_ADDR` (`0x3e000`) that `tools/hexlifyscript.py` hardcodes. So
  V2 isn't "the same embedding trick at a different address" as the
  plan's own O5 write-up first concluded — it needs a REAL flash
  filesystem (littlefs-style, multi-file), located by parsing a
  self-describing "Flash Regions Table" the firmware embeds (confirmed
  by reading `microbit-fs`'s `flash-regions.ts` source directly).
  Reimplementing that filesystem builder in Python is real and bounded
  but meaningfully bigger and riskier to get right with no V2 board to
  verify against — asked the user before proceeding rather than either
  attempting untested V2 flash-image code or silently narrowing scope;
  they chose V1-only, deferring V2 as its own separate follow-up.
- **X8 (V1 only) landed in `dd74cdf5`.** Vendored the real official V1
  firmware release (`micropython-microbit-v1.1.1.hex`, MIT, SHA-256
  recorded in `THIRD_PARTY_LICENSES.md`, marked `binary` in
  `.gitattributes` so git never touches its line endings and the
  committed bytes always match that hash) and ported
  `tools/hexlifyscript.py` + `tools/makecombinedhex.py`'s embedding
  algorithm faithfully into `extensions/microbit/export/hex_build.py`
  (in-memory strings/bytes instead of files/argparse, for testability).
  Verified by a full embed-then-extract round-trip against the REAL
  vendored firmware, not a synthetic fixture — the strongest check
  available without a board — including boundary cases (empty script,
  near-the-8KB-limit script). Wired into `export_microbit_code` as a new
  V1-only "build a ready-to-flash .hex" offer alongside the existing
  device-copy offer, gated the same way (only with exactly one object
  exported). 25 new tests; full microbit+thymio suite 529 passed, 1
  skipped, 0 failed.
- **Still open**: a V2 combined-hex (needs the flash-filesystem builder
  above, not started) and Stages L/P (unchanged). **Needs a real board**:
  the actual `microfs` serial write, and that a built V1 `.hex` really
  boots and runs — everything in X0–X8 is otherwise tested with `microfs`
  mocked or against the real vendored firmware's structure.

**2026-10-27 — micro:bit V2 combined `.hex` and the Universal Hex (plan
`docs/MICROBIT_V2_HEX_PLAN.md`, H0-H7, all done).** Picked up the two items Stage X
left open. File menu -> "Export micro:bit (MicroPython) code..." now offers a
ready-to-flash `.hex` for V2 and a third version choice, "Both", that builds ONE
Universal Hex (V1 + V2, ~1.9 MB, limited by V1's 8 KB slot = 8,187 bytes; V2 alone
holds 20,150). New pure modules in `extensions/microbit/export/`: `intel_hex.py`
(sparse memory map, strict parse/emit), `flash_regions.py` (the V2 regions table),
`mpfs.py` (the chunk file system: build + independent reader), `universal_hex.py`
("sections" format); `hex_build.py` gained `build_v2_hex` / `build_universal_hex`;
the V2 v2.1.2 firmware is vendored (MIT, SHA-256 in `THIRD_PARTY_LICENSES.md`).
~300 new tests; every unit mutation-checked.
- **A correction worth knowing:** the notes above (X8) say V2's file system is
  "littlefs-style". **It is not.** It is the SAME 128-byte-chunk file system as V1
  (`filesystem.c`); only its location differs, and V2 states it in a Flash Regions
  Table at the end of the runtime's last page (measured on the real firmware: pages
  109-114, `0x6D000`-`0x73000`, runtime ending at `0x68000`).
- **Verification limits, stated plainly:** no V2 board; and the reference JS library
  (`microbit-fs`, the natural oracle) could NOT be run — executing a downloaded
  Node binary + npm packages was refused by the environment's safety classifier,
  rightly, and was not worked around. So the checks are the real firmware (every
  byte outside the file system region unchanged, the region holds exactly the
  expected chunks, ascending addresses, valid checksums), two known-answer vectors
  derived by hand, the reference's own hard-coded record strings, a 512-alignment
  property test, and round-trips through an independent reader. **Not yet checked:**
  a real board (QA checklist s11a), and a byte diff against the JS reference.
- **Landmines:** (1) a `sed`-applied "mutation" can silently match nothing, and the
  run then "passes" — confirm the file really changed before believing a mutation
  survived (this happened, and it looked like a test gap). (2) The Bash tool halves backslashes in heredocs (a \\xff in a script reached Python as a lone \xff, so a pattern silently matched nothing): build such strings with `chr(92)` or write the script with the Write tool. (3) A `QCoreApplication` created
  by a test (not a `QApplication`) kills the whole pytest process, with no Python
  traceback, at the next Qt test (found and fixed the same day in the `microbit_1`
  sample test). (4) ~~The Stage X dialog strings have no translations~~ -- fixed 2026-10-27: all 36 are translated in the 10 shipped languages (`tests/test_microbit_export_ui_translations.py`).

**2026-10-28 — micro:bit Stage P, HTML5 half (H1–H6) done: the exported
HTML5 game runs the simulator.** Plan `docs/MICROBIT_STAGE_P_PLAN.md`; Kivy
(K1–K6) is next and untouched. `extensions/microbit/export_html5.js` is a
line-for-line port of the Python simulator, verified in Chromium against the
Python oracle (fuzz traces, layout, hit-test maths, canvas pixels). It needed
four generic `engine.js` seams: `registerExtensionCondition`,
`registerInstanceOverlay`, `registerInputHandler` (plus the existing action and
frame-update registries). Sound is a WebAudio square wave resumed on the first
gesture.
- **Dev-box-only tests.** The browser tests (`test_microbit_html5_*.py`) skip
  where Playwright + Chromium are absent (CI); CI still runs the structural
  tests pinning every table, constant and colour to the Python source.
  `tools/gen_microbit_js_tables.py --check` pins the generated tables block.
- **Real bug found by the H6 frame comparison:** HTML5 `draw_text` ignored its
  `color` param (the bug desktop fixed 2026-09-04), so authored text colours
  were lost on every HTML5 export. Fixed in engine.js.
- **Landmines:** `tests/test_export_html5_extension_syntax.py` counts brackets
  with no string awareness (no quotes/brackets inside string literals); a
  duplicate top-level function name silently overrides (guarded by a test —
  it once replaced the drawing helper with a slider helper); Python `round()`
  is banker's rounding, so the port uses `pyRound`; two module-scoped
  `sync_playwright` fixtures in one test module clash (use a function-scoped
  one for the second).
- **Still needs human eyes/ears:** nobody has used the exported board on a
  real touch screen or heard the beep.

**2026-10-29 — micro:bit Stage P finished: the exported Kivy (Android/iOS) game
runs the whole simulator (K1–K6).** Plan `docs/MICROBIT_STAGE_P_PLAN.md`, all
units ticked; one commit per unit. The simulator ships verbatim in the export as
`microbit_sim`; five small pure modules are shipped beside it (`kivy_draw.py`,
`kivy_touch.py`, `kivy_audio.py`, plus a `state.py` stub for `layout.py`), each
pinned to its pygame twin (`renderer.py`, `input.py`, `audio.py`) by a
differential test. New GENERIC Kivy seams, usable by any extension:
`SUPPORT_FILES`, `CONDITION_CODEGEN`, `EVENT_METHODS` in `export_kivy.py`; scene
hooks `_update_extensions(dt)`, `_extension_touch_down/up/move`,
`_extension_key_down/up`; an optional `anchor` on the draw-queue text command.
- **The board is drawn as draw-queue commands**, not a new renderer — the
  existing `_dq_render_cmd` does the y-flip (and, since A9, draws `polygon` and rounded `rectangle`).
- **Landmines:** `kivy_draw.py` must sit next to `layout.py` (relative import)
  or it can't be imported IDE-side; `BASE_OBJECT_CODE` is a plain string but
  `SCENE_CODE` is %-formatted (double any `%` there); CI runs pytest from
  `tests/`, so a test must never use a repo-relative path (six X5 tests did and
  failed only in CI — fixed `fc5a96e6`); the full suite occasionally dies with a
  native access violation inside a QtWebEngine Blockly test (passes alone, also
  without my changes) — gate with `--ignore-glob='tests/test_blockly*'` and run
  those files separately.
- **Needs human eyes:** a real Android/iOS run (touch, drawn look, text size,
  beep). Suite 7,170+ passed, 0 failed (non-Blockly).

**2026-10-30 — Work queue `docs/OPEN_WORK_2026-10-29.md`: A1-A8 done (resume state is that
file's checkboxes).** One commit per item, each with a guard test, a full suite with nothing
excluded at the end (7,912+ passed, 0 failed).
- **Kivy extension seams, as they stand:** `export_kivy.py` may expose `SUPPORT_FILES`,
  `ACTION_CODEGEN`, `CONDITION_CODEGEN`, `EVENT_METHODS`, `INSTANCE_ATTRS` (room-entry keys copied
  onto the instance), `OBJECT_ATTRS` (object-JSON keys baked into the class), `SCENE_CODE` and
  `BASE_OBJECT_CODE`. Scene hooks are **`_ext_<hook>__<extension>` methods**, never overrides.
  **Landmine this exposed (A8):** with several extensions enabled each scene held three
  definitions of `_init_extensions` / `_render_extension_overlay` and the last (raycast) silently
  won, so Block World's Kivy renderer never ran; invisible because this box disables Block World
  and every extension's tests loaded it alone. Test with ALL extensions forced on
  (`tests/test_kivy_extension_hook_coexistence.py` shows how, and resets
  `code_generator._EXTENSION_CODEGEN`, a process-wide cache).
- **Real Kivy runs here (A9).** Kivy 2.3.1 is installed on this Windows box and works headless with
  `Config.set('graphics', 'window_state', 'hidden')`; an `Fbo`'s `.pixels` can be read back. Creating
  a graphics instruction WITHOUT a window segfaults, so use a subprocess (`tests/_real_kivy_render.py`,
  driven by `test_kivy_microbit_real_render.py`; skips where Kivy or a GL context is missing). The
  generated `objects/base_object.py` imports and renders under it: use this for any Kivy draw code
  instead of trusting the stub harness alone.
- **The intermittent native crash (A1)** is not solved: `Qt6Quick.dll + 0x11593b` inside the
  QWebEngineView's QQuickWidget, never reproduced in 70+ runs. Hardened (`conftest.
  dispose_qt_widget`), and `tools/analyze_crash_dump.py` reads a `python.exe` dump from
  `%LOCALAPPDATA%\CrashDumps` if it recurs.
- **Wiki:** the micro:bit page (with the MicroPython export section) and the Network page exist
  in all nine languages; guard tests `test_wiki_microbit_pages.py` / `test_wiki_network_pages.py`.
  File Exchange is still English-only outside French. The Junior teacher guide EN matches FR.
  **Published 2026-10-30** (owner approved a full `sync_wiki.sh push`: live `806f824..a693f8d`, 213
  files = 69 new + 144 changed; verified by a fresh clone: 988 files identical, no CRLF). Before it, 171
  working-tree `.md` files were CRLF (old checkout) and would have been pushed as CRLF: the tree is
  LF now and `push` strips CRs. The live wiki also holds a `.gitattributes` the repo's `wiki/` lacks.

**2026-11-01 — micro:bit follow-ups M1–M6 (plan `docs/MICROBIT_FOLLOWUPS_PLAN.md`; M7 template only on request).**
One commit per unit, full suite after each (8,045 → 8,141 passed, 0 failed). A1 (the intermittent native
crash in the Blockly tests) recurred once and is still unsolved: run with `-p no:faulthandler` so Windows can
write a dump, then `tools/analyze_crash_dump.py`.
- **M1** `PLUGIN_BLOCK_CATEGORY_COLORS` (extension `__init__`) → `config/blockly_config.register_block_category_colors`
  → pushed before the generated blocks are built (`blocklyApi.setCategoryColors`) → block body AND toolbox drawer.
- **M2/M3** `PLUGIN_GENERATED_BLOCK_TRANSLATIONS["events"]` translates the `event_extension` drop-down;
  micro:bit text now exists in all ten languages (`extensions/microbit/translations_<lang>.py`, merged by a table in
  `translations.py`; multiplayer event labels in per-language tables in their `__init__`). **No native speaker has read
  any of it.** Landmine: parameter labels are shared with core, so registering German relabels core's too.
- **M4** the board is a *screen overlay by design* on all three targets (like `draw_gui`); pinned, not changed.
- **M5** a speaker voice per board (index in the room, cap 4) on desktop / HTML5 / Kivy.
- **M6** `tests/_real_kivy_game.py` + `test_kivy_real_game.py` build generated scenes under real Kivy; a hidden
  window's default framebuffer reads back blank — render with `scene.export_as_image()`. Found no bug.
- Test-writing lessons: a "colours > N" assertion did not notice the raycast overlay never rendering (assert the
  overlay itself); a transliteration test needs a generic pattern, not a word list.

**2026-11-02 — Thymio: Preferences switch, `thymio_hw_test`, and the FIRST run on a real robot (Send to Thymio).**
Plan-less session, one commit per unit, full suite after each (8,141 → 8,245 passed, 0 failed).
- **Preferences → Extensions can switch an extension's UI on** (manifest `ui_toggle: {config_key, default}`; Thymio declares
  `show_thymio_tab`). It used to live only in a menu that is not built until it is already on.
- **`examples/thymio_hw_test`**: six small programs (LEDs, motors held-to-drive, counter, proximity, ground, timer+tone), one
  robot each, EN + FR guides. **Two simulator-vs-robot bugs fixed**: the sim fired a button's event only on PRESS (the robot
  runs it on press AND release; shared `fire_button_events` now, both input paths), and a `draw` event on a `custom_rendered`
  instance (a Thymio robot) was skipped by the room render loop (now runs).
- **`File -> Send to Thymio robot...`** (`extensions/thymio/export/device.py`, Qt-free) sends a program with NO Aseba Studio:
  the Thymio Suite's *device manager* (`thymio-device-manager.exe`, TCP 8596) owns the robot connection and `tdmclient` (pip,
  in requirements.txt) is a client of it. List robots, lock, `compile(source)`, `run()`. **Verified on a real Thymio II** (all
  six programs, user watching): details in `extensions/thymio/README.md`.
- **Landmines:** (1) `tdmclient`'s reader thread is non-daemon and blocked in `recv()`: `disconnect()` alone hangs the process at
  exit (the IDE on quit); a short `settimeout` on its socket ends it cleanly (`shutdown()` instead prints a traceback). (2) The
  device manager takes plain Aseba SOURCE, not `.aesl` XML (`AsebaExporter.generate_source`). (3) **This machine's config
  disables Thymio**, so a test that needs its actions/events must monkeypatch `events.plugin_loader.is_extension_enabled`
  (see `_thymio_enabled` fixtures) -- and Thymio actions live in `THYMIO_ACTIONS`, NOT in core's `ACTION_TYPES`. (4) The Bash tool
  halves backslashes in heredocs: a `\n` in a patch script becomes a real newline inside a Python string literal and breaks the
  target file; write patch scripts with the Write tool. (5) Hardware tests are gated by `PYGM_THYMIO_HW=1` (they send the
  LED-only program).
- **Real-robot findings:** none broke the export; program 4 was improved on the robot (armed by centre, stops at an obstacle,
  drives on by itself, backward disarms; a nested `if` inside the clear branch).
- **Open:** interface text for Send to Thymio is French + Polish only; nobody has clicked the menu item by hand; wireless
  dongle / second robot / Linux / macOS / opening an exported `.aesl` in Aseba Studio untried (`TODO.md`).

**2026-11-03 — Thymio simulator activity sheets (French), plus a ground-sensor fix.**
`docs/thymio_fiches/` — README + 8 progressive fiches (`fiche_N.fr.md`: buttons/LED, colours, motors,
proximity, ground, variables, timer, challenges) + `corrige.fr.md`. Only what the simulator really does
(no sound, mic, accelerometer, preprogrammed modes). Starter projects `examples/thymio_fiches_1..3`
(generated by `tools/gen_thymio_fiches_samples.py`; wall/tape sprites have a CENTRED origin because the
sim treats a solid instance as a rectangle centred on x,y). Every reference program lives in
`tools/thymio_fiches_solutions.py` and is run in the real GameRunner by `tests/test_thymio_fiches.py`;
`tests/test_thymio_fiches_docs.py` pins that the sheets name each action/event as the IDE shows it and keep
their accents. **Real bug found and fixed first (`5c2f1185`):** the ground sensors sampled the screen with
the robot's own shell already drawn on it (always ~988), so black tape/table edges were invisible;
`state.remember_floor`/`floor_frame` keep a robot-free copy of the frame (playground window the same).
Facts the sheets depend on: speed 30 = 1.2 px/frame (sim is ~12x faster than the robot at 200); a quarter
turn at (-30, 30) = 62 frames; ground sensors sit 40 px ahead of the centre; proximity reads ~2300 at
contact; robots pass through walls; the Thymio tab lists only Thymio events (**Create** is not there, so the
timer sheets start from Button Center). Action/event names are English in the IDE and stay English in the sheets.
Not done: PDFs/ODTs (`scripts/generate_tutorial_handouts_pdf.py` works on these files), English version,
other languages, a human trying the sheets with students.

**2026-11-03 (later) — The Thymio simulator is audible; fiche 8 "Les sons" (fiches renumbered: défis is now 9).**
`extensions/thymio/audio.py`: square-wave tones and eight factory-sound *jingles* (`SYSTEM_SOUNDS`, resemblances, NOT
the robot's recordings) through the pygame mixer; one reserved channel per robot at `CHANNEL_BASE` 4 (the micro:bit
owns 0-3); duration -1 loops a whole-cycle buffer until Stop Sound; **M mutes** every robot (only the first robot
toggles, because key_down reaches every robot). Handlers (`thymio_play_tone` / `_play_system_sound` / `_stop_sound`)
call it; the simulator still owns the state and the Sound Finished timing (jingle length = event time). Cached as
bytes only (a Sound/Channel dangles after pygame.quit). `tests/test_thymio_sound.py` runs the fiche-8 reference
programs in the real engine and reads the mixer channel's busy flag. **Not verified by ear** (headless dummy driver):
loudness (AMPLITUDE 4000, a guess like the micro:bit's), how the jingles sound, classroom use with many robots.
Desktop only; Thymio has no HTML5/Kivy renderer. `audio.forget()` must stop the voices or a looping tone leaks into
the next test. PDF/ODT of all sheets are committed in `docs/thymio_fiches/{pdf,odt}` (the ODT generator never
overwrites: delete an ODT to regenerate it).

**2026-11-20 — Climbable stairs in the 2.5D view (plan `docs/RAYCAST_STAIRS_PLAN.md`,
S0–S13 all done).** A non-solid object with **Set Floor Height** in its Create event
is a step; the raycast renderer switches, per room, from one wall hit per column to a
front-to-back *column walk* (risers, treads cast column-major at their own height,
walls clipped, billboards lifted/clipped) -- a room with NO step keeps the old code
byte-for-byte (a 768-frame old-vs-new proof was re-run after every unit). Climbing is
a pure extension frame hook (`climbing.py`: per-axis undo above `max_step`, eased
view, `raycast_floor_z` / `raycast_step_blocked` on every mover). Ported to HTML5
(verified in headless Chromium, parity to 1e-12) and Kivy (stub harness + real Kivy);
sample `raycast_5`. Also fixed on the way: the floor/ceiling eye-height mismatch
(S1), Kivy Begin/End Step handlers missing `dt` (`016f5424` -- every frame aborted
in exports using those events), and `tests/_real_kivy_game.py` reading
`export_as_image()` pixels upside down.
- **Landmines:** (1) reordering a float expression (`* (view_h / d)` vs
  `* view_h / d`, `a // b` vs `floor(a / b)`) changed pixels -- the identity proofs
  caught it; keep the original expressions. (2) HTML5's `registerFrameUpdate(fn,
  phase)` now has an `'after_collision'` phase; Kivy has only the after-collision
  `_ext_update__*` hook, so its climbing compares against the previous frame's
  snapshot. (3) **Browser tests run on this Linux box** without touching the
  project venv: `pip install --target <scratch>/pw312 --python-version 3.12
  --only-binary=:all: playwright` from any pip, `playwright install chromium`, then
  `PYTHONPATH=<scratch>/pw312` -- the micro:bit browser tests run that way too.
  `test_html5_multiplayer_owned_avatar.py::test_losing_the_host_keeps_the_players_own_avatar`
  is flaky here (real WebSocket close; fails ~1 in 5, also before these changes).
  (4) `export_as_image().texture.pixels` is TOP-down; `Fbo.pixels` is bottom-up.
- **Needs human eyes:** how climbing feels; stairs in a real browser and on a phone.

**2026-11-21 — Dead translations revived; every language caught up to French.**
`tests/test_dead_translations.py` (no used string left only as a vanished entry, any
context, all ten languages) and `tests/test_i18n_catchup.py` (no gap to French; no
language shows French text). Tool: `scripts/i18n_catchup.py {report|worklist|apply
[--replace]}`; plan/outcome `docs/I18N_CATCHUP_2026-11-21.md`. **Landmine:** a vanished
`.ts` entry's text is not necessarily in that file's language -- ru/sl held FRENCH
copies, and reviving them put ~60 French strings on screen; always check revived text
against the language. Nothing here has had a native-speaker read. **Second landmine (fixed the same day):**
`tr()` in a mixin or shared base class runs under the CONCRETE class's context
(`SpriteEditor`, `PyGameMakerIDE`), so a translation filed under the mixin's name is dead;
~150 strings showed English even in French. `code_usage()` now maps each mixin string to
its runtime classes and `propagate` copies translations there -- when adding a mixin
string, translate it under the concrete contexts (run `propagate`).
Third: `tr()` called on ANOTHER object (`ide.tr`, `self.ide.tr`, `panel.tr`) runs under
that object's class; the scan maps receivers via `RECEIVERS` in `scripts/i18n_catchup.py`, and a
new receiver fails `test_every_tr_receiver_is_known` until it is listed.

**2026-11-18 → 11-23 — Classroom startup failures; releases 1.6.1, 1.6.2 (withdrawn), 1.6.3.**
A student's IDE (Debian 12, French, release build) "closed right after opening" on every launch,
through logout/reboot/re-download, until the account was deleted. Real cause, found 11-23 on the dev
box via the new `~/.pygamemaker/crash.log` + gdb: **any non-English language + a saved MAXIMISED
window** segfaulted -- the startup LanguageChange deleted the main toolbar while Qt's restoreState
still pointed at it. Fix `9e12d68c`: `create_toolbar()` refills the ONE toolbar in place; never
delete it in `changeEvent`. Offscreen Qt can't reproduce it (no WM); `tests/test_language_change_keeps_toolbar.py`
replays the exact crashing layout on a real X display (skips in CI). Hardening shipped in 1.6.1:
per-user single-instance lock in `$XDG_RUNTIME_DIR` (was machine-wide `/tmp`), `SDL_NO_SIGNAL_HANDLERS`
so SIGTERM kills the IDE (SDL swallowed it), a damaged `config.json` is set aside
(`config.json.broken-*` + `startup_error.log`) and startup retried with defaults, faulthandler → `crash.log`.
- **1.6.2 is WITHDRAWN** (pre-release + warning in its notes; 1.6.1 made Latest): every download died at
  import -- `config/blockly_translations.py` loaded `blockly_block_i18n_<lang>` via
  `importlib.import_module(f"...")`, invisible to PyInstaller. Fix `bda2b0d4` (plain imports) +
  `tests/test_frozen_build_static_imports.py`. **Landmine: never import a module by a computed name in
  frozen code** (extensions/plugins excepted -- they are data-loaded). A local
  `venv/bin/python -m PyInstaller PyGameMaker.spec --distpath <scratch> --workpath <scratch>` build
  (~2 min) is the way to prove a packaging fix before tagging.
- **1.6.3 (`a46600e4`) is published and Latest; verified 2026-11-23**: the downloaded Linux build
  (reports v1.6.3) starts and stays up with a French config holding the crashing maximised layout
  (`CRASHING_GEOMETRY`/`CRASHING_STATE` in `tests/test_language_change_keeps_toolbar.py`) and with
  `{"language":"pt"}`. Only the human step remains: the teacher replaces the classroom downloads (and
  the stale v1.6.0 at `~/Bureau/PyGameMaker-Linux/` on the dev box). Windows/macOS builds were not
  launched by hand.
- **Stairs speed test limit raised 1.6x → 2.5x (+5 ms), decided 2026-11-23** after a human played
  `tools/perf_levels/stairs_speed` (generated by `tools/gen_stairs_perf_level.py`; S = stairs, F =
  the same room flat; yellow readout = work ms/frame): ~17 vs ~11 ms on the dev box, smooth at 60 fps.
  CI had measured a steady 2.0-2.2x and failed every run. The stairs code was NOT changed. (The other
  long-red test, Junior French tip clipping, was fixed in `64455e0a`.)

**2026-11-23 — Per-cell ceilings + seamless teleport: plan written, C0–C3 done.** Plan and resume
state: `docs/RAYCAST_CEILINGS_TELEPORT_PLAN.md` (owner took the recommended choice on D1–D5; next
unit **C4**, textured lowered ceilings, column-major like `cast_stairs_floor`). Done: Set Ceiling
Height action + `heights.build_ceiling_heights` (C1, `1907f921`), timing spike 1.16× (C2,
`4406faa8`), desktop two-clip walk `layout_column_ceilings` with lintels (C3, `2cba0471`).
Also new: hand-test levels `tools/perf_levels/stairs_speed` and `base_heights` (generators
`tools/gen_stairs_perf_level.py`, `tools/gen_heights_perf_level.py`; yellow readout = work
ms/frame via Clock.get_rawtime); stairs speed-test limit raised 1.6x → 2.5x (`4f048fde`).
Landmines from this session:
- **Frame-identity proofs on those levels: exclude the top ~30 rows.** The readout prints
  timings, so two runs of the SAME code differ there; everything below must match.
- **Opening a level in the IDE and running it can save it**, rewriting every file under
  `tools/perf_levels/<level>/` (once with an accidental extra wall). Their guard tests then
  fail locally; `git checkout -- tools/perf_levels/` restores them.
- **Spike/patch scripts must patch the LOADED renderer**: `importlib.import_module(
  "pygm_extension_raycast_2_5d.renderer")` after `load_all_plugins()` (it is imported lazily, so
  it is not in `sys.modules` yet).
- `config/ui_names/<lang>.py` is now the one place action names/descriptions/param text are
  translated (11 tables; pl/ja/zh have no `core.param_description`); the wiki reference
  generator reads it too. A new extension action bumps the count in
  `tests/test_extension_action_i18n.py`.
- Never chain `git commit` after a test run without checking its result (it happened once).

**2026-11-23 — Raycast ceilings + seamless teleport (plan `docs/RAYCAST_CEILINGS_TELEPORT_PLAN.md`, all units done).**
Set Ceiling Height (lowered ceilings, lintels, textured cast, billboards clipped, `raycast_ceiling_z`, view limit) and
Go to Room Seamlessly (marker-offset arrival), on desktop, HTML5 and Kivy; sample `raycast_6`; one commit per unit.
- **Plan corrections found by building it:** the arrival must be applied in `after_collision`, NOT the new room's first
  `before_step` (on desktop the room changes inside `update()` and the frame is drawn in the same iteration -- the
  test fails 4 ways with `before_step`); a movement "headroom" refusal is unnecessary (C1 already clamps every cell's
  ceiling to floor + eye + 4); the held keys belong to the camera INSTANCE, so they must be carried across the jump
  or a player holding Up stops at the junction; a corridor 1 cell wide cannot be entered by the 32 px player.
- **Landmines:** (1) in HTML5 an action fired from a *keyboard* event runs before the room's own step and has no
  gap, one fired from a Step/collision/alarm event does -- test the browser path with a step trigger; a mutation that
  survives means the test does not reach the path. (2) Kivy: the scene constructor already draws the first overlay
  frame after the Create events, so the arrival goes at the head of `_ext_overlay__raycast_2_5d`. (3) **The wiki
  action-reference generator, run bare on this box, drops every disabled extension** (152 actions instead of 188 and
  153 changed files): run it through a wrapper that forces extensions on and read `git diff --stat` before committing.
  (4) The tests' `_real_kivy_*` workers must drop pytest's `SDL_VIDEODRIVER=dummy` (Kivy gets no window under it).
- **Needs human eyes:** how `raycast_6` feels, on desktop, in a browser and on a phone.

**2026-11-23 (later) — Large 2.5D test level + two speed fixes it exposed.** `tools/perf_levels/large_junction`
(generator `tools/gen_large_junction_level.py`, guard `tests/test_large_junction_level.py` incl. a cell-by-cell
walkability check): two 48 x 48 rooms, three seamless junctions, stairs + low ceilings, ~1.1k / 2.4k instances,
22-32 ms/frame on the dev box. Measuring before building it found:
- **`b43352a1`: a camera stopped EXACTLY on a grid line in front of a ledge taller than the eye** (any stairs/ceiling
  room; raycast_6's gallery qualifies) made `_blit_tile_cached` scale each column's strip to ~10.8 million rows
  (~190 ms/frame while standing there). Strips over `MAX_STRIP_ROWS` (4096) are now one fill per texel. Desktop only.
- **`86476d4a`: per-instance per-frame costs.** Floor/ceiling maps are now reused while their geometry key is unchanged
  (they were rebuilt twice a frame from every instance); the micro:bit overlay hook returns before importing for
  instances with no extension state. 64 x 64: 25.1 -> 20.7 ms. Still O(instances) per frame and NOT changed: the wall
  map rebuild (a 2026-10-06 cache keyed on cell size alone left destroyed walls visible -- don't re-add that kind) and
  core's per-instance held-key update in `runtime/input_handler.py`.
- Both proven frame-identical on raycast_5, raycast_6 and the perf levels (scripted walk, frame hashes below the
  readout). The scratch harnesses (`frame_hashes.py`, `scale_spike.py`) are not committed; rewrite from the commit
  messages if needed.

**2026-11-30 — Window sizes, `raycast_7` (stairs building), `raycast_8` + the elevators plan (complete).**
- **One window-size rule** (`runtime/window_size.py`, used by desktop, HTML5, Kivy): a room shows at its
  own size; only a VIEWS room is clamped to the declared window. HTML5 used to lay the page out for the
  declared size (rooms of another shape were distorted) and never resized it on a room change.
- `raycast_7` (three storeys at real heights, stairs + Go to Room Seamlessly) and `raycast_8` (a lift
  built from known actions; plan `docs/RAYCAST_ELEVATORS_PLAN.md`, E0-E8 done) are generated by
  `tools/gen_raycast_7_building.py` / `gen_raycast_8_lift.py` (gen8 imports gen7's layout).
- **Ride rule** (`climbing.py` + both ports): a floor moving under a standing camera by ≤ `max_step`
  carries the view; the seamless arrival carries its memory (`ride_target`).
- Landmines found: (1) a solid object's SPRITE is its collision box AND decides its raycast wall role --
  a 64-px texture as `obj_wall`'s sprite made 64-px walls that shoved the player; (2) HTML5: a jump fired
  from a STEP event runs one Step in the new room before the arrival, at the room's authored start
  (a key-fired one doesn't); (3) the Kivy generator dropped the ELSE of an If with an empty THEN and left
  a bare `if` (fixed `fc690106`); (4) Kivy globals live on the running app: a test without one gets
  silent 0s (give `main._game_app` a stand-in with `.globals`); (5) HTML5 and Kivy run 60 steps/s while
  desktop runs `room_speed` (30 in these samples), so step-counted logic is 2x faster there -- not fixed,
  stated in the guide. Nobody has played raycast_7/8 by hand yet (QA checklist items).

**2026-12-14 — Web editor (`web/`, plan `docs/WEB_IDE_LITE_PLAN.md`): W10–W13 done, nothing published.**
The plan's "Where to pick up" is the resume state (next candidates, and how to set up the browser tests on a new
machine). W10: ten interface languages (`web/src/i18n/<lang>.js`, action/event names generated from the desktop's
tables). W11: *Export game* = the desktop HTML5 export's single file, byte-identical. W12: every tutorial 2–4
checkpoint round-trips web → desktop unchanged (`tools/compare_projects.py`); Chromium + Firefox pass, WebKit
needs `sudo playwright install-deps` on Linux. W13: `docs/WEB_HOSTING.md`, `web/serve.py`, a **manual-only**
Pages workflow (`.github/workflows/web-pages.yml`), wiki `Web-Editor` (+ `_fr`).
- **Published 2026-12-15** (owner approved): Pages enabled (source *GitHub Actions*), the editor is at
  https://gabe1290.github.io/pythongm/, wiki pushed. Re-running *Publish web editor* or `sync_wiki.sh push` still
  needs the owner's explicit approval each time.
- **Landmines:** the browser tests **skip silently** without Playwright and `node` -- read `-rs`. The editor never
  runs from `file://` (Chromium blocks the modules; Firefox cannot fetch data): use `web/serve.py`, which also
  stops Windows' registry from serving `.js` as `text/plain`. `test_web_app_browser.site` is function-scoped; a
  module-scoped page fixture needs `test_web_bundle.site`. A server's `shutdown()` blocks forever if
  `serve_forever()` never started (a test once hung 300 s that way).
- **Found on the way:** the Breakout reference project used the alias `end_game`, which no block represents
  (fixed to `game_end`, the End Game block's action); the Breakout lesson names the wrong toolbox categories
  (`TODO.md` "Tutorials", not fixed). No native speaker has read any web catalogue but French.

**2026-12-16 — Web editor laid out like the desktop (plan `docs/WEB_DESKTOP_LOOK_PLAN.md`, U0–U8 done),
published the same day** (Pages run 49833961940, live wiki `1c4dbba`); any re-run of *Publish web editor* or
`sync_wiki.sh push` still needs the owner's go-ahead. Toolbar of SVG icons with the desktop's
names (*Test Game*, *Save Project*…, `web/src/icons.js`) and a ☰ menu (language, theme); asset tree
(`asset_tree.js`: click opens, + per category, right-click / long-press menu); Properties pane (Rename / Delete,
an open room's size and colour); editor tabs with a Welcome tab (one live editor); resizable panes (`panes.js`);
Default / Light / Dark themes as CSS variables from `docs/web_look/colors.json` (`theme.js`, plus an inline head
script — keep the two in step, a test pins it); under 1100 px the tree and Properties become drawers
(`drawers.js`). Blockly stays dark in every theme, as on the desktop. Lessons 1–2 (EN + FR) were rewritten for
the layout; `WEB_LESSONS_PLAN.md` resumes at **L3**.
- **Browser tests need an English locale on a French box:** `LANG=en_US.UTF-8 LANGUAGE=en
  PYTHONPATH=<scratch>/pw python3 -m pytest tests/test_web*.py -q` (Playwright installed with
  `pip install --target <scratch>/pw playwright`). Otherwise ~24 tests that `goto(site)` without `?lang=en`
  see French and fail. Node is not installed: 28 skips are expected.
- **The Node tests in `web/test/*.test.js` run ONLY in the publish workflow** (`web-pages.yml` runs `node --test`
  before deploying), never on this box -- the first 2026-12-16 publish failed there because a word that is the
  same in English and French (`menu`) was not in `i18n.test.js`'s SAME list. After adding or renaming catalogue
  words, check that list by hand (or install Node) before asking to publish.
- **Landmines:** `.pane[hidden]` needs `display:none !important` (a pane's own `display:flex` beats `hidden`);
  the tree's context menu is appended to `<body>`, so code that closes things on an outside click must treat
  `#treeMenu` as inside; renaming a catalogue word breaks the lessons' `<span class="ui">` checks, the wiki page
  test and several browser tests at once — grep `tests/` and `web/lessons/` for the old word first.

**2026-12-16 (later) — Web lessons L1–L6 done (plan `docs/WEB_LESSONS_PLAN.md` closed), published the same day**
(owner approved: Pages run 49920592155, live wiki `02bf32f`). Any re-publish still needs the owner's go-ahead. - **Fixed on the way:** Test Game's iframe lacked `allow-modals`, so every game dialog (Show message, high-score
  table, End Game's "Game Over") was silently dropped and an ended game froze (`6fd29ed4`); room-editor painting
  now fills every square along a quick stroke and skips squares an instance already covers, as the desktop does
  (so 32 x 16 bricks drag cleanly on a 16 px grid); a Parent drop-down (`web/src/object_parent.js`, no loops).
- **Lesson facts:** with the lesson panel open on a 1500 px screen only ~450 px of a 640 px room is visible (the
  lessons say to scroll); Breakout keeps the pictures' centred origin like the desktop lesson
  (`_same_game(..., origins=False)`). Lesson pages were generated by throwaway scripts; edit the HTML in
  `web/lessons/<lang>/` directly and run `tools/gen_web_data.py`.
- The scratchpad Playwright install does not survive; reinstall with `pip install --target <scratch>/pw
  playwright` + `PYTHONPATH=<scratch>/pw python3 -m playwright install chromium` before the browser tests.

**2026-12-18 — Classroom cleanup (`docs/CLASSROOM_PROJECTS_PLAN.md`, all units ticked).** `samples/` is now
`examples/` (list: `examples/index.json`; rules: `utils/examples.py`, `utils/recent_projects.py`). An example opens
as a scratch copy that never enters Recent; Save makes it a project. A new project has **no room** (new rooms are
640 x 480); template rooms flagged `end_room` never start the game. The web editor deliberately keeps a starter
`room0`, and so do its lessons. The Tutorial 1 student handout ODT/PDF is hand-exported: a human must update it
for "create a room". Nothing published (wiki, Pages). IDE tests that open examples must patch `documents_dir` in
both `utils` and `core.ide._project_actions`, or they touch the real Documents folder.

**2026-12-21 — Drawing sprites and backgrounds in the web editor (plan `docs/WEB_PAINT_EDITORS_PLAN.md`): P0–P11 all done,
published the same day** (Pages run 50816148042, live wiki `3aada4c`). Any re-publish still needs the owner's go-ahead.
- **Browser tests on a new machine:** `pip install --target <scratch>/pw playwright`, then
  `PYTHONPATH=<scratch>/pw python3 -m playwright install chromium firefox`; run with `LANG=en_US.UTF-8 LANGUAGE=en
  QT_QPA_PLATFORM=offscreen PYTHONPATH=<scratch>/pw`. Without Playwright they skip silently (`-rs`). The whole web set
  takes ~7 minutes in one process; split `tests/test_web*.py` over 7 parallel pytest processes for ~90 s.
- **No Node needed:** `tools/run_web_node_tests.py` runs `web/test/*.test.js` in Chromium. Do it after touching
  `web/src/i18n/` or a word, or the publish workflow is the first to notice.
- **Landmines:** a test that builds a Qt editor must set `widget.is_modified = False` before disposing it (a hidden
  "save?" box hangs the run); anything reading `project.files` awaits `project.settled()` first (pictures are written a
  moment after a stroke); a "deliberate mistake" that is a JavaScript syntax error makes every test time out and proves
  nothing; after editing `web/lessons/**` run `tools/gen_web_data.py`.

**2026-12-22 — The web editor works offline and installs (plan `docs/WEB_OFFLINE_PLAN.md`, OF0–OF7 all done,
published 2026-12-22: Pages run 51052657058, live wiki `70961e9`).** Service worker `web/sw.js` + generated list `web/data/offline.json` (`tools/web_offline.py`);
"new version" notice with Reload (draft kept, tab reopened); Offline mark and ☰ status; manifest + icons
(`tools/web_install.py`); opt-in offline Python (`tools/web_pyodide.py`, `web/src/python_offline.js`). Publishing
the site and the wiki needs the owner's approval, as always.
- **Two HTML5 engine bugs fixed on the way (desktop export too):** since 2026-08-21 no Python game worked in
  HTML5 (Create ran before Pyodide was ready; a Python room now waits, `_waitingForPython`), and the desktop's
  "embed Python" export never started Python in a real browser (Pyodide passes a URL object to fetch).
- **Landmines:** the Pyodide files (~14 MB) are NOT in git: `web/data/pyodide/` is git-ignored, filled by
  `tools/web_pyodide.py --site _site` in the publish workflow (pinned SHA-256 read from
  `export/HTML5/pyodide_bundle.py`) or `--web` locally; the real-Pyodide browser tests skip without
  `~/.pygamemaker/pyodide_cache/`. Headless Chromium's `Page.getInstallabilityErrors` says "no errors" even with
  no manifest (useless); `test_web_install.py` checks the parsed manifest instead. A manifest `"id": "./"`
  resolves against the ORIGIN. The worker is off on 127.0.0.1/localhost unless `?sw=on` (tests use it). Two
  publishes in the same second look unchanged to the test server (it compares file dates to the second).

**2026-12-25 — Kivy export: sprite origins and room scale (plan `docs/KIVY_ORIGIN_SCALE_PLAN.md`, K0–K9 done).**
- **The model:** a Kivy `GameObject`'s `x`/`y` is the drawn picture's bottom-left (y up). The author's
  coordinates (origin point, y down) exist only through `_gm_x()`/`_gm_y()`/`_set_gm_x()`/`_set_gm_y()`
  (and `_kivy_x`/`_kivy_y` for a point). Any generated code or engine method that means "the author's x"
  must go through them; collision boxes, picture rectangles and extension geometry stay in picture space
  (the desktop's `_sprite_top_left`), which is why the raycast/Block World ports needed no change.
- **The proof tool:** `tools/compare_kivy_desktop.py <example or project folder> --steps N` runs the first
  room on the real desktop GameRunner and on the generated export under real Kivy and prints the first
  differing step (author x/y, picture corner, drawn size, views). `tests/test_kivy_desktop_trace.py` builds
  small synthetic projects for it (`Project`/`act` from `tools/tutorial_reference_projects.py`). Use it for
  any Kivy position/collision change instead of reasoning about y-flips.
- **Found on the way and fixed:** room placement used the grid size for every sprite's height; the views
  camera started at the room's bottom; Kivy never fired Outside Room; Snap to Grid/Destroy at Position/
  Jump to Random measured the widget corner; a picture moved without speed kept drawing at its old place.
- **Open (TODO.md Export):** a 1.5-px gravity landing difference; the desktop's own inconsistent scale rules
  (drawn from the top-left, collisions unscaled, mouse box scaled) which Kivy copies; no target runs
  Intersect Boundary. `draw_sprite` ignores the origin on the desktop, so Kivy matches it as is.
