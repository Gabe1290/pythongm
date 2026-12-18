"""The Sokoban lesson must match the real editor in de/es/pl/pt (same four-page
structure as EN/FR): the room is set up first (the existing room0 is renamed),
collisions use the "When colliding with" block's drop-down, If Can Push lives in
Sensing and has nothing to fill in, and the drawers are the real ones."""
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent / "Tutorials"
LANGS = ["de", "es", "pl", "pt", "it", "ru", "sl", "uk"]
# Real names, measured in the editor with each language selected.
COLLISION = {"de": "Wenn Kollision mit", "es": "When colliding with",
             "pl": "Gdy kolizja z", "pt": "When colliding with",
             "it": "Quando collisione con", "ru": "При столкновении с", "sl": "Ob trku z", "uk": "Коли зіткнення з"}
SENSING = {"de": "Fühlen", "es": "Sensing", "pl": "Czujniki", "pt": "Sensing",
           "it": "Sensori", "ru": "Сенсоры", "sl": "Zaznavanje", "uk": "Сенсори"}
LOOKS = {"de": "Aussehen", "es": "Looks", "pl": "Wygląd", "pt": "Looks",
         "it": "Aspetto", "ru": "Внешний вид", "sl": "Videz", "uk": "Вигляд"}
CONTROL = {"de": "Steuerung", "es": "Control", "pl": "Sterowanie", "pt": "Control",
           "it": "Controllo", "ru": "Управление", "sl": "Krmiljenje", "uk": "Керування"}


def test_every_language_uses_the_four_page_structure():
    import json
    for lang in LANGS:
        pages = sorted(p.name for p in (ROOT / lang / "05_sokoban").glob("*.html"))
        assert pages == ["01_introduction.html", "02_player_and_walls.html",
                         "03_pushing_crates.html", "04_targets_and_controller.html"], lang
        idx = json.loads((ROOT / lang / "index.json").read_text(encoding="utf-8"))
        entry = next(t for t in idx["tutorials"] if t["folder"] == "05_sokoban")
        assert entry["pages"] == pages, lang


def page(lang, name):
    return (ROOT / lang / "05_sokoban" / name).read_text(encoding="utf-8")


@pytest.mark.parametrize("lang", LANGS)
def test_room_is_set_up_first_from_room0(lang):
    s = page(lang, "02_player_and_walls.html")
    assert "room0" in s and "room_sokoban" in s
    assert s.index("room0") < s.index("Blockly")
    assert "<code>320</code>" in s


@pytest.mark.parametrize("lang", LANGS)
def test_collision_uses_the_real_block_and_dropdown(lang):
    for name, obj in (("02_player_and_walls.html", "obj_wall"), ("03_pushing_crates.html", "obj_crate")):
        s = page(lang, name)
        assert f"<strong>{COLLISION[lang]}</strong>" in s
        assert obj in s


@pytest.mark.parametrize("lang", LANGS)
def test_if_can_push_is_a_sensing_block_with_nothing_to_fill_in(lang):
    s = page(lang, "03_pushing_crates.html")
    assert f"<em>{SENSING[lang]}</em>" in s or (lang == "pl" and "<em>Czujnikach</em>" in s)
    assert "Push Other Instance" not in s and "Przesuń inną instancję" not in s
    assert "Then Action" not in s and "Dann-Aktion" not in s


@pytest.mark.parametrize("lang", LANGS)
def test_controller_blocks_name_the_real_drawers(lang):
    s = page(lang, "04_targets_and_controller.html")
    assert f"<em>{LOOKS[lang]}</em>" in s
    assert f"<em>{CONTROL[lang]}</em>" in s
    assert "<strong>Else</strong>" in s
