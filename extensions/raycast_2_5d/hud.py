#!/usr/bin/env python3
"""HUD command builders for the raycast extension's macro actions.

Moved out of ``runtime/action_executor.py`` (Stage B3, docs/RAYCAST_EXTENSION_
PLAN.md). These are pure functions that turn game state into ordinary
draw-queue commands ('rectangle' / 'line' / 'text' / 'sprite' / 'lives') — the
reason ``draw_minimap`` / ``draw_doom_hud`` can be MACRO actions that need no
new renderer on any target.

Each function here is THE single source for its geometry; the HTML5
(engine.js) and Kivy (kivy_exporter.py / code_generator.py) ports mirror the
arithmetic, and ``tests/test_raycast_export_parity.py`` compares them against
these — the same discipline that keeps the three ``cast_ray`` copies honest.

Coordinates are SCREEN space with y DOWN, matching every other HUD draw
command; Kivy's y-flip happens once, later, in its shared draw-queue path.
"""
import math


# Length of the camera's heading line on the minimap, in minimap pixels, and
# the half-length of the position cross. Kept together with the builder so the
# HTML5 / Kivy ports and tests/test_raycast_export_parity.py can pin the same
# numbers.
MINIMAP_HEADING_LEN = 7.0
MINIMAP_MARKER_HALF = 2.0
# Half-size of an object marker dot (a 5 px square). Big enough to spot a key
# on a 260 px map; the player still stands out by being white, drawn last, and
# the only mark with a heading line.
MINIMAP_MARK_HALF = 2.5
# Half-size of a breadcrumb-trail dot. Smaller again than a mark dot, so a
# trail of visited cells reads as a faint trace, not more pickups.
MINIMAP_TRAIL_HALF = 1.0


def _parse_hex(colour):
    """(r, g, b) from '#rgb' / '#rrggbb', else None (a named colour, say)."""
    if not isinstance(colour, str):
        return None
    c = colour.strip().lstrip('#')
    if len(c) == 3:
        c = ''.join(ch * 2 for ch in c)
    if len(c) != 6:
        return None
    try:
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def blend_hex(a, b, t):
    """Colour a -> b at fraction t, as '#rrggbb'. When either colour is not a
    hex string it cannot be blended: b is returned unchanged."""
    ca, cb = _parse_hex(a), _parse_hex(b)
    if ca is None or cb is None:
        return b
    return '#%02x%02x%02x' % tuple(
        int(round(x + (y - x) * t)) for x, y in zip(ca, cb))


def build_minimap_commands(v_walls, h_walls, cell_size, room_width, room_height,
                           cam_x, cam_y, facing_angle, x, y, size,
                           back_color, wall_color, player_color, marks=None,
                           trail=None, trail_color=None, raised=None):
    """Project raycast wall edges to a north-up minimap; return draw commands.

    THE single source for the minimap's geometry. The HTML5 (engine.js) and
    Kivy (kivy_exporter.py) ports mirror this arithmetic, and
    tests/test_raycast_export_parity.py compares them against it — the same
    approach that keeps the three cast_ray copies honest.

    Returns a list of ordinary draw-queue commands ('rectangle' / 'line'), so
    no target needs a bespoke minimap renderer.

    Coordinates are SCREEN space with y DOWN, matching every other HUD draw
    command; Kivy's y-flip happens once, later, in its shared draw-queue path.

    v_walls: {(line_x, row)} vertical edges; h_walls: {(col, line_y)}.

    marks: optional [{'color': str, 'points': [(world_x, world_y), ...]}] --
    object positions to dot onto the map. OPT-IN, because
    docs/RAYCAST_MINIMAP_PLAN.md (deleted) deliberately showed walls and the player
    only: revealing pickups trivialises a gem-gated maze like raycast_2. But
    raycast_4 is KEY-gated, where finding the keys IS the task and a map that
    hides them is just a worse map. A parameter lets both samples be right.

    raised: optional {(gx, gy): height} -- the raised floor cells of a room
    with steps (docs/RAYCAST_STAIRS_PLAN.md, S9), drawn as filled cells
    UNDER the wall lines, shaded from the panel colour toward the wall colour
    by height (25% for the lowest step, up to 75% for the highest), so a
    staircase reads as a ramp of shades. Empty/None (every room without
    steps) adds no command at all: the list is exactly what it was.

    trail / trail_color: optional breadcrumb trail -- world-pixel points,
    one per visited grid cell, dotted onto the map under everything else so
    a player can see where they've already explored. Sorted here (like
    marks) since the caller's set iteration order isn't guaranteed stable
    across the three engines. Also opt-in (trail_color falsy skips it) so
    the three existing raycast samples render unchanged.
    """
    cmds = [{
        'type': 'rectangle',
        'x1': x, 'y1': y, 'x2': x + size, 'y2': y + size,
        'color': back_color, 'filled': True,
    }]

    span = max(float(room_width or 0), float(room_height or 0))
    if span <= 0 or not cell_size:
        return cmds                      # nothing sensible to project onto
    scale = float(size) / span

    def px(wx, wy):
        return x + wx * scale, y + wy * scale

    cs = float(cell_size)
    # Raised floor cells (stairs) go under the walls, the lowest layer after
    # the panel. Sorted for the same cross-engine parity reason as the rest.
    if raised:
        top = max(raised.values())
        for (gx, gy) in sorted(raised):
            t = 0.25 + 0.5 * (raised[(gx, gy)] / top if top > 0 else 1.0)
            x1, y1 = px(gx * cs, gy * cs)
            x2, y2 = px((gx + 1) * cs, (gy + 1) * cs)
            cmds.append({'type': 'rectangle', 'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2,
                         'color': blend_hex(back_color, wall_color, t),
                         'filled': True})
    for (line_x, row) in sorted(v_walls or ()):
        x1, y1 = px(line_x * cs, row * cs)
        x2, y2 = px(line_x * cs, (row + 1) * cs)
        cmds.append({'type': 'line', 'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2,
                     'color': wall_color})
    for (col, line_y) in sorted(h_walls or ()):
        x1, y1 = px(col * cs, line_y * cs)
        x2, y2 = px((col + 1) * cs, line_y * cs)
        cmds.append({'type': 'line', 'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2,
                     'color': wall_color})

    # Breadcrumb trail goes under the marks AND the player marker -- it's
    # the least important layer, a faint trace of where the player has
    # already been, not something that should compete for attention.
    if trail_color:
        th = MINIMAP_TRAIL_HALF
        for (wx, wy) in sorted(trail or ()):
            tx, ty = px(float(wx), float(wy))
            cmds.append({'type': 'rectangle',
                         'x1': tx - th, 'y1': ty - th,
                         'x2': tx + th, 'y2': ty + th,
                         'color': trail_color, 'filled': True})

    # Object dots go under the player marker, so the player is never hidden
    # by a pickup sitting on the same cell.
    for group in (marks or ()):
        colour = group.get('color') if isinstance(group, dict) else None
        points = group.get('points') if isinstance(group, dict) else None
        if not colour or not points:
            continue
        mh = MINIMAP_MARK_HALF
        # Sorted: instance order is not guaranteed stable, and the parity test
        # compares command lists element by element across three engines.
        for (wx, wy) in sorted(points):
            mx, my = px(float(wx), float(wy))
            cmds.append({'type': 'rectangle',
                         'x1': mx - mh, 'y1': my - mh,
                         'x2': mx + mh, 'y2': my + mh,
                         'color': colour, 'filled': True})

    if cam_x is None or cam_y is None:
        return cmds                      # no camera in this room yet

    cx, cy = px(float(cam_x), float(cam_y))
    m = MINIMAP_MARKER_HALF
    cmds.append({'type': 'line', 'x1': cx - m, 'y1': cy, 'x2': cx + m, 'y2': cy,
                 'color': player_color})
    # Heading: GM angles are 0=right / 90=up, screen y is DOWN — hence the
    # negation, the same convention the three raycast renderers use.
    rad = math.radians(-float(facing_angle or 0.0))
    cmds.append({
        'type': 'line', 'x1': cx, 'y1': cy,
        'x2': cx + math.cos(rad) * MINIMAP_HEADING_LEN,
        'y2': cy + math.sin(rad) * MINIMAP_HEADING_LEN,
        'color': player_color,
    })
    return cmds


def doom_face_frame(health, face_frames):
    """Which face-strip frame to show for a given health, 0 = healthiest.

    An even-bucket map over face_frames, NOT an authored threshold table —
    one formula, portable to all three codegen targets. Frame 0 is the
    healthiest face and the last frame the worst/dying.
    """
    frames = max(1, int(face_frames))
    frac = min(1.0, max(0.0, float(health) / 100.0))
    return min(frames - 1, int((1.0 - frac) * frames))


def build_doom_hud_commands(x, y, width, height, health, score, lives,
                            back_color, divider_color, text_color,
                            health_label, health_bar_width, health_bar_height,
                            bar_color, face_sprite, face_frames,
                            score_label, lives_sprite, lives_scale,
                            objective_value, objective_label):
    """Compose a DOOM-style bottom status bar as ordinary draw-queue commands.

    THE single source for the bar's geometry — the HTML5 (engine.js) and Kivy
    (code_generator.py) ports mirror this, and tests/test_raycast_export_parity
    compares against it, exactly as build_minimap_commands does. Emits only
    'rectangle'/'line'/'text'/'sprite'/'lives' commands, so no target needs a
    new draw-queue type — the reason this can be a macro action.

    Screen space, y DOWN (Kivy's shared draw-queue path flips once, later). The
    caller resolves auto-alignment and game state before calling; this is pure.

    Layout, left to right (DOOM's face-centred arrangement): a health readout
    (label + number + a two-rectangle bar) in the left third; the face icon
    centred in the middle; score over lives in the right third; an objective
    counter at the far-right edge.
    """
    pad = 8.0
    cmds = [{
        'type': 'rectangle',
        'x1': x, 'y1': y, 'x2': x + width, 'y2': y + height,
        'color': back_color, 'filled': True,
    }, {
        'type': 'line',                       # top border / divider
        'x1': x, 'y1': y, 'x2': x + width, 'y2': y,
        'color': divider_color,
    }]

    # --- Health readout (left third) ---
    hx = x + pad
    cmds.append({'type': 'text', 'text': str(health_label),
                 'x': hx, 'y': y + 4, 'color': text_color})
    bar_y = y + 22
    cmds.append({'type': 'rectangle',         # bar background
                 'x1': hx, 'y1': bar_y,
                 'x2': hx + health_bar_width, 'y2': bar_y + health_bar_height,
                 'color': divider_color, 'filled': True})
    frac = min(1.0, max(0.0, float(health) / 100.0))
    cmds.append({'type': 'rectangle',         # proportional fill
                 'x1': hx, 'y1': bar_y,
                 'x2': hx + health_bar_width * frac, 'y2': bar_y + health_bar_height,
                 'color': bar_color, 'filled': True})
    cmds.append({'type': 'text', 'text': str(int(health)),
                 'x': hx + health_bar_width + 6, 'y': bar_y - 2,
                 'color': text_color})

    # --- Face icon (centre) ---
    if face_sprite:
        frame = doom_face_frame(health, face_frames)
        # Centre a roughly bar-tall face; the art is authored to fit height.
        cmds.append({'type': 'sprite', 'sprite_name': face_sprite,
                     'x': x + width / 2.0 - height / 2.0, 'y': y + 2,
                     'subimage': frame})

    # --- Score + lives (right third) ---
    rx = x + width * 2.0 / 3.0 + pad
    cmds.append({'type': 'text', 'text': "{}{}".format(score_label, score),
                 'x': rx, 'y': y + 4, 'color': text_color})
    cmds.append({'type': 'lives', 'count': lives,
                 'x': rx, 'y': y + height - 20,
                 'sprite': lives_sprite, 'scale': lives_scale})

    # --- Objective counter (far-right edge) ---
    cmds.append({'type': 'text',
                 'text': "{}{}".format(objective_label, objective_value),
                 'x': x + width - 96, 'y': y + height / 2.0 - 8,
                 'color': text_color})
    return cmds
