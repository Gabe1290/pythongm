"""C4-C6 of docs/WIKI_TRANSLATION_CATCHUP_PLAN.md: the Junior pages in the other wiki languages.

scripts/build_junior_wiki.py builds a page for every MORE language that has a translated source
(docs/junior/<kind>.<lang>.md, docs/junior/lessons/<lesson>/<kind>.<lang>.md). For each one:

- same shape as English (parts, check boxes, tip and done boxes, table rows, screenshots, notes block);
- the wiki page is what the generator writes from it;
- every interface word the English page quotes is quoted as the IDE shows it in that language:
  Blockly blocks from blockly_i18n.js, menus and dialogs from the shipped .ts files.
"""
import glob
import importlib.util
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
JUNIOR = ROOT / "docs" / "junior"
spec = importlib.util.spec_from_file_location("build_junior_wiki_c4", ROOT / "scripts" / "build_junior_wiki.py")
bjw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bjw)

SETS = [(JUNIOR, bjw.PAGES, None)] + [(JUNIOR / "lessons" / n, l["pages"], l["extra"]) for n, l in bjw.LESSONS.items()]
SOURCES = [(d, kind, page, extra, lang) for d, pages, extra in SETS for kind, page in pages.items()
           for lang in bjw.MORE if (d / f"{kind}.{lang}.md").is_file()]
# French was written by hand before these checks existed; it gets the interface check too.
QUOTED = SOURCES + [(d, kind, page, extra, "fr") for d, pages, extra in SETS for kind, page in pages.items()]
IMG = re.compile(r'!\[[^\]]*\]\(([^)\s]+)(?:\s+"[^"]*")?\)')
I18N = (ROOT / "editors" / "object_editor" / "blockly" / "blockly_i18n.js").read_text(encoding="utf-8")


def _ids(s):
    return f"{s[2]}-{s[4]}"


def _read(p):
    return Path(p).read_text(encoding="utf-8")


def _block(lang, key):
    i = I18N.index("const BLOCK_MESSAGES = {")
    body = I18N[i:I18N.index("\n};", i)]
    section = re.search(r"\n    ['\"]?" + lang + r"['\"]?: \{(.*?)\n    \}", body, re.S).group(1)
    m = re.search(r"['\"]" + re.escape(key) + r"['\"]\s*:\s*(['\"])(.*?)(?<!\\)\1", section)
    return m.group(2).rstrip(" :")


def _block_text(lang, english):
    """A hand-written block's text (BLOCK_TEXT_MESSAGES, keyed by its English text)."""
    i = I18N.index("const BLOCK_TEXT_MESSAGES = {")
    body = I18N[i:I18N.index("\n};", i)]
    section = re.search(r"\n    ['\"]?" + lang + r"['\"]?: \{(.*?)\n    \}", body, re.S).group(1)
    return re.search(r"\"" + re.escape(english) + r"\"\s*:\s*(['\"])(.*?)\1", section).group(2)


def _action_block(lang, action):
    """A generated action block's label (the same table the Blockly editor is built from)."""
    from config.blockly_action_defs import build_action_defs
    return {d["name"]: d["display_name"] for d in build_action_defs(lang)}[action]


def _blockly_msg(lang, key):
    """Blockly's own text (the context menu): the IDE's override table first, then Blockly's catalogue."""
    i = I18N.index("const BLOCKLY_MSG_TRANSLATIONS")
    body = I18N[i:I18N.index("\n};", i)]
    section = re.search(r"\n    ['\"]?" + lang + r"['\"]?: \{(.*?)\n    \}", body, re.S)
    m = section and re.search(r"['\"]" + key + r"['\"]\s*:\s*(['\"])(.*?)\1", section.group(1))
    if m:
        return m.group(2)
    lib = (ROOT / "editors" / "object_editor" / "blockly" / "lib" / "msg" / f"{lang}.js").read_text(encoding="utf-8")
    return re.search(key + r'"\] = "(.*?)"', lib).group(1)


def _ts(lang):
    out = {}
    for f in sorted(glob.glob(str(ROOT / "translations" / f"pygm2_{lang}*.ts"))):
        for m in ET.parse(f).getroot().iter("message"):
            t = m.find("translation")
            if t is not None and t.text and t.get("type") != "vanished":
                out.setdefault(m.findtext("source"), t.text)
    return out


def _menu(ts, *sources):
    """A menu path as the pages write it: no "&" mnemonics, no "..." (a page may add them at the end)."""
    return " > ".join(ts[s].replace("&", "").rstrip(".…") for s in sources)


BLOCKS = {  # English text the pages quote -> BLOCK_MESSAGES key
    "Keyboard: No key": "event_keyboard_nokey", "Stop movement": "move_stop",
    "Set horizontal speed": "move_set_hspeed_prefix", "Set vertical speed to": "move_set_vspeed_prefix",
    "When colliding with": "event_collision_prefix", "Show message": "output_message_prefix",
    "Restart room": "room_restart", "When drawing": "event_draw", "Add to score": "score_add_prefix",
    "Add to lives": "lives_add_prefix", "Destroy this instance": "instance_destroy",
    "Destroy other instance": "instance_destroy_other", "Destroy all instances of": "instance_destroy_object",
    "Other event:": "event_other_prefix", "Left Arrow": "key_left", "Right Arrow": "key_right",
    "Up Arrow": "key_up", "Down Arrow": "key_down",
}
MENUS = {  # English text the pages quote -> the .ts sources of each menu level
    "Assets > Create Sprite": ("&Assets", "Create S&prite..."),
    "Assets > Create Object": ("&Assets", "Create &Object..."),
    "Assets > Create Room": ("&Assets", "Create &Room..."),
    "File > Export as HTML5": ("&File", "Export as HTML5..."),
    "Tools > Restore Deleted Assets": ("&Tools", "&Restore Deleted Assets..."),
    "File > Open Project": ("&File", "&Open Project..."),
    "Build > Export Game": ("&Build", "&Export Game..."),
    "Tools > Preferences > General > IDE Edition": ("&Tools", "&Preferences...", "General", "IDE Edition"),
}
WORDS = {"New Project": "New Project", "Test Game": "Test Game", "Name Already Used": "Name Already Used"}


def _expected(lang, english):
    """{English quote: what the translated page must contain} for the quotes the English page uses."""
    ts = _ts(lang)
    out = {}
    for en, key in BLOCKS.items():
        if en in english:
            out[en] = _block(lang, key)
    for en, sources in MENUS.items():
        if en in english:
            out[en] = _menu(ts, *sources)
    for en, source in WORDS.items():
        if en in english:
            out[en] = ts[source]
    for en, key in {"**If**": "test_expression_if", "**then**": "test_expression_then",
                    "**else**": "test_expression_else"}.items():
        if en in english:
            out[en.strip("*")] = _block(lang, key)
    if "No More Lives" in english:
        out["No More Lives"] = _block(lang, "event_other_opt_no_more_lives")
    if "count of object" in english:
        out["count of object"] = _block_text(lang, "count of object")
    for en, action in {"Jump to Start Position": "jump_to_start", "Restart Game": "restart_game"}.items():
        if en in english:
            out[en] = _action_block(lang, action)
    if "**Duplicate**" in english:
        out["Duplicate"] = _blockly_msg(lang, "DUPLICATE_BLOCK")
    if re.search(r"\*\*Solid\*\*", english):
        out["Solid"] = ts["Solid"]
    return out


def _shape(md):
    return {
        "parts": len(re.findall(r"^## ", md, re.M)),
        "boxes": len(re.findall(r"^\s*- \[ \]", md, re.M)),
        "callouts": re.findall(r"^> (TIP|DONE|INFO)", md, re.M),
        "rows": len(re.findall(r"^\|", md, re.M)),
        "images": [Path(p).name for p in IMG.findall(md)],
        "notes": re.findall(r"\[\[notes:\d+\]\]", md),
    }


def test_the_generator_builds_every_language_that_has_a_source():
    assert set(bjw.MORE) == {"de", "it", "es", "pt", "ru", "uk", "sl"}
    assert SOURCES, "no translated Junior source yet"


@pytest.mark.parametrize("src", SOURCES, ids=_ids)
def test_same_shape_as_english(src):
    d, kind, page, extra, lang = src
    en, md = _read(d / f"{kind}.en.md"), _read(d / f"{kind}.{lang}.md")
    assert _shape(md) == _shape(en)
    for path in IMG.findall(md):
        assert path.startswith("images/en/") and (JUNIOR / path).is_file(), path


@pytest.mark.parametrize("src", QUOTED, ids=_ids)
def test_the_interface_is_quoted_as_the_ide_shows_it(src):
    d, kind, page, extra, lang = src
    en, md = _read(d / f"{kind}.en.md"), _read(d / f"{kind}.{lang}.md")
    expected = _expected(lang, en)
    flat = re.sub(r"\s+", " ", md)  # a quoted block name may wrap onto the next line
    missing = {e: t for e, t in expected.items() if t not in flat}
    assert not missing, missing


def test_the_expected_words_are_read_from_real_tables():
    exp = _expected("de", _read(JUNIOR / "student.en.md"))
    assert exp["Keyboard: No key"] == "Tastatur: Keine Taste"
    assert exp["Assets > Create Sprite"] == "Ressourcen > Sprite erstellen"
    assert len(exp) >= 10
    assert _blockly_msg("de", "DUPLICATE_BLOCK") == "Kopieren"
    assert _block_text("de", "count of object") == "Anzahl der Objekte"
    assert _action_block("ru", "restart_game") == "Перезапустить игру"
    assert _blockly_msg("ru", "DUPLICATE_BLOCK") == "Дублировать"


@pytest.mark.parametrize("src", SOURCES, ids=_ids)
def test_the_wiki_page_is_current(src):
    d, kind, page, extra, lang = src
    wiki = bjw.WIKI / f"{page}_{lang}.md"
    assert _read(wiki) == bjw.page_text(d / f"{kind}.{lang}.md", page, kind, lang, extra), \
        f"{wiki.name} is stale; run scripts/build_junior_wiki.py"
    for target in re.findall(r"\]\(([^)#\s]+)\)", _read(wiki)):
        if target.startswith(("downloads/", "images/")):
            assert (bjw.WIKI / target).is_file(), target
        elif not target.startswith("http"):
            assert (bjw.WIKI / f"{target}.md").is_file(), target


@pytest.mark.parametrize("src", SOURCES, ids=_ids)
def test_no_mojibake(src):
    d, kind, page, extra, lang = src
    md = _read(d / f"{kind}.{lang}.md")
    for bad in ("Ã", "â€", "\ufffd"):
        assert bad not in md, bad


@pytest.mark.parametrize("src", SOURCES, ids=_ids)
def test_the_home_page_links_it(src):
    d, kind, page, extra, lang = src
    assert f"]({page}_{lang})" in _read(bjw.WIKI / f"Home_{lang}.md")
