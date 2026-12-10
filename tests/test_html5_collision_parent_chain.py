"""HTML5 export — maze_3 monsters flew straight through walls and off-room.

Bug report: running maze_3's HTML5 export, the patrolling monster objects
(monster_ud/monster_lr/monster_all) never bounced off walls and sailed off
the edge of the room forever. Reproduced with a real headless-Chromium run
of the exported game (`window.game.changeRoom('room3')`, then stepping the
room's real `step()` loop): on the Python/pygame engine the same monsters
stay bounded and bounce correctly (verified via a real `GameRunner` run of
the same room); on the pre-fix HTML5 export they left the room and never
stopped. Two independent, stacked bugs, both fixed here:

1. `start_moving_direction`'s `speed` parameter ("32/6" in maze_3's monster
   objects) was parsed with a bare `parseFloat()`, which stops at the first
   non-numeric character and returned 32 instead of 32/6 ~= 5.33 -- six
   times too fast. Fixed by routing it through the existing `parseNumParam`
   helper (already used by every other numeric action parameter that needs
   expression support), which correctly evaluates `32/6`.

2. Even at the correct speed, the monsters still escaped: their only
   authored handler is `collision_with_wall_corner`, and maze_2/3/4's
   `wall_horizontal`/`wall_vertical`/`obj_door`/`obj_hole`/`obj_block` (and
   plateforme_*'s `obj_brique_h`/`_v`/`_c`/`obj_marqueur`) all declare
   `"parent": "wall_corner"` / `"parent": "obj_brique"` -- GameMaker-style
   object inheritance, so a `collision_with_wall_corner` handler must also
   match instances of those child object types (this is exactly what the
   desktop runtime's `GameRunner._object_matches_target` /
   `_resolve_collision_event` do, walking the `parent` chain). engine.js had
   NO parent-chain handling anywhere (`grep -n parent engine.js` turned up
   nothing but an unrelated comment) -- every collision-event lookup used an
   exact `collision_with_<other.name>` string match, so a monster's
   movement was never blocked by a plain (non-corner) wall tile and its
   collision actions never ran against one either.

   Fixed with a single shared helper, `resolveCollisionEvent(events,
   otherName, game)`, mirroring desktop's `_resolve_collision_event`
   (capped at 10 parent levels), used at all three sites that previously
   did a literal lookup: `_collisionEventExistsWith` (movement-blocking
   existence check), `_fireBlockedCollision` (the actual handler lookup run
   after a blocked move), and `checkCollisions` (the normal post-move
   overlap-firing path).

Verification tier, per this repo's "no Node in CI" convention (matching
test_html5_room_actions.py / test_html5_solid_movement_blocking.py):
source-level assertions here. The actual behavioral proof was a real
headless Chromium (Playwright, installed ad hoc for this session, not a
project dependency) driving the real exported maze_3 game: pre-fix, all six
room3 monsters left the room's 480x512 bounds within 1-2 seconds and never
returned; post-fix, all six stayed within bounds (approximately x/y in
[32, 416], matching the wall thickness) for a 15-second run, bouncing back
and forth exactly like a parallel real-GameRunner (pygame) run of the same
room.
"""
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

ENGINE = (REPO_ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")


def _method_body(name):
    m = re.search(r"    " + re.escape(name) + r"\([^)]*\)\s*\{(.*?)\n    \}",
                  ENGINE, re.S)
    assert m, f"{name} not found"
    return m.group(1)


def _function_body(name):
    m = re.search(r"^function " + re.escape(name) + r"\([^)]*\)\s*\{(.*?)\n\}",
                   ENGINE, re.S | re.M)
    assert m, f"{name} not found"
    return m.group(1)


def test_start_moving_direction_speed_supports_expressions():
    # Bug 1: a bare parseFloat("32/6") silently truncates to 32.
    case_body = ENGINE.split("case 'start_moving_direction':", 1)[1].split(
        "case 'set_variable':", 1)[0]
    assert "parseFloat(params.speed)" not in case_body
    assert "const moveSpeed = parseNumParam(params.speed, this, 0);" in case_body


def test_resolve_collision_event_exists_and_walks_parent_chain():
    body = _function_body("resolveCollisionEvent")
    # Exact match tried first (cheap, and correct even with no gameData).
    assert "const direct = 'collision_with_' + otherName;" in body
    assert "if (events[direct]) return direct;" in body
    # Then walks the `parent` chain, capped to avoid a cyclic parent hanging.
    assert "for (let i = 0; i < 10; i++)" in body
    assert "objects[current] && objects[current].parent" in body


def test_collision_event_exists_with_uses_resolver_both_directions():
    body = _method_body("_collisionEventExistsWith")
    assert "resolveCollisionEvent(this.events, other.name, game)" in body
    assert "resolveCollisionEvent(other.events, this.name, game)" in body


def test_fire_blocked_collision_uses_resolver_both_sides():
    # Not just existence -- the actual handler lookup must resolve through
    # the parent chain too, or blocking stops the monster but its bounce
    # action never runs (frozen in place instead of turning).
    body = _method_body("_fireBlockedCollision")
    assert "resolveCollisionEvent(this.events, other.name, game)" in body
    assert "resolveCollisionEvent(other.events, this.name, game)" in body


def test_check_collisions_uses_resolver_for_the_overlap_path():
    body = _method_body("checkCollisions")
    assert "resolveCollisionEvent(this.events, other.name, game)" in body
    # No more literal-only lookup for the normal post-move overlap path.
    assert "`collision_with_${other.name}`" not in body


def test_engine_brace_balance_unaffected():
    assert ENGINE.count("{") == ENGINE.count("}")
    assert ENGINE.count("(") == ENGINE.count(")")
