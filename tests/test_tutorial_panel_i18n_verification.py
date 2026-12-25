"""Section L final verification (docs/I18N_CLEANUP_2026-08-06.md).

The registry's last open Section L checkbox calls for opening the Tutorial
panel in a running IDE with each localized language selected and confirming
every lesson appears and every page loads — a step this headless environment
can't perform by hand. This drives the real ``TutorialPanel`` widget through
the exact same code path a click-through would (``set_tutorials_path`` ->
``load_tutorial_list`` -> ``open_tutorial_by_data`` -> ``load_current_page``
for every page of every lesson), for every language that ships a
``Tutorials/<lang>/`` folder, and asserts the widget never falls into one of
its own error/placeholder branches ("Tutorial not found", "No content",
"Error loading page", "No tutorials available").
"""
import json
from pathlib import Path

import pytest

from conftest import skip_without_pyside6

pytestmark = skip_without_pyside6

TUTORIALS_ROOT = Path(__file__).resolve().parent.parent / "Tutorials"

# Section L's scope: the six additive lesson-9 languages plus pt (built from
# scratch). fr predates this registry but is included for free since it also
# ships a Tutorials/fr/ folder and costs nothing extra to verify. pl (all 14
# lessons, docs/POLISH_I18N_PLAN.md Phase 3) added the same way pt was.
LOCALIZED_LANGUAGES = ["de", "es", "fr", "it", "pl", "pt", "ru", "sl", "uk"]

_ERROR_MARKERS = (
    "Tutorial not found",
    "No content",
    "Error loading page",
    "No tutorials available",
    "No tutorials folder found",
)


def _make_app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.fixture
def language(request):
    """Force LanguageManager.get_current_language() to a fixed code, then restore.

    Also forces the edition to "development" (tutorial_folders=None, i.e. show
    all lessons) — the app's real DEFAULT_EDITION ("beginner") only surfaces
    lessons 1-4, and this verification is specifically about every lesson in
    every language, not the beginner-filtered subset.
    """
    from core.language_manager import get_language_manager
    from utils.config import Config

    manager = get_language_manager()
    original_lang = manager.current_language
    original_edition = Config.get("edition", None)

    manager.current_language = request.param
    Config.set("edition", "development")
    yield request.param
    manager.current_language = original_lang
    Config.set("edition", original_edition)


@pytest.mark.parametrize("language", LOCALIZED_LANGUAGES, indirect=True)
def test_localized_folder_is_selected(language):
    """localized_tutorials_path() resolves to Tutorials/<lang>, not the English root."""
    _make_app()
    from widgets.tutorial_panel import TutorialPanel

    panel = TutorialPanel()
    panel.set_tutorials_path(TUTORIALS_ROOT)

    assert panel.tutorials_path == TUTORIALS_ROOT / language


@pytest.mark.parametrize("language", LOCALIZED_LANGUAGES, indirect=True)
def test_tutorial_list_matches_index_json(language):
    """Every tutorial named in index.json appears in the loaded list widget."""
    _make_app()
    from widgets.tutorial_panel import TutorialPanel

    index_path = TUTORIALS_ROOT / language / "index.json"
    with open(index_path, "r", encoding="utf-8") as f:
        index_data = json.load(f)
    expected_titles = [t["title"] for t in index_data["tutorials"]]

    panel = TutorialPanel()
    panel.set_tutorials_path(TUTORIALS_ROOT)

    actual_titles = [panel.tutorial_list.item(i).text()
                      for i in range(panel.tutorial_list.count())]

    assert actual_titles == expected_titles
    for i in range(panel.tutorial_list.count()):
        item = panel.tutorial_list.item(i)
        data = item.data(__import__("PySide6.QtCore", fromlist=["Qt"]).Qt.UserRole)
        assert isinstance(data, dict) and "folder" in data


@pytest.mark.parametrize("language", LOCALIZED_LANGUAGES, indirect=True)
def test_every_lesson_every_page_loads(language):
    """Walk every lesson and every page via the widget's own open/navigate path."""
    _make_app()
    from widgets.tutorial_panel import TutorialPanel

    index_path = TUTORIALS_ROOT / language / "index.json"
    with open(index_path, "r", encoding="utf-8") as f:
        index_data = json.load(f)

    panel = TutorialPanel()
    panel.set_tutorials_path(TUTORIALS_ROOT)

    for tutorial in index_data["tutorials"]:
        panel.open_tutorial_by_data(tutorial)

        # open_tutorial_by_data must have switched to the content page, not
        # bailed into the list page (which it does on a hard failure).
        assert panel.stack.currentIndex() == 1
        assert len(panel.tutorial_pages) == len(tutorial["pages"]), (
            f"{language}/{tutorial['folder']}: expected "
            f"{len(tutorial['pages'])} pages, resolved {len(panel.tutorial_pages)}"
        )

        for page_index in range(len(panel.tutorial_pages)):
            panel.current_page_index = page_index
            panel.load_current_page()

            html = panel.content_browser.toHtml()
            plain = panel.content_browser.toPlainText()

            for marker in _ERROR_MARKERS:
                assert marker not in plain, (
                    f"{language}/{tutorial['folder']} page {page_index}: "
                    f"hit fallback branch {marker!r}"
                )
            # A real lesson page renders substantial prose, not a stub.
            assert len(plain.strip()) > 100, (
                f"{language}/{tutorial['folder']} page {page_index}: "
                f"suspiciously short rendered content ({len(plain.strip())} chars)"
            )
            assert html  # QTextBrowser always produces non-empty HTML once set


class TestTutorial10FileExchangeMultiplayer:
    """docs/MULTIPLAYER_FILE_EXCHANGE_PLAN.md's Track T, Phase 3: the new
    lesson (Tutorials/10_file_exchange_multiplayer + its fr/ mirror) walked
    the same way Section L verified every other lesson -- via the real
    widget, not by asserting on file existence alone. The parametrized
    tests above already re-verify the fr copy generically (it's just
    another entry in Tutorials/fr/index.json now); this class adds the
    ENGLISH root walk, which nothing above covers (LOCALIZED_LANGUAGES
    only ever opens a Tutorials/<lang>/ subfolder, never the root
    directly) and a direct pin on the new lesson's own shape.
    """

    def test_appears_in_both_language_indexes_with_matching_pages(self):
        for index_path in (TUTORIALS_ROOT / "index.json", TUTORIALS_ROOT / "fr" / "index.json"):
            with open(index_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            entries = [t for t in data["tutorials"] if t["folder"] == "10_file_exchange_multiplayer"]
            assert len(entries) == 1, f"{index_path}: expected exactly one entry"
            assert entries[0]["pages"] == [
                "01_introduction.html",
                "02_the_board.html",
                "03_host_and_join.html",
                "04_taking_turns.html",
                "05_winning_and_playing_again.html",
            ]
            assert entries[0]["thumbnail"] == "thumbnails/10_file_exchange_multiplayer.png"

    def test_thumbnail_file_exists(self):
        assert (TUTORIALS_ROOT / "thumbnails" / "10_file_exchange_multiplayer.png").exists()


class TestTutorial06MazeBonusPage:
    """docs/MAZE_2_5D_TUTORIAL_PLAN.md: Tutorial 6 gained a new optional 5th
    page (05_bonus_2_5d.html) plus a Part-A addition to page 2, EN+FR only.
    Same gap as TestTutorial10FileExchangeMultiplayer above -- the
    parametrized LOCALIZED_LANGUAGES tests never walk the English root
    directly, only Tutorials/<lang>/ subfolders -- so this class adds that
    walk and a direct pin on the new page count/shape.
    """

    def test_appears_in_both_language_indexes_with_five_pages(self):
        for index_path in (TUTORIALS_ROOT / "index.json", TUTORIALS_ROOT / "fr" / "index.json"):
            with open(index_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            entries = [t for t in data["tutorials"] if t["folder"] == "06_maze"]
            assert len(entries) == 1, f"{index_path}: expected exactly one entry"
            assert entries[0]["pages"] == [
                "01_introduction.html",
                "02_player_and_maze.html",
                "03_coins_and_exit.html",
                "04_game_controller.html",
                "05_bonus_2_5d.html",
            ]

    def test_new_directional_sprite_assets_exist(self):
        assets = TUTORIALS_ROOT / "06_maze" / "assets"
        for direction in ("up", "down", "left", "right"):
            assert (assets / f"spr_player_{direction}.png").is_file()

    def test_english_root_walks_every_page_without_error(self):
        """The ENGLISH root (Tutorials/, not Tutorials/<lang>/) -- nothing
        in the parametrized tests above ever opens it directly."""
        _make_app()
        from widgets.tutorial_panel import TutorialPanel
        from core.language_manager import get_language_manager
        from utils.config import Config

        manager = get_language_manager()
        original_lang, original_edition = manager.current_language, Config.get("edition", None)
        manager.current_language = "en"
        Config.set("edition", "development")
        try:
            with open(TUTORIALS_ROOT / "index.json", "r", encoding="utf-8") as f:
                index_data = json.load(f)
            maze = next(t for t in index_data["tutorials"] if t["folder"] == "06_maze")

            panel = TutorialPanel()
            panel.set_tutorials_path(TUTORIALS_ROOT)
            panel.open_tutorial_by_data(maze)

            assert panel.stack.currentIndex() == 1
            assert len(panel.tutorial_pages) == 5

            for page_index in range(5):
                panel.current_page_index = page_index
                panel.load_current_page()
                plain = panel.content_browser.toPlainText()
                for marker in _ERROR_MARKERS:
                    assert marker not in plain, f"en/06_maze page {page_index}: hit {marker!r}"
                assert len(plain.strip()) > 100, (
                    f"en/06_maze page {page_index}: suspiciously short ({len(plain.strip())} chars)")
        finally:
            manager.current_language = original_lang
            Config.set("edition", original_edition)

    def test_english_root_every_page_loads(self):
        """The English pages live directly under Tutorials/, not a
        Tutorials/<lang>/ subfolder -- forcing the language to one with no
        dedicated folder (matching test_ja_zh_fall_back_to_english_root_cleanly's
        own technique) is what makes the panel resolve tutorials_path to
        TUTORIALS_ROOT itself, so this walks the real English HTML files."""
        _make_app()
        from core.language_manager import get_language_manager
        from widgets.tutorial_panel import TutorialPanel

        manager = get_language_manager()
        original = manager.current_language
        try:
            manager.current_language = "en"
            panel = TutorialPanel()
            panel.set_tutorials_path(TUTORIALS_ROOT)
            assert panel.tutorials_path == TUTORIALS_ROOT

            with open(TUTORIALS_ROOT / "index.json", "r", encoding="utf-8") as f:
                index_data = json.load(f)
            tutorial = next(t for t in index_data["tutorials"]
                             if t["folder"] == "10_file_exchange_multiplayer")

            panel.open_tutorial_by_data(tutorial)
            assert panel.stack.currentIndex() == 1
            assert len(panel.tutorial_pages) == len(tutorial["pages"])

            for page_index in range(len(panel.tutorial_pages)):
                panel.current_page_index = page_index
                panel.load_current_page()
                plain = panel.content_browser.toPlainText()
                for marker in _ERROR_MARKERS:
                    assert marker not in plain, f"page {page_index}: hit fallback branch {marker!r}"
                assert len(plain.strip()) > 100, f"page {page_index}: suspiciously short content"
        finally:
            manager.current_language = original


class TestTutorial17MicrobitIntro:
    """New lesson: Tutorials/17_microbit_intro + its fr/ mirror (teaching the
    micro:bit extension's setup -- naming an object ``microbit...``, turning
    the extension on, and its first two events/actions). Same gap as the two
    classes above -- the parametrized LOCALIZED_LANGUAGES tests only ever
    open a ``Tutorials/<lang>/`` subfolder, never the English root directly.
    """

    def test_appears_in_both_language_indexes_with_matching_pages(self):
        for index_path in (TUTORIALS_ROOT / "index.json", TUTORIALS_ROOT / "fr" / "index.json"):
            with open(index_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            entries = [t for t in data["tutorials"] if t["folder"] == "17_microbit_intro"]
            assert len(entries) == 1, f"{index_path}: expected exactly one entry"
            assert entries[0]["pages"] == [
                "01_introduction.html",
                "02_create_the_board.html",
                "03_program_the_buttons.html",
                "04_test_and_next_steps.html",
            ]
            assert entries[0]["thumbnail"] == "thumbnails/17_microbit_intro.png"

    def test_thumbnail_file_exists(self):
        assert (TUTORIALS_ROOT / "thumbnails" / "17_microbit_intro.png").exists()

    def test_english_root_every_page_loads(self):
        """The English pages live directly under Tutorials/, not a
        Tutorials/<lang>/ subfolder -- nothing in the parametrized tests
        above ever opens the root directly."""
        _make_app()
        from core.language_manager import get_language_manager
        from widgets.tutorial_panel import TutorialPanel

        manager = get_language_manager()
        original = manager.current_language
        try:
            manager.current_language = "en"
            panel = TutorialPanel()
            panel.set_tutorials_path(TUTORIALS_ROOT)
            assert panel.tutorials_path == TUTORIALS_ROOT

            with open(TUTORIALS_ROOT / "index.json", "r", encoding="utf-8") as f:
                index_data = json.load(f)
            tutorial = next(t for t in index_data["tutorials"] if t["folder"] == "17_microbit_intro")

            panel.open_tutorial_by_data(tutorial)
            assert panel.stack.currentIndex() == 1
            assert len(panel.tutorial_pages) == 4

            for page_index in range(4):
                panel.current_page_index = page_index
                panel.load_current_page()
                plain = panel.content_browser.toPlainText()
                for marker in _ERROR_MARKERS:
                    assert marker not in plain, f"page {page_index}: hit fallback branch {marker!r}"
                assert len(plain.strip()) > 100, f"page {page_index}: suspiciously short content"
        finally:
            manager.current_language = original


@pytest.mark.parametrize("lang", ["ja", "zh"])
def test_ja_zh_list_every_lesson_and_open_every_page(lang, monkeypatch):
    """ja/zh are being translated lesson by lesson (docs/LESSONS_JA_ZH_PLAN.md): whether their
    Tutorials/<lang>/ folder holds some lessons or does not exist yet, the panel lists all of the
    English lessons (each from the language's folder when it has it) and every page of every
    lesson opens without falling into an error branch. (Until 2026-12-25 this asserted they had no
    folder and fell back to the English root as a whole.)"""
    _make_app()
    import config.editions as editions
    from core.language_manager import get_language_manager
    from widgets.tutorial_panel import TutorialPanel

    monkeypatch.setattr(editions, "get_current_edition", lambda: editions.EDITIONS["development"])
    monkeypatch.setattr(get_language_manager(), "current_language", lang)
    english = json.loads((TUTORIALS_ROOT / "index.json").read_text(encoding="utf-8"))["tutorials"]

    panel = TutorialPanel()
    panel.set_tutorials_path(TUTORIALS_ROOT)
    assert panel.tutorial_list.count() == len(english)
    from PySide6.QtCore import Qt
    for row, entry in enumerate(english):
        data = panel.tutorial_list.item(row).data(Qt.UserRole)
        assert data["folder"] == entry["folder"]
        panel.open_tutorial_by_data(data)
        assert panel.stack.currentIndex() == 1
        assert len(panel.tutorial_pages) == len(entry["pages"]), (lang, entry["folder"])
        for page_index in range(len(panel.tutorial_pages)):
            panel.current_page_index = page_index
            panel.load_current_page()
            plain = panel.content_browser.toPlainText()
            for marker in _ERROR_MARKERS:
                assert marker not in plain, (lang, entry["folder"], page_index, marker)
            assert len(plain.strip()) > 100, (lang, entry["folder"], page_index)
