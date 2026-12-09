"""HTML5: the minimap's object dots (raycast_4's keys and monsters) never drew.

The marker lookup compared ``inst.object_name``, but the HTML5 engine's
instances carry the object name in ``.name`` -- so no instance ever matched and
the minimap showed walls only (found by hand in the exported raycast_4, then
confirmed in headless Chromium: gold/red dots appear once it compares .name).
No JS engine in CI, so this is source-level; the browser check lives in the
commit message.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JS = (ROOT / "extensions" / "raycast_2_5d" / "export_html5.js").read_text(encoding="utf-8")
ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")


def _mark_points_body():
    m = re.search(r"const mmMarkPoints = \(objectName\) => \{(.*?)\n                \};", JS, re.S)
    assert m, "mmMarkPoints not found"
    return m.group(1)


def test_marker_lookup_compares_the_engines_instance_name():
    body = _mark_points_body()
    assert "inst.name !== objectName" in body
    assert "object_name" not in body


def test_the_engine_really_names_instances_with_dot_name():
    # The assumption the fix rests on: GameInstance sets .name, never .object_name.
    assert re.search(r"this\.name = name;", ENGINE)
    assert "this.object_name" not in ENGINE
