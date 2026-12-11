"""HTML5 export — `show_message`/`if_question` showed a literal `#` instead
of a line break.

Bug report: exporting maze_4 (and identically maze_3/raycast_2/raycast_3's
`obj_goal*`) to HTML5, the exit's `show_message` action
(``"message": "CONGRATULATIONS#You finished all levels."``) popped a native
browser `alert()` reading the literal text `CONGRATULATIONS#You finished all
levels.` instead of two lines. GameMaker's convention — already implemented
on desktop (`runtime/game_runner.py`'s `expand_hash_newlines`, used by both
the `show_message` and `show_question` dialog paths) — is that a bare `#` in
a display string starts a new line, while an escaped `\#` is a literal `#`.
`expand_hash_newlines` was referenced nowhere under `export/` before this
fix: the HTML5 export's `modalAlert`/`modalConfirm` (the single choke point
`show_message`/`display_message` and `if_question` both route through) built
the native `alert()`/`confirm()` straight from the raw parameter string.

Fixed with a new `expandHashNewlines(text)` helper (ported from the desktop
Python original, including the `\#` escape) called from both `modalAlert`
and `modalConfirm` before the native dialog opens.

Verification tier, per this repo's "no Node in CI" convention: source-level
assertions here. The actual behavioral proof was a real headless Chromium
(Playwright, installed ad hoc, not a project dependency) loading the real
exported maze_4 game and intercepting the native dialog via
`page.on("dialog", ...)`: `window.game.modalAlert('FÉLICITATIONS#Tu as
terminé tous les niveaux !!!')` produced a dialog reading
`'FÉLICITATIONS\nTu as terminé tous les niveaux !!!'` (no literal `#`, a
real newline), and `window.game.modalAlert('3 \\# 4 # next line')` produced
`'3 # 4 \n next line'` (the escaped `#` survives literally; the bare `#`
after it still becomes a newline).
"""
import re
from pathlib import Path

ENGINE = (Path(__file__).resolve().parent.parent / "export" / "HTML5" / "templates"
          / "engine.js").read_text(encoding="utf-8")


def _function_body(name):
    m = re.search(r"^function " + re.escape(name) + r"\([^)]*\)\s*\{(.*?)\n\}",
                  ENGINE, re.S | re.M)
    assert m, f"{name} not found"
    return m.group(1)


def _method_body(name):
    m = re.search(r"\n    %s\([^)]*\) \{(.*?)\n    \}\n" % re.escape(name), ENGINE, re.S)
    assert m, f"{name} not found"
    return m.group(1)


def test_expand_hash_newlines_exists_and_handles_the_escape():
    body = _function_body("expandHashNewlines")
    # Escaped '\#' is checked (and consumed two chars) before a bare '#'.
    assert "text[i] === '\\\\' && text[i + 1] === '#'" in body
    assert "out += '#';" in body
    assert "out += '\\n';" in body


def test_modal_alert_and_confirm_expand_before_the_native_dialog():
    alert_body = _method_body("modalAlert")
    assert "alert(expandHashNewlines(message));" in alert_body

    confirm_body = _method_body("modalConfirm")
    assert "confirm(expandHashNewlines(message));" in confirm_body


def test_engine_brace_balance_unaffected():
    assert ENGINE.count("{") == ENGINE.count("}")
    assert ENGINE.count("(") == ENGINE.count(")")
