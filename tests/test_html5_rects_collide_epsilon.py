"""HTML5 export — a monster "collided" with the player across two different
grid cells, not touching.

Bug report: in maze_3's HTML5 export, a monster (monster_ud, speed "32/6",
bouncing off walls via `reverse_vertical` on `collision_with_wall_corner`)
killed the player even though the two were visually in different grid rows,
not adjacent. Traced with a real headless-Chromium run (monkeypatching
`GameObject.prototype.executeActions` to log both instances' exact
positions at the moment a `collision_with_monster_*` handler fired): the
monster's bounding box was `y: 352.0000000000007` against the player's
`y: 384` (bbox height 31) — an exact touch at `y=384`, one 32px grid cell
apart, with the monster's position carrying 7e-13 of floating-point drift
from repeatedly adding "32/6" across many frames. `rectsCollide`'s strict
`<`/`>` comparisons were specifically written so merely-touching edges
never count as a collision (see `_movementBlocker`'s own commentary) — but
that 7e-13 overshoot was just enough to flip `384 < 384.0000000000007` from
false to true, reporting a collision between instances in two separate
grid cells that only ever shared an edge.

This is specific to a continuously-moving, non-grid-snapped bounce (the
monster never lands exactly on a round number): the desktop/pygame engine
doesn't hit this, since nothing here forces float positions through any
int-truncating step the way `pygame.Rect` would.

Fixed with a tiny epsilon (1e-6, far above float noise and far below any
real, gameplay-visible overlap) so near-touch floating-point jitter can no
longer flip the strict inequality, while a genuine few-pixel overlap still
fires exactly as before.

Verification tier, per this repo's "no Node in CI" convention: source-level
assertions here. The actual behavioral proof was a real headless Chromium
(Playwright, installed ad hoc) calling `instance.rectsCollide(...)` directly
with the exact coordinates captured from the bug reproduction: an exact
touch (`384` vs `384`) and the real noisy touch (`384` vs
`384.0000000000007`) both now return `false`; a genuine partial overlap
(2.67px in x, observed from the same traced run) still returns `true`.
"""
import re
from pathlib import Path

ENGINE = (Path(__file__).resolve().parent.parent / "export" / "HTML5" / "templates"
          / "engine.js").read_text(encoding="utf-8")


def _method_body(name):
    m = re.search(r"\n    %s\([^)]*\) \{(.*?)\n    \}\n" % re.escape(name), ENGINE, re.S)
    assert m, f"{name} not found"
    return m.group(1)


def test_rects_collide_uses_an_epsilon_tolerance():
    body = _method_body("rectsCollide")
    assert "const EPS = 1e-6;" in body
    assert "overlapX > EPS && overlapY > EPS" in body
    # Not just the old bare strict inequality with no tolerance at all.
    assert "r1.x < r2.x + r2.width && r1.x + r1.width > r2.x" not in body


def test_engine_brace_balance_unaffected():
    assert ENGINE.count("{") == ENGINE.count("}")
    assert ENGINE.count("(") == ENGINE.count(")")
