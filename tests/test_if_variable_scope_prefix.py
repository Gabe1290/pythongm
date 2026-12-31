"""The "if variable" condition understands `global.` / `self.` / `other.` prefixes (web audit F4).

Set Variable and Test Variable split a typed `global.score` into a scope; the If-condition's variable
compare did not, so on desktop (`getattr(instance, 'global.score')`) and in the HTML5 engine
(`this['global.score']`) it always read 0 and a check such as `global.score >= 10` was never true.
Kivy already honoured the prefixes. Always runs: desktop. On the dev box (Playwright + Chromium) the
HTML5 engine is driven too.
"""
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pygame
pygame.init()

from runtime.action_executor import ActionExecutor


class _Runner:
    def __init__(self):
        self.global_variables = {"score": 12}
        self.current_room = None


class _Inst:
    x = 0
    y = 0

    def __init__(self, **attrs):
        self.__dict__.update(attrs)


def _holds(variable, operator, value, instance=None, other=None, runner=True):
    ex = ActionExecutor()
    ex.game_runner = _Runner() if runner else None
    ex._collision_other = other
    return ex._evaluate_if_condition(instance or _Inst(hp=3), "variable_compare",
                                     {"variable": variable, "operator": operator, "value": value})


def test_global_prefix_reads_the_global():
    assert _holds("global.score", ">=", "10") is True
    assert _holds("global.score", "<", "10") is False
    assert _holds("global.missing", "==", "0") is True          # unset reads 0, like everywhere else


def test_self_prefix_and_bare_name_read_the_instance():
    assert _holds("self.hp", "==", "3") is True
    assert _holds("hp", "==", "3") is True
    assert _holds("sel.hp", "==", "3") is True


def test_other_prefix_reads_the_collision_partner():
    assert _holds("other.hp", "==", "7", other=_Inst(hp=7)) is True
    assert _holds("other.hp", "==", "0", other=None) is False   # no partner: nothing to compare


def test_global_without_a_game_runner_is_zero_not_a_crash():
    assert _holds("global.score", "==", "0", runner=False) is True


# -- HTML5 (dev box only) ---------------------------------------------------------------

@pytest.fixture(scope="module")
def page():
    sync_api = pytest.importorskip("playwright.sync_api")
    from export.HTML5.html5_exporter import HTML5Exporter
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        out = Path(tempfile.mkdtemp(prefix="html5_ifvar_")) / "out"
        out.mkdir(parents=True)
        assert HTML5Exporter().export(ROOT / "examples" / "maze_1", out)
        pg = browser.new_page(viewport={"width": 900, "height": 700})
        pg.goto(next(out.glob("*.html")).as_uri())
        pg.wait_for_function("window.game && window.game.currentRoom && window.game.currentRoom.instances.length > 10",
                             timeout=20000)
        yield pg
        browser.close()


def test_html5_if_variable_prefixes(page):
    r = page.evaluate("""(() => {
        const g = window.game, i = g.currentRoom.instances[0], j = g.currentRoom.instances[1];
        g.globalVariables.score = 12; i.hp = 3; j.hp = 7; i._collision_other = j;
        const q = (variable, operator, value) => i.evaluateCondition(
            {action: 'if_condition', parameters: {condition_type: 'variable_compare', variable, operator, value}}, g);
        const out = {
            globalYes: q('global.score', '>=', '10'), globalNo: q('global.score', '<', '10'),
            selfYes: q('self.hp', '==', '3'), bare: q('hp', '==', '3'),
            otherYes: q('other.hp', '==', '7'),
        };
        i._collision_other = null;
        out.otherNone = q('other.hp', '==', '0');
        return out;
    })()""")
    assert r == {"globalYes": True, "globalNo": False, "selfYes": True, "bare": True, "otherYes": True,
                 "otherNone": False}
