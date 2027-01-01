"""HTML5 export -- a key held while an alert()/confirm() opened stayed "down".

The browser hands the player's keyup to the dialog, not to the game, so after
a show_message (raycast_2: "collect all the gems" at the exit) the held Up
arrow was still in ``keys`` and its held-key event fired every frame: the view
walked forward until it hit a wall. Desktop's modal dialogs drop the held key
silently for the same reason (``_release_held_key_silent``, audit M54).

No JS engine in CI, so this is source-level: every blocking dialog goes through
``modalAlert`` / ``modalConfirm``, which call ``releaseHeldKeys`` after the
dialog and fire no release events.
"""
import re
from pathlib import Path

ENGINE = (Path(__file__).resolve().parent.parent / "export" / "HTML5" / "templates"
          / "engine.js").read_text(encoding="utf-8")


def _method_body(name):
    m = re.search(r"\n    %s\([^)]*\) \{(.*?)\n    \}\n" % re.escape(name), ENGINE, re.S)
    assert m, f"{name} not found"
    return m.group(1)


def test_no_bare_blocking_dialog_outside_the_helpers():
    text = ENGINE
    for name in ("modalAlert", "modalConfirm", "modalPrompt"):
        text = text.replace(_method_body(name), "")
    code = re.sub(r"//[^\n]*", "", text)
    assert not re.search(r"(?<![\w.])(alert|confirm|prompt)\(", code), \
        "a blocking dialog bypasses modalAlert/modalConfirm"


def test_helpers_release_keys_after_the_dialog():
    for name, call in (("modalAlert", "alert("), ("modalConfirm", "confirm("), ("modalPrompt", "prompt(")):
        body = _method_body(name)
        assert body.index(call) < body.index("this.releaseHeldKeys()"), name
    assert "return answer" in _method_body("modalConfirm")


def test_release_is_silent_and_clears_pressed_state():
    body = _method_body("releaseHeldKeys")
    assert "this.keys[key] = false" in body
    assert "this.keysPressed = {}" in body
    assert "keysReleased" not in body       # no keyboard_release events fire


def test_every_dialog_site_uses_the_helpers():
    assert ENGINE.count("game.modalConfirm(") == 2   # if_question, test_question
    assert ENGINE.count("game.modalAlert(") == 5     # show_message, show_info, splash_show_text, game over, high score
