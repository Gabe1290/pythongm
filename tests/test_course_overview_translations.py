"""C3 of docs/WIKI_TRANSLATION_CATCHUP_PLAN.md: the Maze 3 course pages in the seven other wiki languages.

The lessons exist in English and French only; a course overview can exist in more languages
(scripts/build_teacher_wiki.py OVERVIEW_ONLY). Here:

- every OVERVIEW_ONLY language has an overview for both Maze 3 courses, of the same shape as English;
- each one names the interface as the IDE shows it in that language: the sample title, the Welcome-tab
  button, the File menu path, the Depth field, and (Blockly course) every block by the label the Blockly
  page shows -- read from the same tables the IDE builds the page from;
- the wiki page is what the generator writes from it, links the English lessons and says so,
  and the language's Home links both courses.
"""
import importlib.util
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
COURSES = ROOT / "docs" / "handouts" / "courses"
sys.path.insert(0, str(ROOT / "scripts"))

spec = importlib.util.spec_from_file_location("btw_c3", ROOT / "scripts" / "build_teacher_wiki.py")
btw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(btw)
import handout_dirs as hd  # noqa: E402

LANGS = ("de", "it", "es", "pt", "ru", "uk", "sl")
NAMES = ("maze_3", "maze_3_blockly")


def _read(p):
    return Path(p).read_text(encoding="utf-8")


def _ts(lang, source):
    """A source string's translation in the shipped .ts files of `lang` (any context)."""
    for f in sorted((ROOT / "translations").glob(f"pygm2_{lang}*.ts")):
        for m in ET.parse(f).getroot().iter("message"):
            t = m.find("translation")
            if m.findtext("source") == source and t is not None and t.text and t.get("type") != "vanished":
                return t.text
    return None


def _js_section(const, lang):
    src = _read(ROOT / "editors" / "object_editor" / "blockly" / "blockly_i18n.js")
    i = src.index(f"const {const} = {{")
    body = src[i:src.index("\n};", i)]
    m = re.search(r"\n    ['\"]?" + lang + r"['\"]?: \{(.*?)\n    \}", body, re.S)
    return m.group(1)


def _js_get(section, key):
    m = re.search(r"['\"]" + re.escape(key) + r"['\"]\s*:\s*(['\"])(.*?)(?<!\\)\1", section)
    return m.group(2) if m else None


def _blockly_msg(lang, key):
    text = _read(ROOT / "editors" / "object_editor" / "blockly" / "lib" / "msg" / f"{lang}.js")
    return re.search(r'"' + key + r'"\] = "([^"]*)"', text).group(1)


def _block_labels(lang):
    """English block name used in the overview -> the Blockly page's label in `lang`."""
    from config.blockly_action_defs import build_action_defs
    from config.blockly_generated_block_i18n import get_translated_param_label
    defs = {d["name"]: d["display_name"] for d in build_action_defs(lang)}
    bm, bt = _js_section("BLOCK_MESSAGES", lang), _js_section("BLOCK_TEXT_MESSAGES", lang)
    return {
        "When created": _js_get(bm, "event_create"), "Every step": _js_get(bm, "event_step"),
        "When destroyed": _js_get(bm, "event_destroy"), "When colliding with": _js_get(bm, "event_collision_prefix"),
        "Animation End": _js_get(bm, "event_other_opt_animation_end"),
        "Start Block": defs["start_block"], "End Block": defs["end_block"],
        "Change Instance": defs["change_instance"], "Test Grid Alignment": defs["test_alignment"],
        "Perform Events": get_translated_param_label("Perform Events", lang),
        "Applies to:": _js_get(bt, "Applies to") + ":", "Self": _js_get(bt, "Self"), "Object": _js_get(bt, "Object"),
        "Delete Block": _blockly_msg(lang, "DELETE_BLOCK"),
    }


def _bold(text):
    return set(re.findall(r"\*\*([^*]+)\*\*", text))


def _shape(md):
    return [ln.split()[0] if ln.strip() else "" for ln in md.splitlines()
            if ln.startswith(("#", "|", "-", "1.", "2.", "3.", "4."))]


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("lang", LANGS)
def test_overview_exists_with_the_english_shape(name, lang):
    en, page = _read(COURSES / name / "overview.en.md"), _read(COURSES / name / f"overview.{lang}.md")
    assert _shape(page) == _shape(en)
    assert lang in btw.OVERVIEW_ONLY and lang in btw.course_langs(str(COURSES / name))


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("lang", LANGS)
def test_overview_names_the_ide_as_it_shows_in_that_language(name, lang):
    page = _read(COURSES / name / f"overview.{lang}.md")
    bold = _bold(page)
    for source in ("Maze — Level 3", "Try a sample game"):
        assert _ts(lang, source) in bold, (source, _ts(lang, source))
    file_menu = _ts(lang, "&File").replace("&", "")
    assert f"{file_menu} > {_ts(lang, 'Save Project As...')}" in bold
    assert _ts(lang, "Depth:").rstrip(":") in bold
    assert _ts(lang, "Parent:").rstrip(":") in page


def test_the_blockly_labels_are_read_from_real_tables():
    de = _block_labels("de")
    assert de["When created"] == "Wenn erstellt" and de["Start Block"] == "Block beginnen"
    assert de["Delete Block"] == "Baustein löschen"
    assert all(de.values())


@pytest.mark.parametrize("lang", LANGS)
def test_the_blockly_overview_names_every_block_as_the_page_shows_it(lang):
    en_bold = _bold(_read(COURSES / "maze_3_blockly" / "overview.en.md"))
    bold = _bold(_read(COURSES / "maze_3_blockly" / f"overview.{lang}.md"))
    labels = _block_labels(lang)
    used = [b for b in labels if b in en_bold]
    assert len(used) >= 13, used                       # the overview really talks about these blocks
    missing = {b: labels[b] for b in used if labels[b] not in bold}
    assert not missing, missing


@pytest.mark.parametrize("lang", LANGS)
def test_the_level_by_level_overview_names_test_grid_alignment(lang):
    from config.blockly_action_defs import build_action_defs
    from core.ui_names import action_label
    from events.action_types import ACTION_TYPES
    assert action_label(ACTION_TYPES["test_alignment"], lang=lang) in _bold(
        _read(COURSES / "maze_3" / f"overview.{lang}.md"))
    assert build_action_defs                           # same label in both editors
    assert action_label(ACTION_TYPES["test_alignment"], lang=lang) == _block_labels(lang)["Test Grid Alignment"]


def _en_catalogue(name):
    catalogue = {}
    path = COURSES / name
    for lid, d in hd.course_lesson_dirs(name, str(path)):
        for kind in btw.KINDS:
            src = Path(d) / f"{kind}.en.md"
            if src.is_file():
                catalogue.setdefault(lid, {}).setdefault("en", {})[kind] = (
                    btw.stem(kind, lid, "en"), btw.title_of(_read(src)))
    return catalogue


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("lang", LANGS)
def test_the_wiki_page_is_current_and_links_the_english_lessons(name, lang):
    page = WIKI / f"{btw.course_stem(name, lang)}.md"
    assert page.name == f"Course-{name.replace('_', '-')}_{lang}.md"
    text = _read(page)
    assert text == btw.course_page_text(lang, name, str(COURSES / name), _en_catalogue(name)), \
        f"{page.name} is stale; run scripts/build_teacher_wiki.py"
    words = btw.OVERVIEW_ONLY[lang]
    assert f"[{words['home'][1]}]({words['home'][0]})" in text and words["english"] in text
    assert words["note"] in text
    links = re.findall(r"\]\(([^)#\s]+)\)", text)
    for target in links:
        if not target.startswith(("http", "downloads/")):
            assert (WIKI / f"{target}.md").is_file(), target
    assert sum(t.startswith("Student-Handout-") and not t.endswith("_fr") for t in links) == 7


@pytest.mark.parametrize("lang", LANGS)
def test_home_links_both_courses(lang):
    home = _read(WIKI / f"Home_{lang}.md")
    for name in NAMES:
        assert f"]({btw.course_stem(name, lang)})" in home


def test_english_and_french_course_pages_are_unchanged_by_the_extra_languages():
    for name in NAMES:
        for lang in ("en", "fr"):
            assert btw.course_stem(name, lang) == f"Course-{name.replace('_', '-')}{'' if lang == 'en' else '_fr'}"
            assert "OVERVIEW_ONLY" not in btw.course_page_text(lang, name, str(COURSES / name), {})
