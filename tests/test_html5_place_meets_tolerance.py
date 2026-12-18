"""HTML5: check_empty must not count float-noise overlaps (maze_3's monster_all bouncing up and down).

Movement already ignores overlaps under 1e-6 px (rectsCollide), but placeMeetsCollision -- what check_empty and
check_collision use -- compared strictly. A monster at x = 31.9999999 (416 - 72 * 5.3333... is not exactly 32) "hit" the
border wall it was only touching, so the "turn, else reverse" handler sometimes found the turn blocked and reversed:
a monster_all could patrol one column for ever. The desktop engine keeps integer-clean positions, so it turns.
"""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")


def test_place_meets_collision_uses_the_same_tolerance_as_rects_collide():
    m = re.search(r"\n    placeMeetsCollision\(.*?\n    \}\n", ENGINE, re.S)
    assert m, "placeMeetsCollision not found"
    body = m.group(0)
    assert "PLACE_EPS = 1e-6" in body
    assert body.count("PLACE_EPS") >= 5          # declared once, used on all four edges
    assert re.search(r"const EPS = 1e-6;", ENGINE)   # rectsCollide's, the value this one must equal


def _browser_ok():
    try:
        from test_web_app_browser import _browser_ok as ok
        return ok()
    except Exception:
        return False


@pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
def test_touching_a_wall_by_float_noise_is_not_a_hit(tmp_path):
    from playwright.sync_api import sync_playwright
    from export.HTML5.html5_exporter import HTML5Exporter

    out = tmp_path / "maze_3"
    assert HTML5Exporter().export(ROOT / "examples" / "maze_3", out, {"language": "en"})
    page_file = next(out.glob("*.html"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(page_file.as_uri())
        page.wait_for_function("window.game && window.game.currentRoom", timeout=30000)
        page.evaluate("window.game.changeRoom('room3')")
        result = page.evaluate("""() => {
          const g = window.game;
          const m = g.currentRoom.instances.find(i => i.name === 'monster_all' && i.x === 32 && i.y === 96)
                 || g.currentRoom.instances.find(i => i.name === 'monster_all');
          const y = m.y + 5.333;
          return {
            touching: m.placeMeetsCollision(32 - 1e-9, y, 'solid', g),   // 1e-9 px into the border wall: noise
            noise: m.placeMeetsCollision(32 - 5e-7, y, 'solid', g),
            really: m.placeMeetsCollision(30, y, 'solid', g),             // 2 px into it: a real hit
          };
        }""")
        browser.close()
    assert result["touching"] is False and result["noise"] is False
    assert result["really"] is True
