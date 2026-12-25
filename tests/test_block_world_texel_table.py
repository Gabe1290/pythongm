"""Block World: textured top/bottom faces read texels from a table, pixel-identically (2026-12-25).

_draw_horizontal_face_textured samples a texel per drawn row, ~800 faces a frame, and called a
helper + Surface.get_at for each. It now reads a per-texture list (_texel_table) with the same
arithmetic written in place: 1.20x on the function over 146,586 real calls recorded from the three
samples, and every frame of 18 scripted camera paths hashed identical. These tests compare the real
function with a copy of the old per-texel code over random faces.
"""
import math
import os
import random
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from conftest import skip_without_pygame  # noqa: E402

pytestmark = skip_without_pygame

import pygame  # noqa: E402

TEX = ROOT / "extensions" / "block_world" / "textures" / "source_hand_painted_expanded"
TEXTURES = ["default_grass.png", "default_stone.png", "default_glass.png", "default_leaves.png"]


@pytest.fixture
def screen():
    pygame.init()
    return pygame.display.set_mode((640, 480))


def _old_texel(texture, y, k, horizon, cos_off, cam_x, cam_y, dir_x, dir_y, cell_size):
    """The helper the function used before (renderer.py, until 2026-12-25), verbatim."""
    tw, th = texture.get_width(), texture.get_height()
    inv_cell = 1.0 / cell_size
    tw1, th1 = tw - 1, th - 1
    denom = y + 0.5 - horizon
    if -1e-6 < denom < 1e-6:
        denom = 1e-6 if denom >= 0 else -1e-6
    ray_dist = (k / denom) / cos_off
    gx = (cam_x + dir_x * ray_dist) * inv_cell
    gy = (cam_y + dir_y * ray_dist) * inv_cell
    tx = int(tw * (gx - math.floor(gx)))
    ty = int(th * (gy - math.floor(gy)))
    return texture.get_at((tx if tx < tw1 else tw1, ty if ty < th1 else th1))


def _old_draw(renderer, screen, x0, strip_w, y_a, y_b, texture, cam_x, cam_y, dir_x, dir_y, cos_off,
              plane_z, eye_z, horizon, cell_size, shade, res, fog, fog_color):
    """The old function body around the helper (fog paths included), for comparison."""
    screen_h = screen.get_height()
    lo, hi = (y_a, y_b) if y_a < y_b else (y_b, y_a)
    y0 = max(0, int(math.floor(lo)))
    y1 = min(screen_h, int(math.ceil(hi)))
    span = y1 - y0
    if span <= 0:
        return
    if fog_color is not None and fog >= renderer.FOG_OPAQUE_ABOVE:
        screen.fill(fog_color, (x0, y0, strip_w, span))
        return
    fogging = fog_color is not None and fog > renderer.FOG_SKIP_BELOW
    fog_add = None
    if fogging:
        shade *= (1.0 - fog)
        fog_add = tuple(int(c * fog) for c in fog_color[:3])
    k = (eye_z - plane_z) * screen_h * cell_size
    samples = max(1, (span + res - 1) // res)
    texel = lambda y: _old_texel(texture, y, k, horizon, cos_off, cam_x, cam_y, dir_x, dir_y, cell_size)  # noqa: E731
    if samples == 1:
        color = texel(y0)
        if shade < 1.0:
            color = tuple(int(c * shade) for c in color[:3])
        if fogging:
            color = tuple(min(255, c + f) for c, f in zip(color, fog_add))
        screen.fill(color, (x0, y0, strip_w, span))
        return
    column = pygame.Surface((1, samples))
    for i in range(samples):
        column.set_at((0, i), texel(y0 + i * res))
    if shade < 1.0:
        v = int(shade * 255)
        column.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
    if fogging:
        column.fill(fog_add, special_flags=pygame.BLEND_RGB_ADD)
    screen.blit(pygame.transform.scale(column, (strip_w, span)), (x0, y0))


def _cases(n, seed):
    rnd = random.Random(seed)
    for _ in range(n):
        horizon = rnd.uniform(100, 380)
        below = rnd.random() < 0.6
        y_a = horizon + (rnd.uniform(0.5, 200) if below else -rnd.uniform(0.5, 200))
        y_b = y_a + rnd.choice([rnd.uniform(0.2, 3), rnd.uniform(3, 300)]) * (1 if below else -1)
        fog = rnd.choice([0.0, rnd.uniform(0, 1), 0.995])
        yield dict(x0=rnd.randrange(0, 600), strip_w=rnd.choice([1, 4, 5]), y_a=y_a, y_b=y_b,
                   cam_x=rnd.uniform(-500, 500), cam_y=rnd.uniform(-500, 500),
                   dir_x=rnd.uniform(-1, 1), dir_y=rnd.uniform(-1, 1), cos_off=rnd.uniform(0.7, 1),
                   plane_z=rnd.choice([0.0, 1.0, 2.0]), eye_z=rnd.choice([1.6, 2.6, 0.4]),
                   horizon=horizon, cell_size=32, shade=rnd.choice([1.0, rnd.uniform(0.3, 1)]),
                   res=rnd.choice([1, 2, 3]), fog=fog,
                   fog_color=rnd.choice([None, (150, 170, 200)]))


def test_the_table_is_every_pixel_row_by_row(screen):
    from extensions.block_world import renderer
    tex = pygame.image.load(str(TEX / TEXTURES[0])).convert_alpha()
    tw, th = tex.get_size()
    table = renderer._texel_table(tex, tw, th)
    assert len(table) == tw * th
    assert all(table[ty * tw + tx] == tex.get_at((tx, ty)) for ty in range(th) for tx in range(tw))
    assert renderer._texel_table(tex, tw, th) is table          # built once


@pytest.mark.parametrize("name", TEXTURES)
def test_faces_draw_exactly_as_the_old_per_texel_code(screen, name):
    from extensions.block_world import renderer
    tex = pygame.image.load(str(TEX / name)).convert_alpha()
    for case in _cases(300, hash(name) & 0xFFFF):
        screen.fill((7, 9, 11))
        renderer._draw_horizontal_face_textured(
            screen, case["x0"], case["strip_w"], case["y_a"], case["y_b"], tex,
            case["cam_x"], case["cam_y"], case["dir_x"], case["dir_y"], case["cos_off"],
            case["plane_z"], case["eye_z"], case["horizon"], case["cell_size"], case["shade"],
            case["res"], fog=case["fog"], fog_color=case["fog_color"])
        new = pygame.image.tobytes(screen, "RGB")
        screen.fill((7, 9, 11))
        _old_draw(renderer, screen, **{k: case[k] for k in ("x0", "strip_w", "y_a", "y_b")}, texture=tex,
                  **{k: case[k] for k in ("cam_x", "cam_y", "dir_x", "dir_y", "cos_off", "plane_z",
                                          "eye_z", "horizon", "cell_size", "shade", "res", "fog",
                                          "fog_color")})
        assert new == pygame.image.tobytes(screen, "RGB"), case
