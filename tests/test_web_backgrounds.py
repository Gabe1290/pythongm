"""P6 of docs/WEB_PAINT_EDITORS_PLAN.md: backgrounds can be created, imported, opened, renamed and deleted on the web."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_object_editor import _open  # noqa: E402
from test_web_sprite_editor import Studio, _pixels, _png  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

BLACK = (0, 0, 0, 255)


class Backgrounds(Studio):
    def plus(self, choice):
        self.page.click("#assets section[data-kind=backgrounds] h2 button")
        self.page.get_by_role("menuitem", name=choice).click()

    def new(self, name, kind="backgrounds"):
        if kind == "sprites":
            super().new(name)
            return
        self.page.once("dialog", lambda d: d.accept(name))
        self.plus("Draw a new background")
        self.hook(name)

    def bring(self, file_name, data):
        path = self.tmp / file_name
        path.write_bytes(data)
        with self.page.expect_file_chooser() as chooser:
            self.plus("Import a picture")
        chooser.value.set_files(str(path))
        self.page.wait_for_function("document.getElementById('status').textContent.startsWith('Imported')")

    def click_asset(self, kind, name, button="left"):
        self.page.locator(f"#assets section[data-kind={kind}] li[data-name='{name}']").click(button=button)

    def rename(self, kind, name, to):
        self.click_asset(kind, name, "right")
        self.page.once("dialog", lambda d: d.accept(to))
        self.page.get_by_role("menuitem", name="Rename").click()

    def project_json(self):
        return json.loads(self.saved()["project.json"])

    def error(self):
        self.page.wait_for_function("document.getElementById('status').dataset.kind === 'error'")
        return self.page.inner_text("#status")


@pytest.fixture
def desk(site, tmp_path, browser_page):  # noqa: F811
    return Backgrounds(browser_page, site, tmp_path)


def test_a_new_background_is_room_sized_and_can_be_drawn(desk):
    page = desk.page
    desk.new("bg_sky")
    assert page.inner_text("#tabs [aria-selected=true]").startswith("bg_sky")
    desk.drag((10, 10), (12, 10))
    files = desk.saved()
    body = json.loads(files["project.json"])["assets"]["backgrounds"]["bg_sky"]
    want = {"name": "bg_sky", "asset_type": "background", "file_path": "backgrounds/bg_sky.png", "width": 640, "height": 480,
            "tile_horizontal": False, "tile_vertical": False, "imported": True, "thumbnail": "thumbnails/bg_sky_thumb.png"}
    assert {k: body[k] for k in want} == want
    assert set(body) == set(want) | {"created", "modified"}
    size, drawn = _pixels(files["backgrounds/bg_sky.png"])
    assert size == (640, 480) and drawn == {(x, 10): BLACK for x in (10, 11, 12)}
    assert "backgrounds/bg_sky.json" not in files, "the desktop has no side files for backgrounds"
    # nothing of a sprite's settings
    assert page.locator(".originPreset, .precise, .frameStrip").count() == 0


def test_an_imported_picture_is_what_the_desktop_would_make_of_it(desk, tmp_path):
    from unittest.mock import patch
    pytest.importorskip("PySide6")
    data = _png((300, 200), lambda i: i.putpixel((3, 3), (10, 200, 30, 7)))
    (tmp_path / "hills.png").write_bytes(data)
    with patch("pygame.mixer.init"):
        from core.asset_manager import AssetManager
        manager = AssetManager()
        (tmp_path / "project").mkdir()
        manager.set_project_directory(tmp_path / "project")
        wanted = manager.import_asset(tmp_path / "hills.png", "backgrounds", "hills")
    desk.bring("hills.png", data)
    desk.click_asset("backgrounds", "hills")
    desk.hook("hills")
    desk.page.click("#closeEditor")
    files = desk.saved()
    got = json.loads(files["project.json"])["assets"]["backgrounds"]["hills"]
    assert files["backgrounds/hills.png"] == data, "looking changes nothing"
    # the desktop writes "backgrounds" here and "background" in every other place it makes one
    skip = ("created", "modified", "asset_type")
    assert {k: v for k, v in got.items() if k not in skip} == {k: v for k, v in wanted.items() if k not in skip}


def test_the_picker_makes_sprites_again_afterwards(desk):
    page = desk.page
    page.evaluate("window.pygmWeb.picturesAs = 'backgrounds'")
    with page.expect_file_chooser() as chooser:
        page.evaluate("document.getElementById('import').click()")
    path = desk.tmp / "ship.png"
    path.write_bytes(_png((8, 8)))
    chooser.value.set_files(str(path))
    page.wait_for_function("window.pygmWeb.project.assets().has('sprites', 'ship')")


def test_resize_is_one_step_and_undo_restores_the_size(desk):
    desk.bring("tile.png", _png((20, 10), lambda i: i.putpixel((19, 9), BLACK)))
    desk.click_asset("backgrounds", "tile")
    desk.hook("tile")
    page = desk.page
    page.click("[data-command=resize]")
    page.get_by_label("Width", exact=False).last.fill("30")
    page.check("input[name=resizeMode][value=canvas]")
    page.get_by_role("dialog").get_by_role("button", name="OK").click()
    page.wait_for_function("window.paint.canvas.picture.width === 30")
    sky = desk.project_json()["assets"]["backgrounds"]["tile"]
    assert (sky["width"], sky["height"]) == (30, 10)
    desk.do("undo")
    files = desk.saved()
    sky = json.loads(files["project.json"])["assets"]["backgrounds"]["tile"]
    assert (sky["width"], sky["height"]) == (20, 10)
    assert _pixels(files["backgrounds/tile.png"]) == ((20, 10), {(19, 9): BLACK})


def test_a_background_the_desktop_created_without_a_file_opens_blank(desk):
    desk.page.evaluate("""() => { const a = window.pygmWeb.project.assets();
      a.add('backgrounds', 'empty', { name: 'empty', asset_type: 'background', imported: true }); }""")
    desk.click_asset("backgrounds", "empty")
    desk.hook("empty")
    assert "file_path" not in desk.project_json()["assets"]["backgrounds"]["empty"], "nothing is written for looking"
    desk.drag((0, 0))
    files = desk.saved()
    body = json.loads(files["project.json"])["assets"]["backgrounds"]["empty"]
    assert (body["width"], body["height"], body["file_path"]) == (640, 480, "backgrounds/empty.png")
    assert _pixels(files["backgrounds/empty.png"]) == ((640, 480), {(0, 0): BLACK})


def test_a_very_large_background_is_shown_but_not_drawn_on(desk):
    data = _png((2100, 30))
    desk.bring("wide.png", data)
    desk.click_asset("backgrounds", "wide")
    desk.page.wait_for_function("window.pygmWeb.editor?.name === 'wide'")
    assert "2048" in desk.page.inner_text(".backgroundEditor .muted")
    assert desk.page.locator(".paintEditor").count() == 0
    assert desk.saved()["backgrounds/wide.png"] == data


def test_no_name_is_shared_with_a_sprite(desk):
    page = desk.page
    page.once("dialog", lambda d: d.accept("SPR_person"))
    desk.plus("Draw a new background")
    assert "spr_person" in desk.error().lower()
    desk.new("bg_sky")
    desk.rename("backgrounds", "bg_sky", "spr_person")
    assert "spr_person" in desk.error()
    page.wait_for_function("window.pygmWeb.editor?.name === 'bg_sky'")         # refused, and still open
    page.wait_for_timeout(200)
    assert "spr_person" in page.inner_text("#status"), "opening the tab again must not wipe the reason"
    desk.bring("spr_person.png", _png((8, 8)))
    assert page.evaluate("window.pygmWeb.project.assets().names('backgrounds')") == ["bg_sky", "spr_person_1"]


def test_rename_and_delete_leave_the_open_editor_open(desk):
    """Renaming one asset while another is being edited used to leave an empty middle under the active tab."""
    page = desk.page
    desk.new("bg_a")
    desk.new("bg_b")
    desk.click_asset("rooms", "room0")
    page.wait_for_function("window.pygmWeb.editor?.mode === 'room'")
    desk.rename("backgrounds", "bg_a", "bg_c")
    page.wait_for_function("window.pygmWeb.project.assets().has('backgrounds', 'bg_c') && window.pygmWeb.editor?.name === 'room0'")
    assert page.is_visible(".roomCanvas")
    assert page.evaluate("[window.pygmWeb.tree.selected.kind, window.pygmWeb.tree.selected.name]") == ["backgrounds", "bg_c"]
    assert page.locator("#tabs [role=tab]").all_inner_texts()[1:] == ["bg_c●", "bg_b", "room0"]
    desk.click_asset("backgrounds", "bg_b", "right")
    page.once("dialog", lambda d: d.accept())
    page.get_by_role("menuitem", name="Delete").click()
    page.wait_for_function("!window.pygmWeb.project.assets().has('backgrounds', 'bg_b') && window.pygmWeb.editor?.name === 'room0'")
    assert page.is_visible(".roomCanvas")
    files = desk.saved()
    assert not [f for f in files if "bg_b" in f or "bg_a" in f]


def test_the_active_tab_follows_its_own_rename_and_deletion(desk):
    page = desk.page
    desk.new("bg_a")
    desk.drag((2, 2))
    desk.rename("backgrounds", "bg_a", "bg_z")
    desk.hook("bg_z")
    assert _pixels(desk.saved()["backgrounds/bg_z.png"])[1] == {(2, 2): BLACK}
    page.once("dialog", lambda d: d.accept())
    page.click("#paneDelete")
    page.wait_for_function("window.pygmWeb.activeTab === null && !window.pygmWeb.editor")
    assert not [f for f in desk.saved() if "bg_z" in f]


def test_a_renamed_tilesheet_keeps_its_room_tiles(site, tmp_path, browser_page):  # noqa: F811
    desk = Backgrounds(browser_page, site, tmp_path)
    path = tmp_path / "plateforme_2.zip"
    path.write_bytes(_zip_of(ROOT / "examples" / "plateforme_2"))
    _open(browser_page, site, path)
    browser_page.wait_for_function("window.pygmWeb.project?.name.includes('lateforme')")
    before = browser_page.evaluate("window.pygmWeb.project.assets().usages('backgrounds', 'tuiles_neige').length")
    assert before > 0
    desk.rename("backgrounds", "tuiles_neige", "tuiles_glace")
    browser_page.wait_for_function("window.pygmWeb.project.assets().has('backgrounds', 'tuiles_glace')")
    files = desk.saved()
    assert not [f for f, data in files.items() if f.endswith(".json") and b"tuiles_neige" in data]
    assert browser_page.evaluate("window.pygmWeb.project.assets().usages('backgrounds', 'tuiles_glace').length") == before


def test_a_room_opened_at_once_shows_the_stroke(desk):
    """The file is written a moment after the stroke (here: a slow moment), and the room has to wait for it."""
    red = _png((640, 480), lambda i: i.paste((255, 0, 0, 255), (0, 0, 640, 480)))
    desk.new("bg_sky")
    desk.page.evaluate("""(bytes) => { const { project } = window.pygmWeb; const a = project.assets(); const room = a.get('rooms', 'room0');
      room.backgrounds = [{ visible: true, background_image: 'bg_sky' }]; room.instances = []; a.touch('rooms', 'room0');
      const write = async () => { await new Promise((r) => setTimeout(r, 400)); project.files.set('backgrounds/bg_sky.png', new Uint8Array(bytes)); project.writers.delete(write); };
      project.writers.add(write); }""", list(red))
    desk.click_asset("rooms", "room0")
    desk.page.wait_for_function("window.pygmWeb.editor?.mode === 'room'")
    assert desk.page.evaluate("[...document.querySelector('.roomCanvas').getContext('2d').getImageData(107, 109, 1, 1).data]") == [255, 0, 0, 255]
