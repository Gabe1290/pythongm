"""Export → HTML5 asks with a standard "Save As" window (2026-12-22).

It used to ask for a FOLDER (getExistingDirectory), which confused students: they could not see the other
.html files and did not know what the file would be called. The export is one .html file, so the IDE now asks
for that file (filtered to web pages, starting on the Desktop with the project's name) and the exporter writes
exactly the name chosen (export_settings['html_filename']).
"""
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def _ide(tmp_path, name="Mon jeu"):
    ide = MagicMock()
    ide.current_project_path = tmp_path / "proj"
    ide.current_project_data = {"name": name}
    ide.tr = lambda s: s
    return ide


def _run(tmp_path, answer, name="Mon jeu"):
    """Export with the Save As window answering `answer`; returns (save-as call, exporter mock, box mock)."""
    from core.ide_exporters import IDEExporters
    fake = MagicMock()
    fake.export.return_value = True
    fake.disabled_extensions_used = []
    fake.last_output_file = None
    with patch("export.HTML5.html5_exporter.HTML5Exporter", return_value=fake), \
         patch("core.ide_exporters.QFileDialog") as dialog, \
         patch("utils.desktop_dir", return_value=tmp_path / "Bureau"), \
         patch.object(IDEExporters, "_ask_offline_pyodide", return_value=False), \
         patch("core.ide_exporters.QMessageBox") as box, \
         patch("webbrowser.open") as browser:
        dialog.getSaveFileName.return_value = answer
        box.question.return_value = box.Yes
        IDEExporters(_ide(tmp_path, name)).export_html5()
    dialog.getExistingDirectory.assert_not_called()            # never a folder picker
    return dialog.getSaveFileName, fake, box, browser


def test_it_asks_for_an_html_file_named_after_the_project(tmp_path):
    ask, fake, _, _ = _run(tmp_path, ("", ""), name="Tom: <le jeu>")
    _, title, start, filter_ = ask.call_args[0]
    assert title == "Save Game as a Web Page"
    assert Path(start) == tmp_path / "Bureau" / "Tom_ _le jeu_.html"   # the exporter's own sanitising
    assert "*.html" in filter_ and "*.htm" in filter_
    fake.export.assert_not_called()                            # cancelled: nothing exported


def test_the_chosen_file_is_what_gets_written_and_opened(tmp_path):
    chosen = tmp_path / "classe" / "pong de Léa.html"
    _, fake, box, browser = _run(tmp_path, (str(chosen), "Web pages (*.html *.htm)"))
    project, out_dir = fake.export.call_args[0]
    settings = fake.export.call_args[1]["export_settings"]
    assert out_dir == chosen.parent and settings["html_filename"] == "pong de Léa.html"
    assert "pong de Léa.html" in box.question.call_args[0][2]
    browser.assert_called_once_with(str(chosen))


def test_html_is_added_when_the_student_types_none(tmp_path):
    for typed, written in (("jeu", "jeu.html"), ("jeu.v2", "jeu.v2.html"), ("jeu.HTM", "jeu.HTM")):
        _, fake, _, _ = _run(tmp_path, (str(tmp_path / typed), ""))
        assert fake.export.call_args[1]["export_settings"]["html_filename"] == written


def test_the_exporter_writes_exactly_the_chosen_file(tmp_path):
    from export.HTML5.html5_exporter import HTML5Exporter
    out = tmp_path / "out"
    out.mkdir()
    (out / "autre_jeu.html").write_text("<p>another game</p>", encoding="utf-8")   # a student's other export
    ex = HTML5Exporter()
    assert ex.export(ROOT / "examples" / "maze_1", out, {"html_filename": "mon labyrinthe.html"})
    assert sorted(p.name for p in out.iterdir()) == ["autre_jeu.html", "mon labyrinthe.html"]
    assert ex.last_output_file == out / "mon labyrinthe.html"
    assert (out / "autre_jeu.html").read_text(encoding="utf-8") == "<p>another game</p>"
    # a folder part in the setting is ignored: the page stays in the chosen folder
    assert ex.export(ROOT / "examples" / "maze_1", out, {"html_filename": "../ailleurs/x.html"})
    assert (out / "x.html").is_file() and not (tmp_path / "ailleurs").exists()


def test_without_a_chosen_name_the_project_name_is_used(tmp_path):
    from export.HTML5.html5_exporter import HTML5Exporter
    ex = HTML5Exporter()
    assert ex.export(ROOT / "examples" / "maze_1", tmp_path, {})
    assert ex.last_output_file.parent == tmp_path and ex.last_output_file.suffix == ".html"
