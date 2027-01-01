"""HTML5 engine: the last 13 catalogue actions that had no handler (web audit F3, second batch).

check_room, check_sound, if_can_push (questions); fill_color, set_color, draw_scaled_text,
check_keys_and_move, clear_highscore, save_game, load_game, splash_show_text, splash_show_image,
show_video (actions). Structure always; behaviour in a real Chromium on the dev box.
"""
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8").replace("\r\n", "\n")
NAMES = ["check_room", "check_sound", "if_can_push", "fill_color", "set_color", "draw_scaled_text",
         "check_keys_and_move", "clear_highscore", "save_game", "load_game", "splash_show_text",
         "splash_show_image", "show_video"]


@pytest.mark.parametrize("name", NAMES)
def test_the_engine_has_a_case_for_it(name):
    assert f"case '{name}'" in ENGINE


def test_web_runtime_copy_has_them_too():
    web = (ROOT / "web" / "data" / "runtime" / "engine.js").read_text(encoding="utf-8")
    for name in NAMES:
        assert f"case '{name}'" in web, name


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


@pytest.fixture()
def page(browser):
    from export.HTML5.html5_exporter import HTML5Exporter
    out = Path(tempfile.mkdtemp(prefix="html5_rem_")) / "out"
    out.mkdir(parents=True)
    assert HTML5Exporter().export(ROOT / "examples" / "maze_1", out)
    pg = browser.new_page(viewport={"width": 900, "height": 700})
    pg.goto(next(out.glob("*.html")).as_uri())
    pg.wait_for_function("window.game && window.game.currentRoom && window.game.currentRoom.instances.filter(i => i.sprite).length > 10",
                         timeout=20000)
    pg.evaluate("""(() => {
        window.__inst = window.game.currentRoom.instances.find(i => i.sprite && i.sprite.complete && !i.toDestroy);
        window.__do = (action, parameters) => window.__inst.executeAction({action, parameters: parameters || {}}, window.game);
        window.__cond = (action, parameters) => window.__inst.evaluateCondition({action, parameters: parameters || {}}, window.game);
        return 0;
    })()""")
    yield pg
    pg.close()


def _get(page, expr):
    return page.evaluate(f"(() => {{ return {expr}; }})()")


def test_check_room(page):
    name = _get(page, "window.game.currentRoom.name")
    assert _get(page, f"__cond('check_room', {{room: '{name}'}})") is True
    assert _get(page, f"__cond('check_room', {{room: '{name}', not_flag: true}})") is False
    assert _get(page, "__cond('check_room', {room: 'no_such_room'})") is False
    assert _get(page, "__cond('check_room', {room: '__current__'})") is True


def test_check_sound(page):
    assert _get(page, "__cond('check_sound', {sound: 'nothing'})") is False
    assert _get(page, "__cond('check_sound', {sound: 'nothing', not_flag: true})") is True
    page.evaluate("window.game._audioPool = {snd: [{paused: false, ended: false}]}")
    assert _get(page, "__cond('check_sound', {sound: 'snd'})") is True
    page.evaluate("window.game._audioPool = {snd: [{paused: true, ended: false}]}")
    assert _get(page, "__cond('check_sound', {sound: 'snd'})") is False


def test_both_questions_are_recognised_as_conditions(page):
    assert _get(page, "GameObject.isConditionalAction('check_room')") is True
    assert _get(page, "GameObject.isConditionalAction('check_sound')") is True


def test_fill_color_queues_a_fill_and_set_color_tints(page):
    page.evaluate("__do('fill_color', {color: '#FF8000'})")
    assert _get(page, "__inst._draw_queue.slice(-1)[0].type") == "fill"
    assert _get(page, "__inst._draw_queue.slice(-1)[0].color") == [255, 128, 0]
    page.evaluate("__do('fill_color', {color: 'junk'})")
    assert _get(page, "__inst._draw_queue.slice(-1)[0].color") == [0, 0, 0]
    page.evaluate("__do('set_color', {color: '#FF0000', alpha: 0.5})")
    assert _get(page, "__inst.image_blend") == [255, 0, 0]
    assert _get(page, "__inst.image_alpha") == 0.5
    page.evaluate("__do('set_color', {color: '#FFFFFF', alpha: 1})")
    assert _get(page, "__inst.image_blend") is None


def test_the_tint_really_changes_the_pixels(page):
    page.evaluate("""(() => { const c = document.createElement('canvas'); c.width = c.height = 64;
        window.__c = c; return 0; })()""")
    def draw():
        return page.evaluate("""(() => { const c = window.__c, x = c.getContext('2d');
            x.clearRect(0, 0, 64, 64); const i = window.__inst; const sx = i.x, sy = i.y;
            i.x = 0; i.y = 0; i.render(x); i.x = sx; i.y = sy;
            const d = x.getImageData(0, 0, 64, 64).data; let r = 0, g = 0, n = 0;
            for (let k = 0; k < d.length; k += 4) if (d[k + 3] > 200) { r += d[k]; g += d[k + 1]; n++; }
            return [r, g, n]; })()""")
    plain = draw()
    assert plain[2] > 0
    page.evaluate("__do('set_color', {color: '#FF0000'})")
    tinted = draw()
    assert tinted[2] == plain[2]          # the sprite's own transparency is kept
    assert tinted[1] < plain[1] * 0.2     # green is gone


def test_draw_scaled_text(page):
    page.evaluate("__do('draw_scaled_text', {x: 5, y: 6, text: 'Hi', xscale: 2, yscale: 3})")
    cmd = _get(page, "__inst._draw_queue.slice(-1)[0]")
    assert cmd["type"] == "scaled_text" and cmd["text"] == "Hi"
    assert (cmd["xscale"], cmd["yscale"], cmd["x"], cmd["y"]) == (2, 3, 5, 6)


def test_check_keys_and_move(page):
    page.evaluate("(() => { const i = __inst; i.x = 64; i.y = 64; i.hspeed = 0; i.vspeed = 0; return 0; })()")
    page.evaluate("window.game.keys.ArrowUp = true; window.game.keys.ArrowLeft = true")
    page.evaluate("__do('check_keys_and_move', {grid_size: 32, speed: 4})")
    assert _get(page, "[__inst.hspeed, __inst.vspeed]") == [-4, 0]        # left beats up
    page.evaluate("window.game.keys.ArrowLeft = false; __inst.hspeed = 0; __inst.x = 70")
    page.evaluate("__do('check_keys_and_move', {grid_size: 32, speed: 4})")
    assert _get(page, "[__inst.hspeed, __inst.vspeed]") == [0, 0]         # off the grid: nothing


def test_save_and_load_game(page):
    page.evaluate("(() => { const g = window.game; g.score = 42; g.lives = 2; g.globalVariables.k = 7; "
                  "__inst.x = 96; __inst.y = 128; return 0; })()")
    page.evaluate("__do('save_game', {filename: 'a.sav'})")
    page.evaluate("(() => { const g = window.game; g.score = 0; g.lives = 9; g.globalVariables.k = 0; "
                  "__inst.x = 1; __inst.y = 2; return 0; })()")
    page.evaluate("__do('load_game', {filename: 'a.sav'})")
    assert _get(page, "[window.game.score, window.game.lives, window.game.globalVariables.k]") == [42, 2, 7]
    assert _get(page, "[__inst.x, __inst.y]") == [96, 128]


def test_load_without_a_save_changes_nothing(page):
    page.evaluate("window.game.score = 5")
    page.evaluate("__do('load_game', {filename: 'never_saved.sav'})")
    assert _get(page, "window.game.score") == 5


def test_splash_text_uses_a_dialog_and_clear_highscore_is_harmless(page):
    page.evaluate("(() => { window.__said = []; window.game.modalAlert = t => window.__said.push(t); return 0; })()")
    page.evaluate("__do('splash_show_text', {text: 'Hello'})")
    assert _get(page, "window.__said") == ["Hello"]
    page.evaluate("__do('clear_highscore', {})")


def test_splash_image_shows_and_a_click_closes_it(page):
    name = _get(page, "Object.keys(window.game.sprites)[0]")
    page.evaluate(f"__do('splash_show_image', {{image: '{name}'}})")
    assert _get(page, "!!window.game._splash") is True
    page.mouse.click(10, 10)
    page.wait_for_function("!window.game._splash")


def test_show_video_opens_a_new_tab_for_a_url(page):
    page.evaluate("(() => { window.__opened = []; window.open = u => { window.__opened.push(u); }; return 0; })()")
    page.evaluate("__do('show_video', {filename: 'https://example.org/v.mp4'})")
    page.evaluate("__do('show_video', {filename: 'javascript:alert(1)'})")
    assert _get(page, "window.__opened") == ["https://example.org/v.mp4"]


def test_stop_if_no_keys_with_a_grid_always_stops_and_snaps(page):
    page.evaluate("(() => { const i = __inst; i.x = 70; i.y = 61; i.hspeed = 4; i.vspeed = 0; "
                  "window.game.keys.ArrowRight = true; return 0; })()")
    page.evaluate("__do('stop_if_no_keys', {grid_size: 32})")
    assert _get(page, "[__inst.x, __inst.y, __inst.hspeed, __inst.vspeed]") == [64, 64, 0, 0]


def test_stop_if_no_keys_without_a_grid_keeps_the_old_rule(page):
    # One JavaScript turn: between separate evaluate() calls the game loop may run a frame and move
    # the instance by its hspeed (70 -> 74), which made this test fail now and then (2027-01-01).
    assert page.evaluate("""(() => { const i = __inst; i.x = 70; i.hspeed = 4; window.game.keys.ArrowRight = true;
        __do('stop_if_no_keys', {}); return [i.x, i.hspeed]; })()""") == [70, 4]


def test_draw_actions_honour_relative(page):
    page.evaluate("(() => { __inst.x = 100; __inst.y = 50; return 0; })()")
    for action, extra in (("draw_text", {"text": "T"}), ("draw_score", {}), ("draw_lives", {})):
        page.evaluate(f"__do('{action}', {{x: 3, y: 4, relative: true, ...{extra!r}}})".replace("True", "true"))
        cmd = _get(page, "__inst._draw_queue.slice(-1)[0]")
        assert (cmd["x"], cmd["y"]) == (103, 54), action
        page.evaluate(f"__do('{action}', {{x: 3, y: 4, ...{extra!r}}})")
        cmd = _get(page, "__inst._draw_queue.slice(-1)[0]")
        assert (cmd["x"], cmd["y"]) == (3, 4), action


def test_play_sound_volume(page):
    page.evaluate("""(() => { const g = window.game; g.sounds = g.sounds || {};
        g.sounds.zz = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA=';
        return 0; })()""")
    page.evaluate("__do('play_sound', {sound: 'zz', volume: 0.25})")
    assert _get(page, "window.game._audioPool.zz[0].volume") == 0.25


def test_draw_gui_and_room_end_events_fire(page):
    page.evaluate("""(() => { const g = window.game, i = __inst; window.__log = [];
        i.events = Object.assign({}, i.events, {
          draw_gui: {actions: [{action: 'draw_text', parameters: {x: 1, y: 2, text: 'GUI'}}]},
          room_end: {actions: [{action: 'set_variable', parameters: {variable: 'gone', value: 5}}]}});
        const orig = window.__inst.runDrawEvent.bind(i);
        i.runDrawEvent = (ctx) => { window.__log.push(i._guiPass ? 'draw_gui' : 'draw'); return orig(ctx); };
        return 0; })()""")
    page.wait_for_function("window.__log.indexOf('draw_gui') >= 0")
    other = _get(page, "Object.keys(window.game.rooms).find(n => n !== window.game.currentRoom.name) || null")
    if other:
        page.evaluate(f"window.game.changeRoom('{other}')")
        assert _get(page, "__inst.gone") == 5


def test_a_font_asset_sets_the_canvas_font(page):
    page.evaluate("""(() => { const g = window.game;
        g.gameData.assets.fonts = {fnt_big: {font_name: 'Courier New', size: 40, bold: true, italic: true}};
        return 0; })()""")
    page.evaluate("__do('set_draw_font', {font: 'fnt_big'})")
    page.evaluate("__do('draw_text', {x: 1, y: 2, text: 'Hi'})")
    page.evaluate("__do('set_draw_font', {font: ''})")
    page.evaluate("__do('draw_text', {x: 1, y: 2, text: 'Plain'})")
    fonts = page.evaluate("""(() => { const seen = [];
        const ctx = new Proxy(document.createElement('canvas').getContext('2d'), {
          set(t, k, v) { if (k === 'font') seen.push(v); t[k] = v; return true; },
          get(t, k) { const v = t[k]; return typeof v === 'function' ? v.bind(t) : v; } });
        renderDrawCommands(ctx, __inst._draw_queue.slice(-2), window.game);
        return seen; })()""")
    assert fonts == ['italic bold 40px "Courier New", sans-serif', '18px Arial']


def test_draw_lives_scale(page):
    page.evaluate("window.game.lives = 3")
    page.evaluate("__do('draw_lives', {x: 0, y: 0, sprite: Object.keys(window.game.sprites)[0], scale: 2})")
    cmd = _get(page, "__inst._draw_queue.slice(-1)[0]")
    assert cmd["scale"] == 2 and cmd["count"] == 3
    calls = page.evaluate("""(() => { const out = [];
        const ctx = {drawImage: (img, x, y, w, h) => out.push([x, y, w, h]), save() {}, restore() {}};
        const img = window.game.sprites[__inst._draw_queue.slice(-1)[0].sprite];
        renderDrawCommands(ctx, __inst._draw_queue.slice(-1), window.game);
        return [out, img.width, img.height]; })()""")
    out, w, h = calls
    assert [c[2] for c in out] == [2 * w] * 3 and [c[0] for c in out] == [0, 2 * w, 4 * w]


def test_highscore_table_keeps_the_best_ten_and_clears(page):
    page.evaluate("""(() => { const g = window.game; window.__said = []; window.__names = ['Ann', 'Bob', 'Cy'];
        g.modalAlert = t => window.__said.push(t); g.modalPrompt = () => window.__names.shift();
        localStorage.clear(); return 0; })()""")
    for score in (50, 90, 70):
        page.evaluate(f"window.game.score = {score}; __do('show_highscore', {{}})")
    last = _get(page, "window.__said.slice(-1)[0]")
    assert "1. Bob - 90" in last and "2. Cy - 70  <" in last and "3. Ann - 50" in last
    # a zero score, and a game that turns name entry off, add nothing
    page.evaluate("window.game.score = 0; __do('show_highscore', {})")
    page.evaluate("window.game.score = 99; __do('show_highscore', {allow_new_entry: false})")
    assert _get(page, "window.game.loadHighscores().length") == 3
    # the table is kept between visits
    assert _get(page, "JSON.parse(localStorage.getItem(window.game.saveKey('highscores'))).length") == 3
    # eleven entries keep the top ten
    page.evaluate("""(() => { const g = window.game; g.saveHighscores(Array.from({length: 10}, (_, i) => ({name: 'p' + i, score: 100 + i})));
        window.__names = ['Low']; g.score = 5; __do('show_highscore', {}); return 0; })()""")
    assert _get(page, "window.game.loadHighscores().length") == 10 and "Low" not in _get(page, "window.__said.slice(-1)[0]")
    page.evaluate("__do('clear_highscore', {})")
    assert _get(page, "window.game.loadHighscores()") == []
    page.evaluate("window.game.score = 7; window.__said = []; __do('show_highscore', {allow_new_entry: false})")
    assert "7" in _get(page, "window.__said[0]")
