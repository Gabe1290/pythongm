"""The HTML5 export says so when the project uses an extension that is switched off.

A switched-off extension's engine code is left out of the page, so its actions do nothing in the browser (a
first-person game cannot turn: set_facing_angle is "Unknown action" while forward still works). Students saw
exactly that from a compiled build and nothing told them why.
"""
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def _disable(monkeypatch, *folders):
    import events.plugin_loader as pl
    real = pl.list_available_extensions
    monkeypatch.setattr(pl, "list_available_extensions", lambda *a, **k: [
        dict(i, enabled=False) if i.get("folder") in folders else i for i in real(*a, **k)])


def _export(sample, out):
    from export.HTML5.html5_exporter import HTML5Exporter
    exporter = HTML5Exporter()
    assert exporter.export(ROOT / "samples" / sample, out, {"language": "en"}), exporter.last_error_message
    return exporter


def test_a_disabled_extension_the_project_uses_is_reported(tmp_path, monkeypatch):
    _disable(monkeypatch, "raycast_2_5d")
    exporter = _export("raycast_1", tmp_path / "out")
    assert [m["folder"] for m in exporter.disabled_extensions_used] == ["raycast_2_5d"]
    entry = exporter.disabled_extensions_used[0]
    assert "set_facing_angle" in entry["actions"] and entry["name"]
    # and the page really lacks them, which is what the warning is about
    html = next((tmp_path / "out").glob("*.html")).read_text(encoding="utf-8")
    assert "registerExtensionAction('set_facing_angle'" not in html


def test_nothing_is_reported_when_the_extension_is_on(tmp_path):
    exporter = _export("raycast_1", tmp_path / "out")
    assert exporter.disabled_extensions_used == []
    html = next((tmp_path / "out").glob("*.html")).read_text(encoding="utf-8")
    assert "registerExtensionAction('set_facing_angle'" in html


def test_a_project_without_extension_actions_is_never_reported(tmp_path, monkeypatch):
    import events.plugin_loader as pl
    _disable(monkeypatch, *[i["folder"] for i in pl.list_available_extensions()])   # every extension off
    exporter = _export("maze_1", tmp_path / "out")
    assert exporter.disabled_extensions_used == []


def test_the_ide_shows_the_warning_after_a_successful_export(tmp_path):
    from core.ide_exporters import IDEExporters
    missing = [{"folder": "raycast_2_5d", "name": "Raycast", "actions": ["set_facing_angle"]}]
    fake = MagicMock()
    fake.export.return_value = True
    fake.disabled_extensions_used = missing
    ide = MagicMock()
    ide.current_project_path = tmp_path
    ide.current_project_data = {"name": "jeu"}
    ide.tr = lambda s: s
    with patch("export.HTML5.html5_exporter.HTML5Exporter", return_value=fake), \
         patch("core.ide_exporters.QFileDialog.getExistingDirectory", return_value=str(tmp_path)), \
         patch.object(IDEExporters, "_ask_offline_pyodide", return_value=False), \
         patch("core.ide_exporters.QMessageBox") as box:
        box.question.return_value = box.No
        IDEExporters(ide).export_html5()
    ide._show_disabled_extensions_warning.assert_called_once_with(missing)
    box.question.assert_called_once()                # the success question still follows


def test_the_ide_stays_quiet_when_nothing_is_disabled(tmp_path):
    from core.ide_exporters import IDEExporters
    fake = MagicMock()
    fake.export.return_value = True
    fake.disabled_extensions_used = []
    ide = MagicMock()
    ide.current_project_path = tmp_path
    ide.current_project_data = {"name": "jeu"}
    ide.tr = lambda s: s
    with patch("export.HTML5.html5_exporter.HTML5Exporter", return_value=fake), \
         patch("core.ide_exporters.QFileDialog.getExistingDirectory", return_value=str(tmp_path)), \
         patch.object(IDEExporters, "_ask_offline_pyodide", return_value=False), \
         patch("core.ide_exporters.QMessageBox") as box:
        box.question.return_value = box.No
        IDEExporters(ide).export_html5()
    ide._show_disabled_extensions_warning.assert_not_called()


def test_the_warning_box_names_each_extension_and_its_actions():
    from core.ide_window import PyGameMakerIDE
    stub = SimpleNamespace(tr=lambda s: s)
    missing = [{"folder": "raycast_2_5d", "name": "Raycast", "actions": ["set_facing_angle", "draw_minimap"]}]
    with patch("core.ide._project_actions.QMessageBox") as box:
        PyGameMakerIDE._show_disabled_extensions_warning(stub, missing)
    box.warning.assert_called_once()
    _, title, body = box.warning.call_args[0]
    assert title == "Disabled extensions"
    assert "Raycast" in body and "set_facing_angle, draw_minimap" in body and "Preferences" in body


def test_actions_used_only_in_key_events_are_found():
    """collect_project_action_names used to read an event's top-level actions only, so the Left/Right
    keys of a first-person game (keyboard sub-events) never counted as using the raycast extension."""
    from events.plugin_loader import collect_project_action_names
    project = {"assets": {"objects": {"obj_person": {"events": {
        "create": {"actions": [{"action": "enable_raycast_view", "parameters": {}}]},
        "keyboard": {"left": {"actions": [{"action": "set_facing_angle", "parameters": {}}]},
                     "right": {"actions": [{"action": "if_x", "parameters": {
                         "then_actions": [{"action": "draw_minimap", "parameters": {}}]}}]}},
    }}}}}
    assert collect_project_action_names(project) >= {"enable_raycast_view", "set_facing_angle", "draw_minimap"}
