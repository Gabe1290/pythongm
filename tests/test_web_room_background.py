"""P8 of docs/WEB_PAINT_EDITORS_PLAN.md: a room's background picture, chosen and set beside its colour."""
import copy
import json
import os
import random
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, site  # noqa: F401,E402  (site is a fixture)
from test_web_background_layers import ENGINE, H, W, _zip  # noqa: E402
from test_web_backgrounds import Backgrounds, desk  # noqa: F401,E402  (desk is a fixture)
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_object_editor import _open  # noqa: E402
from test_web_sprite_editor import _png  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

ROOM = "window.pygmWeb.project.assets().get('rooms', 'room0')"
MIGRATE = """async (rooms) => {
  const { backgroundLayers } = await import('./src/room_model.js');
  return rooms.map((r) => { const before = JSON.stringify(r); const out = backgroundLayers(r);
                            return [out, JSON.stringify(r) === before]; });
}"""


def _desktop(room):
    pytest.importorskip("PySide6")
    from widgets.enhanced_properties_panel import _migrate_backgrounds
    return json.loads(json.dumps(_migrate_backgrounds(copy.deepcopy(room))))


def _rooms():
    rng = random.Random(8)
    single = {"background_image": ["bg", "", None], "tile_horizontal": [True, False], "tile_vertical": [True, False],
              "bg_hspeed": [0, 2, -1.5], "bg_vspeed": [0, 3], "bg_stretch": [True, False]}
    layer = {"visible": [True, False], "foreground": [True, False], "background_image": ["bg", "other", ""],
             "x": [0, 7], "tile_h": [True, False], "stretch": [True, False], "mine": ["kept"]}

    def some(choices):
        return {k: rng.choice(v) for k, v in choices.items() if rng.random() < .7}
    rooms = [{}, {"backgrounds": []}, {"backgrounds": None}, {"backgrounds": ["odd"], "background_image": "bg"}]
    rooms += [some(single) for _ in range(40)]
    rooms += [{**some(single), "backgrounds": [some(layer) for _ in range(rng.choice([1, 3, 8, 10]))]} for _ in range(60)]
    return rooms


def _hidden_behind_layers(room):
    """The game shows the older single background although the room has layers, all hidden: the desktop's window
    shows an empty first layer there, the web edits what is seen."""
    layers = room.get("backgrounds") or []
    return bool(room.get("background_image") and layers and isinstance(layers[0], dict)
                and not any(la.get("visible") for la in layers))


def test_an_older_room_becomes_the_desktops_eight_layers(site, browser_page):  # noqa: F811
    browser_page.goto(site)
    rooms = _rooms()
    checked = special = 0
    for room, (layers, untouched) in zip(rooms, browser_page.evaluate(MIGRATE, rooms)):
        assert untouched and len(layers) == 8
        if _hidden_behind_layers(room):
            special += 1
            single = {k: v for k, v in room.items() if k != "backgrounds"}
            assert layers[0] == _desktop(single)[0]
            assert layers[1:] == _desktop(room)[1:]
        else:
            checked += 1
            assert layers == _desktop(room), room
    assert checked > 60 and special > 3


def _room(page, site, tmp_path, room):  # noqa: F811
    path = tmp_path / "room.zip"
    _zip(path, room)
    _open(page, site, path)
    page.locator("#assets section[data-kind=rooms] li", has_text="room0").click()
    page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'room'")
    page.locator(".snap").uncheck()


def _frame(page):
    return page.evaluate("""([w, h]) => Array.from(document.querySelector('.roomCanvas').getContext('2d')
                            .getImageData(0, 0, w, h).data)""", [W, H])


def _choose(page, name):
    page.get_by_label("Background:").select_option(name)
    page.wait_for_function(f"{ROOM}.backgrounds?.[0].background_image === '{name}'")


def _boxes(page):
    return [(b.is_checked(), b.is_enabled()) for b in
            (page.get_by_label("Tile horizontally"), page.get_by_label("Tile vertically"), page.get_by_label("Stretch"))]


def _games_agree(page, tmp_path):
    """The web room, the exported game and the desktop engine draw the same background."""
    import pygame
    from runtime.room import GameRoom
    shown = _frame(page)
    room = page.evaluate(ROOM)
    engine = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    assert shown == page.evaluate(ENGINE, [engine, room, W, H])
    pygame.init()
    picture = tmp_path / "bg.png"
    picture.write_bytes(bytes(page.evaluate("Array.from(window.pygmWeb.project.files.get('backgrounds/bg.png'))")))
    screen = pygame.Surface((W, H))
    screen.fill((0x20, 0x40, 0x60))
    game = GameRoom("room0", copy.deepcopy(room))
    game.set_backgrounds_ref({"bg": pygame.image.load(str(picture))})
    game._render_bg_layers(screen, False)
    game._render_bg_layers(screen, True)
    del (rgb := bytearray(shown))[3::4]
    assert bytes(rgb) == pygame.image.tobytes(screen, "RGB")
    return shown


def test_a_background_is_chosen_repeated_and_undone(site, tmp_path, browser_page):  # noqa: F811
    page = browser_page
    _room(page, site, tmp_path, {})
    empty = _frame(page)
    start = page.evaluate(ROOM)
    assert page.locator("#paneEditorFields .roomBackground option").all_inner_texts() == ["None", "bg"]
    assert _boxes(page) == [(False, False)] * 3

    _choose(page, "bg")
    assert _boxes(page) == [(False, True)] * 3
    frames = [empty, _games_agree(page, tmp_path)]
    for label in ("Tile horizontally", "Tile vertically"):
        page.get_by_label(label).check()
        frames.append(_games_agree(page, tmp_path))
    assert len({bytes(f) for f in frames}) == 4
    assert _boxes(page) == [(True, True), (True, True), (False, False)], "a repeated picture is never stretched"
    layers = page.evaluate(ROOM)["backgrounds"]
    want = {**_desktop({})[0], "visible": True, "background_image": "bg", "tile_h": True, "tile_v": True}
    assert layers == [want] + _desktop({})[1:]

    for frame in reversed(frames[:-1]):
        page.get_by_role("button", name="Undo").click()
        assert _frame(page) == frame
    after = page.evaluate(ROOM)
    after.pop("modified", None)
    start.pop("modified", None)
    assert after == start and _boxes(page) == [(False, False)] * 3
    for frame in frames[1:]:
        page.get_by_role("button", name="Redo").click()
        assert _frame(page) == frame
    assert page.get_by_label("Background:").input_value() == "bg"


def test_stretch_fills_the_room(site, tmp_path, browser_page):  # noqa: F811
    page = browser_page
    _room(page, site, tmp_path, {})
    _choose(page, "bg")
    page.get_by_label("Stretch").check()
    room = page.evaluate(ROOM)
    engine = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    shown = _frame(page)
    assert shown == page.evaluate(ENGINE, [engine, room, W, H])
    assert shown[-4:] != [0x20, 0x40, 0x60, 255], "the last corner is covered"
    assert room["backgrounds"][0]["stretch"] is True


def test_an_older_single_background_is_converted_and_can_be_taken_away(site, tmp_path, browser_page):  # noqa: F811
    """Choosing None must not let the game fall back on the older single background."""
    page = browser_page
    old = {"background_image": "bg", "bg_stretch": False, "tile_horizontal": True}
    _room(page, site, tmp_path, old)
    assert page.get_by_label("Background:").input_value() == "bg"
    assert _boxes(page) == [(True, True), (False, True), (False, False)]
    assert "backgrounds" not in page.evaluate(ROOM), "opening a room changes nothing"
    before = _frame(page)
    page.get_by_label("Tile vertically").check()
    room = page.evaluate(ROOM)
    want = _desktop(old)
    want[0]["tile_v"] = True
    assert room["backgrounds"] == want
    _games_agree(page, tmp_path)
    page.get_by_label("Background:").select_option("")
    blank = _frame(page)
    assert set(zip(*[iter(blank)] * 4)) == {(0x20, 0x40, 0x60, 255)}
    assert page.evaluate(ROOM)["background_image"] == ""
    page.get_by_role("button", name="Undo").click()
    page.get_by_role("button", name="Undo").click()
    assert _frame(page) == before
    assert "backgrounds" not in page.evaluate(ROOM) and page.evaluate(ROOM)["background_image"] == "bg"


def test_the_other_seven_layers_are_kept(site, tmp_path, browser_page):  # noqa: F811
    page = browser_page
    layers = [{"visible": True, "background_image": "gone", "x": 5, "hspeed": 1.5, "mine": 1},
              {"visible": True, "foreground": True, "background_image": "bg", "x": 90, "y": 60, "note": "mine"}]
    _room(page, site, tmp_path, {"backgrounds": layers})
    # its picture is missing: the list still says what the room asks for
    assert page.get_by_label("Background:").input_value() == "gone"
    page.get_by_label("Background:").select_option("")
    saved = page.evaluate(ROOM)["backgrounds"]
    assert saved == [{**layers[0], "visible": False, "background_image": ""}, layers[1]] + _desktop({})[2:]
    _games_agree(page, tmp_path)
    assert bytes(_frame(page)) != bytes([0x20, 0x40, 0x60, 255] * (W * H)), "the second layer is still drawn"


def test_a_room_takes_the_backgrounds_own_repeat_settings(desk):  # noqa: F811
    page = desk.page
    desk.bring("tiles.png", _png((16, 16), lambda i: i.putpixel((3, 3), (10, 200, 30, 255))))
    desk.click_asset("backgrounds", "tiles")
    page.wait_for_function("window.pygmWeb.editor?.name === 'tiles'")
    page.get_by_label("Tile vertically").check()
    name = page.locator("#assets section[data-kind=rooms] li").first.get_attribute("data-name")
    desk.click_asset("rooms", name)
    page.wait_for_function("window.pygmWeb.editor?.mode === 'room'")
    page.get_by_label("Background:").select_option("tiles")
    page.wait_for_function("document.querySelector('.roomTileV').checked")
    assert _boxes(page) == [(False, True), (True, True), (False, False)]
    # one brought in while the room is open can be chosen at once
    desk.bring("later.png", _png((8, 8), lambda i: None))
    page.wait_for_function("window.pygmWeb.editor?.mode === 'room'")
    page.locator(".roomBackground option[value=later]").wait_for(state="attached")
    # renaming reaches the room and its list
    desk.rename("backgrounds", "tiles", "floor")
    page.wait_for_function("document.querySelector('.roomBackground')?.value === 'floor'")
    room = desk.project_json()["assets"]["rooms"][name]
    assert room["backgrounds"][0]["background_image"] == "floor"
