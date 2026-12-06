"""Blockly's media (zoom/trash sprites, cursors, sounds) is bundled, not fetched.

Without a ``media`` option, ``Blockly.inject`` loads them from
blockly-demo.appspot.com, so a classroom without internet saw broken tiles in
place of the zoom controls and the trash can (found 2026-12-06). The folder
editors/object_editor/blockly/lib/media/ comes from the blockly npm package of
the same version as lib/blockly_compressed.js.
"""
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BLOCKLY = ROOT / "editors" / "object_editor" / "blockly"
MEDIA = BLOCKLY / "lib" / "media"


def test_the_page_points_blockly_at_the_bundled_media():
    html = (BLOCKLY / "blockly_workspace.html").read_text(encoding="utf-8")
    inject = html[html.index("Blockly.inject("):]
    inject = inject[:inject.index("});")]
    match = re.search(r"media:\s*'([^']+)'", inject)
    assert match, "Blockly.inject has no media option: Blockly would fetch its media from the internet"
    assert (BLOCKLY / match.group(1)).resolve() == MEDIA.resolve()


def test_every_media_file_blockly_asks_for_is_there():
    core = (BLOCKLY / "lib" / "blockly_compressed.js").read_text(encoding="utf-8")
    wanted = set(re.findall(r'"([a-z]+\.(?:png|mp3|ogg|wav))"', core))
    assert "sprites.png" in wanted
    assert wanted <= {p.name for p in MEDIA.iterdir()}


def test_the_media_matches_the_blockly_version():
    core = (BLOCKLY / "lib" / "blockly_compressed.js").read_text(encoding="utf-8")
    version = re.search(r'VERSION\$\$module\$build\$src\$core\$blockly="([^"]+)"', core).group(1)
    assert f"version {version}" in (MEDIA / "README.md").read_text(encoding="utf-8")


def _webengine_runs():
    try:
        import PySide6.QtWebEngineWidgets  # noqa: F401
    except Exception:
        return False
    sys.path.insert(0, str(ROOT))
    from editors.object_editor.blockly_widget import qtwebengine_missing_libraries
    return not qtwebengine_missing_libraries()


@pytest.mark.skipif(not _webengine_runs(), reason="QtWebEngine can't run here")
def test_the_zoom_sprite_loads_from_the_bundle_in_the_real_page(tmp_path):
    """The real Object Editor Blockly widget (in a subprocess: one web view per
    process): the zoom control's picture is the bundled file, and it loads."""
    script = textwrap.dedent(f"""
        import importlib.util, json, os, sys
        sys.path.insert(0, {str(ROOT)!r})
        spec = importlib.util.spec_from_file_location("a", {str(ROOT / "tools" / "maze_3_blockly_assets.py")!r})
        a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
        p = a.Page("en")
        p.js('''window.__m = null; (function(){{
            var im = document.querySelector('.blocklyZoom image');
            var h = im.getAttribute('xlink:href') || im.getAttribute('href');
            var i = new Image();
            i.onload = function(){{ window.__m = h + ' ' + i.naturalWidth; }};
            i.onerror = function(){{ window.__m = h + ' ERROR'; }};
            i.src = h; }})(); 1''')
        p.wait_for(lambda: p.js("window.__m") is not None, "zoom sprite")
        print("MEDIA=" + p.js("window.__m")); sys.stdout.flush(); os._exit(0)
    """)
    env = dict(os.environ, HOME=str(tmp_path), PYGM_COURSE_ASSETS_HOME=str(tmp_path), QT_QPA_PLATFORM="offscreen")
    out = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, env=env, timeout=180).stdout
    line = [ln for ln in out.splitlines() if ln.startswith("MEDIA=")]
    assert line, out[-2000:]
    href, size = line[0][len("MEDIA="):].rsplit(" ", 1)
    assert href == "lib/media/sprites.png"
    assert size != "ERROR" and int(size) > 0
