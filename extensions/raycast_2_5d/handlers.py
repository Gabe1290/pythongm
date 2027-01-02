#!/usr/bin/env python3
"""Runtime handlers for the raycast extension's actions (Stage B3).

Moved verbatim out of ``ActionExecutor`` (``runtime/action_executor.py``). A
plugin's handlers run as methods of a ``PluginExecutor`` instance, not of the
``ActionExecutor``, so the one mechanical change is how they reach the engine:
what used to be ``self.game_runner`` / ``self._parse_value`` is now reached
through ``instance.action_executor`` — the same handle ``plugins/audio_actions``
already uses for ``game_runner``. Everything else is unchanged, and the raycast
samples are the behavioural proof.

All raycast state these read/write (the camera config + the derived wall-edge
caches) lives under ``room.extension_state["raycast"]`` (Stage B3b), reached via
``state.raycast_state(room)`` — ``GameRoom`` carries nothing raycast-specific.
``facing_angle`` stays a core ``GameInstance`` attribute by design (B4).
"""

from .state import raycast_state


def _label(executor, parameters, name, default):
    """A HUD label in the player's language.

    The DOOM bar's labels are on-screen text like any other, so they honour
    the same `<param>_translations` convention. Routed through the executor's
    localize_param rather than reimplemented, so the extension cannot drift
    from the core rule. Falls back to a plain read when there is no executor.
    """
    if executor is not None and hasattr(executor, "localize_param"):
        return executor.localize_param(parameters, name, default)
    return parameters.get(name, default)


class PluginExecutor:
    """Handles execution of the raycast setup actions."""

    @staticmethod
    def _executor(instance):
        """The ActionExecutor driving this instance — the moved handlers reach
        back to it for expression parsing and the current room, exactly as they
        did when they were ActionExecutor methods."""
        return getattr(instance, "action_executor", None)

    def execute_set_facing_angle_action(self, instance, parameters):
        """Set this instance's facing_angle — persistent look direction for a
        raycast camera (docs/RAYCAST_2_5D_PLAN.md, deleted), independent of movement
        speed. Same GM angle convention as set_direction_speed (0=right, 90=up,
        180=left, 270=down) and the same relative/absolute shape as every other
        set_* action.

        Parameters:
            angle: Angle in degrees (default 0)
            relative: Add to the current facing_angle instead of replacing it
                (default False)
        """
        ae = self._executor(instance)
        raw_angle = parameters.get("angle", 0)
        raw_relative = parameters.get("relative", False)
        angle = ae._parse_value(raw_angle, instance) if ae else raw_angle
        relative = ae._parse_value(raw_relative, instance) if ae else raw_relative
        if isinstance(relative, str):
            relative = relative.lower() in ("true", "1", "yes")

        try:
            angle = float(angle)
        except (TypeError, ValueError):
            angle = 0.0

        if relative:
            instance.facing_angle = (instance.facing_angle + angle) % 360.0
        else:
            instance.facing_angle = angle % 360.0

    def execute_set_billboard_rotation_action(self, instance, parameters):
        """Give this instance rotation-by-viewing-angle billboard frames
        instead of a flat always-the-same-image sprite in the raycast view.

        The sprite's own frame strip is read as `frames` equally-spaced
        views of the object, front view (the camera positioned along the
        object's own facing_angle, set via set_facing_angle) at frame 0,
        advancing clockwise. The billboard pass in the renderer (this
        extension's renderer.billboard_rotation_frame / export_html5.js /
        export_kivy.py all mirror the same formula) picks the frame from
        the live angle between the camera and this instance each time it
        draws — this action only records how many frames the strip has.

        Parameters:
            frames: Count of equally-spaced angle frames in the sprite
                strip (0 disables — the normal animated image_index frame
                draws instead, the pre-existing behaviour).
        """
        ae = self._executor(instance)
        raw = parameters.get("frames", 8)
        frames = ae._parse_value(raw, instance) if ae else raw
        try:
            frames = int(frames)
        except (TypeError, ValueError):
            frames = 0
        instance.billboard_rotation_frames = max(0, frames)

    def execute_set_floor_height_action(self, instance, parameters):
        """Make this instance a step: the cells its sprite covers become
        raised floor in the raycast view (docs/RAYCAST_STAIRS_PLAN.md).

        Only RECORDS the height and textures on the instance, like
        set_billboard_rotation: the height map is derived every frame from
        the live instances by heights.build_floor_heights, which is also
        where out-of-range heights are clamped (one place, one warning).

        Parameters:
            height: Floor height in room pixels (expression allowed).
            top_texture / side_texture: Sprite names (blank = fall back to
                the camera's floor / wall texture).
        """
        ae = self._executor(instance)
        raw = parameters.get("height", 8)
        height = ae._parse_value(raw, instance) if ae else raw
        try:
            height = float(height)
        except (TypeError, ValueError):
            height = 0.0
        if height != height or height in (float("inf"), float("-inf")):
            height = 0.0                      # NaN / inf from an expression
        instance.raycast_floor_height = height
        instance.raycast_step_top_texture = str(parameters.get("top_texture", "") or "")
        instance.raycast_step_side_texture = str(parameters.get("side_texture", "") or "")

    def execute_go_to_room_seamlessly_action(self, instance, parameters):
        """Move to another room with no visible change: the camera arrives at
        the matching spot (the same marker object placed in both rooms), keeping
        its facing, speed and view height (docs/RAYCAST_CEILINGS_TELEPORT_PLAN.md,
        T1; the logic lives in teleport.py).

        Parameters:
            room: The room to go to.
            marker: An object placed once in EACH room at the same spot of the
                shared geometry.
        """
        from . import teleport
        teleport.request(self._executor(instance), instance, parameters)

    def execute_set_ceiling_height_action(self, instance, parameters):
        """Lower the ceiling over the cells this instance's sprite covers
        (docs/RAYCAST_CEILINGS_TELEPORT_PLAN.md, C1) -- the mirror of
        set_floor_height.

        Only RECORDS the height and texture on the instance; the ceiling map is
        derived every frame by heights.build_ceiling_heights, which is also
        where out-of-range heights are clamped (one place, one warning).

        Parameters:
            height: Ceiling height in room pixels above the ground (expression
                allowed).
            texture: Sprite name (blank = the camera's ceiling texture).
        """
        ae = self._executor(instance)
        raw = parameters.get("height", 40)
        height = ae._parse_value(raw, instance) if ae else raw
        try:
            height = float(height)
        except (TypeError, ValueError):
            height = 0.0                      # clamped up to the lowest legal ceiling
        if height != height or height in (float("inf"), float("-inf")):
            height = 0.0                      # NaN / inf from an expression
        instance.raycast_ceiling_height = height
        instance.raycast_ceiling_texture = str(parameters.get("texture", "") or "")

    def execute_set_floor_texture_action(self, instance, parameters):
        """Give the floor cells this instance's sprite covers their own texture,
        at ground level (a rug, a puddle). Only RECORDS the sprite name; the map
        is derived every frame by heights.build_floor_textures.

        Parameters:
            texture: Sprite name (blank = the camera's floor texture).
        """
        instance.raycast_floor_texture = str(parameters.get("texture", "") or "")

    def execute_enable_raycast_view_action(self, instance, parameters):
        """Switch the current room to a Doom/Wolfenstein-style raycast
        first-person view (docs/RAYCAST_2_5D_PLAN.md, deleted), or back to the normal
        top-down view. The renderer that actually draws it lives in this
        extension (renderer.py) and claims the room through the extension_hooks
        seam once this sets raycast_camera['enabled'].

        Parameters (all optional except enable):
            enable: True to switch to the raycast view (default True)
            camera_object: Object name whose x/y/facing_angle is the camera
                (default: the calling instance's own object)
            fov, render_distance, cell_size, columns: projection settings
            wall_color / floor_color / ceiling_color: flat-shade colours
            wall_texture / sky_texture / floor_texture / ceiling_texture,
            wall_textured, floor_cast_res: Phase 5 texturing
            viewport_height: DOOM-bar letterbox (0 = full window height)
            wall_height: walls/ceiling height in grid cells (default 1.5)
            max_step: highest climbable step in room px (default 12)
        """
        ae = self._executor(instance)
        if ae is None or not ae.game_runner or not ae.game_runner.current_room:
            return

        enable = ae._parse_value(parameters.get("enable", True), instance)
        if isinstance(enable, str):
            enable = enable.lower() in ("true", "1", "yes")

        room = ae.game_runner.current_room
        if not enable:
            raycast_state(room)["camera"] = {"enabled": False}
            return

        camera_object = ae._parse_value(parameters.get("camera_object", ""), instance)
        camera_object = str(camera_object) if camera_object else instance.object_name

        def _num(key, default):
            try:
                return float(ae._parse_value(parameters.get(key, default), instance))
            except (TypeError, ValueError):
                return default

        def _bool(key, default):
            raw = parameters.get(key, default)
            if isinstance(raw, str):
                return raw.strip().lower() in ("true", "1", "yes")
            return bool(raw)

        st = raycast_state(room)
        st["camera"] = {
            "enabled": True,
            "camera_object": camera_object,
            "fov": _num("fov", 66),
            "render_distance": int(_num("render_distance", 20)),
            "cell_size": int(_num("cell_size", 32)),
            "columns": int(_num("columns", 320)),
            "wall_color": str(parameters.get("wall_color", "#993333")),
            "floor_color": str(parameters.get("floor_color", "#464632")),
            "ceiling_color": str(parameters.get("ceiling_color", "#87CEEB")),
            # Phase 5 texturing: a sprite NAME to texture every wall (empty =
            # flat colour / per-instance sprite fallback), and an on/off toggle.
            "wall_texture": str(parameters.get("wall_texture", "")),
            "wall_textured": _bool("wall_textured", True),
            # Phase 5b: a sprite NAME for a DOOM-style panning sky over the
            # ceiling (empty = the flat ceiling_color fill).
            "sky_texture": str(parameters.get("sky_texture", "")),
            # Phase 5: floor / (indoor) ceiling texture sprite names, cast via
            # low-res floor casting; floor_cast_res is the downsample factor
            # (higher = faster + chunkier; 4 measured ~5ms/frame). Empty
            # textures -> the flat floor_color / ceiling fills.
            "floor_texture": str(parameters.get("floor_texture", "")),
            "ceiling_texture": str(parameters.get("ceiling_texture", "")),
            "floor_cast_res": int(_num("floor_cast_res", 4)),
            # Height of the walls and the ceiling plane, in grid cells
            # (stairs plan S4). Stored as given; renderer.clamp_wall_height
            # defaults and clamps it where it is used (this module must not
            # import the pygame renderer).
            "wall_height": _num("wall_height", 1.5),
            # Highest climbable step, room px (stairs plan S8; climbing.py).
            "max_step": _num("max_step", 12),
            # DOOM-bar letterbox: shrink the 3D view to this many pixels tall
            # and reserve the band below for a status bar. 0 = full window
            # height, so every existing raycast game renders unchanged.
            "viewport_height": int(_num("viewport_height", 0)),
        }
        # Force the wall edges to rebuild against the (possibly new) cell_size
        # next render instead of reusing a stale cache.
        st["v_walls"] = None

    @staticmethod
    def _mark_points(room, object_name):
        """World centres of every instance of `object_name` in the room.

        Uses the SAME centre-of-cell convention as the camera marker above
        (sprite top-left plus half the cached size): a raycast room is
        grid-aligned, so a raw x/y would park every dot half a sprite
        north-west of where the thing actually is.
        """
        if not object_name:
            return []
        points = []
        top_left = getattr(room, "_sprite_top_left", None)
        for inst in getattr(room, "instances", ()) or ():
            if getattr(inst, "object_name", None) != object_name:
                continue
            if callable(top_left):
                ix, iy = top_left(inst)
            else:
                ix, iy = getattr(inst, "x", 0), getattr(inst, "y", 0)
            points.append((ix + (getattr(inst, "_cached_width", 0) or 0) / 2.0,
                           iy + (getattr(inst, "_cached_height", 0) or 0) / 2.0))
        return points

    def execute_draw_minimap_action(self, instance, parameters):
        """Draw a north-up minimap of the raycast room's wall edges.

        A MACRO action: it reads the wall edges the raycast renderer already
        derived for this room and emits ordinary 'rectangle' / 'line' draw-queue
        commands, so no target needed a new renderer — see
        docs/RAYCAST_MINIMAP_PLAN.md (deleted). The geometry lives in
        extensions/raycast_2_5d/hud.build_minimap_commands so the export targets
        and the parity test share exactly this maths.

        No-ops silently when there's no current room (nothing to map).
        """
        from .hud import build_minimap_commands

        ae = self._executor(instance)
        if ae is None or not ae.game_runner:
            return
        room = getattr(ae.game_runner, "current_room", None)
        if room is None:
            return

        if not hasattr(instance, "_draw_queue"):
            instance._draw_queue = []

        # Resolve the camera exactly as the renderer does (renderer.py:
        # render_raycast_view) — via _find_first_instance on the config's
        # camera_object. NB _find_raycast_camera is a KIVY-only helper; looking
        # for it here silently yields no camera and no player marker.
        st = raycast_state(room)
        cfg = st["camera"]
        camera = None
        finder = getattr(room, "_find_first_instance", None)
        if callable(finder):
            try:
                camera = finder(cfg.get("camera_object", ""))
            except Exception:
                camera = None

        # Camera position must be the same point the rays are cast from — the
        # origin-aware CENTRE of the camera's cell, not its raw x/y. Using the
        # raw corner would park the marker half a sprite off the view's actual
        # viewpoint (the 2026-07-17 exact-grid-line fix).
        cam_x = cam_y = None
        if camera is not None:
            top_left = getattr(room, "_sprite_top_left", None)
            if callable(top_left):
                cam_x, cam_y = top_left(camera)
            else:
                cam_x, cam_y = getattr(camera, "x", 0), getattr(camera, "y", 0)
            cam_x += (getattr(camera, "_cached_width", 0) or 0) / 2.0
            cam_y += (getattr(camera, "_cached_height", 0) or 0) / 2.0

        cell_size = st["cell_size"] or 32
        show_trail = parameters.get("show_trail", False)
        if isinstance(show_trail, str):
            # Route through _parse_value so show_trail can be a bare instance
            # variable (e.g. a cheat-code-toggled flag), not just a literal
            # "true"/"false" string -- the usual authoring convention for
            # every other action parameter in this codebase.
            resolved = ae._parse_value(show_trail, instance)
            if isinstance(resolved, str):
                show_trail = resolved.strip().lower() in ("true", "1", "yes")
            else:
                show_trail = bool(resolved)
        trail_points = None
        if show_trail and cam_x is not None and cam_y is not None:
            trail_points = self._record_trail_cell(st, cell_size, cam_x, cam_y)

        cmds = build_minimap_commands(
            v_walls=st["v_walls"],
            h_walls=st["h_walls"],
            cell_size=cell_size,
            room_width=getattr(room, "width", 0),
            room_height=getattr(room, "height", 0),
            cam_x=cam_x,
            cam_y=cam_y,
            facing_angle=getattr(camera, "facing_angle", 0.0) if camera is not None else 0.0,
            x=float(parameters.get("x", 0)),
            y=float(parameters.get("y", 0)),
            size=float(parameters.get("size", 120)),
            back_color=parameters.get("back_color", "#101018"),
            wall_color=parameters.get("wall_color", "#8080a0"),
            player_color=parameters.get("player_color", "#ffd040"),
            marks=[
                {"color": parameters.get("mark_color", "#40e0ff"),
                 "points": self._mark_points(
                     room, str(parameters.get("mark_object", "") or ""))},
                {"color": parameters.get("mark_color_2", "#ff5050"),
                 "points": self._mark_points(
                     room, str(parameters.get("mark_object_2", "") or ""))},
            ],
            trail=trail_points,
            # Raised floor cells (stairs plan S9): the map the renderer and
            # the climbing rule rebuild every frame; absent/empty -> no change.
            raised=st.get("floor_heights") or None,
            trail_color=parameters.get("trail_color", "#406080") if show_trail else None,
        )
        instance._draw_queue.extend(cmds)

    @staticmethod
    def _record_trail_cell(st, cell_size, cam_x, cam_y):
        """Mark the camera's current grid cell visited and return every
        visited cell's world-pixel CENTRE, for the minimap's breadcrumb
        trail (build_minimap_commands' `trail` param).

        Persisted in the room's own raycast state (st -- raycast_state(room)),
        so it survives across frames but is naturally bounded by the maze's
        cell count, not an ever-growing point list. A set, not a list: the
        camera revisits cells constantly (standing still, backtracking)
        and each one should only ever draw one dot.
        """
        cs = float(cell_size)
        visited = st.setdefault("trail", set())
        visited.add((int(cam_x // cs), int(cam_y // cs)))
        return [(gx * cs + cs / 2.0, gy * cs + cs / 2.0) for (gx, gy) in visited]

    def execute_draw_doom_hud_action(self, instance, parameters):
        """Draw a DOOM-style bottom status bar over the raycast view.

        A MACRO action (see hud.build_doom_hud_commands): resolves game state
        (health/score/lives) and the auto-aligned position, then emits ordinary
        rectangle/line/text/sprite/lives commands — no target needs a new
        draw-queue type. Pairs with enable_raycast_view's viewport_height, which
        reserves the band this bar fills. See docs/RAYCAST_DOOM_HUD_PLAN.md (deleted).
        """
        from .hud import build_doom_hud_commands

        ae = self._executor(instance)
        if ae is None or not ae.game_runner:
            return
        gr = ae.game_runner
        if not hasattr(instance, "_draw_queue"):
            instance._draw_queue = []

        def _num(key, default):
            try:
                return float(parameters.get(key, default))
            except (TypeError, ValueError):
                return float(default)

        height = _num("height", 42)
        # window height for auto-align: window_height is set at run start;
        # fall back to the live surface, then a sane default.
        win_h = getattr(gr, "window_height", 0) or 0
        if not win_h:
            screen = getattr(gr, "screen", None)
            win_h = screen.get_height() if screen is not None else 480
        win_w = getattr(gr, "window_width", 0) or 0

        y = _num("y", -1)
        if y < 0:                      # auto-align under the shrunk viewport
            y = win_h - height
        width = _num("width", 0) or float(win_w or 640)

        cmds = build_doom_hud_commands(
            x=_num("x", 0), y=y, width=width, height=height,
            health=getattr(gr, "health", 100),
            score=getattr(gr, "score", 0),
            lives=getattr(gr, "lives", 0),
            back_color=parameters.get("back_color", "#101010"),
            divider_color=parameters.get("divider_color", "#505050"),
            text_color=parameters.get("text_color", "#ffffff"),
            health_label=_label(ae, parameters, "health_label", "Health"),
            health_bar_width=_num("health_bar_width", 90),
            health_bar_height=_num("health_bar_height", 14),
            bar_color=parameters.get("bar_color", "#20c020"),
            face_sprite=parameters.get("face_sprite", ""),
            face_frames=int(_num("face_frames", 4)),
            score_label=_label(ae, parameters, "score_label", "Score: "),
            lives_sprite=parameters.get("lives_sprite", ""),
            lives_scale=_num("lives_scale", 1.0),
            objective_value=ae._parse_value(parameters.get("objective_value", "0"), instance),
            objective_label=_label(ae, parameters, "objective_label", "Keys: "),
        )
        instance._draw_queue.extend(cmds)
