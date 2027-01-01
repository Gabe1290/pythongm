"""Docs for the desktop's Web style (docs/DESKTOP_WEB_STYLE_PLAN.md U5).

Tutorial 1's interface page says, in every lesson language, that in Web style the menus are under
☰, naming the layout as that language's Preferences dialog does; the wiki's Web Editor page has
the section and its picture in every wiki language; the CHANGELOG mentions it.
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LESSON_LANGS = ["en", "fr", "de", "es", "it", "ja", "pl", "pt", "ru", "sl", "uk", "zh"]


def _interface_page(lang):
    base = ROOT / "Tutorials"
    folder = base if lang == "en" else base / lang
    return (folder / "01_getting_started" / "02_interface.html").read_text(encoding="utf-8")


def _web_style_name(lang):
    if lang == "en":
        return "Web style"
    for ts in sorted((ROOT / "translations").glob(f"pygm2_{lang}*.ts")):
        text = ts.read_text(encoding="utf-8")
        m = re.search(r"<source>Web style</source>\s*<translation>([^<]+)</translation>", text)
        if m:
            return m.group(1)
    raise AssertionError(f"no translation of 'Web style' for {lang}")


@pytest.mark.parametrize("lang", LESSON_LANGS)
def test_tutorial_1_says_where_the_menus_are_in_web_style(lang):
    page = _interface_page(lang)
    notes = re.findall(r'<div class="info" id="web-style-menus">(.*?)</div>', page, re.S)
    assert len(notes) == 1, lang
    note = notes[0]
    assert "☰" in note and _web_style_name(lang) in note, (lang, note)
    # placed in the Key Menus section, before the F5 tip
    assert page.index('id="web-style-menus"') < page.index("F5")


@pytest.mark.parametrize("lang", ["en", "fr", "de", "es", "it", "pt", "ru", "sl", "uk"])
def test_the_wiki_shows_web_style(lang):
    page = (ROOT / "wiki" / ("Web-Editor.md" if lang == "en" else f"Web-Editor_{lang}.md")).read_text(encoding="utf-8")
    assert "](images/desktop-web-style.png)" in page
    assert (ROOT / "wiki" / "images" / "desktop-web-style.png").is_file()
    if lang != "en":
        assert _web_style_name(lang) in page, lang


def test_the_changelog_mentions_it():
    # The entry lives under [Unreleased] until a release, then under that release.
    sections = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").split("\n## [")[1:]
    assert any("Web style" in s and "DESKTOP_WEB_STYLE_PLAN" in s for s in sections)
