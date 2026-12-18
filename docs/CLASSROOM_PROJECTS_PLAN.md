# Classroom-friendly examples, tutorials and recent projects

Status: PLAN, written 2026-12-18. Nothing implemented yet. Resume state = the checkboxes in
"Units" below.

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

Recommendation: **keep the two top-level folders** `Tutorials/` and `samples/` (renaming would touch
the spec, ~100 tests, tools, 9 wiki languages, every README), and make the separation *explicit* instead:

- `samples/index.json`: one manifest, replacing the `SAMPLE_PROJECTS` list in `welcome_tab.py`:
  `{folder, title, theme, edition_min, needs_extension}`. Single source for the Welcome dialog, the
  edition filter, the guides dialog and tests.
- Every example is a plain folder with `project.json`; tutorial assets that a lesson needs live under
  `Tutorials/<lesson>/assets/` only (a test already checks this exists).
- A guard test: nothing in `Tutorials/` is a project, nothing in `samples/` is a lesson page.

If you really want a rename (for instance `samples/` to `examples/`) it is a separate mechanical unit, U9 below.

### 3.6 Migration of what students already have

- On first start after the upgrade, find folders in `<Documents>/PyGameMaker Projects` that are
  **byte-identical to a bundled example** (same file hashes as `samples/<name>`, ignoring the
  `_2`, `_3` suffix). These are untouched copies.
- Prune them from Recent immediately (no files touched).
- Offer once: "We found N unmodified example copies. Move them to `PyGameMaker Projects/Old examples`?"
  Move, never delete (the existing asset-Trash design principle). "No, thanks" is remembered.
- A copy with any difference is treated as the student's own work and left alone.

## 4. Units (one commit each, full relevant tests, then push to `main`)

- [ ] **U0** Write `tools/classroom_projects_audit.py`: counts untouched example copies and recent
      entries in a given Documents folder + config. Used by the migration and the QA checklist. Test with a tmp tree.
- [ ] **U1** `samples/index.json` manifest + loader (`utils/examples.py`); `welcome_tab`,
      `SampleDocsDialog`, `filter_samples_for_edition` read it. Behaviour-identical (proof: old list == new list for all three editions). Guard test for 3.5.
- [ ] **U2** Scratch folder: `open_example()` replaces `_promote_samples_to_working_copy` on the
      load path; `.pygm_example` marker; scratch wiped at start. Keep the old function until U3 lands.
- [ ] **U3** Save-as flow for examples (title bar text, Save intercept, closing prompt, marker
      removal, Recent entry on success). Tests: save does not touch scratch; second click gives a fresh copy; the bundle stays byte-identical.
- [ ] **U4** Recent rules (3.3): stop recording examples/scratch; drop missing folders; last-saved
      time in the Welcome rows; File menu and Welcome share one reader. Test every entry path (New, Open, Recent, zip, drag).
- [ ] **U5** Examples dialog (search, theme groups, README, "Show all") + the three levels and
      `build_profile.json` keys; `File > Open Example...`. Translations for the new strings in all 10 languages (`scripts/i18n_catchup.py`).
- [ ] **U6** Beginner curated list (needs your choice, Q2) and "Try a sample game" becomes "Examples".
- [ ] **U7** Migration (3.6) with the confirm dialog; idempotent; tests against a fabricated Documents tree.
- [ ] **U8** Docs: teacher guide section "Setting up a classroom machine" (build_profile keys, how to
      lock), wiki page EN + FR, `docs/RELEASE_QA_CHECKLIST.md` entries, CHANGELOG, CLAUDE.md note.
- [ ] **U9** (only if you want the rename, Q1) `samples/` to `examples/` mechanical move.
- [ ] **U10** (optional, Q5) machine-wide classroom file (`/etc/pygamemaker/classroom.json`,
      `%ProgramData%\PyGameMaker\classroom.json`) read before the per-user config, so one teacher edit
      covers every student login without re-downloading a build.

U1 to U4 is the core: after it, examples no longer pollute Recent or Documents. U5/U6 reduce the
distraction. U7 cleans what is already there.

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

## 6. Open questions (recommended default in bold)

- **Q1** Rename `samples/` to `examples/`? **No**, keep the folder, say "Examples" in the UI (U9 stays unscheduled).
- **Q2** Which ~8 examples does Beginner list at the top level? **Proposal: maze_1, plateforme_1, match3_1, views_1, treasure, sky_strike_1, microbit_1, fichier_1**, the rest under "Show all". Tell me if you prefer others.
- **Q3** Does a brand-new project that was never saved or edited belong in Recent? **Yes** (it is the student's), but drop it from Recent at the next start if it still has no objects, rooms or sprites.
- **Q4** Default level for the compiled Beginner build: **`collapsed`**.
- **Q5** Do you want the machine-wide classroom file (U10), or is baking `build_profile.json` into the download you hand out enough? **Start without it.**
- **Q6** Should a student be able to open an example's *project* at all (as opposed to just playing it)? **Yes, as in 3.2**, because reading finished block programs is how they learn.
