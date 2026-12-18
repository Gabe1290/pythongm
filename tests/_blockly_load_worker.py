"""Worker for test_blockly_load_does_not_rewrite_events.py: load examples/
maze_1's obj_goal into the REAL Blockly page (QtWebEngine), make one edit,
undo it, and print what happened as one JSON line.

Run in its own process: a QtWebEngineView started inside the long-lived
pytest process (after other Qt tests) can crash it natively.
"""
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def main():
    from PySide6.QtWidgets import QApplication
    app = QApplication([])
    from editors.object_editor.blockly_widget import BlocklyWidget

    def spin(seconds, done=lambda: False):
        end = time.time() + seconds
        while time.time() < end and not done():
            app.processEvents()
            time.sleep(0.02)

    w = BlocklyWidget()
    w.resize(900, 700)
    w.show()
    spin(60, lambda: w._page_ready)
    if not w._page_ready:
        print("RESULT " + json.dumps({"page": False}))
        return
    out = {"page": True}
    pushed = []
    w.events_generated.connect(lambda e: pushed.append(e))
    goal = json.loads((ROOT / "examples" / "maze_1" / "objects" / "obj_goal.json")
                      .read_text(encoding="utf-8"))["events"]
    events = json.loads(json.dumps(goal))
    w.load_events_data(events)
    spin(6, lambda: not w._baseline_pending)
    spin(1.5)                                   # past the auto-apply debounce
    out["locked"] = w.round_trip_unsafe
    out["pushed_after_load"] = len(pushed)
    out["kept_after_load"] = w.events_data is events

    # A real edit: delete Restart Game.
    w.web_view.page().runJavaScript(
        "var rb = workspace.getAllBlocks(false).filter(function(b){return b.type.indexOf('restart') >= 0;})[0];"
        "Blockly.Events.setGroup(true); rb.unplug(); rb.dispose(); Blockly.Events.setGroup(false); 1")
    spin(5, lambda: bool(pushed))
    out["edit_pushed"] = pushed[-1] if pushed else None

    # Undo it: the real events come back.
    w.web_view.page().runJavaScript("workspace.undo(false); 1")
    spin(5, lambda: w.events_data is events)
    spin(1.5)
    out["kept_after_undo"] = w.events_data is events
    out["pushed_after_undo"] = pushed[-1] if pushed else None
    undo = []
    w.web_view.page().runJavaScript("workspace.getUndoStack().length", undo.append)
    spin(3, lambda: bool(undo))
    out["undo_left"] = undo[0] if undo else None
    print("RESULT " + json.dumps(out))
    sys.stdout.flush()
    os._exit(0)                                 # skip QtWebEngine teardown


if __name__ == "__main__":
    main()
