"""W3 of docs/WEB_IDE_LITE_PLAN.md: the web editor's asset list must agree with the desktop's.

web/test/*.test.js cover the model on its own (`cd web && node --test`). These tests pin what has to
match the desktop build, and need a `node` binary (skipped without one):
  - the three side-file merge kernels' key lists (utils/project_file_merge.py),
  - the asset-name rules and messages (widgets/asset_tree/asset_utils.py validate_asset_name),
  - rename: the same fixtures through AssetManager.rename_asset and through the web model must end up
    with the same assets (the audit's M3/M4/M5 cases among them).
"""
import copy
import json
import re
import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest

from conftest import skip_without_pyside6

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="needs node")


def run_node(tmp_path, source, stdin=""):
    script = tmp_path / "probe.mjs"
    script.write_text(textwrap.dedent(source), encoding="utf-8")
    res = subprocess.run([NODE, str(script)], input=stdin, capture_output=True, text=True, timeout=120, cwd=tmp_path)
    assert res.returncode == 0, res.stderr
    return res.stdout


def js_list(name):
    src = (WEB / "src" / "project_merge.js").read_text(encoding="utf-8")
    m = re.search(rf"export const {name} = \[(.*?)\];", src, re.S)
    assert m, name
    return re.findall(r"'([^']+)'", m.group(1))


def test_merge_kernel_key_lists_are_the_desktops():
    from utils import project_file_merge as py
    assert js_list("ROOM_FILE_KEYS") == list(py._ROOM_FILE_KEYS)
    assert js_list("OBJECT_FILE_KEYS") == list(py._OBJECT_FILE_KEYS)
    assert js_list("SPRITE_FILE_KEYS") == list(py._SPRITE_FILE_KEYS)


@needs_node
def test_asset_name_rules_and_messages_match_the_desktop(tmp_path):
    from widgets.asset_tree.asset_utils import validate_asset_name
    names = ["", " ", "obj_player", "room0", "a/b", "a\\b", "a:b", "a<b>c", "x|y", "q?", "s*", '"q"', "CON", "con", "Lpt3", "COM10",
             "x" * 100, "x" * 101, "😀" * 100, "😀" * 101, ".", "..", ".hidden", "trail.", " lead", "trail ", "  both  ", "é", "日本語",
             "7", "007", "a b", "a-b", "a.b", "NUL ", " nul"]
    py = [list(validate_asset_name(n)) for n in names]
    out = run_node(tmp_path, f"""
        import {{ validateAssetName }} from '{(WEB / "src" / "asset_name.js").as_uri()}';
        console.log(JSON.stringify({json.dumps(names)}.map((n) => {{ const r = validateAssetName(n); return [r.valid, r.message]; }})));
    """)
    js = json.loads(out)
    for n, a, b in zip(names, py, js):
        assert a[0] == b[0], f"{n!r}: desktop {a} vs web {b}"
        assert a[1] == b[1], f"{n!r}: message differs: {a[1]!r} vs {b[1]!r}"      # same words, so a student sees the same advice


# ---------------------------------------------------------------- rename: the desktop and the web, same fixtures

def act(name, **params):
    return {"action": name, "parameters": params}


def fixture():
    return {
        "sprites": {"spr_a": {"name": "spr_a", "asset_type": "sprite"}, "spr_b": {"name": "spr_b", "asset_type": "sprite"}},
        "sounds": {"boom": {"name": "boom", "asset_type": "sound"}, "tune": {"name": "tune", "asset_type": "sound"}},
        "backgrounds": {"sky": {"name": "sky", "asset_type": "background"}},
        "objects": {
            "obj_player": {"name": "obj_player", "asset_type": "object", "sprite": "spr_a", "parent": "obj_base", "events": {
                "create": {"actions": [act("set_sprite", sprite="spr_a"), act("play_sound", sound="boom"), act("play_music", music="tune"),
                                       act("goto_room", room="level"), act("create_instance", object="obj_wall"),
                                       act("set_background", background="sky"), act("draw_background", background="spr_b"), act("show_highscore", background="sky")]},
                "collision_with_obj_wall": {"actions": [act("if_can_push", object_type="obj_wall")], "target_object": "obj_wall"},
                "not_collision_with_obj_wall": {"actions": []},
                "keyboard": {"left": {"actions": [act("set_sprite", sprite="spr_a")]}, "right": {"actions": [act("play_sound", sound="boom")]}},
                "step": {"actions": [act("if_condition", condition="x > 3",
                                         then_actions=[act("set_sprite", sprite="spr_a"), act("goto_room", room="level")],
                                         else_actions=[act("create_instance", object="obj_wall"), act("play_sound", sound="boom")])]},
            }},
            "obj_base": {"name": "obj_base", "asset_type": "object", "sprite": "spr_b", "events": {}},
            "obj_wall": {"name": "obj_wall", "asset_type": "object", "sprite": "spr_b", "events": {
                "create": {"actions": [act("goto_room", room="menu")]}}},
        },
        "rooms": {
            "menu": {"name": "menu", "asset_type": "room", "background_image": "sky", "backgrounds": [{"background_image": "sky"}, {"background_image": ""}],
                     "tiles": [{"background_name": "sky", "x": 0}, {"background_name": "", "x": 16}],
                     "instances": [{"object_name": "obj_wall", "x": 0, "y": 0}, {"object": "obj_wall", "x": 1, "y": 1}, {"object_name": "obj_player", "x": 2, "y": 2}]},
            "level": {"name": "level", "asset_type": "room", "instances": [{"object_name": "obj_wall", "x": 5, "y": 5}]},
            "last": {"name": "last", "asset_type": "room", "instances": []},
        },
    }


SCENARIOS = [
    ("sprites", "spr_a", "spr_hero"),
    ("sprites", "spr_b", "spr_drawn"),     # shown by Draw Background
    ("objects", "obj_wall", "obj_brick"),
    ("objects", "obj_base", "obj_root"),
    ("sounds", "boom", "bang"),
    ("sounds", "tune", "song"),
    ("rooms", "level", "stage_1"),
    ("rooms", "menu", "title"),            # the first room: M3, the game must still start in it
    ("backgrounds", "sky", "ciel"),        # M4: the layer list too
]


def strip_times(node):
    if isinstance(node, dict):
        return {k: strip_times(v) for k, v in node.items() if k != "modified"}
    if isinstance(node, list):
        return [strip_times(v) for v in node]
    return node


@skip_without_pyside6
@needs_node
def test_rename_ends_with_the_same_assets_on_the_desktop_and_on_the_web(tmp_path):
    from unittest.mock import patch
    with patch("pygame.mixer.init"):
        from core.asset_manager import AssetManager

    scenarios = []
    for kind, old, new in SCENARIOS:
        am = AssetManager()
        am.set_project_directory(tmp_path)
        am.assets_cache = copy.deepcopy(fixture())
        assert am.rename_asset(kind, old, new) is True
        want = {k: {n: strip_times(b) for n, b in v.items()} for k, v in am.assets_cache.items()}
        order = {k: list(v) for k, v in am.assets_cache.items()}
        scenarios.append({"kind": kind, "old": old, "new": new, "want": want, "order": order})

    out = run_node(tmp_path, f"""
        import {{ readFileSync }} from 'node:fs';
        import {{ Project }} from '{(WEB / "src" / "project.js").as_uri()}';
        const actions = JSON.parse(readFileSync('{(WEB / "data" / "actions.json").as_posix()}', 'utf8')).actions;
        const fixture = {json.dumps(fixture())};
        const scenarios = JSON.parse(readFileSync(0, 'utf8'));
        const strip = (n) => Array.isArray(n) ? n.map(strip) : (n && typeof n === 'object') ? Object.fromEntries(Object.entries(n).filter(([k]) => k !== 'modified').map(([k, v]) => [k, strip(v)])) : n;
        const results = scenarios.map((s) => {{
          const project = Project.fromFiles(new Map([['project.json', new TextEncoder().encode(JSON.stringify({{ name: 'T', assets: structuredClone(fixture) }}))]]));
          const assets = project.assets({{ actions }});
          assets.rename(s.kind, s.old, s.new);
          const got = {{}}, order = {{}};
          for (const kind of Object.keys(fixture)) {{ got[kind] = {{}}; order[kind] = assets.names(kind); for (const n of order[kind]) got[kind][n] = strip(assets.get(kind, n)); }}
          return {{ got, order }};
        }});
        console.log(JSON.stringify(results));
    """, stdin=json.dumps(scenarios))
    results = json.loads(out)
    for s, r in zip(scenarios, results):
        label = f"{s['kind']} {s['old']} -> {s['new']}"
        assert r["order"] == s["order"], f"{label}: order differs"
        assert r["got"] == s["want"], f"{label}: assets differ"
