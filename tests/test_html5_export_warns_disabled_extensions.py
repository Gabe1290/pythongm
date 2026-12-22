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
    assert exporter.export(ROOT / "examples" / sample, out, {"language": "en"}), exporter.last_error_message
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
         patch("core.ide_exporters.QFileDialog.getSaveFileName", return_value=(str(tmp_path / "jeu.html"), "")), \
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
         patch("core.ide_exporters.QFileDialog.getSaveFileName", return_value=(str(tmp_path / "jeu.html"), "")), \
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


# --- the Kivy exports (Android / iOS / Kivy project) ---------------------------------------------------------------

def _merged(sample):
    import json
    from utils.project_file_merge import merge_object_file
    project_dir = ROOT / "examples" / sample
    data = json.loads((project_dir / "project.json").read_text(encoding="utf-8"))
    for name, obj in data["assets"]["objects"].items():
        f = project_dir / "objects" / f"{name}.json"
        if f.exists() and isinstance(obj, dict):
            merge_object_file(obj, json.loads(f.read_text(encoding="utf-8")))
    return project_dir, data


def _kivy_export(sample, out):
    from export.Kivy.kivy_exporter import KivyExporter
    project_dir, data = _merged(sample)
    exporter = KivyExporter(data, project_dir, out)
    assert exporter.export()
    return exporter


def test_the_kivy_export_reports_a_disabled_extension(tmp_path, monkeypatch):
    _disable(monkeypatch, "raycast_2_5d")
    exporter = _kivy_export("raycast_1", tmp_path / "out")
    assert [m["folder"] for m in exporter.disabled_extensions_used] == ["raycast_2_5d"]
    assert "set_facing_angle" in exporter.disabled_extensions_used[0]["actions"]


def test_the_kivy_export_is_quiet_when_the_extension_is_on(tmp_path):
    assert _kivy_export("raycast_1", tmp_path / "out").disabled_extensions_used == []


def test_the_kivy_adapter_export_exposes_the_list_and_resets_it(tmp_path, monkeypatch):
    from export.Kivy import project_adapter
    project_dir, data = _merged("raycast_1")
    monkeypatch.setattr(project_adapter, "adapt_project_for_kivy_export", lambda pm: data)
    pm = SimpleNamespace(project_path=str(project_dir))
    with monkeypatch.context() as m:
        _disable(m, "raycast_2_5d")
        assert project_adapter.export_with_adapter(pm, str(tmp_path / "off")) is True
        assert [x["folder"] for x in project_adapter.last_disabled_extensions_used] == ["raycast_2_5d"]
    assert project_adapter.export_with_adapter(pm, str(tmp_path / "on")) is True      # extension on again
    assert project_adapter.last_disabled_extensions_used == []                       # reset, not left over


def test_the_ide_shows_the_warning_after_a_kivy_project_export(tmp_path):
    from core.ide_exporters import IDEExporters
    from export.Kivy import project_adapter
    missing = [{"folder": "raycast_2_5d", "name": "Raycast", "actions": ["set_facing_angle"]}]
    ide = MagicMock()
    ide.current_project_path = tmp_path
    ide.tr = lambda s: s
    ide._unsupported_actions_note.return_value = ""

    def fake_export(pm, out):
        project_adapter.last_disabled_extensions_used[:] = missing
        return True

    with patch("export.Kivy.project_adapter.export_with_adapter", side_effect=fake_export), \
         patch("core.ide_exporters.QFileDialog.getExistingDirectory", return_value=str(tmp_path)), \
         patch("core.ide_exporters.QMessageBox") as box:
        box.question.return_value = box.No
        IDEExporters(ide).export_kivy_project()
    project_adapter.last_disabled_extensions_used.clear()
    ide._show_disabled_extensions_warning.assert_called_once_with(missing)


def test_the_progress_dialog_export_warns_for_android_and_ios_but_not_for_other_targets():
    """core/ide/_export.py's success path reads exporter.disabled_extensions_used: only the Kivy-based
    exporters carry it, so desktop exports (which load extensions themselves) never warn."""
    from export.android.android_exporter import AndroidExporter
    from export.ios.ios_exporter import iOSExporter
    assert AndroidExporter().disabled_extensions_used == []
    assert iOSExporter().disabled_extensions_used == []
    src = (ROOT / "core" / "ide" / "_export.py").read_text(encoding="utf-8")
    assert "getattr(exporter, 'disabled_extensions_used', None)" in src
    from export.exe.exe_exporter import ExeExporter     # a desktop export never runs the Kivy generator
    assert ExeExporter().disabled_extensions_used == []
    assert "disabled_extensions_used" not in (ROOT / "export" / "desktop" / "pygame_desktop_exporter.py").read_text(encoding="utf-8")
