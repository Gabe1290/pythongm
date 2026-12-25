"""Lessons 02, 06, 07 and 08 must not send students to toolbox categories the
editor no longer shows (the fine categories merged into Motion, Looks, Sensing,
Control and Variables)."""
from pathlib import Path
import re
import pytest

ROOT = Path(__file__).resolve().parent.parent / "Tutorials"
STALE = {
    "": "Movement|Instance|Room|Output|Game|Drawing|Score|Score/Lives/Health",
    "es": "Movement|Instance|Room|Output|Game|Drawing|Score|Score/Lives/Health",
    "pt": "Movement|Instance|Room|Output|Game|Drawing|Score|Score/Lives/Health",
    "fr": "Instance|Niveau|Sortie|Jeu|Score/Vies/Santé",
    "de": "Instanz|Raum|Ausgabe|Spiel|Zeichnen|Punkte|Punkte/Leben/Gesundheit",
    "pl": "Instancja|Poziom|Wyjście|Gra|Wynik/Życia/Zdrowie",
}


@pytest.mark.parametrize("lang", list(STALE))
def test_no_stale_drawer_names(lang):
    base = ROOT / lang if lang else ROOT
    pat = re.compile(r"<em>(%s)</em>" % STALE[lang])
    bad = []
    for f in sorted(base.glob("[0-9][0-9]_*/*.html")):
        for m in pat.finditer(f.read_text(encoding="utf-8")):
            bad.append((f.relative_to(ROOT).as_posix(), m.group(1)))
    assert not bad, bad


def test_set_sprite_is_in_looks_in_the_maze_lesson():
    s = (ROOT / "06_maze" / "02_player_and_maze.html").read_text(encoding="utf-8")
    assert re.search(r"Set Sprite</strong> \(from the\s*<em>Looks</em> category\)", s)


# ---- every language, Tutorials/ and the web lessons (2026-12-25) ----
# The real drawers are the toolbox groups (config/blockly_config.TOOLBOX_CATEGORY_GROUPS) as
# blockly_i18n.js's CATEGORY_MESSAGES names them, plus an extension's own category (3D View,
# micro:bit...) under its config/ui_names name. A merged fine category (Movement, Drawing, Score...)
# is no drawer. The Lunar Lander lesson still sent French and Polish students to "Score"/"Dessin" and
# "Wynik"/"Rysowanie" -- the per-language lists above did not know those words.
import sys

sys.path.insert(0, str(ROOT.parent))
from config.blockly_config import TOOLBOX_CATEGORY_GROUPS  # noqa: E402
from config.ui_names import language_table  # noqa: E402

WEB = ROOT.parent / "web" / "lessons"
MERGED = [c for g, cs in TOOLBOX_CATEGORY_GROUPS.items() for c in cs if c != g]
_JS = (ROOT.parent / "editors" / "object_editor" / "blockly" / "blockly_i18n.js").read_text(encoding="utf-8")
_BLOCK = _JS[_JS.index("const CATEGORY_MESSAGES = {"):]
_BLOCK = _BLOCK[:_BLOCK.index("\n};")]
DRAWERS = {lang: set(re.findall(r"'[^']+': '([^']+)'", body))
           for lang, body in re.findall(r"'(\w+)': \{(.*?)\}", _BLOCK, re.S)}
DRAWERS["en"] = set(TOOLBOX_CATEGORY_GROUPS)


def _lessons():
    for f in sorted(ROOT.rglob("*.html")):
        parts = f.relative_to(ROOT).parts
        yield (parts[0] if len(parts) == 3 else "en"), f
    for f in sorted(WEB.rglob("*.html")):
        yield f.relative_to(WEB).parts[0], f


def _names(lang):
    table = language_table(lang).get("core.category", {}) if lang != "en" else {}
    merged = {table.get(c, c) for c in MERGED}
    real = DRAWERS.get(lang, set()) | DRAWERS["en"]
    extension = {table.get(c, c) for c in table if c not in MERGED and c not in TOOLBOX_CATEGORY_GROUPS}
    extension |= {"3D View", "micro:bit"}
    return merged - real, real | extension


FROM = (r"from|from the|depuis|dans|aus|de|da|z kategorii|из категории|iz kategorije|з категорії")
CATEGORY = (r"the|la catégorie|der Kategorie|la categoría|la categoria|a categoria|kategorii|категории|"
            r"kategorije|категорії")


def test_every_lesson_names_only_real_drawers():
    bad = []
    for lang, f in _lessons():
        stale, real = _names(lang)
        s = f.read_text(encoding="utf-8")
        where = f.relative_to(ROOT.parent).as_posix()
        for m in re.finditer(r"<em>([^<]+)</em>", s):
            if " ".join(m.group(1).split()) in stale:
                bad.append((where, m.group(1)))
        for m in re.finditer(r"\((?:%s)\s*<em>([^<]+)</em>\s*\)" % FROM, s):
            if " ".join(m.group(1).split()) not in real:
                bad.append((where, m.group(1)))
        for m in re.finditer(r"(?:%s)\s+<em>([^<]+)</em>\s+(?:category|drawer)\b" % CATEGORY, s):
            if " ".join(m.group(1).split()) not in real:
                bad.append((where, m.group(1)))
    assert not bad, bad


def test_the_guard_knows_the_real_drawer_names():
    """So the check above cannot pass by knowing no drawer at all."""
    for lang in ("en", "fr", "de", "es", "it", "pl", "pt", "ru", "sl", "uk"):
        stale, real = _names(lang)
        assert len(real) >= 8 and len(stale) >= 8, lang
    assert {"Apparence", "Variables"} <= _names("fr")[1] and "Dessin" in _names("fr")[0]
    assert "Wygląd" in _names("pl")[1] and "Rysowanie" in _names("pl")[0]
