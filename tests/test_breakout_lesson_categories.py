"""The Breakout lessons must name the toolbox drawers the editor really has
(Variables, Looks, Sensing, Control, Motion), not the old fine categories
(Score/Lives/Health, Output, Instance, Game, Movement)."""
from pathlib import Path
import re
import pytest

ROOT = Path(__file__).resolve().parent.parent / "Tutorials"
STALE = {
    "": ["Movement", "Instance", "Score/Lives/Health", "Output", "Game"],
    "fr": ["Instance", "Score/Vies/Santé", "Sortie", "Jeu"],
    "de": ["Instanz", "Punkte/Leben/Gesundheit", "Ausgabe", "Spiel"],
    "es": ["Movement", "Instance", "Score/Lives/Health", "Output", "Game"],
    "pl": ["Instancja", "Wynik/Życia/Zdrowie", "Wyjście", "Gra"],
    "pt": ["Movement", "Instance", "Score/Lives/Health", "Output", "Game"],
}
FILES = ["03_paddle_and_ball.html", "05_first_bricks.html", "07_game_controller.html"]


@pytest.mark.parametrize("lang", list(STALE))
@pytest.mark.parametrize("name", FILES)
def test_no_stale_category_names(lang, name):
    s = (ROOT / lang / "04_breakout" / name).read_text(encoding="utf-8")
    named = set(re.findall(r"<em>([^<]+)</em>", s))
    assert not named & set(STALE[lang])


def test_end_game_and_highscore_drawers_english():
    s = (ROOT / "04_breakout" / "07_game_controller.html").read_text(encoding="utf-8")
    assert re.search(r"Show High-Score Table</strong> \(from <em>Variables</em>\)", s)
    assert re.search(r"End Game</strong> \(from <em>Control</em>\)", s)
