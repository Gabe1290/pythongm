"""HTML5 engine: the simple actions the web editor offers but the engine ignored (web audit F3).

set_alpha, set_image_index, set_image_speed, start_animation, stop_animation, wrap_around_room, stop_sound,
set_volume, set_room_caption, show_info and open_webpage did nothing in Play (the engine only logged
"Unknown action"). Each now mirrors the desktop runtime's handler. Always runs: the structure. On the dev
box (Playwright + Chromium) a real export is driven and each action's effect is read back.
"""
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8").replace("\r\n", "\n")
ACTIONS = ["set_alpha", "set_image_index", "set_image_speed", "start_animation", "stop_animation",
           "wrap_around_room", "stop_sound", "set_volume", "set_room_caption", "show_info", "open_webpage"]


@pytest.mark.parametrize("name", ACTIONS)
def test_the_engine_has_a_case_for_it(name):
    assert f"case '{name}'" in ENGINE


def test_web_runtime_copy_has_them_too():
    web = (ROOT / "web" / "data" / "runtime" / "engine.js").read_text(encoding="utf-8")
    for name in ACTIONS:
        assert f"case '{name}'" in web, name


# -- real browser (dev box only) ---------------------------------------------------------

@pytest.fixture(scope="module")
def browser():
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as pw:
        try:
            chromium = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        yield chromium
        chromium.close()


@pytest.fixture(scope="module")
def page(browser):
    from export.HTML5.html5_exporter import HTML5Exporter
    out = Path(tempfile.mkdtemp(prefix="html5_simple_")) / "out"
    out.mkdir(parents=True)
    assert HTML5Exporter().export(ROOT / "examples" / "maze_1", out)
    pg = browser.new_page(viewport={"width": 900, "height": 700})
    pg.goto(next(out.glob("*.html")).as_uri())
    pg.wait_for_function("window.game && window.game.currentRoom && window.game.currentRoom.instances.filter(i => i.sprite).length > 10",
                         timeout=20000)
    pg.evaluate("""(() => {
        window.__inst = window.game.currentRoom.instances.find(i => i.sprite && i.sprite.complete && !i.toDestroy);
        window.__do = (action, parameters) => window.__inst.executeAction({action, parameters: parameters || {}}, window.game);
        return 0;
    })()""")
    yield pg
    pg.close()


def _get(page, expr):
    return page.evaluate(f"(() => {{ return {expr}; }})()")


def test_alpha_is_clamped_and_drawn(page):
    page.evaluate("window.__do('set_alpha', {alpha: 0.4}); 0")
    assert _get(page, "window.__inst.image_alpha") == 0.4
    seen = page.evaluate("""(() => {
        const ctx = window.game.canvas.getContext('2d'), seen = [], orig = ctx.drawImage.bind(ctx);
        ctx.drawImage = (...a) => { seen.push(ctx.globalAlpha); return orig(...a); };
        window.__inst.visible = true; window.__inst.render(ctx);
        ctx.drawImage = orig;
        return seen;
    })()""")
    assert seen and abs(seen[0] - 0.4) < 1e-9
    assert _get(page, "window.game.canvas.getContext('2d').globalAlpha") == 1      # restored afterwards
    page.evaluate("window.__do('set_alpha', {alpha: 7}); 0")
    assert _get(page, "window.__inst.image_alpha") == 1
    page.evaluate("window.__do('set_alpha', {alpha: -3}); 0")
    assert _get(page, "window.__inst.image_alpha") == 0
    page.evaluate("window.__do('set_alpha', {alpha: 1}); 0")


def test_animation_actions(page):
    page.evaluate("window.__do('set_image_index', {frame: 2}); window.__do('set_image_speed', {speed: 0.5}); 0")
    assert _get(page, "[window.__inst.image_index, window.__inst.image_speed]") == [2, 0.5]
    page.evaluate("window.__do('stop_animation'); 0")
    assert _get(page, "window.__inst.image_speed") == 0
    page.evaluate("window.__do('start_animation'); 0")
    assert _get(page, "window.__inst.image_speed") == 1
    page.evaluate("window.__do('set_image_index', {frame: 'oops'}); window.__do('set_image_speed', {speed: 'oops'}); 0")
    assert _get(page, "[window.__inst.image_index, window.__inst.image_speed]") == [0, 1]


def test_wrap_around_room(page):
    r = page.evaluate("""(() => {
        const i = window.__inst, room = window.game.currentRoom, w = i.boxWidth() || 32, h = i.boxHeight() || 32;
        const out = {};
        i.x = room.width + 5; i.y = 10; window.__do('wrap_around_room'); out.right = [i.x, -w];
        i.x = -w - 5; window.__do('wrap_around_room'); out.left = [i.x, room.width];
        i.x = 50; i.y = room.height + 5; window.__do('wrap_around_room'); out.bottom = [i.y, -h];
        i.y = -h - 5; window.__do('wrap_around_room'); out.top = [i.y, room.height];
        i.x = room.width + 5; i.y = 10; window.__do('wrap_around_room', {horizontal: false}); out.off = [i.x, room.width + 5];
        return out;
    })()""")
    for key, (got, want) in r.items():
        assert got == want, key


def test_volume_and_stop_sound(page):
    r = page.evaluate("""(() => {
        const g = window.game;
        g.sounds = {snd: 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA='};
        const a = acquirePooledAudio(g, 'snd');
        window.__do('set_volume', {volume: 0.3});
        const afterSet = [g._volume, a.volume];
        window.__do('play_sound', {sound: 'snd'});
        const playVolume = g._audioPool.snd[0].volume;
        a.pause();
        window.__do('stop_sound', {sound: 'snd'});
        const stopped = a.paused && a.currentTime === 0;
        window.__do('set_volume', {volume: 5});
        return {afterSet, playVolume, stopped, clamped: g._volume};
    })()""")
    assert r["afterSet"] == [0.3, 0.3] and r["playVolume"] == 0.3
    assert r["stopped"] and r["clamped"] == 1


def test_caption_info_and_webpage(page):
    r = page.evaluate("""(() => {
        const g = window.game, out = {};
        window.__do('set_room_caption', {caption: 'Hello caption'});
        out.title = document.title;
        const alerts = []; const orig = g.modalAlert; g.modalAlert = (t) => { alerts.push(t); };
        window.__do('show_info');
        g.modalAlert = orig;
        out.info = alerts[0];
        const opened = []; const open = window.open; window.open = (u, t, f) => { opened.push([u, t, f]); return null; };
        window.__do('open_webpage', {url: 'example.org/x'});
        window.__do('open_webpage', {url: 'http://example.org/y'});
        window.__do('open_webpage', {url: 'javascript:alert(1)'});
        window.__do('open_webpage', {url: ''});
        window.open = open;
        out.opened = opened.map(o => o[0]);
        return out;
    })()""")
    assert r["title"] == "Hello caption"
    assert "Version:" in r["info"] and "By:" in r["info"]
    assert r["opened"] == ["https://example.org/x", "http://example.org/y", "https://javascript:alert(1)"]
