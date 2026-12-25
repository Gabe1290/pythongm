"""Kivy export: sprites set to Precise collision collide on their pixels, as on the desktop.

The desktop refines a box hit with per-frame pixel masks when both sprites are precise
(runtime/collision.py _precise_refine): in collision events and in position checks (If Collision,
Check Empty, pushing). The solid-wall stop stays on the rectangle. The Kivy export had no masks at
all, so two round precise sprites "collided" as soon as their square pictures overlapped. The
exporter now ships each precise sprite's masks (sprite_meta ``masks``: one int per row, bit x =
opaque pixel x, alpha > 127 like pygame) and ``GameObject._precise_overlap`` refines the same two
places. Compared here offset by offset with pygame's own Mask.overlap, which the desktop uses.
"""
import ast
import json
import random
import sys
import tempfile
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from export.Kivy.kivy_exporter import KivyExporter, _sprite_precise_masks  # noqa: E402


def _circle_strip(path, size, frames, radii):
    im = Image.new("RGBA", (size * frames, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for f, r in zip(range(frames), radii):
        c = f * size + size // 2
        d.ellipse((c - r, size // 2 - r, c + r - 1, size // 2 + r - 1), fill=(200, 50, 50, 255))
    # a half-transparent pixel in a corner: below the 127 threshold, not solid
    im.putpixel((0, 0), (0, 0, 0, 100))
    im.putpixel((1, 0), (0, 0, 0, 200))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    return path


def test_masks_are_rows_of_opaque_bits(tmp_path):
    p = _circle_strip(tmp_path / "a.png", 16, 2, (6, 3))
    masks = _sprite_precise_masks(p, 2, 16, 16)
    assert len(masks) == 2 and all(len(rows) == 16 for rows in masks)
    im = Image.open(p).convert("RGBA")
    for f in range(2):
        for y in range(16):
            for x in range(16):
                opaque = im.getpixel((f * 16 + x, y))[3] > 127
                assert bool(masks[f][y] >> x & 1) == opaque, (f, x, y)
    assert masks[0][0] & 1 == 0 and masks[0][0] >> 1 & 1 == 1      # alpha 100 no, 200 yes


# ---------------------------------------------------------------- the generated method

def _project(tmp_path):
    root = tmp_path / "proj"
    _circle_strip(root / "sprites" / "ball.png", 32, 1, (12,))
    _circle_strip(root / "sprites" / "box.png", 32, 1, (12,))
    sprites = {
        "spr_ball": {"name": "spr_ball", "file_path": "sprites/ball.png", "width": 32, "height": 32,
                     "precise": True},
        "spr_box": {"name": "spr_box", "file_path": "sprites/box.png", "width": 32, "height": 32},
    }
    objects = {"obj_ball": {"sprite": "spr_ball", "events": {}}}
    rooms = {"room0": {"width": 320, "height": 240, "instances": [{"object_name": "obj_ball", "x": 0, "y": 0}]}}
    return {"name": "precise", "assets": {"sprites": sprites, "objects": objects, "rooms": rooms}}, root


@pytest.fixture(scope="module")
def game(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("kivy_precise")
    data, root = _project(tmp)
    out = tmp / "export"
    assert KivyExporter(data, root, out).export()
    return out / "game"


def test_only_precise_sprites_carry_masks(game):
    ns = {}
    exec((game / "sprite_meta.py").read_text(encoding="utf-8"), ns)
    meta = ns["SPRITE_META"]
    assert len(meta["assets/images/spr_ball.png"]["masks"]) == 1
    assert "masks" not in meta["assets/images/spr_box.png"]


def _base_tree(game):
    src = (game / "objects" / "base_object.py").read_text(encoding="utf-8")
    cls = next(n for n in ast.parse(src).body if isinstance(n, ast.ClassDef) and n.name == "GameObject")
    return src, cls


def _overlap_class(game):
    src, cls = _base_tree(game)
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "_precise_overlap")
    seg = ast.get_source_segment(src, fn)
    pad = len(seg.splitlines()[0]) - len(seg.splitlines()[0].lstrip())
    body = "\n".join("    " + line[pad:] if line.strip() else line for line in seg.splitlines())
    ns = {}
    exec("class K:\n" + body + "\n", ns)
    return ns["K"]


def test_the_refinement_is_used_where_the_desktop_uses_it(game):
    src, cls = _base_tree(game)
    at = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "check_collision_at")
    assert "self._precise_overlap(other)" in ast.unparse(at)
    scene = next(p for p in (game / "scenes").glob("*.py") if "def update" in p.read_text(encoding="utf-8"))
    assert "instance.check_collision(other) and instance._precise_overlap(other)" in scene.read_text(encoding="utf-8")
    sp = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "set_sprite")
    assert "self._precise_masks = meta.get('masks')" in ast.unparse(sp)


def test_every_offset_answers_as_pygames_mask_overlap(game, tmp_path):
    import pygame
    pygame.init()
    K = _overlap_class(game)
    room_h = 400
    pa = _circle_strip(tmp_path / "pa.png", 32, 2, (12, 7))
    pb = _circle_strip(tmp_path / "pb.png", 24, 1, (9,))
    masks_a = _sprite_precise_masks(pa, 2, 32, 32)
    masks_b = _sprite_precise_masks(pb, 1, 24, 24)
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((1, 1))
    frames_a = [pygame.image.load(str(pa)).convert_alpha().subsurface((f * 32, 0, 32, 32)) for f in range(2)]
    mask_b = pygame.mask.from_surface(pygame.image.load(str(pb)).convert_alpha())
    rnd = random.Random(7)
    hits = 0
    for _ in range(3000):
        frame = rnd.randrange(2)
        gx_a, gy_a = rnd.uniform(100, 140), rnd.uniform(100, 140)     # GM picture top-left, y down
        gx_b, gy_b = gx_a + rnd.uniform(-34, 34), gy_a + rnd.uniform(-34, 34)
        want = pygame.mask.from_surface(frames_a[frame]).overlap(
            mask_b, (int(gx_b - gx_a), int(gy_b - gy_a))) is not None
        a, b = K(), K()
        a._precise_masks, a.image_index, a.x, a.y = masks_a, float(frame), gx_a, room_h - gy_a - 32
        b._precise_masks, b.image_index, b.x, b.y = masks_b, 0.0, gx_b, room_h - gy_b - 24
        # Fractional positions on purpose: Kivy's (ya + ha) - (yb + hb) IS the desktop's
        # gy_b - gy_a, so both truncate the same number.
        assert a._precise_overlap(b) == want, (frame, gx_a, gy_a, gx_b, gy_b)
        hits += want
    assert 300 < hits < 2700          # both answers were exercised


def test_one_sprite_not_precise_keeps_the_box_hit(game):
    K = _overlap_class(game)
    a, b = K(), K()
    a._precise_masks, a.image_index, a.x, a.y = [[0] * 4], 0.0, 0, 0
    b._precise_masks, b.image_index, b.x, b.y = None, 0.0, 0, 0
    assert a._precise_overlap(b) and b._precise_overlap(a)


@pytest.mark.parametrize("sample", ["plateforme_3", "maze_1"])
def test_a_real_sample_ships_masks_for_its_precise_sprites(sample):
    folder = ROOT / "examples" / sample
    data = json.loads((folder / "project.json").read_text(encoding="utf-8"))
    out = Path(tempfile.mkdtemp(prefix="kivy_precise_sample_")) / "export"
    assert KivyExporter(data, folder, out).export()
    ns = {}
    exec((out / "game" / "sprite_meta.py").read_text(encoding="utf-8"), ns)
    precise = [n for n, d in data["assets"]["sprites"].items() if d.get("precise") and d.get("file_path")]
    assert precise
    with_masks = [k for k, v in ns["SPRITE_META"].items() if "masks" in v]
    assert len(with_masks) == len(precise)
