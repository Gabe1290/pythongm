#!/usr/bin/env python3
"""Block pictures for the maze_3 Blockly course (docs/MAZE_3_BLOCKLY_COURSE_PLAN.md, B1).

Generated, never hand-taken. For every maze_3 object and every one of its
events (a keyboard event: every key), the event alone is loaded into the real
Object Editor Blockly widget (``BlocklyWidget``: its language, its translated
block names, its Blockly message file, maze_3's asset lists in the drop-downs)
and the blocks are exported from inside the page as a PNG (method: plan, B0).

Output, in docs/handouts/courses/maze_3_blockly/:

* ``<lesson>/blocks_<object>__<event>[__<key>]_<lang>.png`` -- the blocks of
  the objects the lesson studies (LESSONS), transparent background, drawn at
  2x for print;
* ``<lesson>/<frame>.png`` -- the game frames, copied from the Events-list
  course (same game, same pictures: tools/maze_3_course_assets.py);
* ``01_start_room/editor_blockly_<lang>.png`` -- the whole Object Editor
  with the Blockly tab open and outlined (EDITOR_SHOT);
* ``block_labels.json`` -- the text of every block, as the page shows it, per
  language/object/event; the names test checks the handouts against it.

    python tools/maze_3_blockly_assets.py          # EN and FR

One process per language (the language is read when the page loads), under a
throwaway HOME: switching the IDE language writes the config.
"""
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "samples" / "maze_3"
COURSE = ROOT / "docs" / "handouts" / "courses" / "maze_3_blockly"
FIRST_COURSE = ROOT / "docs" / "handouts" / "courses" / "maze_3"
LABELS = COURSE / "block_labels.json"
LANGS = ("en", "fr")

# lesson folder -> the blocks it shows: "object" (all its events) or
# "object:event" (the events whose name starts with it). The game frames come
# from the same lesson of the first course.
LESSONS = {
    "01_start_room": ["controller_start"],
    "02_level1_grid_walls": ["obj_person:keyboard", "obj_person:collision_with_wall_corner"],
    "03_level1_score_goal": ["obj_diamond", "obj_goal", "controller_main"],
    "04_level2_doors": ["obj_door"],
    "05_level3_monsters": ["monster_lr", "monster_ud", "monster_all", "obj_person:collision_with_monster"],
    "06_level4_bombs": ["obj_trigger", "obj_explosion"],
    "07_level5_blocks": ["obj_block", "obj_hole", "obj_person:collision_with_obj_block"],
}


def shown_in(lesson, obj, event):
    for spec in LESSONS[lesson]:
        name, _, prefix = spec.partition(":")
        if name == obj and event.startswith(prefix):
            return True
    return False


def picture_jobs():
    """[(object, event, key or None)] -- every event of every maze_3 object,
    a keyboard-style event split per key (one block per key in Blockly)."""
    jobs = []
    for path in sorted((SAMPLE / "objects").glob("*.json")):
        events = json.loads(path.read_text(encoding="utf-8")).get("events", {})
        for event, data in events.items():
            if isinstance(data, dict) and "actions" not in data:
                jobs.extend((path.stem, event, key) for key in data)
            else:
                jobs.append((path.stem, event, None))
    return jobs


def stem(obj, event, key):
    return f"{obj}__{event}" + (f"__{key.lower()}" if key else "")


def picture_name(obj, event, key, lang):
    return f"blocks_{stem(obj, event, key)}_{lang}.png"


def _events_of(obj, event, key):
    data = json.loads((SAMPLE / "objects" / f"{obj}.json").read_text(encoding="utf-8"))["events"][event]
    return {event: {key: data[key]} if key else data}


# Every block in workspace order: its type, nesting depth, name (its first
# label, the words before the first field) and whole own text (fields only,
# not the blocks inside it). Checkboxes read as a tick or nothing, as drawn.
LABELS_JS = r"""
(function(){
  function fieldText(f){
    if (f instanceof Blockly.FieldCheckbox) return f.getValueBoolean() ? '\u2713' : '';
    return f.getText ? f.getText() : '';
  }
  function info(b){
    var parts = [], name = null;
    b.inputList.forEach(function(inp){
      inp.fieldRow.forEach(function(f){
        var t = fieldText(f).replace(/\s+/g, ' ').trim();
        if (name === null && t && f instanceof Blockly.FieldLabel) name = t;
        if (t) parts.push(t);
      });
    });
    return {type: b.type, name: name || '', text: parts.join(' ')};
  }
  function walk(b, d, out){
    var i = info(b); i.depth = d; out.push(i);
    b.getChildren(true).forEach(function(c){ walk(c, c.getSurroundParent() === b ? d + 1 : d, out); });
    return out;
  }
  var out = [];
  Blockly.getMainWorkspace().getTopBlocks(true).forEach(function(b){ walk(b, 0, out); });
  return JSON.stringify(out);
})()"""

# Whole workspace -> PNG (plan B0): clone the SVG with computed styles inline,
# keep the blocks, crop to their bounding box, 2x canvas.
EXPORT_JS = r"""
window.__png = null;
(function(){
  var fin = (Blockly.renderManagement && Blockly.renderManagement.finishQueuedRenders)
            ? Blockly.renderManagement.finishQueuedRenders() : Promise.resolve();
  fin.then(function(){
    var ws = Blockly.getMainWorkspace();
    var bb = ws.getBlocksBoundingBox();
    var orig = ws.getParentSvg();
    var svg = orig.cloneNode(true);
    var oa = orig.querySelectorAll('*'), ca = svg.querySelectorAll('*');
    var PROPS = ['fill','fill-opacity','stroke','stroke-width','stroke-opacity','font-family',
                 'font-size','font-weight','opacity','display','visibility','dominant-baseline','text-anchor'];
    for (var i = 0; i < oa.length && i < ca.length; i++) {
      var cs = getComputedStyle(oa[i]); var s = '';
      PROPS.forEach(function(p){ var v = cs.getPropertyValue(p); if (v) s += p + ':' + v + ';'; });
      ca[i].setAttribute('style', s + (ca[i].getAttribute('style') || ''));
    }
    svg.querySelectorAll('.blocklyBubbleCanvas,.blocklyMainBackground,.blocklyScrollbarHorizontal,'
                         + '.blocklyScrollbarVertical,.blocklyZoom,.blocklyTrash,.blocklyFlyout,'
                         + '.blocklyToolboxDiv').forEach(function(n){ n.remove(); });
    var canvasG = svg.querySelector('.blocklyBlockCanvas');
    var scale = ws.scale || 1;
    canvasG.setAttribute('transform', 'translate(' + (10 - bb.left * scale) + ',' + (10 - bb.top * scale)
                         + ') scale(' + scale + ')');
    var w = Math.ceil((bb.right - bb.left) * scale + 20), h = Math.ceil((bb.bottom - bb.top) * scale + 20);
    svg.setAttribute('width', w); svg.setAttribute('height', h);
    svg.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
    svg.style.removeProperty('background-color');
    var xml = new XMLSerializer().serializeToString(svg);
    var img = new Image();
    img.onload = function(){
      var c = document.createElement('canvas'); c.width = w * 2; c.height = h * 2;
      var x = c.getContext('2d'); x.scale(2, 2); x.drawImage(img, 0, 0);
      window.__png = c.toDataURL('image/png');
    };
    img.onerror = function(e){ window.__png = 'ERROR'; };
    img.src = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(xml)));
  });
})();"""


class Page:
    """The real Object Editor Blockly widget, shown offscreen, in one language,
    with maze_3's asset lists. ``load(events)`` loads events as the IDE does;
    ``js(script)`` runs a script in the page and returns its result."""

    def __init__(self, lang):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout
        self.app = QApplication.instance() or QApplication([])
        from core.language_manager import get_language_manager
        get_language_manager().set_language(lang)
        from events.plugin_loader import load_all_plugins
        load_all_plugins()
        from editors.object_editor.blockly_widget import BlocklyWidget
        # The widget finds the project's asset lists (drop-down choices) on a
        # parent carrying current_project_data, as in the IDE.
        self.holder = QWidget()
        self.holder.current_project_data = json.loads((SAMPLE / "project.json").read_text(encoding="utf-8"))
        QVBoxLayout(self.holder).setContentsMargins(0, 0, 0, 0)
        self.widget = BlocklyWidget(self.holder)
        self.holder.layout().addWidget(self.widget)
        self.holder.resize(1600, 1200)
        self.holder.show()     # shown, or Blockly's render queue never runs (plan B0)
        self.wait_for(lambda: self.widget._page_ready, "Blockly page")
        self.wait(1500)        # language, custom blocks, asset lists: queued scripts

    def wait(self, ms):
        from PySide6.QtCore import QEventLoop, QTimer
        loop = QEventLoop()
        QTimer.singleShot(ms, loop.quit)
        loop.exec()

    def wait_for(self, cond, what, timeout=60.0):
        end = time.time() + timeout
        while not cond():
            if time.time() > end:
                raise TimeoutError(what)
            self.wait(50)

    def js(self, script):
        box = {}
        self.widget.web_view.page().runJavaScript(script, lambda r: box.setdefault("r", r))
        self.wait_for(lambda: "r" in box, "javascript result")
        return box["r"]

    def load(self, events):
        self.widget.load_events_data(events)
        self.wait_for(lambda: not self.widget._loading, "events loaded")
        self.wait(200)


def render_language(lang, out_dir):
    """Every picture (into out_dir) and the block texts, for one language (this process)."""
    page = Page(lang)
    js = page.js
    labels = {}
    for obj, event, key in picture_jobs():
        page.load(_events_of(obj, event, key))
        labels.setdefault(obj, {})[stem(obj, event, key).split("__", 1)[1]] = json.loads(js(LABELS_JS))
        js(EXPORT_JS + " 1")
        page.wait_for(lambda: js("window.__png") is not None, "picture")
        url = js("window.__png")
        if not url.startswith("data:image/png;base64,"):
            raise RuntimeError(f"no picture for {obj} {event} {key}: {url[:80]}")
        (out_dir / picture_name(obj, event, key, lang)).write_bytes(base64.b64decode(url.split(",", 1)[1]))
    return labels


def render_labels(lang):
    """The block texts for one language, from the real page (a subprocess)."""
    out = Path(tempfile.mkdtemp(prefix="maze3_blockly_"))
    subprocess.run([sys.executable, __file__, "--lang", lang, str(out)], check=True, env=os.environ.copy())
    return json.loads((out / "labels.json").read_text(encoding="utf-8")), out


EDITOR_SHOT = ("01_start_room", "controller_start")     # lesson, object: where the Blockly tab is


def editor_name(lang):
    return f"editor_blockly_{lang}.png"


def _devtools_screenshot(port, url_part, page):
    """PNG bytes of the web page whose URL contains url_part, rendered by
    Chromium itself through the DevTools protocol: a widget grab of a
    QWebEngineView is blank without a real display, this is not."""
    import asyncio
    import threading
    import urllib.request
    box = {}

    def shot():
        try:
            import websockets
            targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json"))
            ws_url = [t for t in targets if t.get("type") == "page" and url_part in t.get("url", "")][0][
                "webSocketDebuggerUrl"]

            async def go():
                async with websockets.connect(ws_url, max_size=100_000_000) as ws:
                    await ws.send(json.dumps({"id": 1, "method": "Page.captureScreenshot",
                                              "params": {"format": "png"}}))
                    while True:
                        msg = json.loads(await ws.recv())
                        if msg.get("id") == 1:
                            return msg
            box["r"] = asyncio.run(go())
        except Exception as e:         # reported below, in the Qt thread
            box["r"] = {"error": repr(e)}
    threading.Thread(target=shot, daemon=True).start()
    page.wait_for(lambda: "r" in box, "DevTools screenshot")
    if "result" not in box["r"]:
        raise RuntimeError(f"DevTools screenshot failed: {box['r']}")
    return base64.b64decode(box["r"]["result"]["data"])


def editor_screenshot(lang, out_png, port):
    """The whole Object Editor of EDITOR_SHOT's object, Blockly tab open, in a
    real IDE (offscreen) on a copy of the sample, the Blockly tab outlined in
    red. The Qt parts are a widget grab; the web view's area is Chromium's
    own rendering of the page (_devtools_screenshot)."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QPoint
    from PySide6.QtGui import QColor, QImage, QPainter, QPen
    from PySide6.QtWidgets import QApplication
    from utils.config import Config
    Config.set("recent_projects", [])
    Config.set("edition", "advanced")             # the course's edition: intermediate blocks
    app = QApplication.instance() or QApplication([])
    from core.language_manager import get_language_manager
    get_language_manager().set_language(lang)
    from core.ide_window import PyGameMakerIDE
    project = Path(tempfile.mkdtemp(prefix="maze3_blockly_project_")) / "maze_3"
    shutil.copytree(SAMPLE, project)
    ide = PyGameMakerIDE()
    ide.resize(1900, 1050)
    ide.show()
    ide.load_project(str(project))
    lesson, obj = EDITOR_SHOT
    ide.open_object_editor(obj, ide.asset_manager.get_asset("objects", obj))
    editor = ide.open_editors[ide._editor_key("objects", obj)]
    editor.center_tabs.setCurrentIndex(editor._blockly_tab_index)
    waiter = Page.__new__(Page)                    # its wait helpers only
    waiter.wait_for(lambda: getattr(editor, "blockly_tab", None) is not None, "Blockly tab")
    widget = editor.blockly_tab.blockly_widget
    waiter.wait_for(lambda: widget._page_ready, "Blockly page")
    waiter.wait(2500)
    # The zoom and trash icons come from Blockly's default media URL on the
    # internet (TODO.md); without a connection they draw as broken tiles.
    # The lesson does not use them.
    widget.web_view.page().runJavaScript(
        "document.querySelectorAll('.blocklyZoom,.blocklyTrash').forEach(function(n){ n.style.display = 'none'; })")
    waiter.wait(500)
    page_png = _devtools_screenshot(port, "blockly_workspace", waiter)
    shot = editor.grab().toImage().convertToFormat(QImage.Format_ARGB32)
    view = widget.web_view
    painter = QPainter(shot)
    painter.drawImage(view.mapTo(editor, QPoint(0, 0)), QImage.fromData(page_png))
    bar = editor.center_tabs.tabBar()
    rect = bar.tabRect(editor._blockly_tab_index).translated(bar.mapTo(editor, QPoint(0, 0)))
    painter.setPen(QPen(QColor(220, 30, 30), 4))
    painter.drawRoundedRect(rect.adjusted(-3, -3, 3, 3), 6, 6)
    painter.end()
    if not shot.save(str(out_png)):
        raise RuntimeError(f"could not save {out_png}")


def build():
    labels, made = {}, []
    for lang in LANGS:
        labels[lang], pictures = render_labels(lang)
        for lesson in LESSONS:
            folder = COURSE / lesson
            folder.mkdir(parents=True, exist_ok=True)
            for old in folder.glob(f"blocks_*_{lang}.png"):
                old.unlink()
            for obj, event, key in picture_jobs():
                if shown_in(lesson, obj, event):
                    name = picture_name(obj, event, key, lang)
                    shutil.copyfile(pictures / name, folder / name)
                    made.append(folder / name)
    for lesson in LESSONS:                         # the game frames: same game, same pictures
        for frame in (FIRST_COURSE / lesson).glob("*.png"):
            if not frame.name.startswith("events_"):
                shutil.copyfile(frame, COURSE / lesson / frame.name)
                made.append(COURSE / lesson / frame.name)
    for lang in LANGS:
        out = COURSE / EDITOR_SHOT[0] / editor_name(lang)
        subprocess.run([sys.executable, __file__, "--editor", lang, str(out)], check=True, env=os.environ.copy())
        made.append(out)
    LABELS.write_text(json.dumps(labels, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    return made


def _private_home():
    if not os.environ.get("PYGM_COURSE_ASSETS_HOME"):
        home = tempfile.mkdtemp(prefix="maze3_blockly_home_")
        os.environ["HOME"] = home
        os.environ["PYGM_COURSE_ASSETS_HOME"] = home


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    _private_home()
    if sys.argv[1:2] == ["--editor"]:
        port = 9300 + os.getpid() % 500
        os.environ["QTWEBENGINE_REMOTE_DEBUGGING"] = f"127.0.0.1:{port}"
        editor_screenshot(sys.argv[2], Path(sys.argv[3]), port)
        sys.stdout.flush()
        os._exit(0)
    if sys.argv[1:2] == ["--lang"]:
        out_dir = Path(sys.argv[3])
        result = render_language(sys.argv[2], out_dir)
        (out_dir / "labels.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
        sys.stdout.flush()
        os._exit(0)
    made = build()
    print(len(made), "pictures;", LABELS.relative_to(ROOT))
