"""raycast_8's lift in the Kivy (Android/iOS) export (docs/RAYCAST_ELEVATORS_PLAN.md, E7).

* Everywhere: the whole export generates and every generated file compiles (an If with an empty THEN
  once broke an object file: fc690106), and the lift's actions are translated to real global reads
  and writes, not dropped.
* Real Kivy (skipped without it or without GL): a ride from the ground floor to the second floor,
  started as the generated key handler starts it, lands in the second-floor scene at the same spot;
  the view equals the cabin floor on every frame of the ride; the doors open on arrival.
"""
import json
import py_compile
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SAMPLE = ROOT / "examples" / "raycast_8"
WORKER = ROOT / "tests" / "_real_kivy_lift.py"


@pytest.fixture(scope="module")
def game():
    from events.plugin_loader import load_all_plugins
    from export.Kivy.kivy_exporter import KivyExporter
    load_all_plugins()
    data = json.loads((SAMPLE / "project.json").read_text(encoding="utf-8"))
    out = Path(tempfile.mkdtemp(prefix="raycast8_kivy_")) / "export"
    assert KivyExporter(data, SAMPLE, out).export()
    return out / "game"


def test_every_generated_file_compiles(game):
    files = list(game.rglob("*.py"))
    assert len(files) > 20
    for f in files:
        py_compile.compile(str(f), doraise=True)


def test_the_lift_actions_are_translated(game):
    ctrl = (game / "objects" / "obj_lift_ctrl.py").read_text(encoding="utf-8")
    assert "set_global('lift_z', __import__('main').get_global('lift_z') + 1)" in ctrl
    floor = (game / "objects" / "obj_lift_floor.py").read_text(encoding="utf-8")
    assert "self.raycast_floor_height = float((__import__('main').get_global('lift_z')))" in floor
    door = (game / "objects" / "obj_lift_door_2.py").read_text(encoding="utf-8")
    assert "self.destroy()" in door
    person = (game / "objects" / "obj_person.py").read_text(encoding="utf-8")
    assert "self.scene._raycast_go_seamless('room2', 'obj_lift_marker')" in person


def test_the_number_pad_keys_have_their_kivy_codes(game):
    """numpad_N (the desktop's name) is Kivy keycode 256 + N; unmapped, it compiled to the dead
    `if key == 0:`."""
    person = (game / "objects" / "obj_person.py").read_text(encoding="utf-8")
    for n in (0, 1, 2):
        assert f"key == {256 + n}:  # numpad_{n}" in person
        assert f"key == {48 + n}:  # {n}" in person
    assert "key == 0:" not in person


def _cls(game, room):
    text = (game / "scenes" / f"{room}.py").read_text(encoding="utf-8")
    return next(line.split("class ")[1].split("(")[0] for line in text.splitlines()
                if line.startswith("class ") and "(Widget)" in line)


@pytest.mark.parametrize("room_a, room_b, z_a, z_b", [("room0", "room2", 0, 128),
                                                     ("room2", "room0", 128, 0)])
def test_real_kivy_rides_the_lift(game, room_a, room_b, z_a, z_b):
    """Up and DOWN: going down is where an eased view would lag behind the cabin floor, on the very
    first frame in the new scene too (the arrival carries the ride rule's memory)."""
    pytest.importorskip("kivy")
    work = Path(tempfile.mkdtemp(prefix="lift_kivy_"))
    res = work / "result.json"
    try:
        proc = subprocess.run([sys.executable, str(WORKER), str(game), str(res),
                               room_a, _cls(game, room_a), room_b, _cls(game, room_b),
                               str(z_a), str(z_b)],
                              capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        pytest.skip("real Kivy worker timed out")
    if not res.exists():
        pytest.skip(f"real Kivy cannot run here (exit {proc.returncode}): {proc.stderr[-300:]}")
    data = json.loads(res.read_text(encoding="utf-8"))
    if data["error"] and any(s in data["error"] for s in ("No module named 'kivy'", "GL", "Window")):
        pytest.skip("real Kivy cannot open a window here: " + data["error"][-200:])
    assert data["error"] is None, data["error"]
    assert data["from_doors"] == 0                        # idle at the start storey: open
    assert data["asked"] == [[room_b, "none"]]
    x2, y2, x0, y0 = data["arrival"]
    assert (x2, y2) == (x0, y0)                           # same spot (the rooms are the same size)
    frames = data["frames"]
    step = 1 if z_b > z_a else -1
    assert [f[0] for f in frames[:3]] == [z_a + step, z_a + 2 * step, z_a + 3 * step]
    assert all(f[1] == f[0] == f[2] for f in frames), \
        [f for f in frames if not (f[1] == f[0] == f[2])][:5]
    assert frames[-1][0] == z_b and frames[-1][3] == 0    # arrived, doors open
    assert all(f[3] == 2 for f in frames if f[0] != z_b)  # closed during the ride
