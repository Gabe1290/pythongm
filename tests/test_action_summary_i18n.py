"""The events list's second column (the parameter summary) reads in the IDE language
(docs/OPEN_WORK_2026-11-22.md U1).

The summary reads "Label: value" in every language (English too, since 2026-12-23); the
parameter labels and drop-down words come from the IDE language, and the fixed words ("with:", "then:")
come from the catalogues. A real offscreen QApplication, no pytest-qt.
"""
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from conftest import skip_without_pyside6  # noqa: E402

pytestmark = skip_without_pyside6


@pytest.fixture
def lang(monkeypatch):
    # Loads the catalogues without sending LanguageChange to every widget: late in one long
    # pytest process that walk can reach a widget an earlier test freed and segfault (it killed
    # CI's first chunk three times on 2027-01-01, in this fixture's teardown).
    from conftest import use_language_without_widget_walk
    use = use_language_without_widget_walk(monkeypatch)
    yield use
    use.drop()


def _fmt(action, params):
    from editors.object_editor.object_actions_formatter import ActionParametersFormatter
    return ActionParametersFormatter.format_action_parameters(action, params)


def test_french_shows_labels_and_words(lang):
    lang("fr")
    out = _fmt("set_hspeed", {"speed": 4})
    assert "Vitesse" in out and "speed=" not in out, out
    assert _fmt("if_collision_at", {"object_type": "solid", "x": "0", "y": "0"}).startswith("avec : solide"), \
        _fmt("if_collision_at", {"object_type": "solid", "x": "0", "y": "0"})
    assert "alors : 1, sinon : 0" in _fmt("if_collision_at", {"object_type": "any", "then_actions": [{}]})
    assert _fmt("show_message", {"message": "Hi", "message_translations": {"fr": "Salut"}}).endswith("[1 traduction]")


def _old_formatter():
    old_src = subprocess.run(["git", "show", "f01d3d7a:editors/object_editor/object_actions_formatter.py"],
                             cwd=ROOT, capture_output=True, text=True)
    if old_src.returncode != 0:
        pytest.skip("previous version not in this checkout")
    spec = importlib.util.spec_from_loader("old_formatter", loader=None)
    old = importlib.util.module_from_spec(spec)
    exec(old_src.stdout, old.__dict__)
    return old.ActionParametersFormatter


def test_english_special_summaries_are_unchanged(lang):
    """The hand-written summaries (if_collision_at, if_can_push, push_object, move_to_position,
    move_grid, transform_to) read exactly as before."""
    lang("en")
    old = _old_formatter()
    special = [("if_collision_at", {"object_type": "solid", "x": "self.x + 32", "y": "self.y", "then_actions": [1]}),
               ("if_can_push", {"object_type": "box"}), ("push_object", {"target": "other", "check_collision": False}),
               ("move_to_position", {"x": "1", "y": "2", "smooth": True}),
               ("move_grid", {"direction": "left", "grid_size": 16}), ("transform_to", {"object_name": "obj_a"})]
    for name, params in special:
        assert _fmt(name, params) == old.format_action_parameters(name, params), name


# The default summary reads "Label: value" (2026-12-23), not the code-like "key=value" it was.

def test_english_shows_the_dialog_labels_not_the_keys(lang):
    lang("en")
    assert _fmt("set_alarm", {"alarm_number": 0, "steps": 40}) == "Alarm Number: 0, Steps: 40"
    assert _fmt("set_hspeed", {"speed": 4}) == "Horizontal Speed: 4"


def test_yes_no_settings_are_ticks(lang):
    lang("en")
    assert _fmt("jump_to_position", {"x": "-200", "y": "0", "relative": True}) == "X: -200, Y: 0, Relative: \u2713"
    assert _fmt("create_instance", {"object": "obj_a", "x": 1, "y": 2, "relative": False}).endswith(
        "Relative: \u2717")


def test_empty_values_are_left_out(lang):
    lang("en")
    assert _fmt("set_window_caption", {"show_score": True, "caption": ""}) == "Show Score: \u2713"
    assert _fmt("draw_text", {"text": "Hi", "x": None, "y": 3}) == "Text: Hi, Y: 3"


def test_applies_to_reads_as_on_the_block(lang):
    lang("en")
    assert _fmt("change_instance", {"target": "object", "target_object": "obj_bomb", "object": "obj_explosion",
                                    "perform_events": True}) == \
        "Applies to: obj_bomb, Change Into: obj_explosion, Perform Events: \u2713"
    assert _fmt("destroy_instance", {"target": "other"}) == "Applies to: other"
    for itself in ("self", "sel", ""):
        assert _fmt("destroy_instance", {"target": itself, "target_object": ""}) == "", itself


def test_a_network_recipient_is_not_applies_to(lang, monkeypatch):
    """send_network_message declares its own "target" (who receives it): shown as that parameter."""
    from events import plugin_loader
    monkeypatch.setattr(plugin_loader, "is_extension_enabled", lambda folder, default=True: True)
    plugin_loader.load_all_plugins()
    from events.action_types import get_action_type
    assert get_action_type("send_network_message") is not None
    lang("en")
    out = _fmt("send_network_message", {"target": "other", "message": "hi"})
    assert "Applies to" not in out and "other" in out, out


def test_a_key_without_a_label_becomes_words(lang):
    lang("en")
    assert _fmt("set_hspeed", {"speed": 1, "target_object_kind": "x"}).endswith("Target object kind: x")


def test_french_punctuation_and_words(lang):
    lang("fr")
    assert _fmt("set_alarm", {"alarm_number": 0, "steps": 40}) == "Num\u00e9ro d'alarme : 0, \u00c9tapes : 40"
    assert _fmt("change_instance", {"target": "object", "target_object": "obj_bomb"}) == \
        "S'applique \u00e0 : obj_bomb"
    assert _fmt("destroy_instance", {"target": "other"}) == "S'applique \u00e0 : l'autre"


def test_every_action_with_its_defaults_formats(lang):
    """No action's default parameters make the summary fail, in English or French."""
    from events.plugin_loader import load_all_plugins
    load_all_plugins()
    from events.action_types import ACTION_TYPES
    for code in ("en", "fr"):
        lang(code)
        for name, action in ACTION_TYPES.items():
            out = _fmt(name, {p.name: p.default_value for p in action.parameters})
            assert isinstance(out, str) and "=True" not in out and "=False" not in out, (code, name, out)
    assert len(ACTION_TYPES) > 100


def test_a_list_value_reads_as_words(lang):
    """A multi-choice value is a list (Start Moving's directions): words, not a Python list."""
    lang("en")
    assert _fmt("start_moving_direction", {"directions": ["left", "right"], "speed": 4}) == \
        "Directions: left, right, Speed: 4"
    lang("fr")
    assert _fmt("start_moving_direction", {"directions": ["left"]}).startswith("Directions : gauche"), \
        _fmt("start_moving_direction", {"directions": ["left"]})
