# Elevators in the 2.5D view — plan

Written 2026-11-30, after `raycast_7` ("The Building", three storeys joined by stairs). **The owner
confirmed every recommendation (D1-D5 = option a) the same day; all units E0-E8 were done that day.** Work it unit by unit, one commit
each; the checkboxes below are the resume state.

## Goal

A lift you can ride between the storeys of a raycast building, on desktop, in the HTML5 export and
in the Kivy (Android/iOS) export: walk into the cabin, the doors close, the cabin moves, the doors
open on another storey. Like the stairs in `raycast_7`, the ride must not show where one room ends
and the next begins.

## What already exists (verified 2026-11-30, not assumed)

| Fact | Where |
|---|---|
| A storey is its own room; the stairs between storeys are identical in both rooms, and **Go to Room Seamlessly** jumps between them with the position, facing, speed, held keys and **view height** carried. | `examples/raycast_7`, `extensions/raycast_2_5d/teleport.py` |
| **Set Floor Height** / **Set Ceiling Height** take an *expression* and only record the value on the instance. Run from a **Step** event, they can change a floor every frame. | `handlers.py` `execute_set_floor_height_action` / `_ceiling_` |
| The desktop height maps are rebuilt whenever any step's height changes (the cache key includes it). HTML5 (`buildFloorHeights`) and Kivy (`_raycast_build_floor_heights`) rebuild them every frame. **A moving floor is drawn on all three targets.** | `heights.py`, `export_html5.js`, `export_kivy.py` |
| `global.<name>` reads work in expressions on all three targets. Kivy used to strip them to `0`; `code_generator.resolve_global_refs` now reads the app's globals dict. So **globals can carry the lift's state from room to room.** | `export/Kivy/code_generator.py` |
| The view height eases toward the floor under the camera: **up** at `CLIMB_SPEED` = 2 px/frame (exact tracking for a floor rising ≤ 2 px/frame), **down** with `FALL_GRAVITY` = 0.6 px/frame², which resets its speed to 0 each time it catches the floor. | `climbing.py` (`after_collision`), mirrored in both exports |
| Destroying a solid wall instance removes it from the view at once on desktop. Don't re-add a wall-map cache keyed on cell size alone: one did this, and destroyed walls stayed visible (2026-10-06). | CLAUDE.md, 2026-11-23 note |
| The Kivy phone controls are an arrow-only on-screen D-pad (`VirtualDPad`); HTML5 has a D-pad plus action buttons. | `export/Kivy/kivy_exporter.py`, `game_template.html` |

## The design

**The cabin is the same in every room.** The lift shaft sits at the same place in every storey's
room. The cabin is a small enclosed box: walls on three sides and a door on the fourth. Its floor
is a step at height `global.lift_z`, and its ceiling a lowered ceiling at `global.lift_z + 96`.
Because the cabin is closed while it moves and looks the same in every room, the player can be
moved from one room to another *at any moment of the ride* without seeing it.

**A ride, step by step:**

1. The player is in the cabin and picks a storey (see D3): `global.lift_target` = that storey's height.
2. The doors close: the door cells become solid (D4).
3. **Go to Room Seamlessly** to the destination storey's room, with a marker inside the shaft. The
   destination room's cabin is already at `global.lift_z` (its Create event reads it), so the first
   frame there is identical.
4. A lift controller (one per room; only the current room runs) moves `global.lift_z` toward
   `global.lift_target` by `LIFT_SPEED` px per frame. Each cabin's Step event re-runs Set Floor
   Height / Set Ceiling Height with the new value, and the view rides with it (see gap G1).
5. On arrival (`lift_z == lift_target`) the doors open onto this storey's landing, whose floor is
   the same height.

**Calling the lift:** a trigger cell in front of each landing door. When the cabin is elsewhere,
`lift_target` becomes this storey and the doors stay closed until it arrives. The cabin moves in
this room while the player watches the closed doors, which is the right picture.

**No new action is needed** (D2). The whole lift is built from actions students already know: Set
Floor Height, Set Ceiling Height, Set Variable on globals, Go to Room Seamlessly and Create /
Destroy Instance. That is part of what the sample teaches.

## Engine gaps (the only engine work)

- **G1: the view lags behind a floor that moves down.** The view falls with gravity, which resets
  each time it catches the floor. Under a platform going down at 2 px/frame, worked through by
  hand: the eye lags 2, 3.2, 3.6, 2.6, 0 px behind, then starts over. That is a visible, periodic
  bob for the whole ride. Going up is exact only while the lift moves ≤ 2 px/frame.
  **Fix (the "ride rule"):** if the camera has not changed cell this frame and the floor under it
  changed, the view follows the floor exactly, with no easing. Walking off a ledge or onto a step
  still eases, because the camera changes cell there. The rule goes in `climbing.after_collision`
  and in its HTML5 and Kivy mirrors. Rooms without a moving floor must stay frame-identical (old vs
  new hashes on raycast_5/6/7 and the perf levels, as in the stairs work).
- **G2: the arrival's first frame in the destination room.** The cabin there must already have
  the right height *before* the first frame is drawn. On desktop, Create runs at room build and
  the arrival is applied in `after_collision` before drawing, so it should hold. In HTML5 a
  keyboard-fired action has no gap and a Step-fired one does (a landmine from the ceilings work).
  **To verify in E0 on each target**, not assume.
- **G3: doors that open and close.** "Make a cell solid / not solid" while the game runs: destroy
  and re-create a solid door instance, or move it off the grid and back. E0 picks whichever
  updates the wall map on all three targets. Desktop is known to work for destroy. Kivy and HTML5
  are to be confirmed (both rebuild walls from the live instances, which is promising).
- **G4: the player standing in the doorway.** Closing the door would put a solid cell on the
  player. The doors close only when the player is wholly inside the cabin or wholly outside the
  doorway (a condition in the sample's logic, not an engine change).

## Decisions (owner to confirm; recommendation first)

- **D1. Which sample?** (a) **New sample `raycast_8` "The Lift"**, built on raycast_7's building:
  the same three storeys, with a lift shaft added and the stairs kept. raycast_7 stays the stairs
  lesson. (b) Add the lift to raycast_7.
- **D2. Build it from existing actions?** (a) **Yes**, plus the G1 engine rule. (b) Add a dedicated
  "Elevator" action or object. That is more convenient but hides the mechanics, and it is a new
  action on three targets plus 11 language tables.
- **D3. How does the player choose a storey?** Phones only have arrow keys, so:
  (a) **keys `0` / `1` / `2` in the cabin on desktop and in the browser, and, with no key pressed,
  the lift leaves after 2 s for the next storey** (going up, and down from the top). That works
  with the arrow-only phone D-pad.
  (b) The automatic ride only.
  (c) Walk-in floor buttons (billboards) inside the cabin. That needs a bigger cabin and is fiddly
  with a 32 px player.
- **D4. Doors?** (a) **Snap open/closed** (G3), with an optional "ding". (b) Sliding doors. Walls
  are whole grid cells in this renderer, so sliding would be new rendering work on three targets.
  Out of scope.
- **D5. Lift speed?** (a) **1 px/frame**, about 2 s per storey at room speed 30: it feels like a
  lift, and only moving down needs the ride rule. (b) 2 px/frame.

## Units (one commit each, full checks after each)

- [x] **E0. Spike (throwaway, findings written back here).** Done 2026-11-30, with a draft of the
  E4 generator (`tools/gen_raycast_8_lift.py`) as the test bed. Findings:
  - **Moving floor: works on all three targets** with no engine change. A Step-event Set Floor
    Height of `global.lift_z` moves the cabin floor. Desktop: the view rides it exactly going up at
    1 px/frame. Real Kivy (a scene with a stand-in app holding the globals): the cabin height follows
    `lift_z` frame by frame and the doors remove themselves on arrival.
  - **G1 confirmed, and measured:** going down at 1 px/frame the view lags 0.4 / 0.2 / 0 px in a
    repeating pattern, on desktop and in HTML5 alike (the same easing code). The cabin walls are
    close, so that is a jitter of several pixels on screen. E1-E3 are needed.
  - **G2: desktop is right** (the arrival frame is pixel-identical to the last frame of the old
    room, up and down, when the player faces away from the doors). **HTML5: a jump fired from a Step
    event runs one Step in the new room BEFORE the player is moved to the arrival**, at the room's
    authored start. That cleared a "has ridden" flag, and the lift then left again every 2 s. Fixed
    in the sample, not the engine: the flag is only cleared while the lift is idle, which it never
    is in that first Step. A key-fired jump has no such gap.
  - **G3, the doors: destroy-self is enough.** Each door destroys itself when the lift is idle at its
    storey; rooms are rebuilt on every visit and the ride leaves the room at once, so a door never
    has to close again. That also removes G4: no door ever closes on the player.
  - **Door look:** with the camera's Wall Texture blank, each wall draws its OWN sprite (also in
    the stairs/ceiling drawing mode), so the doors are steel and the walls brick. Step and floor
    sides then need an explicit side texture.
  - **Bug found and fixed (`fc690106`):** the Kivy code generator dropped the ELSE of an If whose
    THEN is empty and left a bare `if ...:` in the file, so the exported game could not start.
  - **Steps per second differ by target, for every sample:** desktop runs the room's speed (30),
    HTML5 and Kivy run 60 logic steps a second (movement is scaled to match, step-counted logic is
    not). So on the exports the lift is twice as fast (about 1 s per storey) and leaves after 1 s.
    Not changed (it is not lift-specific); stated in the sample's guide. **Fixed 2026-12-24:** both
    exports now step `room_speed` times a second, so the lift takes the same time on all three.
  - Whether HTML5's expression evaluator handles `not` was NOT checked (the "rides again every 2 s"
    symptom turned out to be the G2 gap above); the sample avoids `not` anyway, using an If with an
    empty THEN and an ELSE. On desktop, HTML5 (headless Chromium)
  and Kivy (stub harness + real Kivy): (a) a Step-event Set Floor Height reading a global moves a
  floor and the view; (b) destroy/re-create (or move) of a solid door updates the walls; (c) Go to
  Room Seamlessly into a room whose cabin height comes from a global draws an identical first
  frame (G2); (d) measure the G1 lag on each target. Settles G2/G3 and how big G1 is.
- [x] **E1. Ride rule, desktop** (`climbing.py`). Done 2026-11-30. The rule as built: if the floor
  under the camera changed, equals what the cell it stood on last frame is NOW, and moved by at most
  `max_step`, the view is shifted by the same amount (a settled view lands exactly on the floor, and
  one still easing onto a step keeps its offset). The `max_step` limit keeps a step destroyed under
  you a fall. `tests/test_raycast_ride_rule.py`; old-vs-new frame hashes identical on raycast_5/6/7
  and the three perf levels (scripted random walks, 200-400 frames each). Planned as: Tests: a platform going down and up at 1 and
  3 px/frame, where the eye equals the floor every frame; stepping onto a step and walking off a
  ledge still ease exactly as before. Frame-identity proof on raycast_5/6/7 + perf levels.
- [x] **E2. Ride rule, HTML5** (`export_html5.js`). Done 2026-11-30: `raycastClimbAfter`, same three
  conditions; `tests/test_html5_raycast_ride_rule.py` (structural + headless Chromium, -1/-3/+3 px a
  step: the view equals the floor every step; fails without the rule). Planned as: Same cases, run in Chromium against the desktop
  numbers (to 1e-12, as the stairs parity tests).
- [x] **E3. Ride rule, Kivy** (`export_kivy.py` `SCENE_CODE`). Done 2026-11-30;
  `tests/test_kivy_raycast_ride_rule.py` drives the real generated scene code under the stub harness
  with the desktop test's cases (fails without the rule). Planned as: Stub harness + a real-Kivy subprocess
  run (`tests/_real_kivy_game.py`).
- [x] **E4-E6 landed together** (2026-11-30): the E0 draft of the generator already had calling,
  riding and the controls, so they were tested and committed as one unit
  (`tests/test_raycast_8_sample.py`, 10 tests in the real GameRunner). Found while testing: `obj_wall`
  had been given raycast_7's 64-px brick texture as its sprite (for per-wall textures), which made
  every wall a 64-px collision box and pushed the player 20 px; walls now use a 32 x 32 brick drawn
  by the generator. A cabin floor at height 0 is not a raised floor, so it also runs Set Floor
  Texture to show steel at ground level.
- [x] **E4. Sample, part 1: the shaft and a lift you can call.** Generator
  `tools/gen_raycast_8_lift.py`, based on `gen_raycast_7_building.py` (import its layout rather than
  copy it). Adds the shaft at the same cells in all three rooms, the cabin, the doors, the lift
  controller and the call triggers. Tests: the cabin and shaft are identical in all rooms; calling
  from each storey brings the cabin and opens the doors there; no walkable cell is more than a
  step from its neighbour *when the doors are open*.
- [x] **E5. Sample, part 2: riding.** Doors close, seamless jump, move, doors open; G4 doorway guard.
  Tests in the real GameRunner: every ride (0→1, 0→2, 2→0, …) changes room with the same picture
  drawn (pixel-identical frame at the jump, as raycast_7), the view equals the cabin floor every
  frame of the ride, and the doors never close on the player.
- [x] **E6. Controls (D3).** Keys and the automatic departure. Tests for both paths.
- [x] **E7. Exports.** Done 2026-11-30. Found: in HTML5 and Kivy the cabin can move on the very
  first step in the new room, before the ride rule has any memory of "last frame's floor", so the
  view lagged 0.4 px on that one step of a descent. The arrival now carries the ride rule's memory
  (`ride_target`) on all three targets, like it carries the view height. Tests:
  `tests/test_html5_raycast_8_lift.py` (headless Chromium: a 0->2->0 ride, the view equals the cabin
  floor every step, the doors open; the automatic departure fires once) and
  `tests/test_kivy_raycast_8_lift.py` (every generated file compiles; real Kivy, worker
  `tests/_real_kivy_lift.py`: a ride up and a ride down across two real scenes, the view equals the
  cabin floor every frame -- the descent fails without the arrival fix). Planned as: HTML5: a ride driven in headless Chromium, with no errors and the same jump
  picture. Kivy: export compiles; a real-Kivy run of one ride.
- [x] **E8. Guides and wiring.** Done 2026-11-30 (no "ding" sound: left optional). **The plan is
  complete.** Still needs human eyes and ears: how the ride feels on desktop, in a browser and on a
  phone (QA checklist item). Planned as: `README.md` + `README.fr.md` (proper accents), CREDITS, Welcome-tab
  entry "2.5 D — Level 8" with the same seven translations as Level 7, smoke list, QA checklist
  item, a note in `extensions/raycast_2_5d/README.md` that the ride rule exists. Optional: a
  generated "ding" sound (CC0, written by the generator).

## Risks and open questions

- **G1 could change how existing levels feel.** The rule only applies when the camera stays in
  its cell and the floor under it moves, which no existing sample does. The frame-identity proofs
  in E1–E3 are the guard.
- **HTML5 frame timing:** the gap/no-gap difference between keyboard- and step-fired actions
  (ceilings work) may make the jump land a frame early or late. E0 measures it, and the fix stays
  in the sample if possible, not the engine.
- **Performance:** a moving floor changes the desktop cache key every frame, so the height maps are
  rebuilt every frame during a ride (about 2.5 ms on a 64 × 64 level, much less on 17 × 17). Measure
  in E5; the exports already rebuild every frame.
- **Needs human eyes:** how the ride feels (speed, the door snap) on desktop, in a browser and on a
  phone. Nobody has played raycast_7 by hand yet either.
