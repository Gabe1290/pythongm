"""HTML5 export — `_collision_other` stayed set after the collision handler
that set it had already finished running.

Found while verifying raycast_2/raycast_3's HTML5 export after the
maze_3 `rectsCollide` epsilon fix (same session): instrumenting
`GameObject.prototype.executeActions` to log the active collision partner
on every call (not just within a genuine collision) produced large,
negative, clearly-bogus "overlap" values on instances that were nowhere
near each other — because `_collision_other` was left pointing at a long-
past collision partner, and anything that happened to run `executeActions`
afterwards (unrelated step/keyboard events, or another instance's own
collision handler) inherited it.

Desktop already guards against exactly this: `runtime/action_executor.py`'s
`execute_collision_event` sets `self._collision_other = other_instance`
then clears it back to `None` in a `finally` block right after the handler
runs, with its own comment explaining why (a deferred create event running
with stale collision context resolved `self.hspeed`/`vspeed` to the wrong
pair's captured speeds — bug L29). The HTML5 export's `checkCollisions`
(the normal per-frame overlap path) and `_fireBlockedCollision` (the
blocked-movement path) set the same field but never cleared it, so any
LATER unrelated action referencing `other` (`other.x`, a `target: "other"`
destroy, etc.) could silently act on a stale instance instead of correctly
seeing no active collision.

Fixed by clearing `this._collision_other = null` (and, in
`_fireBlockedCollision`, `other._collision_other = null`) right after each
handler's `executeActions` call returns — mirroring desktop's `finally`
block exactly, alongside the existing `this._collision_speeds = null`
reset that was already there.

Verification tier, per this repo's "no Node in CI" convention: source-level
assertions here. The actual behavioral proof was a real headless Chromium
(Playwright) run: forcing a genuine player/monster collision
(`player.checkCollisions(game)` with both at the same position) then
reading `player._collision_other` immediately afterwards returned the
monster's name against the pre-fix engine.js and `null` against the fixed
one.
"""
import re
from pathlib import Path

ENGINE = (Path(__file__).resolve().parent.parent / "export" / "HTML5" / "templates"
          / "engine.js").read_text(encoding="utf-8")


def _method_body(name):
    m = re.search(r"\n    %s\([^)]*\) \{(.*?)\n    \}\n" % re.escape(name), ENGINE, re.S)
    assert m, f"{name} not found"
    return m.group(1)


def test_check_collisions_clears_collision_other_after_each_handler():
    body = _method_body("checkCollisions")
    # The set and the clear must both be present, in that order, inside the
    # same per-collision loop (not just anywhere in the method).
    loop = body.split("Second pass:", 1)[1]
    set_idx = loop.index("this._collision_other = collision.other;")
    clear_idx = loop.index("this._collision_other = null;")
    assert set_idx < clear_idx


def test_fire_blocked_collision_clears_both_sides():
    body = _method_body("_fireBlockedCollision")
    mine_set = body.index("this._collision_other = other;")
    mine_clear = body.index("this._collision_other = null;")
    assert mine_set < mine_clear

    theirs_set = body.index("other._collision_other = this;")
    theirs_clear = body.index("other._collision_other = null;")
    assert theirs_set < theirs_clear


def test_engine_brace_balance_unaffected():
    assert ENGINE.count("{") == ENGINE.count("}")
    assert ENGINE.count("(") == ENGINE.count(")")
