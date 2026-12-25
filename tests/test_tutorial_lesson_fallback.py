"""The Tutorials panel falls back to English lesson by lesson (docs/LESSONS_JA_ZH_PLAN.md, U0).

The panel used to pick ONE folder per language: as soon as ``Tutorials/ja/index.json`` existed, it
listed only the lessons in it. A first Japanese lesson would therefore have hidden the 16 lessons
still in English. ``widgets._tutorial_paths.merged_tutorial_index`` now lists the English index and
takes each lesson from the language's folder when that folder has it, from English otherwise.

These tests build a part-translated copy of the real Tutorials folder (one lesson in a made-up
language folder) and drive the real panel and dialog.
"""
import json
from pathlib import Path

import pytest

from conftest import skip_without_pyside6

pytestmark = skip_without_pyside6

TUTORIALS = Path(__file__).resolve().parent.parent / "Tutorials"
ENGLISH = json.loads((TUTORIALS / "index.json").read_text(encoding="utf-8"))["tutorials"]
LOCAL_TITLE = "はじめに"
LOCAL_PAGE = "<html><body><h1>はじめに</h1><p>" + "日本語のページです。" * 20 + "</p></body></html>"


def _app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.fixture
def part_translated(tmp_path, monkeypatch):
    """A Tutorials folder: the real English lessons, plus ja/ holding only lesson 1."""
    base = tmp_path / "Tutorials"
    base.mkdir()
    (base / "index.json").write_text((TUTORIALS / "index.json").read_text(encoding="utf-8"),
                                     encoding="utf-8")
    for entry in ENGLISH:                       # the pages only (no pictures; no symlinks, for Windows)
        (base / entry["folder"]).mkdir()
        for page in entry["pages"]:
            src = TUTORIALS / entry["folder"] / page
            (base / entry["folder"] / page).write_bytes(src.read_bytes())
    first = ENGLISH[0]
    local = base / "ja"
    (local / first["folder"]).mkdir(parents=True)
    for page in first["pages"]:
        (local / first["folder"] / page).write_text(LOCAL_PAGE, encoding="utf-8")
    entry = dict(first, title=LOCAL_TITLE, description="最初のレッスン")
    (local / "index.json").write_text(json.dumps({"tutorials": [entry]}, ensure_ascii=False),
                                      encoding="utf-8")

    from core.language_manager import get_language_manager
    manager = get_language_manager()
    monkeypatch.setattr(manager, "current_language", "ja")
    return base


def _edition(monkeypatch, key):
    import config.editions as editions
    monkeypatch.setattr(editions, "get_current_edition", lambda: editions.EDITIONS[key])


def _titles(widget_list):
    return [widget_list.item(i).text() for i in range(widget_list.count())]


def test_one_translated_lesson_still_lists_all_lessons(part_translated, monkeypatch):
    _app()
    _edition(monkeypatch, "development")
    from widgets.tutorial_panel import TutorialPanel
    panel = TutorialPanel()
    panel.set_tutorials_path(part_translated)
    titles = _titles(panel.tutorial_list)
    assert len(titles) == len(ENGLISH) == 17
    assert titles[0] == LOCAL_TITLE
    assert titles[1:] == [e["title"] for e in ENGLISH[1:]]


def test_each_lesson_opens_from_its_own_folder(part_translated, monkeypatch):
    _app()
    _edition(monkeypatch, "development")
    from widgets.tutorial_panel import TutorialPanel
    panel = TutorialPanel()
    panel.set_tutorials_path(part_translated)
    first = panel.tutorial_list.item(0).data(0x0100)       # Qt.UserRole
    panel.open_tutorial_by_data(first)
    assert panel.tutorial_pages[0].parent == part_translated / "ja" / ENGLISH[0]["folder"]
    assert "日本語のページです" in panel.content_browser.toPlainText()
    second = panel.tutorial_list.item(1).data(0x0100)
    panel.open_tutorial_by_data(second)
    assert panel.tutorial_pages[0].parent == part_translated / ENGLISH[1]["folder"]
    assert len(panel.tutorial_pages) == len(ENGLISH[1]["pages"])
    assert "Tutorial not found" not in panel.content_browser.toPlainText()


def test_the_beginner_edition_still_filters_the_merged_list(part_translated, monkeypatch):
    _app()
    _edition(monkeypatch, "beginner")
    import config.editions as editions
    allowed = editions.EDITIONS["beginner"]["tutorial_folders"]
    from widgets.tutorial_panel import TutorialPanel
    panel = TutorialPanel()
    panel.set_tutorials_path(part_translated)
    expected = [LOCAL_TITLE if e is ENGLISH[0] else e["title"] for e in ENGLISH if e["folder"] in allowed]
    assert 0 < len(expected) < 17
    assert _titles(panel.tutorial_list) == expected


def test_the_tutorial_dialog_lists_the_same_merged_lessons(part_translated, monkeypatch):
    _app()
    _edition(monkeypatch, "development")
    from widgets.tutorial_dialog import TutorialDialog
    dialog = TutorialDialog(None, part_translated)
    titles = _titles(dialog.tutorial_list)
    assert len(titles) == 17 and titles[0] == LOCAL_TITLE


def test_a_complete_language_folder_is_listed_exactly_as_before(monkeypatch):
    """French has all 17 lessons: the merged list is French's own index, entry for entry."""
    _app()
    _edition(monkeypatch, "development")
    from core.language_manager import get_language_manager
    monkeypatch.setattr(get_language_manager(), "current_language", "fr")
    from widgets._tutorial_paths import ROOT_KEY, merged_tutorial_index
    french = json.loads((TUTORIALS / "fr" / "index.json").read_text(encoding="utf-8"))["tutorials"]
    merged = merged_tutorial_index(TUTORIALS)
    assert [{k: v for k, v in e.items() if k != ROOT_KEY} for e in merged] == french
    assert {e[ROOT_KEY] for e in merged} == {str(TUTORIALS / "fr")}
