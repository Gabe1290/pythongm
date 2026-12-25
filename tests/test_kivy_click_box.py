"""Kivy export: a mouse click hits the sprite's collision box, as on the desktop.

The desktop decides "is the pointer over this instance?" with the sprite's collision box
(runtime/input_handler.py point_over_instance): the opaque pixels of the first frame, or the box
the sprite sets. The Kivy export used the whole picture, so a click on the transparent margin of
a sprite (a round button in a square image) ran its mouse event on Android/iOS and not on the
desktop. The exporter now works the box out the same way (sprite_meta's ``bbox``) and
``GameObject._point_over`` uses it inside the picture Kivy draws.

Kivy still places a picture by its top-left corner (it applies no origin anywhere: not when it
draws, not in collisions), so the click box follows the drawn picture; with the usual top-left
origin that is exactly the desktop's box (checked point by point below).
"""
import ast
import sys
import tempfile
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from export.Kivy.kivy_exporter import KivyExporter, _sprite_collision_box  # noqa: E402


def _png(path, size, opaque=None, frames=1):
    """A transparent image, `frames` frames wide, with `opaque` (l, t, r, b) filled in frame 0."""
    w, h = size
    im = Image.new("RGBA", (w * frames, h), (0, 0, 0, 0))
    if opaque:
        l, t, r, b = opaque
        for x in range(l, r):
            for y in range(t, b):
                im.putpixel((x, y), (200, 40, 40, 255))
    if frames > 1:                      # later frames fully opaque: only frame 0 counts
        for x in range(w, w * frames):
            for y in range(h):
                im.putpixel((x, y), (0, 0, 200, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    return path


# ---------------------------------------------------------------- the box

def test_the_box_is_the_opaque_part_of_the_first_frame(tmp_path):
    p = _png(tmp_path / "a.png", (32, 32), (8, 4, 24, 30))
    assert _sprite_collision_box(p, {}, 32, 32) == [8, 4, 24, 30]


def test_a_fully_opaque_sprite_has_no_box_so_the_export_is_unchanged(tmp_path):
    p = _png(tmp_path / "a.png", (32, 32), (0, 0, 32, 32))
    assert _sprite_collision_box(p, {}, 32, 32) is None


def test_the_sprites_own_box_wins(tmp_path):
    p = _png(tmp_path / "a.png", (32, 32), (8, 4, 24, 30))
    data = {"bbox_left": 2, "bbox_top": 3, "bbox_right": 20, "bbox_bottom": 21}
    assert _sprite_collision_box(p, data, 32, 32) == [2, 3, 20, 21]


def test_only_the_first_frame_of_a_strip_counts(tmp_path):
    p = _png(tmp_path / "a.png", (16, 16), (4, 4, 12, 12), frames=3)
    assert _sprite_collision_box(p, {}, 16, 16) == [4, 4, 12, 12]


def test_a_missing_file_falls_back_to_the_whole_frame(tmp_path):
    assert _sprite_collision_box(tmp_path / "nope.png", {}, 32, 32) is None


# ---------------------------------------------------------------- the export

def _project(tmp_path):
    root = tmp_path / "proj"
    _png(root / "sprites" / "spr_round.png", (32, 32), (8, 8, 24, 24))
    _png(root / "sprites" / "spr_full.png", (32, 32), (0, 0, 32, 32))
    sprites = {
        "spr_round": {"name": "spr_round", "file_path": "sprites/spr_round.png", "width": 32, "height": 32},
        "spr_full": {"name": "spr_full", "file_path": "sprites/spr_full.png", "width": 32, "height": 32},
    }
    objects = {
        "obj_button": {"sprite": "spr_round", "events": {"mouse_left_pressed": {"actions": []}}},
    }
    rooms = {"room0": {"width": 320, "height": 240, "instances": [
        {"object_name": "obj_button", "x": 64, "y": 64}]}}
    data = {"name": "click_box", "assets": {"sprites": sprites, "objects": objects, "rooms": rooms}}
    return data, root


@pytest.fixture(scope="module")
def exported(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("kivy_click_box")
    data, root = _project(tmp)
    out = tmp / "export"
    assert KivyExporter(data, root, out).export()
    return out / "game"


def test_sprite_meta_carries_the_box_only_where_it_is_smaller(exported):
    ns = {}
    exec((exported / "sprite_meta.py").read_text(encoding="utf-8"), ns)
    meta = ns["SPRITE_META"]
    assert meta["assets/images/spr_round.png"]["bbox"] == [8, 8, 24, 24]
    assert "bbox" not in meta["assets/images/spr_full.png"]


def _point_over(game_dir):
    src = (game_dir / "objects" / "base_object.py").read_text(encoding="utf-8")
    cls = next(n for n in ast.parse(src).body if isinstance(n, ast.ClassDef) and n.name == "GameObject")
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "_point_over")
    seg = ast.get_source_segment(src, fn)
    pad = len(seg.splitlines()[0]) - len(seg.splitlines()[0].lstrip())
    body = "\n".join("    " + line[pad:] if line.strip() else line for line in seg.splitlines())
    ns = {}
    exec("class Inst:\n" + body + "\n", ns)
    return ns["Inst"]


def _inst(Inst, box, x=64, gm_y=64, size=32, room_h=240):
    class Scene:
        room_height = room_h
    inst = Inst()
    inst.scene = Scene()
    inst.x, inst.y = x, room_h - gm_y - size      # Kivy keeps the bottom-left, y up
    inst.image_width = inst.image_height = size
    inst.grid_size, inst.has_sprite = 32, True
    inst._click_box = box
    return inst


def test_a_click_on_the_transparent_margin_misses(exported):
    inst = _inst(_point_over(exported), [8, 8, 24, 24])
    assert inst._point_over(64 + 16, 64 + 16)            # the middle
    assert not inst._point_over(64 + 2, 64 + 2)          # inside the picture, outside the box
    assert not inst._point_over(64 + 24, 64 + 16)        # right edge is exclusive, as on the desktop
    assert inst._point_over(64 + 8, 64 + 8)


def test_without_a_box_the_whole_picture_counts(exported):
    inst = _inst(_point_over(exported), None)
    assert inst._point_over(64 + 2, 64 + 2) and not inst._point_over(64 + 32, 64)


# ---------------------------------------------------------------- the same answer as the desktop

def test_every_point_answers_as_on_the_desktop(exported, tmp_path):
    import pygame
    from runtime.input_handler import point_over_instance
    from runtime.sprite import GameSprite

    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((1, 1))
    Inst = _point_over(exported)
    for opaque in ((8, 8, 24, 24), (0, 3, 30, 32), (5, 0, 6, 1)):
        path = _png(tmp_path / f"s{opaque[0]}{opaque[1]}.png", (32, 32), opaque)
        desktop_sprite = GameSprite(str(path), {"width": 32, "height": 32})

        class Desk:
            sprite = desktop_sprite
            x, y = 64, 64
            scale_x = scale_y = 1
        kivy = _inst(Inst, _sprite_collision_box(path, {}, 32, 32))
        for px in range(56, 104, 1):
            for py in range(56, 104, 3):
                assert kivy._point_over(px, py) == point_over_instance(Desk, px, py), (opaque, px, py)


def test_a_scaled_instance_with_an_origin_answers_as_on_the_desktop(exported, tmp_path):
    """K8 (docs/KIVY_ORIGIN_SCALE_PLAN.md): the desktop scales the box about the origin (the
    author's point). Kivy ignored the scale; a centred button drawn twice as big did not answer a
    click on its outer half."""
    import pygame
    from runtime.input_handler import point_over_instance
    from runtime.sprite import GameSprite

    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((1, 1))
    Inst = _point_over(exported)
    path = _png(tmp_path / "round.png", (32, 32), (8, 8, 24, 24))
    for (ox, oy), (sx, sy) in (((16, 16), (2.0, 0.5)), ((0, 0), (1.5, 3.0)), ((4, 28), (0.5, 2.0)),
                               ((16, 16), (-1.0, 1.0))):
        desktop_sprite = GameSprite(str(path), {"width": 32, "height": 32,
                                                "origin_x": ox, "origin_y": oy})

        class Desk:
            sprite = desktop_sprite
            x, y = 120, 110
            scale_x, scale_y = sx, sy
        # Kivy keeps the unscaled picture's corner: author (120, 110) minus the origin.
        kivy = _inst(Inst, _sprite_collision_box(path, {}, 32, 32), x=120 - ox, gm_y=110 - oy)
        kivy._xorigin, kivy._yorigin = float(ox), float(oy)
        kivy.scale_x, kivy.scale_y = sx, sy
        hits = 0
        for px in range(40, 200, 2):
            for py in range(20, 200, 3):
                want = point_over_instance(Desk, px, py)
                hits += want
                assert kivy._point_over(px, py) == want, ((ox, oy), (sx, sy), px, py)
        assert hits, "the sweep never touched the box"


def test_set_sprite_reads_the_box_from_sprite_meta(exported):
    src = (exported / "objects" / "base_object.py").read_text(encoding="utf-8")
    cls = next(n for n in ast.parse(src).body if isinstance(n, ast.ClassDef) and n.name == "GameObject")
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "set_sprite")
    assigns = [n for n in ast.walk(fn) if isinstance(n, ast.Assign)
               and any(isinstance(t, ast.Attribute) and t.attr == "_click_box" for t in n.targets)]
    assert assigns and ast.unparse(assigns[0].value) == "meta.get('bbox')"
