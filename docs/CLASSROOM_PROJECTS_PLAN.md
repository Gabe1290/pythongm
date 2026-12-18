# Classroom-friendly examples, tutorials and recent projects

Status: PLAN, written 2026-12-18, decisions taken 2026-12-18 (section 6). Nothing implemented yet.
Resume state = the checkboxes in "Units" below.

Two parts: **A** keeps examples and tutorials out of the student's own work; **B** changes what a
fresh project contains (no room, 640 x 480 rooms) and rewrites the tutorials that depend on it.

## 1. The problem, in the teacher's words

In class, students are distracted by the long list of examples. If they open a few, the Recent
Projects list fills up with them, and nothing tells the projects a student *worked on and saved*
from the ones they merely *visited*. Each student has a personal login, so every setting (and
`~/.pygamemaker/config.json`) is already per student. That is good and stays.

## 2. What the code does today (verified 2026-12-18)

| Fact | Where |
|---|---|
| Opening any example **copies it** into `<Documents>/PyGameMaker Projects/<name>`, then `<name>_2`, `_3`... on every further click. The copy is a real project from that moment. | `core/ide/_samples.py` `_promote_samples_to_working_copy`, called from `load_project` |
| Every successful `load_project` calls `add_to_recent_projects`, so the copy goes into Recent at once, whether or not the student ever saves anything. | `core/ide/_project_actions.py` lines 66, 157, 169 |
| Recent is stored as `recent_projects` in the per-user config (limit 10, Welcome tab shows 8, the File menu shows 10). It stores paths only: no "saved by the student" notion. | `utils/config.py`, `widgets/welcome_tab.py` `_populate_recent_list`, `core/ide/_menu_builder.py` |
| The dev box's Documents folder already shows the result: `fichier_1`, `fichier_1_2` ... `fichier_1_7`, mixed with real work. | `~/Documents/PyGameMaker Projects` |
| Welcome tab "Choose a sample" is one dropdown, filtered by edition. Beginner still lists ~25 entries (`sample_folders` in `config/editions.py`); Advanced/Development list all ~55. | `widgets/welcome_tab.py` `SAMPLE_PROJECTS`, `filter_samples_for_edition` |
| Tutorials (`Tutorials/`, HTML lessons) and examples (`samples/`, projects) are already two separate top-level folders, both bundled by `PyGameMaker.spec`. Some lessons point at asset folders (`Tutorials/04_breakout/assets/`). | `PyGameMaker.spec` lines 224, 231 |
| A teacher's lever for a whole install exists, but only for the *edition* and *extension defaults*: `build_config/build_profile.json`. Everything else is per user. | `utils/build_profile.py` |

So the real mix-up is not in the bundle (two folders already) but **on the student's disk and in
their Recent list**: the same place holds their own games and throw-away copies of examples.

## 3. Design

### 3.1 Vocabulary (three kinds of content, kept apart everywhere)

1. **Tutorials**: read-only lessons shipped with the IDE (`Tutorials/`). Never copied, never in Recent.
2. **Examples** (today's "samples"): read-only finished games shipped with the IDE (`samples/`).
3. **My projects**: what the student created or saved. Only these appear in Recent.

The UI says "Examples", not "samples", consistently (translation strings already exist for the
names; the heading "Try a sample game" changes).

### 3.2 Opening an example does NOT create a project

- Opening an example copies it to a **scratch folder** in the user's own area, outside Documents:
  `~/.pygamemaker/examples_scratch/<name>/` (rebuilt fresh from the bundle on each open, so a
  second click never gives `_2`, `_3`). A marker file `.pygm_example` inside records the example name and the IDE version.
- A project loaded from scratch is **not** added to Recent and the File menu / Welcome list never shows it.
- The title bar says "Example: maze_1 (not saved)". The Play / Test Game button works as normal.
- **Save** on an example does not write into scratch. It becomes **Save As...**: a short dialog
  "This is an example. Save your own copy to keep your changes", defaulting to
  `<Documents>/PyGameMaker Projects/<name>` (suffix only if that name exists). After it, the project is
  a normal one: marker removed, added to Recent.
- Closing an example with edits asks the usual "Save changes?", whose Save leads to the same Save As.
- Scratch is wiped at IDE start (and on explicit "Close project") so it cannot grow.
- A student who wants to keep working on an example reaches it through the same path as a new project: one deliberate Save As.

### 3.3 Recent means "mine"

- A project enters Recent only when: created with *New project*, saved, saved-as, or opened from
  disk through *Open* or *Recent* (it is already a project).
- Never for examples (3.2), and never for the bundled folders.
- A *created* project that the student never saved: today New already writes the folder, so it
  stays in Recent (it is theirs). Open question Q3 asks whether an untouched empty new project should count.
- Welcome list rows show the **last saved** time (from `project.json` mtime) so a student can tell
  today's work from last month's. Rows whose folder is gone are dropped instead of staying dead.
- Welcome tab keeps 8 rows; the File menu keeps 10; both read the same list (no change to storage format, so downgrades keep working).

### 3.4 Fewer examples on screen (classroom mode)

Three levels, set by the teacher once and stored where a student cannot undo it by accident:

| Level | Welcome tab shows | Typical use |
|---|---|---|
| `all` | the dropdown, as today | home, advanced |
| `collapsed` (new default for Beginner) | one quiet "Examples..." button opening a dialog with a search box, grouped by theme (Maze, Platform, 2.5D, Network...) and each with its README | normal class |
| `hidden` | nothing; File > Open Example... remains for the teacher | exam, "build your own" day |

- Where it is set: `build_config/build_profile.json` gets `"examples": "all|collapsed|hidden"`
  (new key; the compiled IDE already reads this file, and a download is installed once per machine
  by the teacher). A student's Preferences > Display can *lower* the level but, in a profile with
  `"examples_locked": true`, cannot raise it.
- Beginner's `sample_folders` shrinks to a short, curated list (about 8) in a single place; the rest stay reachable at
  `collapsed` through "Show all examples" in the dialog (Q2).
- The **tutorial** list is unchanged (already edition-gated), so tutorials are the first thing a
  Beginner sees, examples the second.

### 3.5 Bundle layout ("stored explicitly in separate folders")

Decided: `samples/` becomes **`examples/`**, next to `Tutorials/`. Two top-level folders, one meaning each.

- The rename is the FIRST unit (U1), mechanical and alone in its commit, so that everything after
  it uses one name: `PyGameMaker.spec` (line 231), `core/ide/_samples.py`, `widgets/welcome_tab.py`
  (`SAMPLE_PROJECTS` paths), `config/editions.py`, `tools/` (generators, smoke runner,
  `verify_desktop_export.py`), ~100 tests, `scripts/`, docs, READMEs, wiki links, `web/` data
  generation. Method: `git mv`, then a word-boundary sweep for `samples/` and `"samples"`, then the whole suite.
  Python identifiers (`_samples_dir`, `SamplesMixin`) are renamed in a second, separate commit.
- Old paths that users may have stored (a Recent entry or a config value containing `.../samples/...`)
  are already handled by `_strip_samples_from_recent_projects`; it learns the new name too.
- `examples/index.json`: one manifest replacing the `SAMPLE_PROJECTS` list:
  `{folder, title, theme, edition_min, needs_extension}`. Single source for the Welcome dialog, the
  edition filter, the guides dialog and the tests.
- Tutorial assets a lesson needs live under `Tutorials/<lesson>/assets/` only. Guard test: nothing in
  `Tutorials/` is a project; nothing in `examples/` is a lesson page.

### 3.6 Migration of what students already have

- On first start after the upgrade, find folders in `<Documents>/PyGameMaker Projects` that are
  **byte-identical to a bundled example** (same file hashes as `samples/<name>`, ignoring the
  `_2`, `_3` suffix). These are untouched copies.
- Prune them from Recent immediately (no files touched).
- Offer once: "We found N unmodified example copies. Move them to `PyGameMaker Projects/Old examples`?"
  Move, never delete (the existing asset-Trash design principle). "No, thanks" is remembered.
- A copy with any difference is treated as the student's own work and left alone.

## 4. Units (one commit each, relevant tests, then push to `main`)

### Part A: examples, Recent, classroom mode

- [x] **A0** `tools/classroom_projects_audit.py`: counts untouched example copies and recent entries
      in a given Documents folder + config (used by the migration and the QA checklist).
- [x] **A1** Rename `samples/` to `examples/` (mechanical, whole suite green). A1b: rename the Python
      identifiers.
- [x] **A2** `examples/index.json` manifest + loader (`utils/examples.py`); Welcome tab, guides
      dialog and `filter_samples_for_edition` read it. Proof: old list == new list for all editions.
- [x] **A3** Scratch folder: `open_example()` replaces `_promote_samples_to_working_copy` on the load
      path; `.pygm_example` marker; scratch wiped at start.
- [x] **A4** Save-as flow for examples (title bar text, Save intercept, close prompt, marker removal,
      Recent entry on success). Tests: Save never writes scratch; a second click gives a fresh copy;
      the bundle stays byte-identical.
- [x] **A5** Recent rules (3.3): no examples, drop missing folders, last-saved time, one shared
      reader; an empty never-edited new project leaves Recent at the next start (Q2). Test every
      entry path (New, Open, Recent, zip, drag).
- [x] **A6** Examples dialog (search, themes, README, "Show all") + the three levels and the
      `build_profile.json` keys (`examples`, `examples_locked`); `File > Open Example...`; translations
      in all 10 languages.
- [x] **A7** Beginner top level = maze_1, plateforme_1, match3_1, views_1, treasure, sky_strike_1,
      microbit_1, fichier_1; "Try a sample game" becomes "Examples"; default level `collapsed` in
      the compiled Beginner build.
- [x] **A8** Migration (3.6) with the confirm dialog; idempotent; tests on a fabricated Documents tree.

### Part B: a fresh project has no room, rooms are 640 x 480

- [x] **B0** Inventory (no code): every place that creates a room or assumes one exists
      (see section 7), written into this file.
- [x] **B1** `create_default_project` stops creating `room0`: `rooms: {}`, `room_order: []`, no
      `starting_room`. Project window size 640 x 480 (was 1024 x 768, `core/project_manager.py:1767`).
      Existing projects are NOT touched. Templates (`resources/templates/`) that ship a room keep it.
- [x] **B2** Default size of every NEW room = 640 x 480: `core/asset_manager.py:344`, `core/ide/_assets.py:516`,
      `editors/room_editor/__init__.py:42,281`, `editors/room_editor/room_canvas.py:41`, the
      project-manager fallback at `:1561`; the background-import fallback at `asset_manager.py:1104`
      (those say 1024x768 too). Loading an existing room with no width still falls back to what it had
      before, so old projects look the same.
- [x] **B3** A project with no room must not crash or silently do nothing: Test Game / Export / Play show
      "Create a room first (right-click Rooms, then New)", the Rooms folder in the tree shows a hint
      row, and the runner, HTML5 and Kivy exports refuse an empty project with the same message
      (`GameRunner.find_starting_room` returns None today and logs only). Translations in 10 languages.
- [x] **B4** The first room created in an empty project becomes the start room (`room_order[0]`);
      deleting the last room returns to the empty state cleanly (test for `_rooms_loaded_this_session`
      resurrection, see the 2026-06-12 audit note on emptied rooms).
- [x] **B5** Tests: update the ~78 test files that mention `room0` (most build their own project, only
      those calling `create_default_project` / relying on `room0` existing change; do NOT delete assertions).
- [x] **B6** `tools/tutorial_reference_projects.py` already builds 640 x 480 rooms; add a check that each
      reference room matches what the rewritten lesson tells the student to set.

### Part C: tutorials and handouts rewritten for Part B

The lessons today say "a room already exists, rename `room0`, set its size" (27 HTML pages in 10
languages mention `room0`; 12 handout sources and 22 wiki pages too; several lessons also set
non-default sizes: Tic-Tac-Toe 480 x 480, Sokoban 320 x 320, Lunar Lander and others). New rule for
every lesson: **"Create the room" is an explicit first step** (name it, accept 640 x 480 unless the
game needs another size, and say why), and any later room-size step says "change the size to ...".

- [x] **C0** House rule (one paragraph, in `docs/TUTORIAL_HANDOUT_WORKFLOW.md`): the standard sentence
      for creating the first room, its translation in each language, the room-name convention
      (`room_<game>`), and which lessons override the size.
- [x] **C1** Tutorial 1 (Getting started), EN + FR first: pages 03 and neighbours, the student
      handout (**hand-exported ODT/PDF, fenced: a human re-exports it**, see 2026-09-25 note), worksheet, teacher guide, screenshots that
      show an existing `room0` (list them in B0).
- [x] **C2** Lessons 02 to 10 and 15, 16 (EN + FR): the `room0` pages, then the same pages in
      de, es, it, pl, pt, ru, sl, uk using the generator technique used for Sokoban/Breakout.
- [x] **C3** Raycast and micro:bit lessons (11 to 14, 17): same check; only edit pages that rely on an existing room.
- [x] **C4** (decision: the web editor keeps its starter `room0`, 640 x 480; its own lessons still say rename) Web editor (`web/`): does its New project create a room? Align it (plan W-lessons L1 to L6
      text and `web/src` project creation), and regenerate `tools/gen_web_data.py`.
- [x] **C5** Wiki pages (22 mention `room0`) and generated handouts via `scripts/build_teacher_wiki.py`;
      never hand-edit generated files. Publishing the wiki still needs your explicit go-ahead.
- [x] **C6** Guard tests: no lesson page says "rename `room0`"; every lesson that uses a project tells
      the student to create a room before using one; every lesson's stated room size equals its reference project's.
- [x] **C7** Docs: CHANGELOG, `docs/RELEASE_QA_CHECKLIST.md` (create a new project and confirm the
      empty-room message), teacher guide "Setting up a classroom machine", CLAUDE.md note.

Order: **A1, A2, then B (B0 to B5) and A3 to A5 in parallel-by-turn, then A6 to A8, then C.** B must land
before any lesson text changes, because the lessons describe the new behaviour. Build number / release:
A and B together make a release (the 1.7.0 candidate); C ships in the same one or the lessons will
contradict the IDE.

## 5. Risks and landmines

- **Tests rely on the promote behaviour.** Grep `tests/` for `_promote_samples_to_working_copy`,
  `PyGameMaker Projects` and `recent_projects` before U2; update, don't delete, the assertions.
- **Examples with relative assets** (`samples/*/` read `../` paths?): scratch must be a full
  `copytree` like today, not a symlink (also Windows without admin).
- **Examples that need two instances / extensions** (reseau, fichier_1, thymio) keep working from
  scratch; `PYGM_NET_*` env flows use the project path, not Documents.
- **Zip projects and drag-and-drop** enter through `load_project`: the single chokepoint in 3.3 must cover them.
- **A student saving over scratch by accident** is prevented by the Save intercept; guard with a test that fails if any code path writes under `examples_scratch` except the copy step.
- **Home directories on a network mount** (this school's `~/Documents` is a CIFS share): scratch
  goes in `~/.pygamemaker` which may be slower. Measure on a school machine (open an example, time it). If slow, fall back to `tempfile.gettempdir()`.
- **Nothing replaces human eyes**: the Welcome tab and the Save-as dialog need a real look in
  German/French/Polish (long labels) before release.

## 5b. Extra risks from Part B

- Tests and tools that call `create_default_project` and then reference `rooms['room0']` break at once (B5).
- A lesson step that says "open the room" now fails on a project with no room: C2 must reread every lesson for that, not just `grep room0`.
- Templates, the Welcome "New project" dialog and the web editor each have their own creation path (B0 lists them); a miss shows as an inconsistent first minute for the student.
- Hand-exported Tutorial 1 handouts cannot be regenerated by script (C1).
- 640 x 480 is smaller than the old 1024 x 768: the Test Game window and the room editor's default zoom are re-checked by eye.

## 6. Decisions (2026-12-18) and remaining questions

Decided by the owner:

1. Beginner top-level examples = maze_1, plateforme_1, match3_1, views_1, treasure, sky_strike_1, microbit_1, fichier_1; the rest under "Show all".
2. A new project the student never touched stays in Recent, and leaves it at the next start while still empty.
3. The teacher's settings come only from the downloaded build (`build_profile.json`); no machine-wide file.
4. `samples/` is renamed `examples/`.
5. The compiled Beginner build defaults to `collapsed`.
6. A new project contains NO room; the default size of a new room is 640 x 480; the tutorials are rewritten to match.

Still open (small, default proposed):

- **Q7** "Never touched" for an empty project (decision 2): **no objects, no rooms, no sprites, no sounds**.
  With decision 6 a new project is empty by construction, so it leaves Recent until the student adds something.
- **Q8** Should the New Room dialog offer common sizes (640 x 480, 800 x 600, 320 x 320, custom)? **Yes, a short drop-down, default 640 x 480.**
- **Q9** Does the project window size (`window_width/height`) follow the first room? **It already does (a room shows at its own size, only a views room is clamped), so default it to 640 x 480 and leave it.**
- **Q10** Release number for A + B + C together? **Next minor (1.7.0).**

## 7. B0 inventory seeds (to be completed in B0)

Places that create or default a room: `core/project_manager.py:1781` (room0), `:1561` fallback,
`:1767` window size; `core/asset_manager.py:344,1104-1115`; `core/ide/_assets.py:516`;
`editors/room_editor/__init__.py:42,281`; `editors/room_editor/room_canvas.py:41`;
`resources/templates/*`; `web/src` project creation; `tools/` generators (they build their own
projects, unaffected). Places that assume a room exists: `runtime/game_runner.py:606`
`find_starting_room`, exporters' start-room lookup, `core/asset_manager.py:566` (rename of the start
room), the Welcome-tab "New project" flow.
