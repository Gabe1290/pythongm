"""Lessons rewritten for the web editor (docs/WEB_LESSONS_PLAN.md): web/lessons/<lang>/.

Structure, EN/FR parity with each other and with the desktop lesson's pages, the interface words and
toolbox drawers each page names (checked against the editor itself, so a renamed button fails here),
French accents, and the generated panel data marking these lessons as written for the web.
"""
import json
import re
import sys
from html import unescape
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "web" / "lessons"
WEB = ROOT / "web"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
from tools.gen_web_data import WEB_LESSONS  # noqa: E402
from test_teacher_resources import _accent_stripped  # noqa: E402

LANGS = sorted(d.name for d in LESSONS.iterdir() if (d / "index.json").is_file())


def _index(lang):
    return {t["folder"]: t for t in json.loads((LESSONS / lang / "index.json").read_text(encoding="utf-8"))["tutorials"]}


def _desktop_index(lang):
    path = ROOT / "Tutorials" / ("index.json" if lang == "en" else f"{lang}/index.json")
    return {t["folder"]: t for t in json.loads(path.read_text(encoding="utf-8"))["tutorials"]}


def _pages(lang):
    for folder, entry in _index(lang).items():
        for page in entry["pages"]:
            yield folder, page, (LESSONS / lang / folder / page).read_text(encoding="utf-8")


def _catalogue(lang):
    """Every string value of web/src/i18n/<lang>.js."""
    src = (WEB / "src" / "i18n" / f"{lang}.js").read_text(encoding="utf-8")
    values = [v.replace("\\'", "'") for v in re.findall(r":\s*'((?:[^'\\]|\\.)*)'", src)]
    values += [v.replace('\\"', '"') for v in re.findall(r':\s*"((?:[^"\\]|\\.)*)"', src)]
    return set(values)


def _drawers(lang):
    """The toolbox drawer names the block editor shows in this language."""
    workspace = (WEB / "data" / "blockly" / "blockly_workspace.html").read_text(encoding="utf-8")
    colours = re.search(r"TOOLBOX_GROUP_COLORS = \{(.*?)\}", workspace, re.S).group(1)
    english = re.findall(r"'([^']+)':", colours)
    if lang == "en":
        return set(english)
    i18n = (WEB / "data" / "blockly" / "blockly_i18n.js").read_text(encoding="utf-8")
    table = re.search(r"const CATEGORY_MESSAGES = \{(.*?)\n\};", i18n, re.S).group(1)
    block = re.search(rf"'{lang}': \{{(.*?)\}}", table, re.S).group(1)
    return set(dict(re.findall(r"'([^']+)': '([^']+)'", block)).values())


def _marked(html, cls):
    return [re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", m))).strip()
            for m in re.findall(rf'<span class="{cls}">(.*?)</span>', html, re.S)]


def test_there_are_english_and_french_lessons():
    assert {"en", "fr"} <= set(LANGS)


@pytest.mark.parametrize("lang", LANGS)
def test_each_lesson_is_complete_and_matches_the_desktop_pages(lang):
    index, desktop = _index(lang), _desktop_index(lang)
    assert set(index) <= set(WEB_LESSONS)
    for folder, entry in index.items():
        assert entry["pages"] == desktop[folder]["pages"], folder       # same lesson, same pages (D2)
        assert entry["title"] == desktop[folder]["title"], folder       # the panel's list reads the same
        assert sorted(p.name for p in (LESSONS / lang / folder).glob("*.html")) == sorted(entry["pages"])


def test_english_and_french_cover_the_same_lessons():
    assert list(_index("en")) == list(_index("fr"))


@pytest.mark.parametrize("lang", LANGS)
def test_pages_are_plain_html_whose_pictures_exist(lang):
    for folder, page, html in _pages(lang):
        assert f'<html lang="{lang}">' in html, (folder, page)
        assert "<script" not in html.lower(), (folder, page)
        for ref in re.findall(r'(?:src|href)="([^"]*)"', html):
            assert (WEB / "data" / "tutorials" / ref).is_file(), (folder, page, ref)


@pytest.mark.parametrize("lang", LANGS)
def test_every_interface_word_is_the_editors_own(lang):
    words, drawers = _catalogue(lang), _drawers(lang)
    for folder, page, html in _pages(lang):
        for word in _marked(html, "ui"):
            assert word in words, f"{lang}/{folder}/{page}: no button or label reads {word!r}"
        for word in _marked(html, "cat"):
            assert word in drawers, f"{lang}/{folder}/{page}: no toolbox drawer is called {word!r}"


def test_the_word_checks_catch_a_wrong_word():
    assert "Save as .zip" in _catalogue("en") and "Save as zip" not in _catalogue("en")
    assert "Détection" in _drawers("fr") and "Instance" not in _drawers("fr")
    assert "Sensing" in _drawers("en") and "Score/Lives/Health" not in _drawers("en")


def test_desktop_words_do_not_slip_in():
    """The point of these pages: no menus, F5, right-clicks or drawing from the desktop app."""
    desktop = re.compile(r"\bF5\b|Ctrl\+|right-click|clic droit|Sprite Editor|éditeur de sprite|"
                         r"File &gt;|Fichier &gt;|Build &gt;|Asset Tree|arborescence|Blockly tab|onglet Blockly", re.I)
    for lang in LANGS:
        for folder, page, html in _pages(lang):
            assert not desktop.search(html), f"{lang}/{folder}/{page}: {desktop.search(html).group(0)}"


def test_french_keeps_its_accents():
    for folder, page, html in _pages("fr"):
        text = re.sub(r"<code>.*?</code>", "", re.sub(r"(?s)<style>.*?</style>", "", html))
        assert not _accent_stripped(text), (folder, page, _accent_stripped(text))


def test_the_panel_data_marks_web_lessons():
    index = json.loads((WEB / "data" / "tutorials" / "index.json").read_text(encoding="utf-8"))
    for lang, lessons in index["languages"].items():
        web = set(_index(lang)) if lang in LANGS else set()
        for lesson in lessons:
            assert lesson.get("web", False) == (lesson["folder"] in web), (lang, lesson["folder"])
    # a language without web lessons keeps the desktop text
    assert not any(lesson.get("web") for lesson in index["languages"]["de"])
