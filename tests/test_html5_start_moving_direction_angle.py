"""HTML5 engine: start_moving_direction with a bare numeric angle.

The web editor's Move block saves a single ticked direction as an angle
(`directions: 270`), which the desktop runtime accepts. engine.js only
handled names and lists, so on an exported / web-editor game the block did
nothing (e.g. the on-screen "down" or diagonal arrows did not move the player).
No Node in CI, so these are source-level assertions (the repo's HTML5 convention).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINES = [
    ROOT / "export" / "HTML5" / "templates" / "engine.js",
    ROOT / "web" / "data" / "runtime" / "engine.js",
]


def _case_body(src: str) -> str:
    start = src.index("case 'start_moving_direction'")
    end = src.index("case 'set_variable'", start)
    return src[start:end]


def test_numeric_angle_is_handled_before_the_name_list_path():
    for path in ENGINES:
        body = _case_body(path.read_text(encoding="utf-8"))
        num = body.index("typeof dirs === 'number'")
        names = body.index("if (!Array.isArray(dirs)")
        assert num < names, path
        # the numeric branch sets both speeds from the angle, y pointing down
        branch = body[num:names]
        assert "Math.cos(numRad)" in branch and "-moveSpeed * Math.sin(numRad)" in branch, path


def test_numeric_string_angle_is_converted():
    for path in ENGINES:
        body = _case_body(path.read_text(encoding="utf-8"))
        assert re.search(r"!isNaN\(Number\(dirs\)\)", body), path


def test_web_runtime_copy_matches_export_engine():
    a, b = (p.read_text(encoding="utf-8").replace("\r\n", "\n") for p in ENGINES)
    assert _case_body(a) == _case_body(b)
