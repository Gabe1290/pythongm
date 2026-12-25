# Kivy (Android/iOS) export: sprite origin, sprite height and instance scale

Written 2026-12-25 (K0 of `docs/OPEN_WORK_2026-12-25.md`). Resume state: the checkboxes below. One unit
is one commit pushed to `main`, with a test that fails before the change (mutation-checked) and a
desktop-vs-Kivy comparison where the unit changes where something is.

## The problem, as the code stands

The desktop engine (`runtime/`) treats an instance's `x`/`y` as the sprite's **origin point**: the
picture is drawn at `(x - origin_x, y - origin_y)` (`runtime/instance.py` `render`), the collision box is
`x - origin_x + bbox_left …` (`runtime/collision.py`, every path), the click box the same
(`runtime/input_handler.py` `point_over_instance`). HTML5 does the same.

The Kivy generator (`export/Kivy/kivy_exporter.py` + `code_generator.py`) keeps a Kivy widget whose
`self.x`/`self.y` is the picture's **bottom-left corner** (Kivy is y-up), and:

1. **Room placement uses the grid size, not the sprite's height** (`_generate_room_scene`,
   `y = height - y_gamemaker - self.grid_size`). Any sprite whose height is not the room's grid size is
   placed `grid - height` pixels off, *even with a top-left origin*: `plateforme_3`'s 32x16 and 16x32
   pieces, Breakout's 32x16 bricks. (`_gm_y`/`_set_gm_y`/`_create_gm` already use the sprite height, so
   instances created at run time are right and room-placed ones are not.)
2. **The origin is never read.** `SPRITE_META` carries frames/size/`bbox`/`masks`, no origin. A centred
   origin (`match3_1`, `maze_3`'s explosion, `reseau_1`/`reseau_4`, `multiplayer_lan_1`, the Breakout
   lesson's ball and paddle) is drawn, collides and clicks half a sprite away from Test Game.
3. **Collisions use the whole frame**, not the sprite's collision box (`check_collision`: `self.size`).
   The desktop uses `bbox_*` (set, or the opaque pixels of frame 0). The click box already uses it
   (`_click_box`, 2026-12-25).
4. **Instance scale is ignored** (no `scale_x` anywhere in the Kivy generator). The room editor sets it
   (Instance properties, 10–1000 %); no bundled example uses anything but 1.0 (6,542 instances checked).

## Model (decided)

**Keep the Kivy widget position as the picture's bottom-left corner**, and put the origin into the
*author-facing* conversion, exactly as y is already handled:

- `GameObject._gm_x()` = `self.x + origin_x`; `_gm_y()` = `room_height - self.y - image_height + origin_y`;
  `_set_gm_x` / `_set_gm_y` are their inverses. Every author-facing read or write of x/y (expressions,
  Set Variable x/y, Jump to position, Create instance at, Move towards, snap/grid tests, views follow,
  extension ports) goes through them.
- Drawing (`_redraw_frame`), the widget `pos`, collisions between two pictures and the precise-mask
  offsets stay in picture space: the origin cancels out there (both the desktop and Kivy compare
  `x - origin` against `x - origin`), so they need no origin at all.

Why not make `self.x` the origin (the desktop's literal model)? `self.x` is the Kivy Widget's own
position: the Rectangle, `on_pos`, the child-widget/Fbo draw path, the extension renderers and ~40
generated collision expressions read it as the picture corner. Moving the origin there would touch every
one of them; the `_gm_*` route is the one the y-flip already proved (2026-08 onwards) and confines the
change to the places that speak the author's coordinates.

**Relative moves stay as they are** (`self.x += dx` moves the picture and the origin by the same
amount). **Scale** follows the desktop *as it behaves*, not GameMaker: drawn size `frame * scale`
anchored at the unscaled `x - origin_x` corner, collisions unscaled, the click box scaled about the
origin (`point_over_instance`). That the desktop's own three rules disagree with each other is a desktop
question, recorded in `TODO.md`, not changed here.

## Proof (decided)

A trace harness, built first (K1): the same room run headless on the desktop engine (`GameRunner`, SDL
dummy driver, a tick hook) and on the real-Kivy harness (`tests/_real_kivy_game.py`, a subprocess; Kivy
2.3.1 works here), no input, N steps, recording each step's live instances as
`(object, author x, author y)` plus the step's collision events and destroyed instances. A unit is done
when the two traces agree (positions to 1e-6; events and destructions exactly) on:

- `plateforme_3` (sprites of three sizes on a 16 px grid; moving monsters) — catches 1 and 3;
- `maze_1` (top-left origins, a mover) — must stay identical throughout (the regression guard);
- `match3_1` (centred origins on every gem; falling and matching) — catches 2;
- the Breakout reference project from `tools/tutorial_reference_projects.py` (32x16 bricks, centred ball).

Where a trace can only differ for a reason outside this plan (e.g. randomness), the harness seeds both
sides or compares only the steps before the first random call, and says so.

## Units

- [x] **K1 — the trace harness.** *(done: `tools/compare_kivy_desktop.py` + `tools/_kivy_trace_worker.py`, any project folder too; each row also carries the drawn picture's corner. `match3_1` draws its gems in a Draw event, so it agrees here and belongs to K6 (draw_sprite); the origin case is a synthetic centred-origin project instead. maze_1 agrees over 30 steps.)* `tools/compare_kivy_desktop.py ROOM_PROJECT [--steps N]` printing the
  first difference; the Kivy side as a worker in `tests/_real_kivy_game.py` style. Test
  `tests/test_kivy_desktop_trace.py`: `maze_1` agrees at step 0 and after N steps; the known differences
  of `plateforme_3`, `match3_1` and Breakout are pinned as *expected* failures, each naming the unit
  that removes it (so each unit flips one to a pass).
- [x] **K2 — room placement uses the sprite's height.** *(done: built at the grid guess, then `_set_gm_y` + start point + `_update_position` so the first frame draws it there; `plateforme_3` agrees at room entry. From step 1 it differs for a gravity reason outside this plan (TODO.md Export); the test pins room entry only.)* Instances are built at the author's position and
  placed with `_set_gm_y` (as `_create_gm` already does); `xstart`/`ystart` follow. Trace: `plateforme_3`
  and Breakout agree at step 0.
- [x] **K3 — the origin.** *(done: `SPRITE_META['origin']`, `_gm_x`/`_set_gm_x`, origin in `_gm_y`/`_set_gm_y` (read with a 0 default, so a bare stand-in still works), room placement + `_create_gm` by the author's x too and synced to the picture at once, a sprite change keeps the author's point. Pulled forward from K7: the LAN multiplayer glue (`kivy_glue.py` `_place`/`_room_xy`) sends and applies the author's point, or reseau_1's centred avatars would be 16 px off across a desktop host and a phone. Until K4 lands, generated code that reads `self.x` as the author's x is off by the origin for centred sprites.)* `origin_x`/`origin_y` written into `SPRITE_META` (only when non-zero),
  `set_sprite` stores them, `_gm_x`/`_set_gm_x` added and `_gm_y`/`_set_gm_y` take the origin; room
  placement and `_create_gm` place by them; Set Sprite keeps the author's point fixed when the origin
  changes (the desktop keeps `x`/`y`). Trace: `match3_1` agrees at step 0.
- [x] **K4 — every author-facing x through `_gm_x`.** *(done. Sites: expression names `x`/`self.x`/`other.x` (condition resolver + self/other read code), grid-alignment test (also read the Kivy y — now `_gm_x`/`_gm_y`), Check Empty absolute (new `_kivy_x`/`_kivy_y`; a relative check with no x used to add `self.x` to itself), position check on x, Create instance relative, Move towards point, Jump to position, Set Variable x, LAN `network_spawn` relative. Relative offsets and collision probes left in picture space. Found on the way and fixed: an instance moved without speed (Set Variable x, Jump to) kept drawing at its old place until it next moved — the scene now syncs every picture at the end of the step.)* `code_generator.py`: the ~36 `self.x`/`other.x`
  sites that mean the author's x (absolute positions, expression names, snap tests, Move towards, Jump
  to, Create at) — relative offsets left alone. Each site listed in the commit. Trace: `match3_1` and
  Breakout agree over N steps.
- [x] **K5 — collisions use the sprite's collision box.** *(done: `GameObject._collision_box` (the meta `bbox` the click box already used, measured down from the picture's top; a probe with only x/y/size falls back to its size) behind `check_collision`, so collision events, If Collision, Check Empty and solid blocking all use it. Proof: a mover with a 16x16 opaque centre stops where the desktop stops it, and one with an opaque band near its top does not touch a wall just below it; mutations to the whole frame or a flipped y each fail.)* `check_collision` (and so `check_collision_at`
  and the collision-event loop) on `bbox` rather than the whole frame; `bbox` written for every sprite
  whose box is smaller than the frame (already so for the click box). Trace: `plateforme_3` agrees over
  N steps (events included).
- [x] **K6 — the rest of the engine that reads a position:** *(K6a `190eb80a`: the views camera — each view's y was exported unflipped, so a Kivy camera started at the room's BOTTOM; and the follow tracked the picture's bottom-left corner, not the origin. The trace harness now records views and takes the desktop's step after render(), where it moves its views. K6b `3aa9d226`: **the Kivy scene never fired Outside Room at all** (only the method name existed) — it now runs after the collision passes, every step the picture is wholly outside, as `check_outside_room_events`; Snap to Grid, the on-grid test, Destroy at Position and Jump to Random worked on the widget corner (y up, no origin) and now on the author's point; Snap to Grid also ignored the action's grid size. Corrections to this plan: the desktop's `draw_sprite` blits the sprite's top-left at x,y and ignores the origin, so Kivy already agrees (no change); the desktop has **no** Intersect Boundary implementation, so there is nothing to match; the mouse box is picture space on both (x − origin + bbox), checked by reading, no change; particle emitter positions are expressions, already routed through `_gm_x`/`_gm_y` by K4.)* views follow target, `outside_room` /
  `intersect_boundary`, `draw_sprite` in the draw queue (the desktop draws it at x - origin), mouse
  box with an origin (already picture-space; prove it), particles' emitter positions. One test each.
- [x] **K7 — extension ports.** *(done — **no code change was needed; the premise below was wrong.** The desktop raycast and Block World code never use the author's x/y for geometry: they take the picture's top-left with `room._sprite_top_left(inst)` (x − origin, y − origin, y down). The Kivy ports' `room_height - y - image_height` helpers (`_raycast_gm_xy`, `_bw_gm_xy`, climbing's `floor_at`/`ceiling_at`) compute that same point from the widget, and since K3 the widget corner IS the picture's corner, origins included. The seamless arrival offset is a difference of two picture corners of fixed sprites, so it equals the desktop's author-space offset. Proof: `test_raycast_climbing_stops_a_centred_camera_where_the_desktop_does` — a centred 16-px camera walks into a step it cannot climb and stops at the same x on both engines; adding the 8-px origin to the Kivy climbing centre fails it. Block World checked by reading (same helper shape, its desktop side `_sprite_top_left` at every site).)* `extensions/raycast_2_5d/export_kivy.py` (14 sites) and
  `extensions/block_world/export_kivy.py` (3) convert positions with `room_height - y - image_height`;
  route them through `_gm_x`/`_gm_y` so a camera or block sprite with an origin agrees with the desktop.
  Raycast/Block World Kivy tests unchanged; one new test with a centred-origin camera.
- [x] **K8 — instance scale.** *(done: the room entry's `scale_x`/`scale_y` are emitted at room placement (only when not 1); the picture rectangle is the frame scaled and truncated like the desktop's `int(width * scale_x)`, with its TOP edge kept at the unscaled y − origin (Kivy is y-up, so the rectangle's bottom moves); the mouse box is scaled about the origin like `point_over_instance`; collisions stay unscaled (the desktop's rectangle path). The trace harness now records the drawn size too. Proof: a trace test (a 3 × 1.5 ball stops at a post when its UNSCALED box reaches it; a half-size band) and a point-by-point mouse sweep over four origin/scale pairs, one negative. Mutations caught: scale not emitted, rectangle not lowered, size not updated, box not scaled. Scale is only ever set by the room editor — no action changes it, on any target.)* `scale_x`/`scale_y` baked from the room entry (`INSTANCE_ATTRS`-style),
  drawn size scaled, click box scaled about the origin, collisions unscaled — the desktop's behaviour.
  Real-Kivy frame test against a desktop frame.
- [x] **K9 — docs.** *(done: `TODO.md` — the Kivy origin/scale entry struck, new Export entries for the desktop's inconsistent scale rules and for Intersect Boundary running on no target; the Kivy section of the Exporting Games wiki page (EN + FR, hand-written pages) lists the remaining differences; `CLAUDE.md` note.)* `TODO.md` (strike the Kivy origin entry; add the desktop's scale-rule inconsistency),
  the Kivy export wiki page's limitations list (regenerate/edit per its rules), `CLAUDE.md` note.

Not in this plan: rotation (`image_angle`) on Kivy — the desktop's collisions ignore it too; a real
phone run (needs a device; `docs/RELEASE_QA_CHECKLIST.md`).
