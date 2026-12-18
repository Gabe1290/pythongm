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
