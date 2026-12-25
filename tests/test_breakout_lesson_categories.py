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


# ---- it / ru / sl / uk: the seven-page Blockly lesson, real drawer names ----
import json

NEW = {
    "it": dict(drawers=["Movimento", "Sensori", "Variabili", "Controllo", "Aspetto"], wc="Quando collisione con"),
    "ru": dict(drawers=["Движение", "Сенсоры", "Переменные", "Управление", "Внешний вид"], wc="При столкновении с"),
    "sl": dict(drawers=["Gibanje", "Zaznavanje", "Spremenljivke", "Krmiljenje", "Videz"], wc="Ob trku z"),
    "uk": dict(drawers=["Рух", "Сенсори", "Змінні", "Керування", "Вигляд"], wc="Коли зіткнення з"),
    "ja": dict(drawers=["動き", "調べる", "変数", "制御", "見た目"], wc="衝突したとき:"),
    "zh": dict(drawers=["运动", "侦测", "变量", "控制", "外观"], wc="当碰到"),
}
PAGES = ["01_introduction.html", "02_sprites_basic.html", "03_paddle_and_ball.html", "04_first_room.html",
         "05_first_bricks.html", "06_more_bricks.html", "07_game_controller.html"]


@pytest.mark.parametrize("lang", list(NEW))
def test_translated_breakout_has_the_seven_blockly_pages(lang):
    assert sorted(p.name for p in (ROOT / lang / "04_breakout").glob("*.html")) == PAGES
    idx = json.loads((ROOT / lang / "index.json").read_text(encoding="utf-8"))
    entry = next(t for t in idx["tutorials"] if t["folder"] == "04_breakout")
    assert entry["pages"] == PAGES


@pytest.mark.parametrize("lang", list(NEW))
def test_translated_breakout_names_the_real_drawers_and_blocks(lang):
    text = "".join((ROOT / lang / "04_breakout" / p).read_text(encoding="utf-8") for p in PAGES)
    named = set(re.findall(r"<em>([^<]+)</em>", text))
    for d in NEW[lang]["drawers"]:
        assert d in named, d
    assert NEW[lang]["wc"] in text
    assert "<strong>Blockly</strong>" in text
    assert "Execute Code" not in text


@pytest.mark.parametrize("lang", list(NEW))
def test_translated_breakout_has_no_english_prose_left(lang):
    for p in PAGES:
        s = (ROOT / lang / "04_breakout" / p).read_text(encoding="utf-8")
        s = s[s.index("<body>"):]
        s = re.sub(r"<code>.*?</code>|<pre>.*?</pre>", " ", s, flags=re.S)
        s = re.sub(r"<[^>]*>", " ", s)
        words = {w.lower() for w in re.findall(r"[A-Za-z']+", s)}
        assert not words & {"the", "and", "your", "with", "click", "place", "create", "press", "when", "that", "this"}, (p, words)
