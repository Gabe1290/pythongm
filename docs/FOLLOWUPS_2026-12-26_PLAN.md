# Follow-ups from the Kivy origin/scale work + the draw-together LAN sample (written 2026-12-26)

Four pieces of work, the leftovers of `docs/KIVY_ORIGIN_SCALE_PLAN.md` (items A-C, recorded in
`TODO.md` "Export") and the optional LAN sample 8.4 of `docs/MULTIPLAYER_LAN_V2_PLAN.md` (item D).
**This file is the resume state**: tick each box with its commit hash.

Rules, as for every queue: one unit = one commit pushed to `main` at once; every code change gets a
regression test that fails when the change is reverted (mutation-checked); targeted local tests only
(CI is the full-suite gate on this box); edits through Write/Edit or script files. Nothing here
publishes anything (wiki push, Pages, release): that still needs the owner's approval each time.

**Decisions.** Each section opens with the decision it needs. **The owner accepted every
recommendation on 2026-12-26** (A1, A2, B1, B2, C1 as written below) and asked for the work to start.

---

## A. Instance scale applied the same way everywhere

**What is wrong today** (measured 2026-12-25, K8):

| | draws the scaled picture | collision box | mouse box |
|---|---|---|---|
| Desktop | top-left fixed at `x - origin` (grows right/down) | **unscaled** (`runtime/collision.py` `_bbox_in_world`) | scaled about the origin (`runtime/input_handler.py` `point_over_instance`) |
| HTML5 | about the origin (`engine.js` render, `ctx.translate` + `ctx.scale`) | not checked yet | scaled about the origin |
| Kivy | copies the desktop exactly (K8) | copies the desktop | copies the desktop |

So on the desktop a sprite drawn twice as big collides at its old size and can be clicked where it is
not drawn. GameMaker scales all three about the origin.

**Who is affected:** no bundled example sets a scale other than 1 (checked 2026-12-26 over every
`examples/*/project.json` and `rooms/*.json`), and no action sets it. It can only be set per instance
in the room editor's instance properties. So the risk is limited to students' own projects that
scaled an instance in the room editor.

**Decision A1, recommended: scale all three about the origin, on all three targets (GameMaker's rule).**
The alternative is to keep today's rules and only document them. That would leave the mouse box and
the drawn picture disagreeing, which is the bug a student sees.

**Decision A2, recommended: precise (pixel-mask) collision of a scaled instance stays box-only**, as
today on every target (`collision.py` ~800, `engine.js` ~4017). Scaling masks is a separate feature.

Units:

- [ ] **A0 — Measure HTML5.** Add scaled-instance cases to the existing trace tools: a centred 32 x 32
  sprite at scale 2 and 0.5, one negative scale (mirroring), and a scaled wall against a moving
  instance. Record what HTML5 does for the collision box (headless Chromium, as the other HTML5 tests
  do). Write the result into this section. No behaviour change.
- [ ] **A1 — Desktop drawing about the origin.** `GameInstance.render` places the scaled surface at
  `x - origin_x * scale_x` (and y). A negative scale flips the surface (`pygame.transform.flip`) and is
  placed by the same rule. Test: the drawn pixels of a scaled centred sprite are centred on (x, y).
- [ ] **A2 — Desktop collision box scaled about the origin.** `_bbox_in_world` (and every caller that
  reads `_cached_width/height` for solids: movement blocking, `place_free`/`place_meeting`, Outside
  Room, push-back) uses the scaled box. Test: a scale-2 wall blocks a mover at its drawn edge; a
  scale-0.5 wall lets it pass where the unscaled box would not.
- [ ] **A3 — HTML5 to match** whatever A0 found missing (likely the collision box). Same test cases, in
  the browser.
- [ ] **A4 — Kivy to match.** Change the K8 copy of the desktop rules to the new ones. Check it with
  `tools/compare_kivy_desktop.py` on a synthetic scaled project (`tests/test_kivy_desktop_trace.py`
  pattern): no differing step.
- [ ] **A5 — Room editor and docs.** The room editor already draws scaled instances; check that it
  scales about the origin too, or fix it to match. Strike the `TODO.md` entry. Add a `CHANGELOG.md`
  line under "Changed", saying that projects which scaled an instance in the room editor now collide at
  the drawn size.

## B. Intersect Boundary

**What is wrong today:** the event is offered in the editor (`events/event_types.py`, translated in
all eleven `config/ui_names` tables and the Blockly "other" options), but no target runs it. The
desktop has no code for it, HTML5's `engine.js` never names it, and Kivy only maps a method name
(`kivy_exporter.py` ~6790).

**Decision B1, recommended: implement it, on all three targets.** The alternative is to remove it
from the editor and the Blockly options. Implementing it is small, because Outside Room already exists
on every target and is the model (desktop `runtime/collision.py` `check_outside_room_events`,
HTML5 `engine.js` step "5b", Kivy `kivy_exporter.py` ~3384).

**Decision B2, recommended rule:** the event fires when the instance's box (placed by its origin, as
Outside Room's) **crosses** a room edge, meaning part of it is inside the room and part outside. It is
checked at the same point in the step as Outside Room, and **fires once when the box starts crossing,
not again until the box has been fully inside or fully outside**. Firing every step would make the
classic "Bounce" handler bounce again on the next step and stick to the wall. Unit B0 checks what
GameMaker 8 actually does and, if it differs, records why we chose otherwise. Outside Room's own rule
(today it fires every step while outside) is **not** changed by this plan.

Units:

- [x] **B0 — Pin the rule.** (done 2026-12-26) Write the exact condition and timing into this section, plus a small
  synthetic project (a ball moving right with Bounce in Intersect Boundary) used by B1-B3. No code.

  **The rule, as built.** The box is the same picture rectangle Outside Room uses on that target:
  `left = x - origin_x`, `top = y - origin_y`, the sprite's width and height (32 x 32 with no sprite,
  as HTML5's Outside Room). Room `W x H`.
  - *fully inside*: `left >= 0 and top >= 0 and left + w <= W and top + h <= H`;
  - *fully outside*: Outside Room's own test (`left + w < 0 or left > W or top + h < 0 or top > H`);
  - *crossing*: neither of the two.
  - **Fires on the step an instance becomes crossing** (it was inside or outside, or it was just
    created, on the step before). It does not fire again until the instance has been inside or outside
    for a step. The flag lives on the instance, so a room restart (new instances) starts clean.
  - **Checked once per step, right before Outside Room** on each target: the desktop after the
    collision passes (`input_handler.update`, next to `check_outside_room_events`); HTML5 at step 5b;
    Kivy at step 6b2.
  - **GameMaker:** not checked, because no GameMaker is available here. GameMaker 8 is generally
    described as firing it every step while the instance touches the edge. We fire once, for the
    reason in B2: a Bounce or Reverse handler must not re-fire on the next step while the instance is
    still on the edge.

  **Test project** (built in each test with `Project`/`act` from `tools/tutorial_reference_projects.py`):
  a 200 x 100 room; `obj_ball`, a 20 x 20 sprite with origin (0, 0), placed at (150, 40) with
  `hspeed` 4. Its Intersect Boundary event reverses the horizontal direction and adds 1 to a
  `global.hits` counter. Expected: one hit when its right edge passes 200, then the ball travels left
  and makes one more hit at the left wall, and no hit on any step in between.

  **Also noted, not changed here:** HTML5's Outside Room places the box at `x`, not `x - origin_x`
  (the desktop and Kivy subtract the origin). The new event uses the origin on all three. The Outside
  Room difference is added to `TODO.md`.
- [x] **B1 — Desktop.** (`05f1e92b`) `check_intersect_boundary_events` beside `check_outside_room_events`, with the
  "already crossing" state kept per instance. Tests: fires once on touching the edge; does not fire
  while the instance is fully inside or fully outside; the Bounce handler sends the ball back without
  sticking; an instance with no such event costs nothing (same early-out as Outside Room).
- [x] **B2 — HTML5.** (`0753b6d7`) The same check next to step 5b. Browser test with the B0 project.
- [x] **B3 — Kivy.** (`a35528bf`) Generate `on_intersect_boundary` calls next to `on_outside_room`; check with
  `tools/compare_kivy_desktop.py` (same step on which it fires).
- [x] **B4 — Docs.** (2026-12-26: wiki source in all nine languages, TODO, CHANGELOG; wiki not pushed) Strike the `TODO.md` entry. Update the wiki `Event-Reference` page *source* in
  `wiki/` (English and French, plus the other languages if the page already lists the event). Do not
  push the wiki.

## C. A falling instance lands 1.5 px differently on desktop and Kivy

**What is wrong today** (found 2026-12-25 by `tools/compare_kivy_desktop.py plateforme_3`): from step
1, the desktop lets `obj_pingus` (gravity 0.5) sink 1.5 px into the floor and rest at y 577.5. The
Kivy export stops it on top, at 576. Placement and origin are the same on both, so the difference is
in the order of gravity, movement and the solid check.

**Decision C1, recommended: the instance should rest ON the floor (Kivy's answer, and GameMaker's:
an instance is never left overlapping a solid).** So C fixes the desktop, then makes HTML5 agree. It is
a change of at most a pixel or two in a platformer's resting height. It is decided only after C0 has
found the cause. If C0 shows the desktop is right for a reason not known today, record that here and
change Kivy instead.

Units:

- [ ] **C0 — Find the cause.** Trace one landing step by step on both engines (the harness prints the
  first differing step). Read the desktop order in `runtime/input_handler.py` `update` (gravity at
  ~706, then the per-axis movement with `check_movement_collision_with_blocker`) against Kivy's
  `_process_movement`. Write the cause and the planned fix here. No code change.
- [ ] **C1 — Fix the engine C0 names.** Regression test: a gravity-0.5 instance dropped on a solid
  floor rests with its box exactly touching the floor's top, on the step the harness shows. Re-run
  `tools/compare_kivy_desktop.py plateforme_3`: no differing step. Run the platformer examples'
  existing tests and `tools/smoke_run_samples.py` for `plateforme_*`.
- [ ] **C2 — HTML5.** Check the same landing in the browser and fix it if it differs.
- [ ] **C3 — Docs.** Strike the `TODO.md` entry. Add a `CHANGELOG.md` line.

## D. LAN sample "Dessine ensemble" (draw together)

The v2 plan's 8.4. The name `reseau_4` is taken: `examples/reseau_4` is the Test-Game-launchable
"Salle partagée". **So the new sample is `examples/reseau_5`.** Design from the v2 plan: a shared
canvas, each player a cursor, strokes broadcast as `network_message` events. It uses pure message
passing (Tier A) and no instance sync, which makes it the gentlest introduction to the network actions.

**Decisions (no owner input needed: nothing existing changes):**
- A stroke is a line of dot instances (`obj_dot`, one small sprite per colour). Each machine creates
  its own dots when a message arrives. Nothing is synced as an instance, so late joiners see only the
  strokes drawn after they joined. The guide says so; it is a teaching point about messages versus
  shared state.
- Each player has a colour chosen from `player_id`, and the dots are capped (for example 2,000, with
  the oldest destroyed first) so a long session cannot slow the room down.
- Started like `reseau_4`: H hosts with the lobby, J joins with the server browser, so it works from
  Test Game on two machines with no environment variables.
- **On-screen text is quoted**, so it can never be evaluated as an expression (the `_parse_value`
  landmine, guarded by `tests/test_sample_visible_text.py`).

Units:

- [ ] **D0 — Check the building blocks.** Confirm in code that `send_network_message` can carry the
  stroke (x, y, colour) and that the receiving `network_message` event can read it; confirm the mouse
  position and held-button events the stroke needs. Write any gap here. If a gap needs a core change,
  stop and record it rather than widening the sample.
- [ ] **D1 — The sample.** `examples/reseau_5/` built by a committed generator
  (`tools/gen_reseau_5.py`, like the raycast generators), with an `examples/index.json` entry (hidden
  from the beginner edition like the other `reseau` samples), and `README.md` + `README.fr.md` with
  proper accents.
- [ ] **D2 — Tests.** `tests/test_reseau_5_sample.py`: two real `GameRunner`s over `127.0.0.1` (the
  `test_reseau_1_sample.py` pattern). A stroke drawn on the host appears as dots on the client and the
  other way round; the dot cap holds; the visible-text guard passes. Add it to the smoke list.
- [ ] **D3 — Docs.** Tick 8.4 in `docs/MULTIPLAYER_LAN_V2_PLAN.md` and add a QA checklist line
  (two real machines). Translate the Welcome-tab title in the `.ts` catalogues that list the other
  `reseau` titles.

---

## Order

D can start at once. A, B and C wait for the owner's answer to their decisions. Once answered, the
order is **B** (smallest, adds behaviour without changing any), then **C0** (only reads code), then
**C1-C3**, then **A** (the largest, and it changes collisions).

Needs a person afterwards (QA checklist): two real machines for D; a phone for the Kivy halves of A-C.
