"""A generated block's object drop-down offers the action's own special values.

Destroy at Position and Move to Contact take an object name *or* one of the
action's choices ('all', 'solid', 'non-solid'). The generated drop-down only
listed the project's objects plus the default, so a saved 'non-solid'
(maze_3's explosion) showed as "non-solid (missing)", as if it were a deleted
object (found 2026-12-06 while writing the maze_3 Blockly course).
"""
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _webengine_runs():
    try:
        import PySide6.QtWebEngineWidgets  # noqa: F401
    except Exception:
        return False
    sys.path.insert(0, str(ROOT))
    from editors.object_editor.blockly_widget import qtwebengine_missing_libraries
    return not qtwebengine_missing_libraries()


def test_the_generated_asset_field_uses_the_choices():
    html = (ROOT / "editors" / "object_editor" / "blockly" / "blockly_workspace.html").read_text(encoding="utf-8")
    branch = html[html.index("var assetDefault = String(param.default_value"):]
    branch = branch[:branch.index("createAssetField(")]
    assert "param.choices" in branch and "param.choice_labels" in branch


@pytest.mark.skipif(not _webengine_runs(), reason="QtWebEngine can't run here")
@pytest.mark.parametrize("lang,shown,labels", [
    ("en", "non-solid", ["all", "solid", "non-solid"]),
    ("fr", "non solide", ["tous", "solide", "non solide"]),
])
def test_destroy_at_position_shows_non_solid_as_a_choice(lang, shown, labels, tmp_path):
    """The real Object Editor page (in a subprocess: one web view per process),
    maze_3's explosion: the field reads 'non-solid', the three choices are
    offered first, and the value saved back is unchanged."""
    script = textwrap.dedent(f"""
        import importlib.util, json, os, sys
        sys.path.insert(0, {str(ROOT)!r})
        spec = importlib.util.spec_from_file_location("a", {str(ROOT / "tools" / "maze_3_blockly_assets.py")!r})
        a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
        p = a.Page({lang!r})
        p.load(json.loads(open({str(ROOT / "examples" / "maze_3" / "objects" / "obj_explosion.json")!r},
                               encoding="utf-8").read())["events"])
        out = p.js('''(function(){{
            var b = Blockly.getMainWorkspace().getAllBlocks(false)
                .filter(function(x){{ return x.type == 'custom_destroy_at_position'; }})[0];
            var f = b.getField('OBJECT');
            return JSON.stringify({{text: f.getText(), value: f.getValue(),
                                   options: f.getOptions(false).map(function(o){{ return o[0]; }}),
                                   code: JSON.parse(window.blocklyApi.getCode())}});
        }})()''')
        print("RESULT=" + out); sys.stdout.flush(); os._exit(0)
    """)
    env = dict(os.environ, HOME=str(tmp_path), PYGM_COURSE_ASSETS_HOME=str(tmp_path), QT_QPA_PLATFORM="offscreen")
    out = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, env=env, timeout=180).stdout
    line = [ln for ln in out.splitlines() if ln.startswith("RESULT=")]
    assert line, out[-2000:]
    import json
    r = json.loads(line[0][len("RESULT="):])
    assert r["text"] == shown and r["value"] == "non-solid"
    assert r["options"][:3] == labels
    assert not any("(missing)" in o for o in r["options"])
    actions = r["code"]["create"]["actions"]
    assert [a["parameters"]["object"] for a in actions if a["action"] == "destroy_at_position"] == ["non-solid"]
