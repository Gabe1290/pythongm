#!/usr/bin/env python3
"""Block World renderer -- Phases 2a-2c of the voxel-world plan (docs/VOXEL_WORLD_PLAN.md, deleted
2026-09-02 once done; read it with `git show 0fc511da^:docs/VOXEL_WORLD_PLAN.md`): a
first-person view of a world whose blocks STACK, which you can look up and
down in.

Reuses the SHAPE of extensions/raycast_2_5d/renderer.py (DDA ray marching,
per-column screen strips, camera-plane projection, fisheye correction) but
the hit test is genuinely different: raycast derives thin WALL EDGES from
sprite instances and a ray stops at a specific edge; a voxel world's blocks
each fill a whole grid cell, so this is the more standard "cell occupancy"
DDA (Amanatides & Woo), stepping cell by cell.

Where 2a stopped a ray at the first occupied cell on ONE layer and drew a
single cube centred on the horizon, 2b marches on and draws the whole
vertical STACK at each cell -- so a wall can be two blocks high, a step can
be climbed, and standing on a ledge lets you see over things. The vertical
projection is one line of maths, spelled out in render_block_world_view's
own docstring.

Looking up and down (2c) is a Y-shear -- see horizon_for -- so it costs the
horizontal DDA nothing. No sky, no billboards: later-phase work, mirroring
how raycast staged its own texturing in over several phases.

What ``room`` must provide is ordinary GameRoom API, none of it owned by
this extension: ``parse_color()``, ``_find_first_instance()``,
``_sprite_top_left()`` -- plus ``extension_state`` (the per-room namespace,
reached through ``state.py``).
"""

import math
import weakref

import pygame

from .state import (block_world_state, get_block, block_face_textures,
                    column_index, is_transparent, CHUNK_SIZE, DEFAULT_COLUMNS,
                    DEFAULT_RENDER_DISTANCE,
                    ensure_chunks_loaded, unload_distant_chunks,
                    world_revision)

_TEXTURE_CACHE = {}


def _load_texture(path):
    """Lazily load + cache a block face texture. Matches the convert_alpha
    convention runtime/game_runner.py's GameSprite already uses for sprite
    loading -- proven safe under this repo's headless
    (SDL_VIDEODRIVER=dummy) test setup, so no separate fallback is needed."""
    surface = _TEXTURE_CACHE.get(path)
    if surface is None:
        surface = pygame.image.load(path).convert_alpha()
        _TEXTURE_CACHE[path] = surface
    return surface


def march_ray(room, px: float, py: float, angle_rad: float,
              cell_size: int, max_cells: int):
    """Walk the DDA cell by cell, yielding one tuple per cell ENTERED:

        (map_x, map_y, entry_dist, exit_dist, side, tex_u)

    both distances in pixels from the ray origin. Phase 2b needs the exit
    distance as well as the entry one: a block's TOP face is a horizontal
    surface running from the near vertical face (entry) back to the far one
    (exit), so projecting it needs both edges.

    This is the single DDA in the extension -- cast_ray below is a thin
    first-hit wrapper over it, and Phase 3's block picking should reuse it
    too rather than growing a third copy of the same stepping code.

    The ray does NOT yield the cell the origin is already inside; a camera
    standing inside a block is a caller bug, not a thing to render.
    """
    px_cell, py_cell = px / cell_size, py / cell_size
    dx, dy = math.cos(angle_rad), math.sin(angle_rad)
    map_x, map_y = int(math.floor(px_cell)), int(math.floor(py_cell))

    delta_x = abs(1 / dx) if dx != 0 else 1e30
    delta_y = abs(1 / dy) if dy != 0 else 1e30

    if dx < 0:
        step_x = -1
        side_x = (px_cell - map_x) * delta_x
    else:
        step_x = 1
        side_x = (map_x + 1 - px_cell) * delta_x
    if dy < 0:
        step_y = -1
        side_y = (py_cell - map_y) * delta_y
    else:
        step_y = 1
        side_y = (map_y + 1 - py_cell) * delta_y

    for _ in range(max_cells):
        # The entry distance is deliberately recovered as (side - delta)
        # AFTER the step rather than captured before it. Those differ by an
        # ULP in floating point, and the pre-step value -- though marginally
        # the more accurate one -- shifts a strip edge by a pixel in the
        # occasional column where the rounding lands either side of an
        # integer. Phase 2a's renderer computed it this way, so matching it
        # keeps a single-layer world provably pixel-identical and leaves any
        # future difference meaning a real regression.
        if side_x < side_y:
            side_x += delta_x
            map_x += step_x
            side = 0
            entry = side_x - delta_x
        else:
            side_y += delta_y
            map_y += step_y
            side = 1
            entry = side_y - delta_y
        # Texture-U: fractional position along the hit face, same derivation
        # as raycast_2_5d.renderer.cast_ray.
        if side == 0:
            wall_coord = py_cell + entry * dy
            if dx > 0:
                wall_coord = -wall_coord
        else:
            wall_coord = px_cell + entry * dx
            if dy < 0:
                wall_coord = -wall_coord
        tex_u = wall_coord - math.floor(wall_coord)
        exit_cells = side_x if side_x < side_y else side_y
        yield (map_x, map_y, max(entry, 1e-4) * cell_size,
               exit_cells * cell_size, side, tex_u)


def cast_ray(room, px: float, py: float, z_layer: int, angle_rad: float,
             cell_size: int, max_cells: int):
    """First-hit raycast through the block grid at a SINGLE z_layer: march
    until the ray enters an occupied cell -- not "crosses an edge" (see this
    module's docstring for why that differs from raycast_2_5d's own
    cast_ray).

    Returns (distance_in_pixels, side, hit, tex_u, block_type):
      - side is 0 for a vertical face (x-step hit) or 1 for a horizontal one
        (y-step hit), the same convention raycast_2_5d uses -- a free depth
        cue for shading.
      - hit is False when the ray reached max range without entering an
        occupied cell; the caller must draw no strip for that column.
      - tex_u in [0, 1) is the horizontal texture coordinate along the hit
        face; block_type is the block id at the hit cell (or None on a miss).

    Since 2b the renderer draws every layer and uses march_ray directly, so
    this is no longer on the render path -- it stays as the single-layer
    query (Phase 3 picking, tests, anything wanting one answer not a stack).
    """
    side = 0
    for map_x, map_y, dist, _exit, side, tex_u in march_ray(
            room, px, py, angle_rad, cell_size, max_cells):
        block_type = get_block(room, map_x, map_y, z_layer)
        if block_type is not None:
            return dist, side, True, tex_u, block_type
    return max(float(max_cells), 1e-4) * cell_size, side, False, 0.0, None


def pick_block(room, cam_x, cam_y, layer, angle_rad, cell_size, reach):
    """What the camera's centre ray is pointing at (Phase 3).

    Returns ``(target, placement)``, each an ``(x, y, z)`` cell or None:

    - ``target`` is the first cell along the ray that holds a block -- what
      breaking removes.
    - ``placement`` is the empty cell a new block should occupy. In order of
      preference: the first GAP the ray passes through, else the cell
      immediately before the target, else — when the ray reaches nothing
      within ``reach`` — the cell directly ahead. None when there is nowhere
      valid (the camera is already up against a block, so the only cell
      "before" the target is the one the camera is standing in).

    A **gap** is an empty cell at the camera's layer with a block resting on
    top of it: the hole left by knocking a block out of a wall. It gets
    priority because otherwise such a hole can never be refilled — a
    one-cell-thick wall has no cell "before the hit" that IS the hole, from
    either side, so the block always lands somewhere past it. That was a real
    dead end found by playtesting, not a theoretical one. An open doorway is
    not a gap (nothing above it) and so is never blocked up by accident.

    Note the target still reaches PAST a gap, so the crosshair lights up on
    whatever is really behind the hole and can still be broken. Only where
    the new block goes changes.

    **A returned placement is always air**, and callers may rely on it: the
    march only advances past cells it has read as empty, and a first cell
    that is occupied returns immediately with no placement at all. Nothing
    downstream needs to re-check before building there.

    Deliberately the same march the renderer uses, at the same angle the
    centre column is drawn from, so you break exactly what is under the
    middle of the screen. A second raycast for picking would be a second
    thing to keep in step.

    Phase 2b's level camera constrains this: the ray runs horizontally at eye
    height, so it can only ever reach blocks on the camera's OWN layer. You
    build outwards at your feet and climb what you have built -- digging down
    and placing onto ground below you need the free look Phase 2c is for.

    Transparency is not consulted: glass is pickable like anything else, or
    it could not be broken.
    """
    first = None
    prev = None
    gap = None
    for map_x, map_y, _entry, _exit, _side, _tex_u in march_ray(
            room, cam_x, cam_y, angle_rad, cell_size, reach):
        if first is None:
            first = (map_x, map_y)
        if get_block(room, map_x, map_y, layer) is not None:
            if gap is not None:
                return (map_x, map_y, layer), gap
            return (map_x, map_y, layer), (prev[0], prev[1], layer) if prev else None
        if gap is None and get_block(room, map_x, map_y, layer + 1) is not None:
            gap = (map_x, map_y, layer)   # a hole with a block resting on it
        prev = (map_x, map_y)
    if gap is not None:
        return None, gap
    return None, (first[0], first[1], layer) if first else None


def project_point(wx, wy, wz, cam_x, cam_y, eye_z, facing_screen_rad,
                  fov_rad, screen_w, screen_h, cell_size, horizon=None):
    """Screen (x, y) for a world point, or None if it is at or behind the
    camera plane.

    The inverse of what the render loop does per column, and deliberately
    built from the same two facts, so an overlay lands exactly on the
    geometry underneath it:

    - depth is the CAMERA-PLANE distance (the component along the facing
      direction), the same already-fisheye-corrected quantity the wall pass
      shades and scales by;
    - the vertical mapping is render_block_world_view's one line,
      ``y = horizon + (eye_z - wz) * (screen_h * cell_size / depth)``.

    Horizontally, a column's ray offset satisfies
    ``lateral / depth == tan(fov/2) * camera_x`` with camera_x running -1 to
    +1 across the screen, so inverting that gives the column a point falls
    in. Screen-right is the facing direction turned +90 degrees in this
    y-down frame, i.e. ``(-dir_y, dir_x)``.
    """
    dir_x, dir_y = math.cos(facing_screen_rad), math.sin(facing_screen_rad)
    rel_x, rel_y = wx - cam_x, wy - cam_y
    depth = rel_x * dir_x + rel_y * dir_y
    if depth <= 1e-6:
        return None
    lateral = rel_x * -dir_y + rel_y * dir_x
    plane_tan = math.tan(fov_rad / 2)
    sx = screen_w * 0.5 * (1.0 + lateral / (depth * plane_tan))
    if horizon is None:
        horizon = screen_h * 0.5
    sy = horizon + (eye_z - wz) * (screen_h * cell_size / depth)
    return sx, sy


def screen_ray(sx, sy, facing_screen_rad, fov_rad, screen_w, screen_h,
               cell_size, horizon=None):
    """The 3D ray through a screen pixel, as ``(angle_rad, z_per_px)``.

    A level camera constrains the forward AXIS to horizontal; it does not
    make every ray horizontal. Each pixel still corresponds to a real ray
    sloping up or down, which is exactly what unproject_to_plane relies on.
    Reading that slope out explicitly is what lets picking work in three
    dimensions without the renderer gaining pitch.

    ``z_per_px`` is the change in height, in cells, per pixel travelled along
    the ray: negative below the horizon (descending), zero on it. Its
    magnitude is bounded by the screen: at the very bottom of a 600px view
    the ray drops about half a cell per cell travelled, roughly 26 degrees.
    That IS the vertical field of view, and it is why you cannot look
    straight down -- the limit Phase 2c exists to lift.
    """
    camera_x = 2.0 * sx / screen_w - 1.0
    offset = math.atan(math.tan(fov_rad / 2) * camera_x)
    if horizon is None:
        horizon = screen_h * 0.5
    z_per_px = -(sy - horizon) * math.cos(offset) / (screen_h * cell_size)
    return facing_screen_rad + offset, z_per_px


def pick_voxel(room, cam_x, cam_y, eye_z, angle_rad, z_per_px, cell_size,
               reach, z_min=-64, z_max=256):
    """March a 3D ray and return ``(target, placement)``.

    ``target`` is the first solid voxel it enters. ``placement`` prefers the
    same GAP pick_block prefers -- an empty voxel with a solid one directly
    above it (x, y, z+1) -- generalised from "cell" to "voxel": whichever
    empty voxel the ray reaches first that has something resting on it is
    remembered and preferred over whatever voxel merely happens to be next
    to the eventual hit. Without that, a hole punched through a wall stops
    being refillable the moment open space follows it before the ray hits
    something else -- see pick_block's docstring for the playtest that found
    this. Absent a gap, placement is the voxel on the near side of whichever
    FACE the ray came through, so pointing at a top face places on top and a
    side face places beside it -- no case analysis, it falls out of tracking
    the previous voxel. On a total miss (nothing within reach and no gap
    seen), placement is the FIRST voxel entered: build directly ahead, not
    wherever the march gave up.

    This is the general form of pick_block, and now literally: at
    z_per_px == 0 every voxel visited sits on the one layer eye_z floors to,
    one per cell, in the same order gap-then-hit-then-fallback -- the same
    walk, with the same result. The two coexist because the ACTIONS have a
    crosshair and no mouse: their ray is the centre column at the horizon,
    where z_per_px is 0 and this reduces to that walk exactly.

    Reuses the one DDA for the horizontal steps and tracks height across each
    cell's entry and exit distance, so a column the ray passes through
    diagonally has every layer it clips checked in ray order.
    """
    first = None
    prev = None
    gap = None
    for map_x, map_y, entry, exit_d, _side, _tex_u in march_ray(
            room, cam_x, cam_y, angle_rad, cell_size, reach):
        z_entry = eye_z + z_per_px * entry
        z_exit = eye_z + z_per_px * exit_d
        low, high = (z_entry, z_exit) if z_entry <= z_exit else (z_exit, z_entry)
        low = max(int(math.floor(low)), z_min)
        high = min(int(math.floor(high)), z_max)
        if high < low:
            continue                      # the ray left the world vertically
        layers = range(low, high + 1) if z_per_px >= 0 else range(high, low - 1, -1)
        for layer in layers:
            if first is None:
                first = (map_x, map_y, layer)
            if get_block(room, map_x, map_y, layer) is not None:
                if gap is not None:
                    return (map_x, map_y, layer), gap
                return (map_x, map_y, layer), prev
            if gap is None and get_block(room, map_x, map_y, layer + 1) is not None:
                gap = (map_x, map_y, layer)   # a hole with a block resting on it
            prev = (map_x, map_y, layer)
    if gap is not None:
        return None, gap
    return None, first


def unproject_to_plane(sx, sy, plane_z, cam_x, cam_y, eye_z,
                       facing_screen_rad, fov_rad, screen_w, screen_h,
                       cell_size, horizon=None):
    """Where a screen point lands on the horizontal plane at height
    ``plane_z``: returns world ``(x, y)`` in pixels, or None if that ray
    never meets the plane.

    The exact inverse of project_point, which is what makes a mouse cursor
    land on the cell it appears to be over. Rearranging that function's two
    mappings:

        depth   = (eye_z - plane_z) * screen_h * cell_size / (sy - horizon)
        lateral = depth * tan(fov/2) * (2 * sx / screen_w - 1)

    and the world point is the camera plus ``depth`` along the facing
    direction plus ``lateral`` along screen-right.

    Returns None when the screen point is on the wrong side of the horizon
    for the plane -- looking at or above it never meets a floor below you,
    and the divide would run away to infinity as it is approached.
    """
    if horizon is None:
        horizon = screen_h * 0.5
    drop = sy - horizon
    height = eye_z - plane_z
    if height == 0 or (drop > 0) != (height > 0) or abs(drop) < 1e-6:
        return None
    depth = height * screen_h * cell_size / drop
    lateral = depth * math.tan(fov_rad / 2) * (2.0 * sx / screen_w - 1.0)
    dir_x, dir_y = math.cos(facing_screen_rad), math.sin(facing_screen_rad)
    return (cam_x + dir_x * depth + -dir_y * lateral,
            cam_y + dir_y * depth + dir_x * lateral)


def draw_cell_outline(screen, cell, cam_x, cam_y, eye_z, facing_screen_rad,
                      fov_rad, cell_size, color=(255, 255, 255), alpha=95,
                      width=1, horizon=None):
    """Outline the FLOOR square of a world cell -- the footprint a block
    would occupy if it were placed there.

    Returns True if anything was drawn. Skips silently when a corner falls at
    or behind the camera plane: a partly-behind quad projects to nonsense,
    and half an outline is worse than none.

    Drawn through a small translucent surface sized to the outline's own
    bounding box rather than a full-screen overlay, so a faint line costs a
    few hundred pixels a frame instead of a screen-sized allocation.
    """
    x, y, z = cell
    w, h = screen.get_size()
    corners = [(x * cell_size, y * cell_size),
               ((x + 1) * cell_size, y * cell_size),
               ((x + 1) * cell_size, (y + 1) * cell_size),
               (x * cell_size, (y + 1) * cell_size)]

    points = []
    for wx, wy in corners:
        projected = project_point(wx, wy, z, cam_x, cam_y, eye_z,
                                  facing_screen_rad, fov_rad, w, h, cell_size,
                                  horizon)
        if projected is None:
            return False
        points.append(projected)

    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    left, top = int(math.floor(min(xs))) - width, int(math.floor(min(ys))) - width
    right, bottom = int(math.ceil(max(xs))) + width, int(math.ceil(max(ys))) + width
    left, top = max(0, left), max(0, top)
    right, bottom = min(w, right), min(h, bottom)
    if right <= left or bottom <= top:
        return False  # entirely off-screen

    overlay = pygame.Surface((right - left, bottom - top), pygame.SRCALPHA)
    pygame.draw.lines(overlay, tuple(color) + (alpha,), True,
                      [(px - left, py - top) for px, py in points], width)
    screen.blit(overlay, (left, top))
    return True


# --- wall shading -----------------------------------------------------
# A smaller, self-contained copy of raycast_2_5d.renderer's shading formula
# -- deliberately duplicated rather than imported, so each extension stays
# independently removable (see extensions/README.md).
SIDE_SHADE = 0.85
FOG_STRENGTH = 0.55
MIN_SHADE = 0.35

# _draw_wall_strip can apply its distance shading either to the 1px texture
# column (before scaling) or to the scaled strip (after). The two are
# pixel-identical -- see the comment there -- so this is purely a cost choice:
# shading at source touches src_h pixels but needs a Surface copy, shading the
# strip touches strip_w * dest_h and needs none. Source wins once the strip is
# this many times taller than its source, which is exactly the near-wall case
# that dominates a frame while the player walks.
_SHADE_AT_SOURCE_ABOVE = 8

# Horizontal faces (Phase 2b). A top face catches the light and a bottom face
# is in shadow; without that split a stepped stack reads as one flat mass,
# since every face would otherwise share the vertical faces' shading.
TOP_SHADE = 1.15
BOTTOM_SHADE = 0.55

# How high the eye sits above the layer the feet are on.
#
# 1.5 makes the camera a TWO-BLOCK-TALL body, the way every block game does,
# and that is load-bearing rather than cosmetic: a block beside you has its
# top face at z = 1, so an eye at 0.5 is BELOW that surface and sees its
# underside. You cannot stack onto a block at your own level, at any pitch,
# because the face is pointing away from you. Playtesting found exactly that.
#
# Phases 2a and 2b drew 0.5 (2a centred a 1-cell cube on the horizon), which
# is why the pixel-identity proof recorded in the plan doc used that value.
# Changing the default is free only because no sample ships on this engine
# yet -- after Phase 5 it would not be.
DEFAULT_EYE_HEIGHT = 1.5


def eye_z_for(cfg):
    """The camera's eye height in cells: the layer its body occupies plus
    how far up its eye sits in that layer.

    The renderer, picking (handlers._pick) and the mouse-aim preview tool
    all need this exact number and must never disagree on it -- a mismatch
    is how picking drifts away from the crosshair. This is the one place it
    is computed; call it rather than re-deriving ``z_layer`` + ``eye_height``
    inline.

    ``z_layer`` is a clean whole number at rest (still true for every
    project that doesn't configure gravity -- move_and_collide's legacy
    footing always snaps to an exact layer). Tier 7a's gravity mode
    (handlers.execute_apply_gravity_action) needs it to carry sub-layer
    precision mid-jump/fall so the eye rises and falls smoothly instead of
    snapping between whole layers -- read as a plain float, not through
    ``int()``, for exactly that reason. World-grid lookups (which cell a
    ray is in) are unaffected: those key off x/y columns only, never z_layer.
    """
    return float(cfg.get("z_layer", 0)) + float(cfg.get("eye_height", DEFAULT_EYE_HEIGHT))

# Horizontal faces are cast every Nth screen row and the column upscaled.
# 4 matches raycast_2_5d's floor_cast_res default, chosen there by the same
# reasoning: full-res per-pixel casting is roughly an order of magnitude too
# slow in pure Python, and on a horizontal plane the rows between samples
# differ too little for the interpolation to show.
DEFAULT_TOP_CAST_RES = 4

# Distance fog. Geometry fades toward `fog_color` (the sky, unless a project
# says otherwise) as it recedes, reaching it exactly at the render distance --
# so the far edge of the world reads as haze rather than the hard cut it was.
#
# That cut is the reason this exists. Before it, the world simply stopped and
# the flat floor colour showed through: a dark brown void with a floating
# island of terrain on it, which made a shorter render distance unusable even
# though it is by far the biggest performance dial this renderer has (16 -> 10
# cells measured 15.4 -> 32.8 fps on block_world_2, past its 30fps target).
# See docs/BLOCK_WORLD_PERF_PLAN.md.
#
# Squared rather than linear so the near and middle distance stay clear and
# the haze gathers where the geometry is about to run out; 1.0 exactly at
# max_dist is what makes the boundary invisible.
FOG_CURVE = 2.0

# Below this a strip's fog is not worth an extra Surface op -- it is under a
# pixel of colour shift on an 8-bit channel.
FOG_SKIP_BELOW = 0.02

# At or above this a strip IS the fog colour, so it can be one flat fill: no
# subsurface, no scale, no blit. The most distant geometry is also the most
# numerous, which makes this a speed-up, not just a shortcut.
FOG_OPAQUE_ABOVE = 0.985

# How far past the fogged void the floor keeps fading, as a multiple of the
# void's own height, and in how many steps. Purely cosmetic: it stops the
# bottom of the haze being a second hard line.
FLOOR_HAZE_TAIL = 0.5
FLOOR_HAZE_BANDS = 16


def fog_amount(corrected: float, max_dist: float) -> float:
    """How far a surface at this distance has faded into the fog, in [0, 1].

    Deliberately independent of wall_shade/face_shade: those stay exactly as
    they were (and stay pinned across the three renderers by
    tests/test_block_world_export_parity.py), and fog composes on top of
    whatever they return.
    """
    if max_dist <= 0:
        return 0.0
    t = corrected / max_dist
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    return t ** FOG_CURVE


# The additive half of the fog blend, memoised. Building it inline was the
# first version's real cost: `tuple(int(c * fog) for c in fog_color[:3])` is a
# generator, a slice and a tuple built ~9,000 times a frame, which cost more
# than the Surface op it fed. Quantising to FOG_ADD_STEPS makes the cache
# small and the lookup a dict hit; the step is far finer than an 8-bit channel
# can show.
FOG_ADD_STEPS = 128


def fog_add_for(fog, fog_color, cache):
    """The `fog_color * fog` term, quantised and cached per frame."""
    key = int(fog * FOG_ADD_STEPS)
    hit = cache.get(key)
    if hit is None:
        f = key / FOG_ADD_STEPS
        hit = cache[key] = (int(fog_color[0] * f), int(fog_color[1] * f),
                            int(fog_color[2] * f))
    return hit


def fog_mix(color, fog, fog_color):
    """Blend a resolved RGB tuple toward the fog colour."""
    if fog <= FOG_SKIP_BELOW:
        return color
    keep = 1.0 - fog
    return tuple(int(c * keep + f * fog) for c, f in zip(color[:3], fog_color[:3]))


# Looking up and down (Phase 2c) is a Y-SHEAR: the horizon slides along the
# screen and every other formula is left alone. That works because the whole
# renderer expresses height as
#     y = horizon + (eye_z - zval) * (screen_h * cell_size / distance)
# and because pitch does not change AZIMUTH -- a screen column still
# corresponds to the same ray, so the horizontal DDA is untouched.
#
# It is a shear, not a rotated camera: vertical edges stay vertical instead
# of converging. Doom did the same, and for a world made of cubes the
# parallel edges arguably read better than true perspective would. Past
# roughly this clamp the stretch stops being convincing, and tan() runs away.
MAX_PITCH_DEGREES = 70.0


def clamp_pitch(pitch_degrees):
    """Clamp a look angle to +/-MAX_PITCH_DEGREES.

    The one place this bound is applied -- call it at every site that WRITES
    ``cfg["pitch"]`` (set_look_pitch, enable_block_world_view, the preview
    tool's look controls), not just here at render time. horizon_for clamps
    too, defensively, so a stored value that somehow got past every writer
    still cannot rotate the view inside out -- but a config that never
    actually held a clamped number is a bug in its own right (e.g. a project
    JSON round-trip that reads pitch back out expects the bound already
    applied), so writers should not rely on the render-time clamp alone.
    """
    return max(-MAX_PITCH_DEGREES, min(MAX_PITCH_DEGREES, float(pitch_degrees)))


def horizon_for(screen_h, pitch_degrees):
    """Screen row the horizon sits on for a given look angle.

    Positive pitch looks UP, which pushes the horizon DOWN the screen. The
    vertical focal length works out to exactly screen_h pixels -- a point one
    cell above the eye at one cell away lands screen_h * (cell/cell) from the
    horizon -- so the shift is simply ``screen_h * tan(pitch)``.
    """
    pitch = clamp_pitch(pitch_degrees)
    return screen_h * 0.5 + screen_h * math.tan(math.radians(pitch))


def wall_shade(side: int, corrected: float, max_dist: float) -> float:
    """Brightness multiplier in [MIN_SHADE, 1] for a wall strip."""
    side_factor = SIDE_SHADE if side == 1 else 1.0
    t = corrected / max_dist if max_dist > 0 else 0.0
    if t < 0.0:
        t = 0.0
    elif t > 1.0:
        t = 1.0
    shade = side_factor * (1.0 - FOG_STRENGTH * t)
    return shade if shade > MIN_SHADE else MIN_SHADE


def face_shade(corrected: float, max_dist: float, facing: float) -> float:
    """Brightness for a HORIZONTAL face (top/bottom) at a given distance.

    Same fog curve as wall_shade so a stack's vertical and horizontal faces
    recede together, but with the top/bottom light constant in place of the
    x/y side hint. Clamped to 1.0 at the top so TOP_SHADE brightens a near
    face without blowing it out."""
    t = corrected / max_dist if max_dist > 0 else 0.0
    if t < 0.0:
        t = 0.0
    elif t > 1.0:
        t = 1.0
    shade = facing * (1.0 - FOG_STRENGTH * t)
    if shade > 1.0:
        shade = 1.0
    return shade if shade > MIN_SHADE else MIN_SHADE


_AVG_COLOR_CACHE = {}


def face_average_color(path):
    """The average colour of a face texture, cached.

    Phase 2b draws horizontal faces as flat colour rather than mapping the
    texture per pixel. Per-pixel floor casting is the expensive step the
    raycast arc deliberately deferred on two of its three targets, and a
    step or a pit reads correctly without it -- what matters is that the top
    of a block is a distinct surface at the right screen position, not that
    its grain is visible. Textured tops belong with 2c's real 3D marching.
    """
    color = _AVG_COLOR_CACHE.get(path)
    if color is None:
        surface = _load_texture(path)
        try:
            color = pygame.transform.average_color(surface, consider_alpha=True)
        except TypeError:  # pygame < 2.1.3 has no consider_alpha
            color = pygame.transform.average_color(surface)
        color = tuple(int(c) for c in color[:3])
        _AVG_COLOR_CACHE[path] = color
    return color


def _has_neighbor(stack, index, delta):
    """Is there an entry at ``stack[index]``'s z-value + ``delta``?
    ``delta=+1`` asks "is something resting directly on top of this entry"
    (hides its top face); ``delta=-1`` asks the same for directly below
    (hides its bottom face).

    O(1): ``stack`` is sorted lowest z first (see ``column_index``'s
    guarantee), so a neighbouring z-value, if present at all, can only be
    the very next or previous entry -- a full rescan of the stack (what an
    earlier version of this did, checking "is z+1 present anywhere") is
    unneeded work the caller's own loop index already avoids.
    """
    j = index + (1 if delta > 0 else -1)
    return 0 <= j < len(stack) and stack[j][0] == stack[index][0] + delta


def _fully_covers(stack, eye_z, horizon, screen_h, px_per_cell):
    """Does this cell's stack hide everything behind it in this column?

    Only true for a GAPLESS stack of OPAQUE blocks. Two ways to be seen
    through, and both have to be excluded:

    - a hole in the stack, so the ray passes between blocks;
    - a transparent block (glass, water, ice), so the ray passes THROUGH one.

    Missing the second cost a real bug, reported from a playtest: a glass
    block looked right from the side and from a distance, then showed raw sky
    and floor through itself when you walked up to it face-on. Nothing was
    wrong with the compositing -- getting close simply made the glass big
    enough to satisfy the covers-the-screen test, which stopped the march, so
    the blocks it should have been compositing against were never drawn.
    Distance-dependent, which is why it read as a rendering glitch rather
    than an occlusion one."""
    lowest, highest = stack[0][0], stack[-1][0]
    if len(stack) != highest - lowest + 1:
        return False
    for _z, block_type in stack:
        if is_transparent(block_type):
            return False
    return (horizon + (eye_z - (highest + 1)) * px_per_cell <= 0
            and horizon + (eye_z - lowest) * px_per_cell >= screen_h)


def _stack_opaque_spans(stack, eye_z, horizon, px_per_cell, screen_h):
    """Per-block screen-Y spans for this stack's OPAQUE blocks, clipped to
    the visible screen (gaps and transparent blocks contribute nothing --
    they let farther geometry show through, so they can never be claimed as
    occluding it).

    The column loop now uses `_stack_draw_flags`, which also counts opaque
    top faces as cover and looks at transparent blocks (2026-12-28); this is
    kept for its tests and as the plain statement of the wall-only rule.
    What it was for: a farther
    cell whose entire span already falls inside nearer, already-collected
    coverage is guaranteed to be painted over (painting runs far-to-near,
    see the loop's own comment) and can be dropped without ever touching a
    pixel a player could see -- purely a perf shortcut, same guarantee
    `_fully_covers` already relies on for the single-stack case.

    Deliberately per-BLOCK rather than one merged span per stack: a distant
    tall wall can be fully hidden by several nearer, shorter cells acting
    TOGETHER even when no single nearer cell alone covers its whole height
    (their `covered` contributions land at different screen rows and
    combine) -- checking each block separately catches that; collapsing to
    one span per stack does not. Measured on the bundled samples: the
    coarser one-span-per-stack version was neutral-to-slightly-worse on an
    open, mostly single-block-tall scene (block_world_2, procedurally
    generated) and lost block_world_1's entire ~25% win on its maze-like
    corridors -- the fine-grained check is what actually pays for its own
    bookkeeping."""
    spans = []
    for z, block_type in stack:
        if is_transparent(block_type):
            continue
        y0 = horizon + (eye_z - (z + 1)) * px_per_cell
        y1 = horizon + (eye_z - z) * px_per_cell
        if y0 < 0.0:
            y0 = 0.0
        if y1 > screen_h:
            y1 = screen_h
        if y1 > y0:
            spans.append((y0, y1))
    return spans


def _stack_draw_flags(stack, eye_z, horizon, px_per_cell, px_per_cell_far, screen_h, covered):
    """What of this cell still needs painting, and what it hides from farther cells.

    Returns ``(flags, spans)``. ``flags`` holds one ``(draw_wall, draw_face)`` pair per block of the
    stack, False where nearer geometry (``covered``) already hides every row of it or where it is entirely
    off screen. ``draw_face`` is about the one horizontal face the paint loop would draw for that block --
    its top (eye above it, nothing stacked on it) or its underside (eye below it, nothing under it) -- and is
    False when neither applies. ``spans`` are the screen rows the cell's OPAQUE blocks paint over
    completely, walls and horizontal faces both, for the caller to add to ``covered``.

    Two things this replaced, both found on 2026-12-28 by rendering random worlds with and without the
    culling. The cell used to be dropped once its opaque WALLS were covered, ignoring its transparent
    blocks (glass, water, grass): one standing on a hidden stone block vanished and the sky showed through
    (15 of 300 scenes lost 2 to 156 pixels). And only walls counted as cover, so the tops of nearer blocks
    -- most of what open terrain seen from above shows -- never hid anything behind them."""
    flags = []
    spans = []
    n = len(stack)
    for i, (z, block_type) in enumerate(stack):
        y0 = horizon + (eye_z - (z + 1)) * px_per_cell
        y1 = y0 + px_per_cell
        if y0 < 0.0:
            y0 = 0.0
        if y1 > screen_h:
            y1 = screen_h
        opaque = not is_transparent(block_type)
        wall = y1 > y0 and not (covered and _is_covered(covered, y0, y1))
        if opaque and y1 > y0:
            spans.append((y0, y1))
        face = False
        if eye_z > z + 1 and not (i + 1 < n and stack[i + 1][0] == z + 1):
            f0 = horizon + (eye_z - (z + 1)) * px_per_cell_far
            f1 = horizon + (eye_z - (z + 1)) * px_per_cell
        elif eye_z < z and not (i > 0 and stack[i - 1][0] == z - 1):
            f0 = horizon + (eye_z - z) * px_per_cell
            f1 = horizon + (eye_z - z) * px_per_cell_far
        else:
            f0 = f1 = None
        if f0 is not None:
            if f0 > f1:
                f0, f1 = f1, f0
            if f0 < 0.0:
                f0 = 0.0
            if f1 > screen_h:
                f1 = screen_h
            face = f1 > f0 and not (covered and _is_covered(covered, f0, f1))
            if opaque and f1 > f0:
                spans.append((f0, f1))
        flags.append((wall, face))
    return flags, spans


def _merge_covered(covered, y0, y1):
    """Fold [y0, y1) into `covered`, a sorted list of merged, non-touching
    screen-Y intervals, in place."""
    if y1 <= y0:
        return
    merged = []
    placed = False
    for a, b in covered:
        if b < y0:
            merged.append((a, b))
        elif y1 < a:
            if not placed:
                merged.append((y0, y1))
                placed = True
            merged.append((a, b))
        else:
            y0, y1 = min(y0, a), max(y1, b)
    if not placed:
        merged.append((y0, y1))
    covered[:] = merged


def _is_covered(covered, y0, y1):
    """Is [y0, y1) entirely inside the union of `covered`? `covered`'s
    entries are already merged/sorted, so containment in any single entry
    is sufficient -- overlapping or touching spans never stay separate."""
    if y1 <= y0:
        return True
    return any(a <= y0 and y1 <= b for a, b in covered)


# When a texel is taller than the screen (standing against a wall), the strip below would be scaled to a
# height far beyond what is ever shown -- measured 133,000 px for a 480 px window, 76x the screen's area
# scaled per frame while walking in block_world_1, 40% of the frame. Above this multiple of the screen
# height, _fill_visible_window paints just the rows that get blitted instead.
_WINDOW_FILL_ABOVE = 2


def _fill_visible_window(screen, x0, y0, strip_w, vis_h, col_surf, src_h, dest_h, frac_px,
                         shade, shade_at_source, fogging, fog_add):
    """Paint exactly what blitting ``transform.scale(col_surf, (strip_w, dest_h))`` would show, without
    building that surface: one fill per source texel in the visible window.

    It relies on two facts, both checked by tests/test_block_world_window_fill.py:
    * pygame's ``transform.scale`` maps destination row r to source row ``r * src_h // dest_h`` (verified
      exhaustively against the real function, up to 200,000 px tall);
    * shading and fog commute with that nearest-neighbour copy (the shade-at-source proof above), so they
      are applied to the 1px source column here whichever branch the caller would have taken.
    Returns False -- having drawn nothing -- when a texel in the window is not fully opaque: a fill cannot
    blend the way a blit does, so the caller falls back to the scale + blit path."""
    col = col_surf
    if not shade_at_source and (fogging or shade < 1.0):
        v = int(shade * 255)
        col = col.copy()
        col.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
        if fogging:
            col.fill(fog_add, special_flags=pygame.BLEND_RGB_ADD)
    off = int(round(frac_px))
    if off < 0:
        off = 0
    elif off > dest_h - 1:
        off = dest_h - 1
    covered = dest_h - off
    if vis_h < covered:
        covered = vis_h
    fills = []
    end = off + covered
    for j in range(off * src_h // dest_h, (end - 1) * src_h // dest_h + 1):
        c = col.get_at((0, j))
        if c.a != 255:
            return False
        a = -((-j * dest_h) // src_h)                  # first destination row of texel j
        b = -((-(j + 1) * dest_h) // src_h)            # first row of texel j + 1
        if a < off:
            a = off
        if b > end:
            b = end
        if b > a:
            fills.append(((c.r, c.g, c.b), (x0, y0 + a - off, strip_w, b - a)))
    if covered < vis_h:                                # the seam patch: repeat the strip's last row
        c = col.get_at((0, (dest_h - 1) * src_h // dest_h))
        if c.a != 255:
            return False
        fills.append(((c.r, c.g, c.b), (x0, y0 + covered, strip_w, vis_h - covered)))
    for color, rect in fills:
        screen.fill(color, rect)
    return True


def _draw_wall_strip(screen, x0, strip_w, y_top, full_h, shade,
                     texture_path, tex_u, flat_color, screen_h=None,
                     fog=0.0, fog_color=None, fog_add=None):
    """One block's vertical face in one column.

    Runs up to ~18,000 times a frame on open terrain, where the profile is
    flat -- no hot spot, just per-call overhead repeated. The clamps below are
    therefore written as conditionals rather than min()/max(): builtin calls
    cost a full Python call each, and they were 10.6% of a whole frame across
    ~272,000 calls. Same arithmetic, same results; only the dispatch differs.
    """
    if screen_h is None:
        screen_h = screen.get_height()
    y0 = int(math.floor(y_top))
    if y0 < 0:
        y0 = 0
    y1 = int(math.ceil(y_top + full_h))
    if y1 > screen_h:
        y1 = screen_h
    vis_h = y1 - y0
    if vis_h <= 0:
        return

    if fog_color is not None and fog >= FOG_OPAQUE_ABOVE:
        # Fully fogged: the strip IS the fog colour, so skip the texture work
        # entirely. The furthest geometry is also the most numerous, which
        # makes this the cheapest strip in the frame instead of the same
        # subsurface/scale/shade/blit as a wall in your face.
        screen.fill(fog_color, (x0, y0, strip_w, vis_h))
        return

    if texture_path is None:
        lit = tuple(int(c * shade) for c in flat_color)
        if fog_color is not None:
            lit = fog_mix(lit, fog, fog_color)
        screen.fill(lit, (x0, y0, strip_w, vis_h))
        return

    fogging = fog_color is not None and fog > FOG_SKIP_BELOW
    if fogging:
        # out = texel * shade * (1 - fog) + fog_color * fog -- an exact lerp
        # toward the fog colour, expressed as the multiply this already did
        # (with the factor scaled down) plus one add. Both commute with the
        # nearest-neighbour scale below, so either may be applied to the 1px
        # source column just as the shade is.
        shade *= (1.0 - fog)
        if fog_add is None:
            fog_add = tuple(int(c * fog) for c in fog_color[:3])

    frame = _load_texture(texture_path)
    tw, th = frame.get_width(), frame.get_height()
    tex_x = int(tex_u * tw)
    if tex_x < 0:
        tex_x = 0
    elif tex_x > tw - 1:
        tex_x = tw - 1
    # Sub-texel crop (see raycast_2_5d.renderer's identical comment):
    # rounding src_y per column would snap adjacent columns to different
    # texels on a close wall, so crop to the floor texel and carry the
    # remainder as a blit offset instead.
    texels_per_px = th / full_h
    src_y_f = (y0 - y_top) * texels_per_px
    src_y = int(math.floor(src_y_f))
    if src_y < 0:
        src_y = 0
    elif src_y > th - 1:
        src_y = th - 1
    frac_px = (src_y_f - src_y) / texels_per_px
    need = int(math.ceil(vis_h * texels_per_px)) + 2
    src_h = th - src_y
    if need < src_h:
        src_h = need
    if src_h < 1:
        src_h = 1
    dest_h = int(round(src_h / texels_per_px))
    if dest_h < 1:
        dest_h = 1
    col_surf = frame.subsurface((tex_x, src_y, 1, src_h))
    shade_at_source = (shade < 1.0
                       and strip_w * dest_h > _SHADE_AT_SOURCE_ABOVE * src_h)
    if shade_at_source:
        # Shade the 1px SOURCE column, not the scaled strip. pygame's
        # transform.scale is a nearest-neighbour copy, so every destination
        # pixel takes its value from exactly one source pixel and a per-pixel
        # multiply commutes with it -- byte-identical output, verified across
        # 2,464 (src_h, dest_h, strip_w, shade) combinations by
        # tests/test_block_world_shading.py. Shading here instead costs
        # src_h pixels rather than strip_w * dest_h, and dest_h is the full
        # screen height for a wall you are standing next to: profiled at 48.9%
        # of the entire frame while walking in block_world_1, 23.5M shaded
        # px/frame against 319K here.
        #
        # NOTE this rests on `scale` specifically -- `smoothscale` interpolates
        # between source pixels and would NOT commute. Do not carry this over
        # if the scale below ever changes.
        #
        # The copy is not optional: col_surf is a subsurface of the CACHED
        # texture, so filling it in place would permanently darken the texture
        # for every later draw.
        v = int(shade * 255)
        col_surf = col_surf.copy()
        col_surf.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
        if fogging:
            col_surf.fill(fog_add, special_flags=pygame.BLEND_RGB_ADD)
    if dest_h > _WINDOW_FILL_ABOVE * screen_h and _fill_visible_window(
            screen, x0, y0, strip_w, vis_h, col_surf, src_h, dest_h, frac_px,
            shade, shade_at_source, fogging, fog_add):
        return
    strip = pygame.transform.scale(col_surf, (strip_w, dest_h))
    if fogging and shade_at_source:
        pass                      # already applied to the source column
    elif fogging:
        v = int(shade * 255)
        strip.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
        strip.fill(fog_add, special_flags=pygame.BLEND_RGB_ADD)
    elif shade < 1.0 and not shade_at_source:
        # Short strip: the copy above would cost more than it saves, so shade
        # the destination as before. Measured, not assumed -- shading at source
        # unconditionally made block_world_2 (all distant blocks, ~21,800
        # strips a frame) 15% SLOWER even while it made walking in
        # block_world_1 3x faster. The two branches are pixel-identical.
        v = int(shade * 255)
        strip.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
    off = int(round(frac_px))
    if off < 0:
        off = 0
    elif off > dest_h - 1:
        off = dest_h - 1
    covered = dest_h - off
    if vis_h < covered:
        covered = vis_h
    screen.blit(strip, (x0, y0), (0, off, strip_w, covered))
    if covered < vis_h:
        # dest_h ROUNDS the scaled column height while vis_h CEILS the span
        # it has to fill, so the two disagree by a pixel often enough to
        # leave a seam along the bottom of a wall -- 2a showed the flat floor
        # colour there, and 2b would show whatever block stands behind. Repeat
        # the strip's last row into the shortfall rather than rescaling the
        # whole strip to fit: rescaling shifts every texel above the seam too,
        # which recolours the entire wall to patch one row.
        last_row = strip.subsurface((0, dest_h - 1, strip_w, 1))
        screen.blit(pygame.transform.scale(last_row, (strip_w, vis_h - covered)),
                    (x0, y0 + covered))


def _draw_horizontal_face(screen, x0, strip_w, y_a, y_b, color,
                          fog=0.0, fog_color=None, fog_add=None):
    """A block's top or bottom face in one column, flat-shaded: the span
    between its near edge (the cell's entry distance) and its far edge (the
    exit). The fallback when texturing is off."""
    screen_h = screen.get_height()
    y0 = max(0, int(math.floor(min(y_a, y_b))))
    y1 = min(screen_h, int(math.ceil(max(y_a, y_b))))
    if y1 > y0:
        if fog_color is not None:
            color = fog_mix(color, fog, fog_color)
        screen.fill(color, (x0, y0, strip_w, y1 - y0))


_HORIZONTAL_FACE_SCRATCH = None


def _horizontal_face_scratch(samples):
    """A reusable 1xN scratch surface for _draw_horizontal_face_textured,
    grown (never shrunk) to fit rather than allocated fresh every call.

    This runs once per exposed top/bottom face per column -- up to a few
    hundred times a frame on a scene with a lot of visible deck -- and
    raycast_2_5d.cast_floor_plane already established the one-scratch-
    surface pattern for the identical reason. Created lazily (module import
    must not need a live pygame display) rather than at module scope."""
    global _HORIZONTAL_FACE_SCRATCH
    if _HORIZONTAL_FACE_SCRATCH is None or _HORIZONTAL_FACE_SCRATCH.get_height() < samples:
        _HORIZONTAL_FACE_SCRATCH = pygame.Surface((1, samples))
    return _HORIZONTAL_FACE_SCRATCH.subsurface((0, 0, 1, samples))


_TEXEL_TABLES = weakref.WeakKeyDictionary()


def _texel_table(texture, tw, th):
    """Every pixel of a face texture as a flat list (row by row, ``ty * tw + tx``), built once per
    texture. _draw_horizontal_face_textured reads a texel per sampled row, thousands a frame; a
    list index is several times cheaper than Surface.get_at. Same Color objects get_at returns,
    so the drawn pixels are identical. Safe to keep: a texture is loaded once (_load_texture) and
    never drawn into. Weakly keyed, so a texture nobody holds is not kept alive."""
    table = _TEXEL_TABLES.get(texture)
    if table is None:
        at = texture.get_at
        table = [at((tx, ty)) for ty in range(th) for tx in range(tw)]
        _TEXEL_TABLES[texture] = table
    return table


def _draw_horizontal_face_textured(screen, x0, strip_w, y_a, y_b, texture,
                                   cam_x, cam_y, dir_x, dir_y, cos_off,
                                   plane_z, eye_z, horizon, cell_size,
                                   shade, res, screen_h=None,
                                   fog=0.0, fog_color=None, fog_add=None):
    """The same face, texture-mapped.

    Inverting the projection gives the distance to the plane for a screen
    row directly -- ``y = horizon + (eye_z - zval) * (h * cell / dist)``
    rearranges to::

        dist_perp = (eye_z - plane_z) * h * cell_size / (y - horizon)

    so each row of the span is a known distance out along this column's ray,
    and the world point there gives the texel. Sampled every ``res`` rows
    into a one-pixel-wide column and upscaled, the trick
    raycast_2_5d.cast_floor_plane uses -- full-res per-pixel casting is an
    order of magnitude too slow in pure Python, and vertical neighbours on a
    horizontal plane differ little enough that the interpolation is close to
    free visually.

    Shading is applied once to the finished column with a hardware multiply,
    never per texel.
    """
    if screen_h is None:
        screen_h = screen.get_height()
    lo, hi = (y_a, y_b) if y_a < y_b else (y_b, y_a)
    y0 = int(math.floor(lo))
    if y0 < 0:
        y0 = 0
    y1 = int(math.ceil(hi))
    if y1 > screen_h:
        y1 = screen_h
    span = y1 - y0
    if span <= 0:
        return
    if fog_color is not None and fog >= FOG_OPAQUE_ABOVE:
        screen.fill(fog_color, (x0, y0, strip_w, span))
        return
    tw, th = texture.get_width(), texture.get_height()
    if tw <= 0 or th <= 0:
        return
    fogging = fog_color is not None and fog > FOG_SKIP_BELOW
    if fogging:
        shade *= (1.0 - fog)
        if fog_add is None:
            fog_add = tuple(int(c * fog) for c in fog_color[:3])

    # Same sign top or bottom: looking down, eye_z > plane_z and the rows sit
    # below the horizon; looking up, both flip. The ratio stays positive.
    k = (eye_z - plane_z) * screen_h * cell_size
    samples = (span + res - 1) // res
    if samples < 1:
        samples = 1
    table = _texel_table(texture, tw, th)
    floor = math.floor
    inv_cell = 1.0 / cell_size
    tw1, th1 = tw - 1, th - 1

    # The texel for screen row y, written out where it is used (it runs once per sampled row,
    # thousands of times a frame, so the call itself cost as much as the work). The arithmetic is
    # exactly the old _texel helper's, term for term, so the pixels are identical.
    if samples == 1:
        # Most faces are a handful of rows -- a distant deck is hundreds of
        # one-sample slivers. Allocating a Surface and scaling it to fill a
        # span this short costs far more than the fill it replaces, and per
        # face per column that overhead was the dominant cost.
        denom = y0 + 0.5 - horizon
        if -1e-6 < denom < 1e-6:
            denom = 1e-6 if denom >= 0 else -1e-6
        ray_dist = (k / denom) / cos_off
        gx = (cam_x + dir_x * ray_dist) * inv_cell
        gy = (cam_y + dir_y * ray_dist) * inv_cell
        tx = int(tw * (gx - floor(gx)))
        ty = int(th * (gy - floor(gy)))
        color = table[(ty if ty < th1 else th1) * tw + (tx if tx < tw1 else tw1)]
        if shade < 1.0:
            color = tuple(int(c * shade) for c in color[:3])
        if fogging:
            color = tuple(min(255, c + f) for c, f in zip(color, fog_add))
        screen.fill(color, (x0, y0, strip_w, span))
        return

    column = _horizontal_face_scratch(samples)
    put = column.set_at

    for i in range(samples):
        denom = (y0 + i * res) + 0.5 - horizon
        if -1e-6 < denom < 1e-6:
            denom = 1e-6 if denom >= 0 else -1e-6
        ray_dist = (k / denom) / cos_off
        gx = (cam_x + dir_x * ray_dist) * inv_cell
        gy = (cam_y + dir_y * ray_dist) * inv_cell
        tx = int(tw * (gx - floor(gx)))
        ty = int(th * (gy - floor(gy)))
        put((0, i), table[(ty if ty < th1 else th1) * tw + (tx if tx < tw1 else tw1)])

    if shade < 1.0:
        # Same swap as _draw_wall_strip, and the same proof: shade the sampled
        # column (1 x samples) rather than the strip it scales up to
        # (strip_w x span). Safe to do in place -- `column` is the module
        # scratch surface, every row of which this call has just overwritten.
        # This is also what the docstring above always claimed happened.
        v = int(shade * 255)
        column.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
    if fogging:
        column.fill(fog_add, special_flags=pygame.BLEND_RGB_ADD)
    screen.blit(pygame.transform.scale(column, (strip_w, span)), (x0, y0))


def render_block_world_view(room, screen: pygame.Surface):
    """Render the room as a first-person voxel view with stacked, pitchable
    layers (Phases 2b and 2c).

    Projection. A world height of ``zval`` cells projects to a single screen
    row:

        y = horizon + (eye_z - zval) * (screen_h * cell_size / distance)

    where ``eye_z`` is the camera's own height in cells and ``horizon`` is
    ``horizon_for(screen_h, pitch)`` -- looking up or down (2c) is a Y-shear
    on that one term, so this formula does not otherwise change with pitch.
    That is the whole of the vertical maths -- a block at layer z spans
    z..z+1, its top face sits at z+1, and everything else follows.

    Phase 2a is the special case pitch = 0, eye_z = 0.5, one layer at z = 0:
    the block's top lands at ``horizon - P/2`` and its bottom at
    ``horizon + P/2``, a cube centred on the horizon, exactly what 2a drew.
    That makes a single-layer, level, eye_z = 0.5 world pixel-identical
    through this code -- the compatibility proof this renderer was checked
    against. It is not a claim about what any real game looks like: the
    shipped default is DEFAULT_EYE_HEIGHT = 1.5 (a two-block-tall camera,
    needed for stacking -- see the voxel-world plan named at the top), under which even a
    single-layer world draws a top face 2a never had reason to draw. Nothing
    exposes eye_height as low as 0.5 through the action system; the geometry
    tests pin it there deliberately, to keep their closed-form numbers simple.

    Horizontal faces are flat shaded rather than texture-mapped per pixel by
    default (see face_average_color); top_cast_res turns per-pixel top/bottom
    texturing on.
    """
    st = block_world_state(room)
    cfg = st["camera"]
    # cell_size/columns are author-set camera parameters with no lower
    # bound at the action layer; 0 reaches several raw divisions below
    # (inv_cell, col_width) and crashes the game (L3,
    # docs/FULL_AUDIT_2026-09-07.md). Clamped once here, at the single
    # place this function reads them, rather than at every division site.
    cell_size = max(1, int(cfg.get("cell_size", 32)))

    camera = room._find_first_instance(cfg.get("camera_object", ""))
    w, h = screen.get_size()
    horizon = horizon_for(h, cfg.get("pitch", 0.0))

    floor_color = room.parse_color(cfg.get("floor_color", "#3a2f1c"))
    ceiling_color = room.parse_color(cfg.get("ceiling_color", "#87CEEB"))
    # Fog defaults to the sky, which is what makes the far edge of the world
    # look like distance rather than an edge. A project can override it (a
    # cave wants its own colour), and "" means "follow the sky".
    _fog_cfg = str(cfg.get("fog_color", "") or "").strip()
    fog_color = room.parse_color(_fog_cfg) if _fog_cfg else ceiling_color
    # Off restores the pre-fog look exactly -- no blend, no haze band -- for a
    # world that does not want it (an enclosed cave, or a project that liked
    # the hard horizon) and for tests that measure projection geometry by
    # looking for pixels which differ from the flat background.
    if not cfg.get("fog", True):
        fog_color = None

    screen.fill(ceiling_color, (0, 0, w, int(horizon)))
    screen.fill(floor_color, (0, int(horizon), w, h - int(horizon)))

    if camera is None:
        return  # nothing to render from -- flat floor/ceiling only

    # Ray origin is the camera instance's sprite CENTER, not its raw x/y
    # (top-left corner) -- a grid-aligned camera at rest has a raw x/y that
    # can land exactly on a cell boundary, which is the same exact-grid-line
    # DDA hazard raycast_2_5d hit (see its 2026-07-17 fix); centering in the
    # occupied cell avoids it here from the start rather than rediscovering
    # it later.
    _cx, _cy = room._sprite_top_left(camera)
    cam_x = _cx + camera._cached_width / 2
    cam_y = _cy + camera._cached_height / 2
    # z_layer is the layer the camera's body OCCUPIES; the eye sits partway
    # up it. Walking up a step is that number going up by one.
    eye_z = eye_z_for(cfg)

    wall_color = room.parse_color(cfg.get("wall_color", "#8a8a8a"))
    fov_deg = cfg.get("fov", 66)
    fov_rad = math.radians(fov_deg)
    render_distance_cells = int(cfg.get("render_distance",
                                      DEFAULT_RENDER_DISTANCE))
    max_dist = render_distance_cells * cell_size

    # Haze band. Beyond the render distance the ground plane simply is not
    # drawn, and the flat floor colour shows through -- the dark brown void
    # that made a shorter render distance unusable, and the whole reason fog
    # exists here (docs/BLOCK_WORLD_PERF_PLAN.md).
    #
    # Its extent is DERIVED, not a tuned fraction: the ground at the render
    # distance lands at horizon + eye_z * (h * cell / max_dist), so everything
    # between the horizon and that row is past the edge of the world and gets
    # solid fog. Below it, where real terrain starts, a short gradient returns
    # to the floor colour. A first attempt used a fixed 45% of the floor with a
    # squared falloff and left a brown band exactly where the void was: the
    # region that needs covering grows as the render distance SHRINKS, which
    # is the opposite of what a fixed fraction does.
    if fog_color is not None and fog_color != floor_color and max_dist > 0:
        _edge = horizon + eye_z * (h * cell_size / max_dist)
        _y0, _y1 = int(horizon), min(h, int(_edge) + 1)
        if _y1 > _y0:
            screen.fill(fog_color, (0, _y0, w, _y1 - _y0))
        # Fade back to the floor over half again as much screen, so the join
        # is not a second hard line.
        _tail = int((_y1 - _y0) * FLOOR_HAZE_TAIL)
        if _tail > 0:
            _band = max(1, _tail // FLOOR_HAZE_BANDS)
            _y = _y1
            while _y < min(h, _y1 + _tail):
                _t = 1.0 - (_y - _y1) / _tail
                _hi = min(_band, min(h, _y1 + _tail) - _y)
                screen.fill(fog_mix(floor_color, _t, fog_color), (0, _y, w, _hi))
                _y += _band
    num_columns = max(1, int(cfg.get("columns", min(w, DEFAULT_COLUMNS))))
    col_width = w / num_columns

    # Tier 7e Phase 2 of the infinite-terrain plan (deleted; `git show
    # 0fc511da^:docs/BLOCK_WORLD_INFINITE_TERRAIN_PLAN.md`): generate
    # chunks around the camera before marching rays through them, so a
    # chunk exists by the time a ray reaches it rather than reading as
    # empty air for one frame. No-ops entirely for a room with no seed
    # (every pre-Phase-2 project, unchanged). Eviction radius is
    # deliberately larger than the generation radius so the two passes
    # don't fight (generate a chunk one frame, evict it the next).
    cell_cam_x, cell_cam_y = cam_x / cell_size, cam_y / cell_size
    ensure_chunks_loaded(room, cell_cam_x, cell_cam_y,
                         render_distance_cells + CHUNK_SIZE)
    unload_distant_chunks(room, cell_cam_x, cell_cam_y,
                          render_distance_cells + 3 * CHUNK_SIZE)

    # Reuse an unchanged frame (docs/BLOCK_WORLD_SPEED_PLAN_2026-12.md, S2). Everything
    # this function draws follows from the key below: the camera settings (which hold the
    # pitch and eye height), where the camera stands, its size and which way it faces, the
    # screen size, and the blocks (their revision, raised by every write -- see
    # state._note_world_change; a new seed shows only through chunks it generates, which
    # raise it too). Textures are files read once and never drawn into. Nothing else
    # reaches the picture, and the fills above cover the whole screen, so a frame kept for
    # the same key is exactly what drawing again would give. Anything new this function
    # comes to read must join the key, or a stale picture stays on screen.
    frame_key = (repr(sorted(cfg.items())), _cx, _cy,
                 camera._cached_width, camera._cached_height, camera.facing_angle,
                 w, h, world_revision(room))
    kept = st.get("_kept_frame")
    if kept is not None and kept[0] == frame_key:
        screen.blit(kept[1], (0, 0))
        return

    # GM angle convention (0=right, 90=up, ...) -> screen-space radians,
    # matching raycast_2_5d's facing_angle-to-ray-space conversion.
    facing_screen_rad = math.radians(-camera.facing_angle)
    # CAMERA-PLANE projection (not uniform-angle) -- see raycast_2_5d's own
    # comment on why: uniform-angle sampling bends straight walls.
    plane_tan = math.tan(fov_rad / 2)
    textured = bool(cfg.get("wall_textured", True))
    # Horizontal faces cast every Nth row and upscale. 0 turns texturing of
    # tops off and falls back to the flat average colour, which is markedly
    # cheaper on a scene with a lot of visible deck.
    top_res = int(cfg.get("top_cast_res", DEFAULT_TOP_CAST_RES))
    top_textured = textured and top_res >= 1
    columns = column_index(room)
    # One cache per frame: the fog colour is constant within a frame, so the
    # quantised add terms can be shared across every column.
    _fog_cache = {}

    for col in range(num_columns):
        camera_x = 2.0 * (col + 0.5) / num_columns - 1.0
        ray_offset = math.atan(plane_tan * camera_x)
        ray_angle = facing_screen_rad + ray_offset
        cos_off = math.cos(ray_offset)  # fisheye correction
        dir_x, dir_y = math.cos(ray_angle), math.sin(ray_angle)
        x0 = int(col * col_width)
        x1 = int((col + 1) * col_width)
        strip_w = x1 - x0
        if strip_w < 1:
            strip_w = 1

        # Collect near->far so the occlusion early-out can stop the march,
        # then paint far->near.
        #
        # `covered` tracks the cumulative screen-Y coverage guaranteed by
        # already-collected (nearer) opaque geometry. A farther cell whose
        # own projected span is already entirely inside it can only ever be
        # painted over -- painting below runs far-to-near, so nearer hits
        # are drawn LAST, on top -- and is dropped before it costs a single
        # _draw_wall_strip/_draw_horizontal_face_textured call. This is the
        # multi-cell generalization of the single-stack `_fully_covers`
        # check below: a long, open sightline over uniform terrain still
        # costs one draw per cell crossed (each is genuinely visible, a
        # distinct thin band -- see the module's perf notes), but a
        # sightline into a wall or a stack of tall blocks now stops
        # accumulating draws the moment nearer geometry has already sealed
        # the column, instead of continuing to build (and then paint) hits
        # for cells no pixel will ever show. Subsumes the single-stack
        # `_fully_covers` case (still kept as its own tested function --
        # this loop's break condition covers the identical scenario the
        # moment a single gapless stack's own span reaches full coverage).
        hits = []
        covered = []
        for map_x, map_y, d_entry, d_exit, side, tex_u in march_ray(
                room, cam_x, cam_y, ray_angle, cell_size, render_distance_cells):
            stack = columns.get((map_x, map_y))
            if not stack:
                continue  # air column -- floor/ceiling fill shows through
            near = d_entry * cos_off
            if near < 1e-4:
                near = 1e-4
            far = d_exit * cos_off
            if far < near:
                far = near
            # Computed once here and carried in the tuple rather than
            # recomputed in the paint loop below -- one division per non-air
            # cell the ray enters, every column, every frame otherwise.
            px_per_cell = h * cell_size / near
            # Which walls and faces of this cell nearer geometry has not hidden yet. A cell with nothing
            # left is dropped; in a cell that is drawn, the hidden walls and faces are skipped one by one.
            flags, spans = _stack_draw_flags(stack, eye_z, horizon, px_per_cell, h * cell_size / far, h,
                                             covered)
            if not any(wall or face for wall, face in flags):
                continue
            hits.append((near, far, side, tex_u, stack, px_per_cell, flags))
            for y0, y1 in spans:
                _merge_covered(covered, y0, y1)
            if covered and _is_covered(covered, 0.0, float(h)):
                break

        # Painter's algorithm. Every face is opaque, and within one cell the
        # faces of a stack tile the column without overlapping (a block's top
        # face sits directly above its own vertical face, and the next block
        # up starts exactly where this one ends), so the ordering only has to
        # be right BETWEEN cells.
        for near, far, side, tex_u, stack, px_per_cell, flags in reversed(hits):
            px_per_cell_far = h * cell_size / far
            shade = wall_shade(side, near, max_dist)
            mid = (near + far) / 2.0
            wall_fog = fog_amount(near, max_dist)
            face_fog = fog_amount(mid, max_dist)
            if fog_color is None:
                wall_add = face_add = None
            else:
                wall_add = fog_add_for(wall_fog, fog_color, _fog_cache)
                face_add = fog_add_for(face_fog, fog_color, _fog_cache)
            stack_len = len(stack)
            for i, (z, block_type) in enumerate(stack):
                draw_wall, draw_face = flags[i]
                if not (draw_wall or draw_face):
                    continue
                faces = block_face_textures(block_type) if textured else None
                if draw_wall:
                    _draw_wall_strip(
                        screen, x0, strip_w,
                        horizon + (eye_z - (z + 1)) * px_per_cell, px_per_cell,
                        shade, faces["side"] if faces else None, tex_u, wall_color,
                        h, wall_fog, fog_color, wall_add)
                if not draw_face:
                    continue

                # Top/bottom face visibility: visible only from the
                # corresponding side, and only when nothing sits against it.
                # stack is sorted lowest z first (column_index's guarantee),
                # so a block at z+1/z-1, if any, can only be the very next/
                # previous entry -- no scan needed.
                # Inlined _has_neighbor (kept, and still tested, for its
                # other callers): two comparisons rather than a Python call,
                # twice per strip and ~18,000 times a frame.
                nxt = i + 1
                above = nxt < stack_len and stack[nxt][0] == z + 1
                below = i > 0 and stack[i - 1][0] == z - 1

                # Top face: visible only from above it, and only when nothing
                # is stacked on top.
                if eye_z > z + 1 and not above:
                    lit = face_shade(mid, max_dist, TOP_SHADE)
                    y_far = horizon + (eye_z - (z + 1)) * px_per_cell_far
                    y_near = horizon + (eye_z - (z + 1)) * px_per_cell
                    if top_textured:
                        _draw_horizontal_face_textured(
                            screen, x0, strip_w, y_far, y_near,
                            _load_texture(faces["top"]), cam_x, cam_y,
                            dir_x, dir_y, cos_off, z + 1, eye_z, horizon,
                            cell_size, lit, top_res, h,
                            face_fog, fog_color, face_add)
                    else:
                        base = face_average_color(faces["top"]) if faces else wall_color
                        _draw_horizontal_face(
                            screen, x0, strip_w, y_far, y_near,
                            tuple(int(c * lit) for c in base),
                            face_fog, fog_color, face_add)
                # Underside: only reachable by standing below an overhang,
                # which a pure heightmap never has -- but a hand-built world
                # can, and a missing face there is a hole straight to the sky.
                elif eye_z < z and not below:
                    lit = face_shade(mid, max_dist, BOTTOM_SHADE)
                    y_near = horizon + (eye_z - z) * px_per_cell
                    y_far = horizon + (eye_z - z) * px_per_cell_far
                    if top_textured:
                        _draw_horizontal_face_textured(
                            screen, x0, strip_w, y_near, y_far,
                            _load_texture(faces["bottom"]), cam_x, cam_y,
                            dir_x, dir_y, cos_off, z, eye_z, horizon,
                            cell_size, lit, top_res, h,
                            face_fog, fog_color, face_add)
                    else:
                        base = face_average_color(faces["bottom"]) if faces else wall_color
                        _draw_horizontal_face(
                            screen, x0, strip_w, y_near, y_far,
                            tuple(int(c * lit) for c in base),
                            face_fog, fog_color, face_add)

    # Keep this frame for the next one (see the reuse check above). A copy, not a blit into
    # a kept surface: a blit would blend if the screen had per-pixel alpha.
    st["_kept_frame"] = (frame_key, screen.copy())
