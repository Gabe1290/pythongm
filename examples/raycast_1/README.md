# 2.5 D — Level 1

A Doom/Wolfenstein-style first-person view of **the same maze layout as
`maze_1`** — same rooms, same goal, same solvable paths. Where `maze_1`
shows the maze top-down with full-cell wall blocks, this sample renders
it as a raycast projection with **thin edge-walls** (8px partitions
sitting on cell boundaries, not 32px blocks filling a cell) — genuinely
Wolfenstein-proportioned corridors, not just a first-person camera bolted
onto the old blocky layout. `rooms/room0.json` and `room1.json` were
regenerated from `maze_1`'s original layout via a topology-preserving
conversion (same connectivity/solvability, different wall geometry), not
hand-redesigned. See
[`docs/RAYCAST_2_5D_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/RAYCAST_2_5D_PLAN.md) in the repo
root for the full engineering plan, including the "Complete rethink"
section on why full-cell walls didn't work for real turning clearance.

**This is 2.5D, not 3D** — gameplay logic is completely unchanged from
`maze_1` (the same 2D `x`/`y` position, the same solid-wall collision); only
the *picture* is faked into looking three-dimensional. There's no vertical
look (no pitch), corridors must be grid-aligned, and there's no true
room-over-room. That's a deliberate, honest limitation, not a missing
feature — see the plan doc's "why raycasting" pedagogy note.

**Status — fully textured (walls, sky, floor, billboards) on all three
targets: desktop (pygame), HTML5, and native (Kivy).** Walls sample a **brick
texture** (`spr_wall_texture`,
via `wall_texture`): each screen column samples a vertical strip at the ray's
hit position, scaled by distance, with the away-facing wall face at half
brightness as a free depth cue. The ceiling is a **DOOM-style sky** (`spr_sky`,
via `sky_texture`) — a panorama that pans horizontally as you turn (a full 360°
turn pans it once) and does *not* recede with distance, so it reads as an
infinitely-far horizon. The floor is a **cast stone texture** (`spr_floor`, via
`floor_texture`) — low-res floor casting (full-res per-pixel was ~13× too slow
in pure Python; `floor_cast_res` sets the downsample, 4 ≈ 5ms) that tiles per
grid cell and meets the wall bases seamlessly. `obj_goal` renders as a
camera-facing billboard sprite (scaled by distance, occluded by walls) — see
"What's new here". To go back to the flat look, clear
`wall_texture`/`sky_texture`/`floor_texture` on the `enable_raycast_view`
action.

## How to play

- **Up / Down** move forward / backward in whichever direction you're
  facing (continuous movement, not grid-snapped — walls still block you via
  the engine's normal solid-instance collision, unchanged from `maze_1`).
- **Left / Right** turn in place (rotates `facing_angle`, independent of
  movement — you can turn while standing still).
- **Objective:** find the goal. Touching it advances to the next room if one
  exists (same `obj_goal` logic as `maze_1`, byte-identical file).

## What's new here, engine-wise

- `GameInstance.facing_angle` — persistent look direction (GM angle
  convention: 0=right, 90=up, 180=left, 270=down), set via the new
  `set_facing_angle` action. Unlike the existing `direction` property
  (derived from `hspeed`/`vspeed`, always 0 when stationary), this survives
  standing still — required for "turn on the spot" FPS controls.
- `enable_raycast_view` — switches the current room to the raycast camera
  (bound to the calling instance, here `obj_person`'s `create` event) or
  back to normal top-down rendering.
- The wall map is **derived from this room's existing solid instances**,
  not a separate authoring format — but as of the thin-wall rework, it's
  derived as real edges (`GameRoom._build_raycast_walls`), not coarse
  per-cell occupancy: a solid instance's sprite aspect ratio decides
  whether it's a horizontal or vertical wall segment (roughly square
  falls back to blocking a whole cell, for backward compatibility with
  non-thin-wall content). This is what makes `obj_wall_h`/`obj_wall_v`'s
  8px thickness actually matter for both rendering and turning
  clearance, not just visually — see the plan doc's "Complete rethink"
  section.
- **Billboard sprites.** Any visible, non-solid instance with a sprite
  (here, `obj_goal`) draws as a camera-facing 2D sprite in the raycast
  view, scaled by distance and vertically centered on the horizon like a
  wall strip. Occlusion is real per-column clipping against the wall
  distances already computed for that frame's wall pass, so a goal
  behind a wall is properly hidden rather than showing through. This is
  a first cut of the plan doc's Phase 6 (walls only draw solid
  instances; billboards only draw non-solid ones, so nothing gets drawn
  twice) — no partial-transparency blending, no rotation to match the
  sprite's own facing, just the flat scale-and-clip a Wolfenstein-style
  engine used for pickups and enemies.

## Project structure

| File | Purpose |
|---|---|
| `project.json` | Project manifest |
| `rooms/room0.json`, `rooms/room1.json` | Same maze *topology* as `maze_1`, regenerated with thin edge-walls (see the plan doc's conversion algorithm) |
| `objects/obj_person.json` | Player/camera — `create` enables the raycast view, `keyboard` events drive turning + forward/back, registers `collision_with_obj_wall_h`/`_v` |
| `objects/obj_goal.json` | Goal object — byte-identical to `maze_1`'s |
| `objects/obj_wall_h.json`, `obj_wall_v.json` | Thin wall segments (32×8 and 8×32) — replace `maze_1`'s single full-block `obj_wall` |
| `sprites/` | `spr_person`, `spr_goal` (from `maze_1`) plus this sample's own `spr_wall_h`/`spr_wall_v` (thin, solid-color placeholders — never rendered in first-person mode, only their dimensions matter for collision/raycasting) |

## Things to tweak

- Turn rate is `3`°/frame (`room_speed: 30` → 90°/sec) and move speed is `3`
  px/frame, both hardcoded in `obj_person`'s `keyboard` events.
- FOV `66`°, `render_distance` `20` cells, `cell_size` `32` — all
  `enable_raycast_view` parameters on `obj_person`'s `create` event.
- Wall/floor/ceiling colors are also `enable_raycast_view` parameters —
  the flat-look fallback when the matching texture is cleared.
- Wall thickness is `8`px, hardcoded in the conversion that generated
  `rooms/*.json` (not a runtime parameter) — regenerate the rooms to
  change it.
- `spr_person` is **16×16** with a `(4,4)-(12,12)` collision bbox — the player
  was halved from the old 32×32 (and re-centred in its start cell, so the camera
  still sits at the cell centre) because the full-size player made the 1-cell
  corridors feel cramped; a smaller footprint gives much more room to move. The
  wall **brick texture** was likewise made finer (bricks at half scale) so the
  walls read as more distant — both tweaks trade "in-your-face" for a roomier
  sense of space.

## Export status

The **complete** first-person view now renders on **all three targets** —
desktop (pygame), **HTML5** (`export/HTML5/templates/engine.js`), and
**native/Kivy** (`export/Kivy/kivy_exporter.py`) — with facing-angle look
controls, textured + flat walls, the panning sky, low-res textured floor
casting, and occlusion-clipped billboard sprites. The three renderers share no
code (three hand-written copies), so their DDA core is locked together by
`tests/test_raycast_export_parity.py` (desktop↔Kivy exact numeric equality
across a 260-ray matrix; HTML5 structural parity, since there's no JS engine in
CI).

Floor casting uses the same low-res-cast-then-upscale approach on every target
(`floor_cast_res`, default 4); on-hardware timing spikes confirmed it fits
budget (browser ~0.4 ms at res=2; Kivy/AMD 840M ~5 ms at res=4). A project can
still clear `floor_texture` for a flat `floor_color` floor.

Available from the IDE's Welcome tab — pick **"2.5 D — Level 1"** from the
*Choose a sample* dropdown (opening a sample copies it into your Documents so
the bundled original stays pristine).

**Learn how it's built:** the in-app Tutorials panel has a 2.5D series (Lessons 11-14); see Lessons 11 and 12.
