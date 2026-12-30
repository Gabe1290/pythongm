"""The web editor warns when a collision that STOPS an object is between two non-solid objects.

Neither object being Solid means they do not block each other: the mover stops inside the wall and the next
key press walks it out the other side (the Properties box says so, and ticking Solid clears the warning).
Skipped without Playwright + Chromium (CI has neither); the detection itself is covered by
web/test/solid_check.test.js and the structural checks below.
"""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)
from test_web_list_editor import browser_page  # noqa: F401,E402

sys.path.insert(0, str(ROOT))
I18N = ROOT / "web" / "src" / "i18n"


def test_warning_text_exists_in_every_language_with_its_placeholder():
    files = sorted(I18N.glob("*.js"))
    assert len(files) >= 10
    for f in files:
        m = re.search(r"^\s*solidWarning: '((?:[^'\\]|\\.)+)'", f.read_text(encoding="utf-8"), re.M)
        assert m and "{names}" in m.group(1), f.name


def test_detection_module_is_listed_for_offline_use():
    assert '"src/solid_check.js"' in (ROOT / "web" / "data" / "offline.json").read_text(encoding="utf-8")


def _project(tmp_path):
    from tools.tutorial_reference_projects import Project
    p = Project(tmp_path / "solid", "Solid")
    p.sprite("spr_box", "rect", 32, 32, (200, 200, 200, 255))
    p.obj("obj_wall", "spr_box")                                       # not solid: the mistake
    p.obj("obj_coin", "spr_box")
    p.obj("obj_person", "spr_box", {
        "collision_with_obj_wall": {"target_object": "obj_wall", "actions": [
            {"action": "stop_movement", "parameters": {}}]},
        "collision_with_obj_coin": {"target_object": "obj_coin", "actions": [
            {"action": "destroy_instance", "parameters": {"target": "other"}}]}})
    p.room("room0", 320, 64, [("obj_person", 0, 0), ("obj_wall", 96, 0)])
    p.save()
    z = tmp_path / "solid.zip"
    z.write_bytes(_zip_of(tmp_path / "solid"))
    return z


def _open_object(page, name):
    page.locator("#assets section[data-kind=objects] li", has_text=name).first.click()
    page.wait_for_function(f"window.pygmWeb.editor && window.pygmWeb.editor.name === '{name}'")


@pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
def test_warning_shows_and_clears_when_the_wall_is_made_solid(site, tmp_path, browser_page):  # noqa: F811
    page = browser_page
    page.set_viewport_size({"width": 1500, "height": 1000})
    page.goto(site + "?lang=en")
    page.set_input_files("#file", str(_project(tmp_path)))
    page.wait_for_selector("#assets section[data-kind=objects]")

    _open_object(page, "obj_person")
    warning = page.locator("#objectProps .solidWarning")
    assert warning.count() == 1
    assert "obj_wall" in warning.inner_text() and "obj_coin" not in warning.inner_text()
    assert "⚠" in page.inner_text("#propsToggle")

    _open_object(page, "obj_wall")                                     # the other side sees it too
    assert page.locator("#objectProps .solidWarning").count() == 1
    page.locator("#objectProps input[data-prop=solid]").check()
    page.wait_for_function("window.pygmWeb.project.assets().get('objects', 'obj_wall').solid === true")
    assert page.locator("#objectProps .solidWarning").count() == 0
    _open_object(page, "obj_person")
    assert page.locator("#objectProps .solidWarning").count() == 0
    assert "⚠" not in page.inner_text("#propsToggle")

    _open_object(page, "obj_coin")                                     # a coin: nothing stops, no warning
    assert page.locator("#objectProps .solidWarning").count() == 0
