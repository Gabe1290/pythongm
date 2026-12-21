"""P9 of docs/WEB_PAINT_EDITORS_PLAN.md: the drawing editors and a room's background in every language, on small
screens, in the three themes and with the keyboard alone."""
import io
import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import _browser_ok, site  # noqa: F401,E402  (site is a fixture)
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_object_editor import _saved  # noqa: E402
from test_web_sprite_editor import _pixels, _png  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

LANGUAGES = ["en", "fr", "de", "es", "it", "pt", "pl", "ru", "sl", "uk"]
SCREENS = [(1500, 900), (1024, 768), (768, 1024)]
ASSETS = [("sprites", "spr_hero"), ("backgrounds", "bg_a_rather_long_name"), ("rooms", "room0")]

# What is cut off: controls that reach outside the column, bar or pane that holds them, and text outside its button.
CUT = """() => {
  const out = [];
  for (const holder of ['.paintSide', '.paintMain', '#properties', '#centre']) {
    const box = document.querySelector(holder);
    if (!box || !box.clientWidth) continue;
    const right = box.getBoundingClientRect().left + box.clientLeft + box.clientWidth;
    for (const node of box.querySelectorAll('button, input, select, label, legend, output, fieldset')) {
      if (node.closest('.frameList, .roomScroll, #tabs')) continue;                       // these scroll sideways
      const r = node.getBoundingClientRect();
      if (r.width && r.right > right + 1) out.push(`${holder}: ${node.tagName} ${node.className} ${(node.textContent || node.title).slice(0, 30)}`);
      if (node.tagName === 'BUTTON' && node.scrollWidth > node.clientWidth + 1) out.push(`text: ${node.textContent || node.title}`);
    }
  }
  const small = [...document.querySelectorAll('.paintButton')].filter((b) => b.offsetWidth < 40 || b.offsetHeight < 40);
  if (small.length) out.push(`${small.length} buttons under 40 px`);
  const view = document.querySelector('.paintView');
  return { out, view: view && [view.clientWidth, view.clientHeight] };
}"""


def _project(path):
    sheet = _png((192, 32), lambda i: [i.putpixel((x, 8), (200, 30, 30, 255)) for x in range(192)])
    data = {"name": "small", "assets": {
        "objects": {}, "sounds": {},
        "sprites": {"spr_hero": {"name": "spr_hero", "asset_type": "sprite", "file_path": "sprites/h.png", "width": 192, "height": 32,
                                 "frame_width": 32, "frame_height": 32, "frames": 6, "animation_type": "strip_h", "speed": 10,
                                 "origin_x": 16, "origin_y": 16}},
        "backgrounds": {ASSETS[1][1]: {"name": ASSETS[1][1], "asset_type": "background", "file_path": "backgrounds/b.png",
                                       "width": 64, "height": 48}},
        "rooms": {"room0": {"name": "room0", "asset_type": "room", "width": 640, "height": 480, "background_color": "#204060",
                            "instances": [], "background_image": ASSETS[1][1]}}}}
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("project.json", json.dumps(data))
        z.writestr("sprites/h.png", sheet)
        z.writestr("backgrounds/b.png", _png((64, 48)))
    return path


def _start(page, site, tmp_path, lang="en"):  # noqa: F811
    page.goto(f"{site}?lang={lang}")
    page.wait_for_function("window.pygmWeb")
    page.set_input_files("#file", str(_project(tmp_path / "small.zip")))
    page.wait_for_function("window.pygmWeb.project")


def _show(page, kind, name):
    if page.locator("#treePane").is_hidden():
        page.click("#treeToggle")
    page.locator(f"#assets section[data-kind={kind}] li[data-name='{name}']").click()
    page.wait_for_function(f"window.pygmWeb.editor?.name === '{name}'")
    page.wait_for_timeout(60)


@pytest.mark.parametrize("lang", LANGUAGES)
def test_nothing_is_cut_off_in_any_language(site, tmp_path, browser_page, lang):  # noqa: F811
    page = browser_page
    page.set_viewport_size({"width": 1500, "height": 900})
    _start(page, site, tmp_path, lang)
    for lesson in (False, True):
        if lesson:
            page.click("#lessons")
            page.locator("#tutorial iframe").wait_for()
        for width, height in SCREENS:
            page.set_viewport_size({"width": width, "height": height})
            for kind, name in ASSETS:
                _show(page, kind, name)
                if kind == "rooms" and width < 1100:
                    page.click("#propertiesToggle")
                seen = page.evaluate(CUT)
                assert seen["out"] == [], (lang, width, kind, lesson)
                if kind != "rooms":
                    across, down = seen["view"]
                    assert across >= (180 if lesson else 500) and down >= 160, (lang, width, kind, lesson, seen["view"])


def _luminance(rgb):
    channels = [c / 255 for c in rgb]
    return sum(k * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for k, c in zip((.2126, .7152, .0722), channels))


@pytest.mark.parametrize("theme", ["default", "light", "dark"])
def test_words_and_icons_can_be_read_in_every_theme(site, tmp_path, browser_page, theme):  # noqa: F811
    page = browser_page
    page.set_viewport_size({"width": 1500, "height": 900})
    _start(page, site, tmp_path)
    page.click("#menuButton")
    page.select_option("#theme", theme)
    page.click("#menuButton")
    checked = 0
    for kind, name in ASSETS:
        _show(page, kind, name)
        pairs = page.evaluate("""() => [...document.querySelectorAll('.paintEditor button:not(:disabled):not(.paintSwatch), .paintEditor label,'
              + '.paintEditor legend, .paintEditor input[type=number], .paintEditor select, .paintEditor .muted, #paneEditorFields label, #paneEditorFields select')]
            .map((node) => {
              let at = node; let back = 'rgba(0, 0, 0, 0)';
              while (at && /, 0\\)$/.test(back)) { back = getComputedStyle(at).backgroundColor; at = at.parentElement; }
              const n = (c) => c.match(/[\\d.]+/g).slice(0, 3).map(Number);
              return [node.className || node.textContent, n(getComputedStyle(node).color), n(back)];
            })""")
        for what, ink, paper in pairs:
            light, dark = sorted((_luminance(ink), _luminance(paper)), reverse=True)
            assert (light + .05) / (dark + .05) >= 4.5, (theme, kind, what, ink, paper)
            checked += 1
    assert checked > 50


def _focus(page):
    return page.evaluate("""() => { const a = document.activeElement;
      return a.dataset.command || a.dataset.frame || a.dataset.tool || a.className || a.id || a.tagName; }""")


def _tab_to(page, wanted, most=60):
    """Press Tab until the element is reached, as someone without a mouse does."""
    for _ in range(most):
        if page.evaluate("(sel) => document.activeElement.matches(sel)", wanted):
            assert page.evaluate("document.activeElement.matches(':focus-visible')")
            return
        page.keyboard.press("Tab")
    raise AssertionError(f"Tab never reached {wanted}; now on {_focus(page)}")


@pytest.mark.parametrize("width", [1500, 768])
def test_a_sprite_is_drawn_and_a_room_dressed_with_the_keyboard_alone(site, tmp_path, browser_page, width):  # noqa: F811
    page = browser_page
    page.set_viewport_size({"width": width, "height": 1000})
    _start(page, site, tmp_path)
    keys = page.keyboard

    def tree(kind, name):
        if width < 1100:
            page.locator("body").evaluate("(b) => b.focus()")
            page.locator("#newProject").focus()
            _tab_to(page, "#treeToggle")
            keys.press("Enter")
        else:
            page.locator("#assetFilter").focus()
        _tab_to(page, "#assets [role=treeitem]")
        keys.press("Home")
        for _ in range(20):
            if page.evaluate("document.activeElement.dataset.name") == name:
                break
            keys.press("ArrowDown")
        keys.press("Enter")
        page.wait_for_function(f"window.pygmWeb.editor?.name === '{name}'")
        page.wait_for_timeout(100)

    tree("sprites", "spr_hero")
    if width < 1100:
        assert page.locator("#treePane").is_hidden()
        assert page.evaluate("document.activeElement.matches('#tabs [aria-selected=true]')"), "not lost with the hidden tree"
    _tab_to(page, ".paintSwatch[title='#0000ff']")
    keys.press("Enter")
    _tab_to(page, ".paintView canvas")
    keys.press("ArrowRight")
    keys.press("Space")
    drawn = page.evaluate("window.pygmWeb.editor.paint.canvas.picture.data.slice(4 * (16 * 32 + 16), 4 * (16 * 32 + 16) + 4)")
    _tab_to(page, "[data-frame=frameDuplicate]")
    keys.press("Enter")
    _tab_to(page, ".frameThumb")
    keys.press("ArrowLeft")
    assert page.inner_text(".frameCount") == "1 / 7"
    assert list(drawn.values() if isinstance(drawn, dict) else drawn) == [0, 0, 255, 255]

    tree("rooms", "room0")
    if width < 1100:
        page.locator("#treeToggle").focus()
        _tab_to(page, "#propertiesToggle")
        keys.press("Enter")
    _tab_to(page, ".roomTileH")
    keys.press("Space")
    page.wait_for_function("window.pygmWeb.project.assets().get('rooms', 'room0').backgrounds?.[0].tile_h === true")
    files = _saved(page, tmp_path)
    size, dots = _pixels(files["sprites/h.png"])
    assert size == (7 * 32, 32) and dots[(16, 16)] == dots[(48, 16)] == (0, 0, 255, 255)


def test_a_new_picture_puts_the_small_screens_tree_away(site, tmp_path, browser_page):  # noqa: F811
    page = browser_page
    page.set_viewport_size({"width": 768, "height": 1000})
    _start(page, site, tmp_path)
    page.click("#treeToggle")
    page.once("dialog", lambda d: d.accept("spr_new"))
    page.click("#assets section[data-kind=sprites] h2 button")
    page.get_by_role("menuitem", name="Draw a new sprite").click()
    page.wait_for_function("window.pygmWeb.editor?.name === 'spr_new'")
    assert page.locator("#treePane").is_hidden() and page.is_visible(".paintView canvas")
