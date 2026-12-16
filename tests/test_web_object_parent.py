"""The web object editor's Parent setting (docs/WEB_LESSONS_PLAN.md L4): a drop-down beside Sprite.

Only objects that make no loop are offered; the choice is saved as the object's "parent", which the desktop
loads; and in Play a collision event with the parent fires for its children (lesson 4's bricks).
Skipped without Playwright + Chromium (CI has neither).
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_object_editor import _saved  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
sys.path.insert(0, str(ROOT))


def _project(tmp_path):
    """obj_base (no sprite), obj_brick (solid, no parent yet) and a ball that scores on hitting obj_base."""
    from tools.tutorial_reference_projects import Project
    p = Project(tmp_path / "parents", "Parents")
    p.sprite("spr_box", "rect", 32, 32, (200, 200, 200, 255))
    p.obj("obj_base")
    p.obj("obj_other")
    p.obj("obj_brick", "spr_box", solid=True)
    p.obj("obj_ball", "spr_box", {
        "create": {"actions": [{"action": "set_hspeed", "parameters": {"speed": 4}}]},
        "collision_with_obj_base": {"target_object": "obj_base", "actions": [
            {"action": "set_score", "parameters": {"value": 10, "relative": True}},
            {"action": "destroy_instance", "parameters": {"target": "other"}}]}})
    p.room("room0", 320, 64, [("obj_ball", 0, 0), ("obj_brick", 96, 0)])
    p.save()
    z = tmp_path / "parents.zip"
    z.write_bytes(_zip_of(tmp_path / "parents"))
    return z


def _open_object(page, name):
    page.locator("#assets section[data-kind=objects] li", has_text=name).first.click()
    page.wait_for_function(f"window.pygmWeb.editor && window.pygmWeb.editor.name === '{name}'")
    return page.locator("#objectProps select[data-prop=parent]")


def _choices(select):
    """The offered values, (none) first, the objects in any order (they follow the project's order)."""
    values = select.locator("option").evaluate_all("os => os.map(o => o.value)")
    return values[:1] + sorted(values[1:])


def test_parent_choices_saving_and_play(site, tmp_path, browser_page):
    page = browser_page
    page.set_viewport_size({"width": 1500, "height": 1000})
    page.goto(site + "?lang=en")
    page.set_input_files("#file", str(_project(tmp_path)))
    page.wait_for_selector("#assets section[data-kind=objects]")

    parent = _open_object(page, "obj_brick")
    assert page.locator("#objectProps label", has=page.locator("select[data-prop=parent]")).inner_text().startswith("Parent")
    assert _choices(parent) == ["", "obj_ball", "obj_base", "obj_other"]           # never itself
    parent.select_option("obj_base")
    page.wait_for_function("window.pygmWeb.project.assets().get('objects', 'obj_brick').parent === 'obj_base'")
    assert "obj_base" in page.locator("#properties").inner_text()                  # the pane shows it

    # obj_base's choices leave out its child: obj_brick -> obj_base -> obj_brick would be a loop
    assert _choices(_open_object(page, "obj_base")) == ["", "obj_ball", "obj_other"]
    other = _open_object(page, "obj_other")
    other.select_option("obj_brick")                                               # obj_other -> obj_brick -> obj_base
    assert _choices(_open_object(page, "obj_base")) == ["", "obj_ball"]

    # (none) takes the parent away again
    other = _open_object(page, "obj_other")
    other.select_option("")
    page.wait_for_function("!('parent' in window.pygmWeb.project.assets().get('objects', 'obj_other'))")

    # Play: the ball hits the brick, and the collision event with its parent fires
    page.click("#closeEditor")
    page.click("#play")
    page.wait_for_selector("#game iframe")
    game = page.locator("#game iframe").element_handle().content_frame()
    game.wait_for_function("window.game && game.score === 10", timeout=15000)
    page.click("#stop")

    # Saved, the desktop loads the parent
    files = _saved(page, tmp_path)
    out = tmp_path / "saved"
    for name, data in files.items():
        (out / name).parent.mkdir(parents=True, exist_ok=True)
        (out / name).write_bytes(data)
    from core.project_manager import ProjectManager
    manager = ProjectManager()
    assert manager.load_project(out)
    objects = manager.current_project_data["assets"]["objects"]
    assert objects["obj_brick"]["parent"] == "obj_base"
    assert not objects["obj_other"].get("parent")


def test_the_choices_never_make_a_loop(site, browser_page):
    """parentChoices on its own, through the page's own module: chains, loops already in a file, and itself."""
    page = browser_page
    page.goto(site + "?lang=en")
    got = page.evaluate("""async () => {
      const { parentChoices } = await import('./src/object_parent.js');
      const parents = { b: 'a', c: 'b', x: 'y', y: 'x' };              // x <-> y: a loop already in a file
      const of = (n) => parents[n] || '';
      const names = ['a', 'b', 'c', 'd', 'x', 'y'];
      return Object.fromEntries(names.map((n) => [n, parentChoices(n, names, of)]));
    }""")
    assert got["a"] == ["d", "x", "y"]                  # not b or c, its descendants
    assert got["b"] == ["a", "d", "x", "y"]             # not c
    assert got["c"] == ["a", "b", "d", "x", "y"]
    assert got["d"] == ["a", "b", "c", "x", "y"]
    assert got["x"] == ["a", "b", "c", "d"]             # y already leads back to x
