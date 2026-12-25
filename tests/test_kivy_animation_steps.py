"""Kivy export: a sprite animates image_speed subimages per game STEP, as on the desktop.

The Kivy base object added ``image_speed * dt`` (per second) and, every time a sprite was set, reset
image_speed to the sprite's own ``speed`` field, which the desktop never reads. So a strip animated
at its sprite speed in frames per second on Android/iOS (10 frames/s for most samples) and at one
subimage per step in Test Game (30 a second at room speed 30). The scene steps at the room speed, so
advancing per step now matches the desktop frame for frame. Checked here against the desktop's own
GameInstance.step for a range of speeds and strip lengths, animation_end included.
"""
import ast
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

SAMPLE = ROOT / "examples" / "plateforme_3"


@pytest.fixture(scope="module")
def base_src():
    import json
    from export.Kivy.kivy_exporter import KivyExporter
    data = json.loads((SAMPLE / "project.json").read_text(encoding="utf-8"))
    out = Path(tempfile.mkdtemp(prefix="kivy_anim_")) / "export"
    assert KivyExporter(data, SAMPLE, out).export()
    return (out / "game" / "objects" / "base_object.py").read_text(encoding="utf-8")


def _method(src, name):
    cls = next(n for n in ast.parse(src).body if isinstance(n, ast.ClassDef) and n.name == "GameObject")
    return next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == name)


def _kivy_class(src):
    seg = ast.get_source_segment(src, _method(src, "_advance_animation"))
    pad = len(seg.splitlines()[0]) - len(seg.splitlines()[0].lstrip())
    body = "\n".join("    " + line[pad:] if line.strip() else line for line in seg.splitlines())
    ns = {}
    exec("class K:\n" + body + "\n", ns)
    return ns["K"]


def _desktop(frames, speed):
    from runtime.instance import GameInstance

    class Sprite:
        frame_count = frames
    inst = GameInstance("obj", 0, 0, {})
    inst.sprite = Sprite()
    inst.image_speed = speed
    ends = []
    inst.object_data = {"events": {"animation_end": {"actions": []}}}

    class Exec:
        def execute_event(self, instance, name, events):
            if name == "animation_end":
                ends.append(name)
    inst.action_executor = Exec()
    return inst, ends


@pytest.mark.parametrize("frames, speed", [(8, 1.0), (8, 0.5), (4, 0.25), (3, 2.0), (6, 1.5), (5, 0.0)])
def test_every_step_matches_the_desktop(base_src, frames, speed):
    K = _kivy_class(base_src)
    k = K()
    k._sprite_frames, k.image_index, k.image_speed = frames, 0.0, speed
    k.visible, k._last_frame_drawn = False, None          # the redraw is separate
    k_ends = []
    k.on_animation_end = lambda: k_ends.append(1)
    desk, d_ends = _desktop(frames, speed)
    for step in range(60):
        k._advance_animation(1.0 / 30.0)                  # dt must not matter any more
        desk.step()
        assert int(k.image_index) == int(desk.image_index), (step, k.image_index, desk.image_index)
        assert len(k_ends) == len(d_ends), step


def test_the_frame_rate_does_not_change_the_animation(base_src):
    K = _kivy_class(base_src)
    a, b = K(), K()
    for inst in (a, b):
        inst._sprite_frames, inst.image_index, inst.image_speed = 8, 0.0, 1.0
        inst.visible = False
    for _ in range(10):
        a._advance_animation(1 / 30)
        b._advance_animation(1 / 60)
    assert a.image_index == b.image_index == 2.0          # 10 steps of 1 over 8 frames


def test_setting_a_sprite_leaves_image_speed_alone(base_src):
    fn = _method(base_src, "set_sprite")
    assigned = [t.attr for n in ast.walk(fn) if isinstance(n, ast.Assign)
                for t in n.targets if isinstance(t, ast.Attribute)]
    assert "image_speed" not in assigned
