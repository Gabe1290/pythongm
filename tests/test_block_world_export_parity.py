"""Block World DDA/shading parity across the desktop and Kivy renderer
copies (Phase 6 Unit 10 of docs/VOXEL_WORLD_PLAN.md, deleted).

Mirrors tests/test_raycast_export_parity.py's own two-tier approach:

- **Desktop <-> Kivy: exact numeric equality.** Both are runnable Python, so
  the same world is fed to each and march_ray/pick_voxel are asserted to
  return identical results across a dense ray matrix -- the ports were
  transcribed line-for-line and must stay so.
- **HTML5: structural equivalence + shared shading constants.** No JS
  engine/Playwright in this environment (same standing limitation as the
  raycast HTML5 port), so bwMarchRay can't be executed here; instead its
  body is checked for the same load-bearing DDA statements, and the shading
  constants are compared as literal numbers extracted from the source.
"""
import math
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # for sibling test import

from extensions.block_world.renderer import (  # noqa: E402
    march_ray, pick_voxel, wall_shade, face_shade, fog_amount,
    SIDE_SHADE, FOG_STRENGTH, MIN_SHADE, TOP_SHADE, BOTTOM_SHADE,
    FOG_CURVE, FOG_SKIP_BELOW, FLOOR_HAZE_TAIL, FLOOR_HAZE_BANDS,
    DEFAULT_EYE_HEIGHT, MAX_PITCH_DEGREES,
)

from test_kivy_block_world import (  # noqa: E402
    _stub_kivy_env, _scene_class, _blank_scene, _export_block_world_1,
)

EXPORT_HTML5 = (REPO_ROOT / "extensions" / "block_world" / "export_html5.js").read_text(
    encoding="utf-8")


class _DesktopRoom:
    """A bare state bag matching what march_ray/pick_voxel read off `room`
    via extension_state -- mirrors GameRoom.__new__'s role in the raycast
    parity test, without needing a real GameRoom.

    Buckets the flat {"x,y,z": type} dict into per-chunk sub-dicts (Tier 7e
    Phase 1's chunked storage, docs/BLOCK_WORLD_INFINITE_TERRAIN_PLAN.md, deleted) via
    state.py's own _chunk_key, so this stays in sync with CHUNK_SIZE rather
    than duplicating it."""
    def __init__(self, blocks):
        from extensions.block_world.state import _chunk_key
        chunks = {}
        for key, block_type in blocks.items():
            x, y, _z = (int(part) for part in key.split(","))
            chunks.setdefault(_chunk_key(x, y), {})[key] = block_type
        self.extension_state = {"block_world": {"chunks": chunks, "camera": {}, "_chunk_columns": {}}}


def _shared_world():
    """A representative sparse world: a 4x4 floor at z=0, a single-block
    step at (2,2,1), and a taller 2-block obstacle at (5,5,{0,1}) -- enough
    structure to exercise stacking, gaps, and multi-layer hits."""
    blocks = {}
    for x in range(4):
        for y in range(4):
            blocks[f"{x},{y},0"] = "stone"
    blocks["2,2,1"] = "cobble"
    blocks["5,5,0"] = "stone"
    blocks["5,5,1"] = "stone"
    return blocks


def test_desktop_and_kivy_march_ray_are_numerically_identical():
    game = _export_block_world_1()
    blocks = _shared_world()
    cell_size = 32
    max_cells = 20
    origins = [(1.5, 1.5), (0.5, 3.5), (2.2, 2.7), (5.9, 5.1), (3.0, 0.5)]
    angles = [math.radians(a) for a in range(0, 360, 9)]

    desktop_room = _DesktopRoom(blocks)

    with _stub_kivy_env(game):
        cls = _scene_class(game)
        scene = _blank_scene(cls)
        scene._bw_blocks = {tuple(int(p) for p in k.split(",")): v
                            for k, v in blocks.items()}

        checked = 0
        for (ox, oy) in origins:
            px, py = ox * cell_size, oy * cell_size
            for ang in angles:
                d_hits = list(march_ray(desktop_room, px, py, ang, cell_size, max_cells))
                k_hits = list(scene._bw_march_ray(px, py, ang, cell_size, max_cells))
                assert len(d_hits) == len(k_hits), (ox, oy, ang)
                for d, k in zip(d_hits, k_hits):
                    # desktop: (map_x, map_y, entry, exit, side, tex_u);
                    # kivy: (map_x, map_y, entry, exit, side) -- no tex_u
                    # (this port never texture-maps).
                    assert d[0] == k[0] and d[1] == k[1], (ox, oy, ang, "cell")
                    assert abs(d[2] - k[2]) < 1e-9, (ox, oy, ang, "entry")
                    assert abs(d[3] - k[3]) < 1e-9, (ox, oy, ang, "exit")
                    assert d[4] == k[4], (ox, oy, ang, "side")
                checked += 1
        assert checked == len(origins) * len(angles)


def test_desktop_and_kivy_pick_voxel_are_numerically_identical():
    game = _export_block_world_1()
    blocks = _shared_world()
    cell_size = 32
    desktop_room = _DesktopRoom(blocks)

    with _stub_kivy_env(game):
        cls = _scene_class(game)
        scene = _blank_scene(cls)
        scene._bw_blocks = {tuple(int(p) for p in k.split(",")): v
                            for k, v in blocks.items()}

        cases = [
            (48.0, 48.0, 1.5, 0.0, 0.0, 10),      # level ray, east
            (48.0, 48.0, 1.5, math.radians(45), 0.0, 10),
            (176.0, 176.0, 1.5, math.pi, -0.2, 10),  # looking down near the tall obstacle
            (16.0, 16.0, 0.5, math.radians(90), 0.3, 8),
        ]
        for cam_x, cam_y, eye_z, angle_rad, z_per_px, reach in cases:
            d_target, d_placement = pick_voxel(
                desktop_room, cam_x, cam_y, eye_z, angle_rad, z_per_px, cell_size, reach)
            k_target, k_placement = scene._bw_pick_voxel(
                cam_x, cam_y, eye_z, angle_rad, z_per_px, cell_size, reach)
            assert d_target == k_target, (cam_x, cam_y, angle_rad, z_per_px)
            assert d_placement == k_placement, (cam_x, cam_y, angle_rad, z_per_px)


def test_wall_and_face_shade_match_across_desktop_and_kivy():
    game = _export_block_world_1()
    with _stub_kivy_env(game):
        cls = _scene_class(game)
        scene = _blank_scene(cls)
        cases = [(0, 10.0, 320.0), (1, 10.0, 320.0), (0, 300.0, 320.0), (1, 0.0, 320.0)]
        for side, corrected, max_dist in cases:
            assert abs(wall_shade(side, corrected, max_dist)
                      - scene._bw_wall_shade(side, corrected, max_dist)) < 1e-12
        face_cases = [(10.0, 320.0, TOP_SHADE), (300.0, 320.0, BOTTOM_SHADE)]
        for corrected, max_dist, facing in face_cases:
            assert abs(face_shade(corrected, max_dist, facing)
                      - scene._bw_face_shade(corrected, max_dist, facing)) < 1e-12


def test_fog_amount_matches_across_desktop_and_kivy():
    """Fog is what makes a short render distance usable, so a target whose fog
    curve differs shows the world ending somewhere else -- a divergence a
    player sees immediately and no structural check would catch."""
    game = _export_block_world_1()
    with _stub_kivy_env(game):
        scene = _blank_scene(_scene_class(game))
        for corrected in (0.0, 1.0, 40.0, 160.0, 319.0, 320.0, 400.0):
            for max_dist in (320.0, 512.0, 0.0):
                assert abs(fog_amount(corrected, max_dist)
                           - scene._bw_fog_amount(corrected, max_dist)) < 1e-12, (
                    corrected, max_dist)


def test_kivy_fog_constants_match_desktop():
    game = _export_block_world_1()
    with _stub_kivy_env(game):
        cls = _scene_class(game)
        assert cls.BW_FOG_CURVE == FOG_CURVE
        assert cls.BW_FOG_SKIP_BELOW == FOG_SKIP_BELOW
        assert cls.BW_FLOOR_HAZE_TAIL == FLOOR_HAZE_TAIL
        assert cls.BW_FLOOR_HAZE_BANDS == FLOOR_HAZE_BANDS


def test_kivy_shading_constants_match_desktop():
    game = _export_block_world_1()
    with _stub_kivy_env(game):
        cls = _scene_class(game)
        assert cls.BW_SIDE_SHADE == SIDE_SHADE
        assert cls.BW_FOG_STRENGTH == FOG_STRENGTH
        assert cls.BW_MIN_SHADE == MIN_SHADE
        assert cls.BW_TOP_SHADE == TOP_SHADE
        assert cls.BW_BOTTOM_SHADE == BOTTOM_SHADE
        assert cls.BW_DEFAULT_EYE_HEIGHT == DEFAULT_EYE_HEIGHT
        assert cls.BW_MAX_PITCH_DEGREES == MAX_PITCH_DEGREES


# --- HTML5: structural + constant parity (no JS engine here) -----------------

def _js_march_ray_body():
    m = re.search(r"function\* bwMarchRay\([^)]*\)\s*\{(.*?)\n\}", EXPORT_HTML5, re.S)
    assert m, "bwMarchRay not found"
    return m.group(1)


def test_html5_march_ray_mirrors_desktop_dda():
    body = _js_march_ray_body()
    assert "Math.abs(1 / dx)" in body and "Math.abs(1 / dy)" in body
    assert "sideX < sideY" in body
    assert "mapX += stepX" in body and "mapY += stepY" in body


def test_html5_fog_constants_match_desktop():
    checks = {
        "BW_FOG_CURVE": FOG_CURVE, "BW_FOG_SKIP_BELOW": FOG_SKIP_BELOW,
        "BW_FLOOR_HAZE_TAIL": FLOOR_HAZE_TAIL,
        "BW_FLOOR_HAZE_BANDS": FLOOR_HAZE_BANDS,
    }
    for name, value in checks.items():
        m = re.search(rf"const {name} = ([0-9.]+);", EXPORT_HTML5)
        assert m, name
        assert float(m.group(1)) == float(value), name


def test_html5_fog_curve_mirrors_desktop():
    """The shape, not just the constant: a linear falloff would leave a step
    exactly where the world ends."""
    m = re.search(r"function bwFogAmount\([^)]*\)\s*\{(.*?)\n\}",
                  EXPORT_HTML5, re.S)
    assert m, "bwFogAmount not found"
    body = m.group(1)
    assert "Math.pow(t, BW_FOG_CURVE)" in body
    assert "if (t >= 1.0) return 1.0;" in body, (
        "fog must reach 1.0 exactly at the render distance, or the cut shows")


def test_every_target_draws_the_haze_band():
    """All three derive its extent from the render distance rather than a
    fixed fraction of the floor -- the region needing cover GROWS as the
    distance shrinks."""
    assert "eyeZ * (h * cellSize / maxDist)" in EXPORT_HTML5
    kivy = (REPO_ROOT / "extensions" / "block_world" / "export_kivy.py").read_text(
        encoding="utf-8")
    assert "eye_z * (H * cell_size / _max_dist_px)" in kivy
    desktop = (REPO_ROOT / "extensions" / "block_world" / "renderer.py").read_text(
        encoding="utf-8")
    assert "eye_z * (h * cell_size / max_dist)" in desktop


def test_html5_shading_constants_match_desktop():
    checks = {
        "BW_SIDE_SHADE": SIDE_SHADE, "BW_FOG_STRENGTH": FOG_STRENGTH,
        "BW_MIN_SHADE": MIN_SHADE, "BW_TOP_SHADE": TOP_SHADE,
        "BW_BOTTOM_SHADE": BOTTOM_SHADE, "BW_DEFAULT_EYE_HEIGHT": DEFAULT_EYE_HEIGHT,
        "BW_MAX_PITCH_DEGREES": MAX_PITCH_DEGREES,
    }
    for name, value in checks.items():
        m = re.search(rf"const {name} = ([0-9.]+);", EXPORT_HTML5)
        assert m, name
        assert float(m.group(1)) == value, name


# --- Tier 4b: top/bottom per-pixel face texturing ----------------------------

def test_desktop_and_kivy_horizontal_face_texel_grid_matches():
    """Exact numeric parity for the Tier 4b projection math: feed the SAME
    inputs to desktop's real _draw_horizontal_face_textured (via a fake
    pygame-Surface-like texture that records every get_at() call) and the
    Kivy port's _bw_draw_horizontal_face_textured (via a fake texture
    recording get_region() calls), and assert the two sample the SAME grid
    cell (tx, ty) at every row -- ty compared through the th-1-ty flip
    _bw_fill_span_textured's own docstring derives for Kivy's bottom-left
    get_region origin. This is the strongest available proof the two
    renderers agree, short of literally watching pixels on screen."""
    import pygame
    pygame.init()
    screen = pygame.Surface((320, 240))

    from extensions.block_world.renderer import _draw_horizontal_face_textured

    class _FakeDesktopTex:
        def __init__(self, w, h):
            self._w, self._h = w, h
            self.calls = []

        def get_width(self):
            return self._w

        def get_height(self):
            return self._h

        def get_at(self, pos):
            self.calls.append(tuple(pos))
            return (10, 20, 30, 255)

    tw, th = 128, 128
    cam_x, cam_y = 48.0, 48.0
    dir_x, dir_y = math.cos(math.radians(20)), math.sin(math.radians(20))
    cos_off = math.cos(math.radians(5))
    plane_z = 1.0
    eye_z = 1.5
    cell_size = 32
    horizon = 130.0
    shade = 1.0
    res = 4
    y_a, y_b = 60.0, 100.0   # a clean 40px span, evenly divisible by res

    desktop_tex = _FakeDesktopTex(tw, th)
    # Since 2026-12-25 the renderer reads texels from a per-texture table (_texel_table, built
    # once with get_at for every pixel), so record the TABLE lookups: index ty * tw + tx.
    from extensions.block_world import renderer as _renderer

    class _RecordingTable(list):
        def __init__(self, *a):
            super().__init__(*a)
            self.calls = []

        def __getitem__(self, i):
            self.calls.append((i % tw, i // tw))
            return super().__getitem__(i)

    real_table = _renderer._texel_table
    tables = []

    def _recording(texture, w, h):
        tables.append(_RecordingTable(real_table(texture, w, h)))
        return tables[-1]

    _renderer._texel_table = _recording
    try:
        _draw_horizontal_face_textured(
            screen, 10, 5, y_a, y_b, desktop_tex,
            cam_x, cam_y, dir_x, dir_y, cos_off, plane_z, eye_z, horizon,
            cell_size, shade, res)
    finally:
        _renderer._texel_table = real_table
    desktop_calls = tables[0].calls
    assert len(desktop_calls) == 10   # span/res

    # Export BEFORE entering the stub: inside it, sys.path starts with the exported game, whose
    # utils.py would shadow the IDE's utils package (plugin_loader imports utils.build_profile).
    game = _export_block_world_1()
    with _stub_kivy_env(game):
        cls = _scene_class(game)
        scene = _blank_scene(cls, disp_h=240)

        class _FakeKivyTex:
            def __init__(self, w, h):
                self.width, self.height = w, h
                self.calls = []

            def get_region(self, x, y, w, h):
                self.calls.append((x, y, w, h))
                return self

        kivy_tex = _FakeKivyTex(tw, th)
        from test_kivy_block_world import _Group as KivyGroup
        group = KivyGroup()
        scene._bw_draw_horizontal_face_textured(
            group, 10, 5, y_a, y_b, kivy_tex,
            cam_x, cam_y, dir_x, dir_y, cos_off, plane_z, eye_z, horizon,
            cell_size, shade, res, 240.0)
        kivy_calls = kivy_tex.calls
        assert len(kivy_calls) == 10

        for (dtx, dty), (ktx, kty, kw, kh) in zip(desktop_calls, kivy_calls):
            assert ktx == dtx, (dtx, dty, ktx, kty)
            assert kty == th - 1 - dty, (dtx, dty, ktx, kty)


def test_top_cast_res_stored_in_camera_config_both_targets():
    """Tier 4b needed enable_block_world_view to actually store
    top_cast_res (previously accepted but silently dropped on both export
    targets)."""
    kivy_src = (REPO_ROOT / "extensions" / "block_world" / "export_kivy.py").read_text(encoding="utf-8")
    assert "'top_cast_res':" in kivy_src
    html5_src = EXPORT_HTML5
    assert "top_cast_res:" in html5_src


def test_html5_owns_the_horizontal_face_texture_functions():
    assert "function bwDrawHorizontalFaceTextured(" in EXPORT_HTML5
    assert "function bwTextureData(" in EXPORT_HTML5


def test_kivy_owns_the_horizontal_face_texture_method():
    kivy_src = (REPO_ROOT / "extensions" / "block_world" / "export_kivy.py").read_text(encoding="utf-8")
    assert "def _bw_draw_horizontal_face_textured(self" in kivy_src
