# maze_3 course — plan

Written 2026-12-05 from the owner's draft notes ("Maze 3 – level by level"):
a complete course built on `examples/maze_3`, one lesson per level, each
lesson explaining in detail the programming behind every feature that level
introduces. This file is the plan **and the resume state**: work the units
at the bottom in order, one commit + push per unit, and tick the box with
the commit hash.

## Decisions (owner, 2026-12-05)

| | Decision |
|---|---|
| Format | **Printable handouts** in `docs/handouts/`, like tutorials 01–16: per lesson a student handout, a worksheet, an answer key and a teacher guide, generated into wiki pages + PDF + ODT by `scripts/build_teacher_wiki.py`. |
| Languages | **French and English**, kept in structural parity (existing tests). French names actions, events and objects exactly as the French IDE shows them (`config/ui_names/fr.py`, e.g. « Si salle suivante existe »). |
| Approach | **Study, then modify.** Students open the finished maze_3, explore the level's objects and events with the handout, answer questions, then change or extend something. No rebuild from scratch. |

## What maze_3 contains, level by level (verified against the project)

Read from `examples/maze_3/objects/*.json` and `rooms/*.json` on 2026-12-05
(not from memory). Room speed 30 everywhere; levels are 480×512 (480×480
maze + a 32-px status strip); the start room is 480×480.

### Start room (`room_start`) — new: `controller_start`
- `controller_start` (no sprite, invisible) — **Create**: Set Score 0,
  Set Window Caption (score/lives captions), Set Lives 3, Play Sound
  `sound_background` looping. **Keyboard (held) Space**: Next Room.
  *Draft correction: it sets score and lives, not health.*
- The splash screen is **not** drawn by code: it is two room background
  layers — `background_tiles` tiled, with `background_start` (the title
  picture, transparent around the text) on top. "Use of background as an
  easy way to place text."

### Level 1 (`room1`) — new: `obj_person`, walls, `obj_diamond`, `obj_goal`, `controller_main`
- **`obj_person`** — Keyboard (held) left/right/up/down: *If aligned with
  the 32-px grid* (Test Alignment) → Start Moving in that direction, speed 4.
  Keyboard **No Key**: if aligned → stop. Collision with `wall_corner`:
  stop + Snap to Grid 32. (Grid movement: a turn is only accepted on a grid
  cell, so the cat always walks the corridors.)
- **Inheritance**: `wall_horizontal` and `wall_vertical` have **parent
  `wall_corner`**; `obj_person` has a collision event with `wall_corner`
  only, and it applies to both children. (Later: `obj_door`, `obj_block`
  and `obj_hole` are children of `wall_corner` too — lessons 2 and 5.)
- **`obj_diamond`** (the wrapped sweets) — Collision with `obj_person`:
  Destroy Instance (self). **Destroy** event: Score +5, Play Sound. The
  score lives in the *destroy* event, not the collision: whatever removes a
  diamond scores it.
- **`obj_goal`** — Collision with `obj_person`: Play Sound, then
  **If next room exists → Next Room, else** Show Message
  "CONGRATULATIONS…", Score +100, Show Highscore, Restart Game.
- **`controller_main`** (no sprite, visible so its Draw event runs):
  - **Draw**: Set Font `score_font`, Set Draw Color white, Draw Score at
    (8, 488), Draw Text "Lives:", **Draw Lives** with `sprite_person` at
    **scale 0.7** (the miniature lives).
  - **No More Lives**: Show Highscore, Restart Game.
  - **Keyboard (held) R**: Play Sound, Lives −1, Restart Room (holding R
    costs one life only: the restart clears the held key — measured).
  - **Key press N / P**: *If next/previous room exists* → Next/Previous Room.
    *Draft question* ("what happens when there are no more levels?"): since
    2026-12-04 the keys check first, so nothing happens. The modify task:
    remove the check, press N in the last level, and read the notice the
    engine now shows at the bottom of the window ("Next Room: … is the last
    room… Check first with If Next Room Exists").

### Level 2 (`room2`) — new: `obj_door`
- `obj_door` (parent `wall_corner`, solid) — **Step**: *Test Instance
  Count* `obj_diamond` = 0 → (block) Play Sound, Destroy Instance.
  Doors are walls (inheritance, so the cat and later the monsters stop at
  them) until the last diamond is eaten; then every door destroys itself.
  Teaching points: the Step event runs every step (30 times a second); a
  question + block; one rule written once works for every door.

### Level 3 (`room3`) — new: `monster_lr`, `monster_ud`, `monster_all`
- All: **Create**: Start Moving in a random one of the allowed directions,
  speed `32/6` (an expression).
- `monster_lr` — Collision with `wall_corner`: Reverse Horizontal.
  `monster_ud` — Reverse Vertical.
- `monster_all` — Collision with `wall_corner`: turn +90°, *Check Empty* at
  (hspeed, vspeed) for solids → **Exit Event**; else turn +180°, check →
  Exit Event; else turn −90°. A GameMaker-style decision chain:
  try options in order and stop at the first that works.
- `obj_person` — Collision with each monster: Play Sound, Lives −1,
  Restart Room. (Three identical events; a good place to ask "how would a
  parent `monster` object make this one event?")

### Level 4 (`room4`) — new: `obj_bomb`, `obj trigger` (`obj_explosion` created at run time)
- `obj trigger` — Collision with `obj_person`: Play Sound, **Change
  Instance** of *every* `obj_bomb` into `obj_explosion` (performing
  events), Destroy self.
- `obj_explosion` (depth −10, in front) — **Create**: jump +16,+16 (to its
  centre), **Destroy at Position** radius 64 for non-solid objects
  (so it clears diamonds and monsters, not walls), jump back.
  **Animation End**: Destroy self.
- `obj_bomb` (depth 10, behind) — no events at all: it only waits to be
  changed.
- Teaching points: one object acting on others (change_instance with a
  target object), Create of a newly made instance, depth, animation end.

### Level 5 (`room5`) — new: `obj_block`, `obj_hole`
- `obj_block` (parent `wall_corner`, solid) — Collision with `obj_person`:
  *Check Empty* 8×other.hspeed, 8×other.vspeed (relative, all objects) →
  block: sound + Jump there; **Else** → block: *If Collision* with
  `obj_hole` there → Jump there. (`other` = the cat; 8 × speed 4 = one
  32-px cell.)
- `obj_hole` (parent `wall_corner`, solid: the cat cannot walk into it) —
  Collision with `obj_block`: sound, Destroy *other* (the block), Destroy
  self → the hole is filled.
- `obj_person` — Collision with `obj_block`: Snap to Grid (+ a comment
  action explaining it does nothing else).
- Two goals in this level.

## Course shape

One handout folder per lesson. Level 1 introduces six ideas, so it is
split in two lessons; the others stay one level each.

| # | Lesson | Ideas | Modify task (draft) |
|---|---|---|---|
| 0 | Course overview (teacher, once) | sequence, timing, assessment map | — |
| 1 | Start room: initialising a game | Create event, game variables (score, lives), looping music, window caption, backgrounds as a free splash screen | Make your own title picture / change the starting lives |
| 2 | Level 1a: moving on a grid, walls and inheritance | held keyboard events, Test Alignment, Snap to Grid, collision, **parent objects** | Add a new wall kind as a child of `wall_corner`; speed change and what breaks |
| 3 | Level 1b: score, goal and the game controller | destroy event, score, If…Then…Else, the controller object, Draw event (score, text, lives scaled 0.7), No More Lives, N/P/R keys, checking that a room exists | Remove the check on N and read the notice; change the HUD |
| 4 | Level 2: doors | Step event, Test Instance Count, block, self-destruction, inheritance again | A door that needs only half the sweets; a second kind of door |
| 5 | Level 3: monsters | random start direction, expressions (`32/6`), reverse, decision chain with Check Empty + Exit Event, losing a life | A parent `monster` object to merge the three collision events |
| 6 | Level 4: triggers and bombs | acting on other objects (Change Instance), Create of a new instance, Destroy at Position, depth, Animation End | A trigger that only explodes nearby bombs; a bigger blast |
| 7 | Level 5: pushing blocks into holes | `other`, relative positions, Check Empty + Else, If Collision, two objects destroying each other | A level of your own with blocks and holes |

Per lesson: `student`, `worksheet`, `answer_key`, `teacher` × `en`, `fr`
(the existing four kinds). Target length like the existing handouts
(student ~1,000 words, teacher ~1,000–1,300 per language).

## How every claim stays true

- **Truth tests.** Each behaviour a handout states (a door disappears when
  the last sweet is eaten, `monster_lr` reverses, holding R costs one life,
  a block fills a hole…) gets a test that runs maze_3 in the real
  `GameRunner` (the `_rooms_after_keys` / scripted-key pattern used by
  `tests/test_room_end_notice.py`).
- **Modify-task solutions** are reference projects (maze_3 copies with the
  change applied), built by a script and run by the same tests, zipped for
  teachers like `wiki/downloads/solutions/`.
- **Names.** A test checks that every action/event/object name a French
  handout quotes is what the French IDE shows.
- **Screenshots** are generated, not hand-taken: game frames from the real
  engine per level, and the object's event list from an offscreen
  `ObjectEventsPanel` in each language — so they can be regenerated.

## Infrastructure change (unit 1)

`tests/test_teacher_resources.py` requires every `docs/handouts/NN_*`
folder to match an in-app tutorial (`Tutorials/NN_*`) and reads its page
count from `Tutorials/index.json`. A sample-based course has no in-app
tutorial. Done in U1: a course folder `docs/handouts/courses/maze_3/` holding
`NN_slug/` lesson folders plus `course.json` and `overview.{en,fr}.md`; teach
`build_teacher_wiki.py` and the tests about it (same four kinds, same
EN/FR parity and accent checks, wiki freshness, landing-page entry, no
in-app page-count check).

## Questions (all answered yes by the owner, 2026-12-05)

1. **Rename `obj trigger` → `obj_trigger`?** *Done in U1.* It is the only maze_3 object
   with a space in its name; students copy names into actions and
   expressions. *Recommend yes*, before the lessons quote it (sample +
   guides + tests updated).
2. **Level 1 in two lessons** (as above) or one long one? *Recommend two.*
3. **The three monster collision events on `obj_person`** — keep them (a
   lesson-5 refactoring exercise) or merge them in the sample?
   *Recommend keep: the exercise is the point.*

## Units (one commit + push each)

- [x] U0 — this plan committed (`0d685bc9`).
- [x] U1 (`413f4efe`) — course infrastructure: `docs/handouts/courses/maze_3/`, builder +
      tests for sample-based courses, empty landing entry. (+ open question 1
      if accepted.)
- [x] U2 (`22e901bf`) — screenshot generator (game frames per level, event-panel images
      EN/FR) + truth-test harness for maze_3.
- [x] U3 — lesson 1 (start room): 4 kinds × EN/FR + truth tests + wiki + ODT.
      **PDFs** (done 2026-12-06, see U10): this machine lacked the DejaVu oblique fonts the PDF
      generator needs (`fonts-dejavu-extra`); run the PDF generator on the
      course's `.md` files on a machine that has them, then rebuild.
- [x] U4 — lesson 2 (level 1a): grid, walls, parents (+ ODT; PDFs pending as U3).
- [x] U5 — lesson 3 (level 1b): score, goal, controller (+ ODT; PDFs pending as U3).
- [x] U6 — lesson 4 (level 2): doors (+ ODT; PDFs pending as U3).
- [x] U7 — lesson 5 (level 3): monsters (+ ODT; PDFs pending as U3).
- [x] U8 — lesson 6 (level 4): triggers and bombs (+ ODT; PDFs pending as U3).
- [x] U9 — lesson 7 (level 5): blocks and holes (+ ODT; PDFs pending as U3).
- [x] U10 — course overview (EN/FR, teachers' section + rubric map),
      reference projects (`tools/maze_3_course_projects.py`, 19 variants,
      `wiki/downloads/solutions/maze_3_course_reference_projects.zip` holding
      only the files that differ from the sample — its music is 5 MB; checked
      by `tests/test_maze_3_course_projects.py`), linked from every course
      teacher guide via `course.json` `solutions`; landing page section (U1).
      `sync_wiki.sh check` (2026-12-06): DRIFT — the course's 122 new entries
      + Teacher-Resources, and 156 unrelated pages from earlier work.
      ~~**Open:** the object editor's missing depth field (TODO.md).~~ Done 2026-12-23: the object editor has a Depth field; the course notes now point to it.
      Publishing done (2026-12-06). PDFs done 2026-12-06 (git log: "first
      course PDFs"), with the session-scratchpad fonts + fpdf2 and the
      generator fixes of the Blockly course's PDF commit; published.
