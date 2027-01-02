#!/usr/bin/env python3
"""
Kivy Exporter for PyGameMaker IDE
Exports projects to Kivy format for mobile deployment
"""

import ast
import re
from typing import Dict

from core.logger import get_logger
logger = get_logger(__name__)


# Names the runtime's _eval_bool_expression resolves WITHOUT an instance
# prefix that we must NOT rewrite to self.<name>: the binding (self/other),
# Python constants, and the four callables the runtime exposes.
_EXPR_LEAVE_BARE = frozenset({
    'self', 'other', 'True', 'False', 'None',
    'abs', 'min', 'max', 'round',
    # resolve_global_refs substitutes `__import__('main').get_global(...)` into
    # the expression text BEFORE it is parsed here, so unlike _EXPR_GLOBAL_MAP
    # (whose replacements this transformer builds itself and never revisits)
    # the builtin arrives as an ordinary Name. Without this it was bound to
    # `self.__import__`, and every condition touching a global raised
    # AttributeError at runtime.
    '__import__',
})

# Game-global names the runtime resolves from the GameRunner / current room,
# mapped to their Kivy-export equivalents. score/lives/health go through the
# main module's getters, imported lazily via __import__('main') — the same
# circular-import-safe, call-time pattern the set_score/goto_room actions use
# (a plain `from main import` at object-module top can deadlock the import
# graph). room_width/height read the scene widget's size.
_EXPR_GLOBAL_MAP = {
    'score': "__import__('main').get_score()",
    'lives': "__import__('main').get_lives()",
    'health': "__import__('main').get_health()",
    'room_width': 'self.scene.width',
    'room_height': 'self.scene.height',
}

# Named-key -> Kivy keycode. The single source of truth for both
# if_key_pressed's condition codegen below (needs the keycode baked in as a
# literal INT at export time) and GameObject._check_key's `keyboard.check()`
# binding for execute_code/execute_script (kivy_exporter.py's
# _generate_base_object imports this dict and embeds a repr() of its items
# into the generated base_object.py at export time — not a hand-maintained
# second copy).
_KIVY_KEY_NAME_TO_CODE = {
    'right': 275, 'left': 276, 'up': 273, 'down': 274,
    'space': 32, 'enter': 13, 'return': 13, 'escape': 27,
    'backspace': 8, 'tab': 9,
}


class _SelfNameResolver(ast.NodeTransformer):
    """Rewrite bare instance/custom variable names in an author expression to
    self.<name>, so exported conditions resolve them the way the IDE runtime's
    _eval_bool_expression does (it evaluates against a namespace seeded with
    the instance's attributes). Without this, a condition such as
    ``vspeed > 0 and y < other.y+8`` exports as a literal ``if`` whose bare
    ``vspeed`` / ``y`` raise NameError at runtime."""

    def visit_Name(self, node):
        if not isinstance(node.ctx, ast.Load) or node.id in _EXPR_LEAVE_BARE:
            return node
        if node.id in _EXPR_GLOBAL_MAP:
            new = ast.parse(_EXPR_GLOBAL_MAP[node.id], mode='eval').body
        elif node.id == 'vspeed':
            # The export stores vspeed in Kivy's (sign-flipped) Y space, so
            # compare the GameMaker-space value — same convention the
            # test_variable conditional uses (-(self.vspeed)).
            new = ast.parse('-(self.vspeed)', mode='eval').body
        else:
            new = ast.Attribute(
                value=ast.Name(id='self', ctx=ast.Load()),
                attr=node.id, ctx=ast.Load(),
            )
        return ast.copy_location(new, node)


class _ConditionNameResolver(_SelfNameResolver):
    """_SelfNameResolver for a CONDITION expression. Authors write `x`/`y` (and `self.y`,
    `other.x`...) in the editor's space -- y DOWN, both at the sprite's ORIGIN point -- as the
    desktop runtime evaluates them; an instance here keeps Kivy's picture corner (y up from the
    bottom), so each read is converted back through GameObject._gm_x() / _gm_y(). (`vspeed`
    already is, in the parent class.) Without it `y < other.y + 8` -- the platformer stomp
    test -- compared the wrong way round, and a centred sprite's x was off by its origin."""

    _GM = {'x': '_gm_x', 'y': '_gm_y'}

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load) and node.id in self._GM:
            return ast.copy_location(
                ast.parse(f'self.{self._GM[node.id]}()', mode='eval').body, node)
        return super().visit_Name(node)

    def visit_Attribute(self, node):
        self.generic_visit(node)
        if (isinstance(node.ctx, ast.Load) and node.attr in self._GM
                and isinstance(node.value, ast.Name) and node.value.id in ('self', 'other')):
            return ast.copy_location(
                ast.Call(func=ast.Attribute(value=node.value, attr=self._GM[node.attr], ctx=ast.Load()),
                         args=[], keywords=[]), node)
        return node


def _bool_expression_code(raw) -> str:
    """Python source for a boolean expression the way the desktop's _eval_bool_expression
    answers it: empty, malformed, or failing at run time (an unknown name, `other` outside a
    collision) is FALSE, never an exception. A malformed expression used to be pasted into
    the generated file verbatim, so one typo (`x > 5 && hp < 10`, or an empty field) was a
    SyntaxError that stopped the WHOLE object module from importing."""
    text = str(raw if raw is not None else '').strip()
    if not text:
        return 'False'
    text = resolve_global_refs(text)
    try:
        tree = ast.parse(text, mode='eval')
    except SyntaxError:
        return 'False'
    _ConditionNameResolver().visit(tree)
    ast.fix_missing_locations(tree)
    try:
        return f"self._cond(lambda: ({ast.unparse(tree)}))"
    except Exception:
        return 'False'


def _compare_value_code(raw) -> str:
    """The right-hand side of a variable_compare, as the desktop's _parse_value reads it: a
    bare name that is one of this instance's variables is that variable's value, anything
    else is a number / expression / text. (`hp == hp` and `hp == 2 + 3` compared against the
    TEXT "hp" / "2 + 3" before.)"""
    text = str(raw if raw is not None else '').strip()
    if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', text) and text.lower() not in ('true', 'false', 'none'):
        return f"getattr(self, {text!r}, {text!r})"
    return _value_code(raw)


# `global.<name>` (e.g. the LAN multiplayer extension's `global.is_host`,
# `global.network_connected`, or any author-defined shared global) is not
# even syntactically valid Python -- `global` is a reserved keyword, so
# ast.parse() raises SyntaxError on it before _SelfNameResolver ever runs,
# and _resolve_instance_names used to swallow that and return the ORIGINAL
# text unchanged, which then reached the generated file verbatim: `if
# global.network_connected != 1:` is a literal SyntaxError, so the WHOLE
# exported module failed to import.
#
# The first fix substituted a literal 0, because Kivy had no global storage to
# read from at all. It now does -- GameApp.globals, sitting beside score and
# lives -- so a reference resolves for REAL, matching desktop's
# game_runner.global_variables and HTML5's game.globalVariables. A name that
# was never set reads 0 on all three targets.
#
# Multiplayer identity globals (is_host, network_connected, player_id, ...)
# still come out 0/false here, which remains the right answer: a Kivy export
# never networks (those actions export as no-ops, see
# get_unsupported_actions), so nothing ever writes them and the default
# stands.
_GLOBAL_REF_RE = re.compile(r'\bglobal\.([A-Za-z_][A-Za-z0-9_]*)\b')

# Read and write one global through main.py's module-level accessors, reached
# with the same call-time `__import__('main')` pattern _EXPR_GLOBAL_MAP above
# already uses for score/lives/health -- and for the same reason: these get
# substituted into arbitrary expressions, INCLUDING an `if` condition, where
# there is nowhere to hang an import statement, and a plain `from main import`
# at the top of a generated object module can deadlock the import graph.
# main.get_global answers the default when the app does not exist yet, so no
# guard is needed at the call site.
_GLOBAL_READ = "__import__('main').get_global({name!r})"
_GLOBAL_WRITE = "__import__('main').set_global({name!r}, {value})"


def resolve_global_refs(expr: str) -> str:
    """Rewrite every ``global.<name>`` in ``expr`` into a real read of the
    app's globals dict. Self-contained -- the result needs no import line."""
    if not isinstance(expr, str) or 'global.' not in expr:
        return expr
    return _GLOBAL_REF_RE.sub(
        lambda m: _GLOBAL_READ.format(name=m.group(1)), expr)


# Kept under the old name: existing call sites and tests still use it, and the
# rename would be churn for no behaviour change.
_strip_global_refs = resolve_global_refs


def _resolve_instance_names(expr, gm=True) -> str:
    """Bind bare instance/custom variable names in ``expr`` to self.<name>.

    Already-qualified names (self.x, other.y) are left untouched, as are the
    game-global names the export can't map. Malformed or non-string
    expressions are returned unchanged so codegen never crashes on bad input.

    gm=True: a read of ``y`` (bare, ``self.y``, ``other.y``) is the AUTHOR's y -- down from
    the sprite's top, as the editor and the desktop runtime see it -- converted from Kivy's
    (see _ConditionNameResolver). For an expression whose RESULT is written back into the
    instance (set_variable), where the author's arithmetic is in that space.
    """
    if not isinstance(expr, str) or not expr.strip():
        return expr
    expr = _strip_global_refs(expr)
    try:
        tree = ast.parse(expr, mode='eval')
    except SyntaxError:
        return expr
    (_ConditionNameResolver if gm else _SelfNameResolver)().visit(tree)
    ast.fix_missing_locations(tree)
    try:
        return ast.unparse(tree)
    except Exception:
        return expr

# GM operation words -> Python comparison operators (mirrors the runtime's
# execute_test_variable_action / execute_test_instance_count_action).
_COMPARISON_OPS = {
    'equal': '==', 'not_equal': '!=',
    'less': '<', 'greater': '>',
    'less_equal': '<=', 'greater_equal': '>=',
}


def _literal(value):
    """Emit a parameter as a Python expression: numbers raw, the rest quoted."""
    if isinstance(value, (int, float)):
        return str(value)
    try:
        float(value)
        return str(value)
    except (TypeError, ValueError):
        return repr(value)


def _tofloat(value, default):
    """Parse a param value to float at codegen time; fall back to default."""
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return float(default)


# What makes a custom-variable VALUE an expression rather than text, mirroring
# the desktop runtime's _parse_value: an arithmetic operator, a GML function
# call (which carries no operator, so it needs its own trigger), or a scoped
# reference. Everything else is plain text -- a bare word stays the word, which
# is what both desktop and this exporter already did.
_VALUE_IS_EXPRESSION = re.compile(
    r'[*+\-/%]'
    r'|\b(?:random|irandom|choose|max|min|abs|round|sqrt|ln|log10|exp)\s*\('
    r'|\b(?:self|other|global)\.')


def _value_code(raw, gm=True):
    """Emit a custom variable's VALUE, which may be a number, an expression or
    plain text.

    Until 2026-09-06 this was always `_literal`, so `coins + 1` exported as the
    STRING "coins + 1" and the most ordinary counter a student writes assigned
    text instead of incrementing -- silently, on this target only. `_literal`
    was chosen because a custom var may legitimately hold text and a malformed
    field must never emit uncompilable Python; both concerns are kept here, by
    only treating a value as an expression when it looks like one and by
    falling back to the literal when the result does not parse.
    """
    if isinstance(raw, bool) or isinstance(raw, (int, float)):
        return _literal(raw)
    text = str(raw)
    stripped = text.strip()
    try:
        float(stripped)
        return _literal(stripped)
    except ValueError:
        pass
    # Explicitly quoted text is verbatim, the escape hatch desktop's
    # _parse_value offers for text containing an operator ("W A S D - Move").
    # The quotes are part of the escape, not part of the value -- desktop
    # strips them, and this used to keep them.
    if len(stripped) >= 2 and stripped[0] == stripped[-1] and stripped[0] in '"\'':
        return repr(stripped[1:-1])
    if not _VALUE_IS_EXPRESSION.search(stripped):
        return _literal(text)
    resolved = _resolve_instance_names(stripped, gm)
    try:
        ast.parse(resolved, mode='eval')
    except SyntaxError:
        # "Level 1 - Start": operator-looking prose. Desktop evaluates it and
        # lands on 0 (the landmine CLAUDE.md documents); keeping the text is
        # both safer and closer to what the author meant.
        return _literal(text)
    return f"({resolved})"


def _applies_to(params):
    """Who a variable action applies to, as the desktop resolves it (execute_set_variable_action /
    execute_test_variable_action): ``("global", None)``, ``("self", None)``, ``("other", None)`` or
    ``("object", <object name>)``. The `scope` parameter (self / other / global) and GameMaker's
    "Applies to" (`target`: self / other / object + `target_object`, emitted by the GMK importer)
    both count: global scope wins, then `target` when present, then `scope`. The generator used to
    read neither, so a variable set with scope "global" -- or "other" -- was written to THIS
    instance's attribute instead."""
    scope = str(params.get('scope', 'self') or 'self').strip().lower()
    if scope == 'global':
        return ('global', None)
    if 'target' in params:
        target = params.get('target')
        if target == 'other':
            return ('other', None)
        if target == 'object':
            return ('object', str(params.get('target_object', '') or ''))
        return ('self', None)
    if scope == 'other':
        return ('other', None)
    return ('self', None)


# The basic colour names a draw block can save (the desktop's runtime/action_drawing._NAMED_COLORS;
# tests/test_kivy_draw_block_colour.py pins the two tables equal).
_NAMED_COLORS = {
    'white': (255, 255, 255), 'black': (0, 0, 0), 'red': (255, 0, 0), 'green': (0, 128, 0),
    'blue': (0, 0, 255), 'yellow': (255, 255, 0), 'orange': (255, 165, 0), 'purple': (128, 0, 128),
    'pink': (255, 192, 203), 'brown': (165, 42, 42), 'gray': (128, 128, 128), 'grey': (128, 128, 128),
    'cyan': (0, 255, 255), 'magenta': (255, 0, 255), 'lime': (0, 255, 0),
}


def _explicit_color(params):
    """The colour a draw block picked (`color`/`colour`: '#rrggbb' or a basic name) as an (r, g, b)
    tuple, or None when there is none (the active draw colour is used then). Resolved at export time:
    the web editor's colour picker only ever saves a literal."""
    raw = params.get('color', params.get('colour'))
    if raw in (None, ''):
        return None
    if isinstance(raw, (list, tuple)) and len(raw) >= 3:
        try:
            return tuple(int(v) for v in raw[:3])
        except (TypeError, ValueError):
            return None
    text = str(raw).strip().lower()
    if text in _NAMED_COLORS:
        return _NAMED_COLORS[text]
    if text.startswith('#') and len(text) == 7:
        try:
            return (int(text[1:3], 16), int(text[3:5], 16), int(text[5:7], 16))
        except ValueError:
            return None
    return None


def _color_code(params):
    """Python source for a draw-queue `color=` argument: the block's own colour, else the active one."""
    explicit = _explicit_color(params)
    if explicit is not None:
        return repr(explicit)
    return "getattr(self, 'draw_color', None) or (0, 0, 0)"


def _variable_read_code(var_name, event_type='', applies=('self', None)):
    """Read one variable by the name an author typed, honouring its scope
    prefix -- `self.x`, `other.x`, `global.x` or a bare name.

    Shared by test_variable and set_variable's relative path so the two cannot
    disagree about where a name lives: before this existed, test_variable read
    `getattr(self, 'global.coins', 0)`, which is silently always 0.
    """
    name = str(var_name).strip()
    target = _GLOBAL_REF_RE.fullmatch(name)
    if target:
        return _GLOBAL_READ.format(name=target.group(1))
    if name.startswith('self.'):
        name = name[len('self.'):]
    elif name.startswith('other.'):
        return _other_read_code(name[len('other.'):], event_type)
    elif applies[0] == 'global':
        return _GLOBAL_READ.format(name=name)
    elif applies[0] == 'other':
        return _other_read_code(name, event_type)
    elif applies[0] == 'object':
        # the first live instance of that object; no such instance is NaN, which no comparison
        # satisfies (desktop: the condition is false)
        return f"self._var_of({applies[1]!r}, {name!r})"
    if name == 'vspeed':
        # Kivy's Y axis is inverted and set_vspeed flips the sign on export,
        # so compare the GameMaker-space value.
        return "-(self.vspeed)"
    if name == 'y':
        return "self._gm_y()"       # the author's y, not Kivy's (see _ConditionNameResolver)
    if name == 'x':
        return "self._gm_x()"       # the author's x: the sprite's origin point
    return f"getattr(self, {name!r}, 0)"


def _other_read_code(attr, event_type):
    """`other.<attr>` as the author reads it: only a collision handler has an `other` (else the
    runtime's own unresolved answer, 0), and y / vspeed are the author's (down), not Kivy's."""
    if 'collision' not in (event_type or ''):
        return '0'
    if attr == 'y':
        return 'other._gm_y()'
    if attr == 'x':
        return 'other._gm_x()'
    if attr == 'vspeed':
        return '-(other.vspeed)'
    return f"getattr(other, {attr!r}, 0)"


def _num_code(value, default=0, gm=True):
    """Emit a NUMERIC parameter that may be an expression ("direction+90").

    view_* variables become 0 (views unimplemented — matches the pygame
    runtime's unresolved-variable-defaults-to-0 fallback); plain numbers
    embed as literals; anything else resolves bare instance names to
    self.<name> and embeds as a parenthesized expression.
    """
    s = str(default if value is None or str(value).strip() == '' else value).strip()
    s = re.sub(r'view_[a-z]+', '0', s)
    try:
        f = float(s)
        return str(int(f)) if f.is_integer() else str(f)
    except ValueError:
        pass
    resolved = _resolve_instance_names(s, gm)
    # Only emit the expression if it actually parses — a malformed field
    # ("10 pixels", "x >") would otherwise become uncompilable Python and
    # kill the whole exported object module. Fall back to the numeric
    # default (matching the runtime's silent no-op on a bad numeric field).
    try:
        ast.parse(resolved, mode='eval')
        return f"({resolved})"
    except SyntaxError:
        return str(default if isinstance(default, (int, float)) else 0)



# --- Unsupported-action tracking --------------------------------------------
# The DEFAULT branch of _convert_simple_action emits `pass # TODO` for any action
# the generator (and no enabled extension) handles — the exported game silently
# skips it. We accumulate those names so the exporter can SURFACE them to the
# user ("N actions couldn't be exported and were skipped") instead of the export
# looking fully successful. Reset at the start of each export.
def _sprite_frame_code(params) -> list:
    """Statements for set_sprite's `subimage` / `speed`, expressions included.

    A literal below zero (or absent) is GameMaker's "leave it alone" sentinel
    and emits nothing. A non-numeric value is an authored expression --
    `random(image_number)` is the common one -- and is emitted through
    _num_code, which binds bare names to self.
    """
    statements = []

    for name, attribute, cast in (("subimage", "image_index", "int"),
                                  ("speed", "image_speed", "float")):
        raw = params.get(name, -1)
        text = str(raw).strip()
        if not text:
            continue
        try:
            numeric = float(text)
        except (TypeError, ValueError):
            expression = _num_code(text, -1)
            # _num_code falls back to the default for anything unparseable,
            # which here means "no change" -- same as before, minus the silence
            # for expressions that DO parse.
            if expression != "-1":
                statements.append("self.%s = %s(%s)"
                                  % (attribute, cast, expression))
            continue
        if numeric >= 0:
            value = int(numeric) if cast == "int" else numeric
            statements.append("self.%s = %s" % (attribute, value))

    return statements


def _direction_names(value) -> list:
    """Normalise a `directions` parameter to a list of direction names.

    Three shapes reach here and all are legitimate:
      * a list, from the events panel's 3x3 checkbox picker (`multi_choice`);
      * a single name as a plain string -- what the bundled samples and GMK
        imports store (`"right"`);
      * a comma- or space-separated string, from hand-edited project JSON.

    Iterating a bare string as if it were a list yields its characters, which
    is how `"right"` silently became five unrecognised directions.
    """
    if isinstance(value, str):
        separated = [part.strip() for part in value.replace(',', ' ').split()]
        return [part for part in separated if part]
    if isinstance(value, (list, tuple, set)):
        return [str(item).strip() for item in value if str(item).strip()]
    if value is None:
        return []
    return [str(value).strip()]


_UNSUPPORTED_ACTIONS: set = set()


# Events the Kivy generator has no handler for. Their actions are dropped, so
# they are tallied (and reported after the export) like unsupported actions.
_UNSUPPORTED_EVENTS: set = set()


def reset_unsupported_actions() -> None:
    _UNSUPPORTED_ACTIONS.clear()
    _UNSUPPORTED_EVENTS.clear()


def note_unsupported_event(event_type: str) -> None:
    _UNSUPPORTED_EVENTS.add(str(event_type))


def get_unsupported_events() -> list:
    """Sorted event names whose actions were dropped since the last reset."""
    return sorted(_UNSUPPORTED_EVENTS)


def get_unsupported_actions() -> list:
    """Sorted action names dropped as no-ops since the last reset."""
    return sorted(_UNSUPPORTED_ACTIONS)


# --- Extension action codegen (Stage C2c) -----------------------------------
# An extension ships an export_kivy.py exposing ACTION_CODEGEN: {name: fn}, where
# fn(gen, params, event_type) -> code string. Loaded once per process; the
# loader honours the extension enable/disable config.
_EXTENSION_CODEGEN = None
# An extension may also ship CONDITION_CODEGEN: {name: fn}, where
# fn(gen, params, event_type) -> a Python boolean EXPRESSION; the generator
# wraps it in a guard exactly as it does for its own conditionals.
_EXTENSION_CONDITIONS = {}
# ... and EVENT_METHODS: {event_type: handler method name}. The generated object
# gets that method; the extension's own scene code calls it (K2).
_EXTENSION_EVENT_METHODS = {}
# ... and INSTANCE_ATTRS: room-entry keys (e.g. "is_microbit") the extension wants copied
# onto the instance that entry creates, as plain attributes (the desktop hands the whole
# room entry to an on_instance_created hook; a Kivy export has no such hook).
_EXTENSION_INSTANCE_ATTRS = []
# ... and OBJECT_ATTRS: OBJECT-level properties (keys of the object's own JSON, e.g.
# "microbit_keyboard") baked into every instance of that object as plain attributes. The
# desktop reads these from instance.object_data; an exported object has no such dict.
_EXTENSION_OBJECT_ATTRS = []


def extension_object_attrs():
    _extension_codegen()
    return list(_EXTENSION_OBJECT_ATTRS)


def clean_instance_attrs(attrs):
    """The usable entries of an extension's INSTANCE_ATTRS / OBJECT_ATTRS: a list/tuple of Python identifiers.
    The names are pasted into generated code (``inst_0.<name> = ...``), so anything that is not
    a plain identifier is dropped rather than trusted."""
    if not isinstance(attrs, (list, tuple)):
        return []
    return [key for key in attrs if isinstance(key, str) and key.isidentifier()]


def extension_instance_attrs():
    _extension_codegen()
    return list(_EXTENSION_INSTANCE_ATTRS)


def _extension_conditions():
    _extension_codegen()
    return _EXTENSION_CONDITIONS


def extension_event_methods():
    _extension_codegen()
    return _EXTENSION_EVENT_METHODS


def _extension_codegen():
    global _EXTENSION_CODEGEN
    if _EXTENSION_CODEGEN is None:
        _EXTENSION_CODEGEN = {}
        _EXTENSION_CONDITIONS.clear()
        _EXTENSION_EVENT_METHODS.clear()
        _EXTENSION_INSTANCE_ATTRS.clear()
        _EXTENSION_OBJECT_ATTRS.clear()
        try:
            from events.plugin_loader import (
                list_available_extensions, get_extension_directory)
            ext_dir = get_extension_directory()
        except Exception as exc:
            logger.warning(f"Could not enumerate extensions for codegen: {exc}")
            return _EXTENSION_CODEGEN
        for info in list_available_extensions():
            if not info.get("enabled", True):
                continue
            py = ext_dir / info["folder"] / "export_kivy.py"
            if not py.exists():
                continue
            # Per-extension guard: a broken extension must not silently zero out
            # EVERY extension's action codegen (which would make their actions
            # export as `pass # TODO` with no signal). Log loudly and skip it.
            try:
                ns = {}
                exec(compile(py.read_text(encoding="utf-8"), str(py), "exec"), ns)
                table = ns.get("ACTION_CODEGEN", {})
                if isinstance(table, dict):
                    _EXTENSION_CODEGEN.update(table)
                conditions = ns.get("CONDITION_CODEGEN", {})
                if isinstance(conditions, dict):
                    _EXTENSION_CONDITIONS.update(conditions)
                events = ns.get("EVENT_METHODS", {})
                if isinstance(events, dict):
                    _EXTENSION_EVENT_METHODS.update(events)
                for key in clean_instance_attrs(ns.get("INSTANCE_ATTRS", ())):
                    if key not in _EXTENSION_INSTANCE_ATTRS:
                        _EXTENSION_INSTANCE_ATTRS.append(key)
                for key in clean_instance_attrs(ns.get("OBJECT_ATTRS", ())):
                    if key not in _EXTENSION_OBJECT_ATTRS:
                        _EXTENSION_OBJECT_ATTRS.append(key)
            except Exception as exc:
                logger.error(
                    f"Extension '{info['folder']}' export_kivy.py failed to load; "
                    f"its actions will export as no-ops: {exc}")
    return _EXTENSION_CODEGEN

class ActionCodeGenerator:
    # Font assets as {name: (size, bold, italic)}, set by the exporter before it generates code. A Kivy export cannot
    # load an installed family by name, so size and style are what a Font asset gives a game there.
    font_styles = {}

    """
    Handles proper code generation with indentation tracking for block-based actions.

    This class solves the critical problem where conditional actions like if_on_grid,
    start_block, and else_action need to properly indent subsequent actions.
    """

    def __init__(self, base_indent=2, sprite_paths=None, sound_paths=None,
                 background_paths=None, scripts=None, extension_data=None):
        """
        Initialize the code generator.

        Args:
            base_indent: Base indentation level (2 = inside a method definition)
            sprite_paths: Optional {sprite_name: 'assets/images/<file>'} map so
                the set_sprite action can resolve a sprite name to its exported
                asset path. Empty when not supplied (set_sprite then emits a
                no-op comment rather than a broken path).
            sound_paths: Optional {sound_name: 'assets/sounds/<file>'} map so the
                play_sound action can resolve a sound name to its exported path.
            background_paths: Optional {background_name: 'assets/images/<file>'}
                map so the draw_background action can resolve a background name
                to its exported path.
            extension_data: Optional project_data['_extension_data'] (see
                KivyExporter._collect_extension_data) -- an extension's
                ACTION_CODEGEN function can read this to bake export-time
                data (e.g. Block World's load_block_world) into the
                generated code as a literal.
        """
        self.base_indent = base_indent
        self.sprite_paths = sprite_paths or {}
        self.sound_paths = sound_paths or {}
        self.background_paths = background_paths or {}
        self.extension_data = extension_data or {}
        # {script_name: code} so execute_script can inline a project script's
        # body (mirrors the runtime resolving it from assets.scripts).
        self.scripts = scripts or {}
        self.indent_level = 0  # Additional indent beyond base
        self.lines = []
        self.block_stack = []  # Track open blocks for proper nesting
        # True right after a conditional's guarded unit closed: the next
        # action may be an else_action attaching to that conditional.
        self._await_else = False

    def add_line(self, code):
        """Add a line with current indentation"""
        if not code:
            return
        total_indent = self.base_indent + self.indent_level
        indent_str = "    " * total_indent

        # Handle multi-line code - indent each line properly
        if '\n' in code:
            for line in code.split('\n'):
                if line.strip():
                    self.lines.append(f"{indent_str}{line}")
        else:
            self.lines.append(f"{indent_str}{code}")

    def push_indent(self):
        """Increase indentation level (entering block)"""
        self.indent_level += 1

    def pop_indent(self):
        """Decrease indentation level (exiting block)"""
        self.indent_level = max(0, self.indent_level - 1)

    def get_code(self):
        """Get final generated code"""
        # Auto-close any remaining open blocks
        while self.block_stack:
            self._pop_block()
        return '\n'.join(self.lines)

    def _push_block(self, label):
        """Track an open suite together with the line count at open, so an
        empty suite can be padded with 'pass' when it closes."""
        self.block_stack.append((label, len(self.lines)))

    def _top_label(self):
        return self.block_stack[-1][0] if self.block_stack else None

    def _pop_block(self):
        label, opened_at = self.block_stack.pop()
        if len(self.lines) == opened_at:
            self.add_line("pass")  # empty suite — keep the code valid
        self.pop_indent()
        return label

    def _open_guard(self, condition_line):
        """Emit a conditional that guards exactly the next action or
        start_block..end_block group (GameMaker semantics — what the IDE
        runtime's skip-next dispatcher implements). The scope is closed by
        _complete_unit / end_block instead of staying open for the rest of
        the event (audit H6)."""
        self.add_line(condition_line)
        self.push_indent()
        self._push_block('guard_open')

    def _complete_unit(self):
        """A complete construct (simple action, self-contained conditional)
        was just emitted. If a conditional is waiting for its guarded unit,
        this was it — close the scope and allow a following else_action."""
        if self._top_label() == 'guard_open':
            self._pop_block()
            self._await_else = True

    def _script_call_name(self, params):
        """The script's name when an execute_code body is JUST that name (as
        GameMaker imports write a script call), else ''. Mirrors desktop's
        `stripped.isidentifier() and stripped in scripts`."""
        code = (params or {}).get('code', '')
        if not isinstance(code, str):
            return ''
        stripped = code.strip()
        if stripped.isidentifier() and stripped in self.scripts:
            return stripped
        return ''

    def process_action(self, action: Dict, event_type: str = ''):
        """
        Process a single action and generate appropriate code.

        Handles both simple actions and complex block actions.
        Supports both 'action_type' and 'action' keys for compatibility.
        """
        # Support both 'action_type' and 'action' keys
        action_type = action.get('action_type', action.get('action', ''))
        params = action.get('parameters', {})
        # Numeric GameMaker comparison codes -> operator names (audit B18).
        from runtime.gm_math import normalize_gm_operation
        params = normalize_gm_operation(action_type, params)

        # A conditional's guarded unit just closed: an else_action here
        # attaches to it; anything else means enclosing pending conditionals
        # (whose unit was that whole construct) close too (audit H6).
        if self._await_else:
            self._await_else = False
            if action_type in ('else_action', 'else_block'):
                self.add_line("else:")
                self.push_indent()
                self._push_block('guard_open')
                return
            while self._top_label() == 'guard_open':
                self._pop_block()

        # Extension-owned conditions (a question action the extension
        # generates a boolean expression for): guard the next unit like any
        # other conditional.
        _ext_condition = _extension_conditions().get(action_type)
        if _ext_condition is not None:
            self._open_guard(f"if {_ext_condition(self, params, event_type)}:")
            return

        # BLOCK CONTROL ACTIONS
        if action_type == 'start_block':
            if self._top_label() == 'guard_open':
                # This block is the conditional's guarded unit — same scope,
                # the conditional already pushed the indent.
                self.block_stack[-1] = ('guard_block', self.block_stack[-1][1])
            else:
                # Standalone grouping block: emit a no-op opener so the
                # deeper indentation stays syntactically valid.
                self.add_line("if True:  # action block")
                self.push_indent()
                self._push_block('block')
            return

        elif action_type == 'end_block':
            top = self._top_label()
            if top == 'guard_block':
                self._pop_block()
                self._await_else = True
            elif top in ('block', 'guard_open'):
                self._pop_block()
            else:
                self.pop_indent()
            return

        elif action_type == 'else_action' or action_type == 'else_block':
            if self._top_label() in ['if', 'if_on_grid', 'if_next_room_exists', 'if_previous_room_exists']:
                # Legacy nested shape: attach to the open if-block.
                self.pop_indent()
                self.add_line("else:")
                self.push_indent()
                self.block_stack[-1] = ('else', self.block_stack[-1][1])
            else:
                # ORPHANED else — no guard to attach to (GMK mis-imports
                # sometimes drop the question action, e.g. if_free_position
                # imported as set_score; see TODO.md maze_3 findings). The
                # IDE runtime skips the next action/block after such an
                # else; an "if False:" guard is the codegen equivalent.
                # The old pop/bare-else/push here emitted a SyntaxError
                # module (plateforme_4/5 Kivy exports never imported).
                self._open_guard("if False:  # orphaned else_action (runtime skips its unit)")
            return

        # CONDITIONAL ACTIONS (these start blocks)
        elif action_type == 'if_on_grid':
            then_actions = params.get('then_actions', [])
            if then_actions:
                self.add_line("if self.is_on_grid():")
                self.push_indent()
                # Snap to exact grid position when on grid
                self.add_line("self.snap_to_grid()")
                for nested_action in then_actions:
                    if isinstance(nested_action, dict):
                        self.process_action(nested_action, event_type)
                    elif isinstance(nested_action, str) and nested_action.strip():
                        self.add_line(nested_action)
                self.pop_indent()
                self._complete_unit()
            else:
                self._open_guard("if self.is_on_grid():")
                # Snap to exact grid position when on grid
                self.add_line("self.snap_to_grid()")
            return

        elif action_type == 'test_alignment':
            # GM "if aligned with grid" question (maze samples gate their
            # keyboard movement on it). Same guard shape as test_expression.
            try:
                hsnap = int(float(params.get('hsnap', 32) or 32))
                vsnap = int(float(params.get('vsnap', 32) or 32))
            except (TypeError, ValueError):
                hsnap, vsnap = 32, 32
            self._open_guard(
                f"if (self._gm_x() % {hsnap} == 0) and (self._gm_y() % {vsnap} == 0):")
            return

        elif action_type == 'test_expression':
            expr = _bool_expression_code(params.get('expression', ''))
            then_actions = params.get('then_actions') or []
            else_actions = params.get('else_actions') or []
            if then_actions or else_actions:
                # Blockly's test_expression block (audit B6c) saves nested
                # branches; a guard alone would drop them and wrap the NEXT
                # action instead.
                self.add_line(f"if {expr}:")
                self.push_indent()
                self.add_line("pass")
                for nested_action in then_actions:
                    if isinstance(nested_action, dict):
                        self.process_action(nested_action, event_type)
                self.pop_indent()
                if else_actions:
                    self.add_line("else:")
                    self.push_indent()
                    self.add_line("pass")
                    for nested_action in else_actions:
                        if isinstance(nested_action, dict):
                            self.process_action(nested_action, event_type)
                    self.pop_indent()
                self._complete_unit()
            else:
                self._open_guard(f"if {expr}:")
            return

        elif action_type == 'test_chance':
            # GM "with 1 in N chance" question (mirrors
            # execute_test_chance_action). __import__ keeps the guard
            # self-contained without a module-level `import random`.
            try:
                sides = max(1, int(float(params.get('sides', 6) or 6)))
            except (TypeError, ValueError):
                sides = 6
            self._open_guard(
                f"if __import__('random').randint(1, {sides}) == 1:")
            return

        elif action_type == 'test_score':
            value = _num_code(params.get('value', 0))
            op = _COMPARISON_OPS.get(str(params.get('operation', 'equal')))
            if op is None:
                # Unknown operation (e.g. raw GM numeric codes in old
                # imports): the IDE runtime evaluates these to False.
                self._open_guard(
                    f"if False:  # test_score: unknown operation "
                    f"{params.get('operation')!r}")
            else:
                self.add_line("from main import get_game_app as _tsga")
                self._open_guard(
                    f"if (_tsga().score if _tsga() else 0) {op} {value}:")
            return

        elif action_type in ('test_health', 'test_lives'):
            # Same shape as test_score above, against the app's health/lives.
            # Missing until 2026-07-20, which made health and lives usable as
            # DISPLAY only on this target: set_health and draw_health_bar were
            # exported, but any conditional on them silently vanished, so a
            # "you died" branch never fired on Android.
            attr = 'health' if action_type == 'test_health' else 'lives'
            default = 100 if attr == 'health' else 3
            value = _num_code(params.get('value', 0))
            op = _COMPARISON_OPS.get(str(params.get('operation', 'equal')))
            if op is None:
                self._open_guard(
                    f"if False:  # {action_type}: unknown operation "
                    f"{params.get('operation')!r}")
            else:
                self.add_line("from main import get_game_app as _tsga")
                self._open_guard(
                    f"if (_tsga().{attr} if _tsga() else {default}) {op} {value}:")
            return

        elif action_type in ('if_collision', 'if_collision_at', 'check_collision'):
            obj_name = params.get('object', params.get('target', 'object'))
            # The pygame runtime treats x/y as OFFSETS from the instance
            # (check_x = instance.x + x_offset), defaulting to 0 — match that
            # here instead of passing them as absolute coordinates.
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            # The y offset is SUBTRACTED: the author writes GameMaker offsets,
            # where +y is downward, but instance coordinates here are Kivy's
            # (y up). Adding it probed the opposite side -- a platformer's
            # "is there ground just below me?" (y = 1) asked about the ceiling,
            # so the jump never found the floor.
            cond = f"self.check_collision_at(self.x + ({x}), self.y - ({y}), {obj_name!r})"
            # GM stores the NOT checkbox as not_flag (older JSON: negate/not)
            if params.get('not_flag', params.get('negate', params.get('not', False))):
                cond = f"not {cond}"
            self._open_guard(f"if {cond}:")
            return

        elif action_type == 'check_empty':
            # Check if position is collision-free. check_collision_at takes the widget's own
            # (picture-corner) position: an offset applies as it is (y flipped, as if_collision),
            # an absolute author position converts through _kivy_x/_kivy_y (origin included), and
            # a missing coordinate means "where I am now". (A relative check with no x used to
            # add self.x to self.x.)
            relative = params.get('relative', False)
            if relative:
                x = _num_code(params.get('x') if params.get('x') not in (None, '') else 0)
                y = _num_code(params.get('y') if params.get('y') not in (None, '') else 0)
                self._open_guard(f"if not self.check_collision_at(self.x + {x}, self.y - ({y})):")
            else:
                x = ('self.x' if params.get('x') in (None, '')
                     else f"self._kivy_x({_num_code(params.get('x'))})")
                y = ('self.y' if params.get('y') in (None, '')
                     else f"self._kivy_y({_num_code(params.get('y'))})")
                self._open_guard(f"if not self.check_collision_at({x}, {y}):")
            return

        elif action_type == 'if_key_pressed':
            # Kivy keycodes. Arrows + common keys; letters/digits map to their
            # ASCII code (Kivy uses those). An unknown key maps to -1 so the
            # event simply never fires — the old fallback of '275' made EVERY
            # non-arrow key trigger on the RIGHT arrow.
            key = str(params.get('key', 'right')).lower()
            if key in _KIVY_KEY_NAME_TO_CODE:
                key_code = _KIVY_KEY_NAME_TO_CODE[key]
            elif len(key) == 1 and (key.isalpha() or key.isdigit()):
                key_code = ord(key)
            else:
                key_code = -1
            self._open_guard(f"if self.scene.keys_pressed.get({key_code}, False):")
            return

        elif action_type == 'test_instance_count':
            # Conditional: compare the live count of an object type
            # (audit H7 — previously fell through to 'pass  # TODO', which
            # made the following block a SyntaxError and the guarded
            # actions unconditional).
            obj_name = params.get('object', '')
            target = params.get('number', params.get('count', 0))
            op = _COMPARISON_OPS.get(params.get('operation', 'equal'), '==')
            self._open_guard(
                f"if self.scene.count_instances('{obj_name}') {op} {_literal(target)}:")
            return

        elif action_type == 'test_variable':
            # Conditional: compare an instance variable (audit H7)
            var_name = params.get('variable') or params.get('variable_name') or 'temp'
            value = params.get('value', 0)
            op = _COMPARISON_OPS.get(params.get('operation', 'equal'), '==')
            # Both sides used to ignore what the author actually wrote: the
            # NAME went into getattr verbatim, so `global.coins` read
            # `getattr(self, 'global.coins', 0)` and was silently always 0,
            # and the VALUE went through _literal, so comparing against
            # `coins + 1` compared against that text.
            applies = _applies_to(params)
            name = str(var_name).strip()
            if name.startswith('other.'):
                applies = ('other', None)
            elif name.startswith(('self.', 'global.')):
                applies = ('self', None) if name.startswith('self.') else ('global', None)
            if applies[0] == 'other' and 'collision' not in (event_type or ''):
                self._open_guard("if False:")          # no collision partner: the question is false
                return
            current = _variable_read_code(var_name, event_type, applies)
            if applies[0] == 'object':
                # no such instance (None): false for EVERY operator, `!=` included
                self._open_guard(f"if (lambda _v: _v is not None and _v {op} {_value_code(value)})({current}):")
                return
            self._open_guard(f"if {current} {op} {_value_code(value)}:")
            return

        elif action_type == 'if_condition':
            # Build condition from condition_type or direct expression
            condition_type = params.get('condition_type', '')
            if condition_type == 'instance_count':
                obj_name = str(params.get('object_name', '') or '').strip()
                operator = str(params.get('operator', '==') or '==').strip()
                operator = _COMPARISON_OPS.get(operator, operator)
                if operator not in ('==', '!=', '<', '<=', '>', '>='):
                    operator = '=='
                try:
                    value = int(params.get('value', 0))
                except (TypeError, ValueError):
                    value = 0                      # desktop: int(value) or 0
                # No object named: false (desktop), not "zero of nothing" == 0 -> true.
                condition = ("False" if not obj_name else
                             f"self.scene.count_instances({obj_name!r}) {operator} {value}")
            elif condition_type == 'expression':
                condition = _bool_expression_code(params.get('expression', ''))
            elif condition_type == 'key_pressed':
                # Is the named key held? (desktop: key in instance.keys_pressed.) The
                # scene tracks held keys by raw Kivy keycode. Until 2026-11-19 every
                # condition_type except instance_count/expression fell through to
                # `if True:`, so a key-steered avatar (the reseau samples) moved
                # in every direction at once.
                key = str(params.get('key', '') or '').strip().lower()
                if key.endswith(' arrow'):
                    key = key[:-len(' arrow')]
                if key in _KIVY_KEY_NAME_TO_CODE:
                    code = _KIVY_KEY_NAME_TO_CODE[key]
                elif len(key) == 1 and (key.isalpha() or key.isdigit()):
                    code = ord(key)
                else:
                    code = None
                condition = ("False" if code is None
                             else f"self.scene.keys_pressed.get({code}, False)")
            elif condition_type == 'random_chance':
                try:
                    chance = int(params.get('chance', 50))
                except (TypeError, ValueError):
                    chance = 50
                condition = f"__import__('random').randint(1, 100) <= {chance}"
            elif condition_type == 'position_check':
                # Compare this instance's x or y (desktop: "x" anywhere in check_type
                # means x, otherwise y) with an integer. Kivy's y is up from the
                # sprite's BOTTOM, the author's is down from its TOP, so y is converted
                # back to the author's.
                check_type = str(params.get('check_type', 'x position') or 'x position').lower()
                operator = str(params.get('operator', '==') or '==').strip()
                operator = _COMPARISON_OPS.get(operator, operator)
                if operator not in ('==', '!=', '<', '<=', '>', '>='):
                    operator = '=='
                try:
                    value = int(params.get('value', 0))
                except (TypeError, ValueError):
                    value = 0            # desktop: int(value) or 0, no expression evaluation
                if 'x' in check_type:
                    current = "self._gm_x()"
                else:
                    current = "self._gm_y()"
                condition = f"{current} {operator} {value}"
            elif condition_type == 'collision_check':
                # Would this instance overlap `object` at an offset? Offsets are the
                # author's (+y is down), so y is subtracted -- the same flip if_collision
                # makes. Desktop's object_type: "any" means SOLID objects only and "all"
                # any overlapping instance; Kivy's check_collision_at names those the
                # other way round, so translate.
                obj = str(params.get('object', '') or '').strip()
                if not obj:
                    condition = "False"
                else:
                    target = {'any': 'solid', 'all': 'any'}.get(obj, obj)
                    ox = _num_code(params.get('offset_x', 0))
                    oy = _num_code(params.get('offset_y', 0))
                    condition = (f"self.check_collision_at(self.x + ({ox}), "
                                 f"self.y - ({oy}), {target!r})")
            elif condition_type == 'mouse_check':
                # Which button is held / is the pointer over this instance (the scene
                # tracks both; see _track_mouse and GameObject._mouse_check).
                check = str(params.get('check', '') or '')
                condition = f"self._mouse_check({check!r})"
            elif condition_type == 'variable_compare':
                variable = str(params.get('variable', '') or '').strip()
                operator = str(params.get('operator', '==') or '==').strip()
                if operator not in ('==', '!=', '<', '<=', '>', '>='):
                    operator = '=='
                if not variable:
                    condition = "False"
                else:
                    condition = (f"{_variable_read_code(variable, event_type)} {operator} "
                                 f"{_compare_value_code(params.get('value', 0))}")
            else:
                condition = _resolve_instance_names(
                    params.get('condition', params.get('expression', 'True')))

            then_actions = params.get('then_actions') or []
            else_actions = params.get('else_actions') or []
            # Branches when EITHER list is non-empty, like the desktop runtime and HTML5: an
            # If with an empty THEN and a real ELSE used to fall through to the flat guard
            # below, which dropped the else and left a bare `if ...:` (an IndentationError
            # that broke the whole object file -- found by raycast_8's lift, 2026-11-30).
            if then_actions or else_actions:
                self.add_line(f"if {condition}:")
                self.push_indent()
                self.add_line("pass")
                for nested_action in then_actions:
                    if isinstance(nested_action, dict):
                        self.process_action(nested_action, event_type)
                self.pop_indent()

                # Process else_actions if present
                if else_actions:
                    self.add_line("else:")
                    self.push_indent()
                    for nested_action in else_actions:
                        if isinstance(nested_action, dict):
                            self.process_action(nested_action, event_type)
                    self.pop_indent()
                self._complete_unit()
            else:
                # No nested actions: guard the next action / block (H6)
                self._open_guard(f"if {condition}:")
            return

        elif action_type == 'if_can_push':
            # Sokoban-specific: check if a box can be pushed in the current direction
            # Check if there's a collision with a box AND the space behind the box is free
            self.add_line("# Check if box can be pushed")
            self.add_line("_can_push = False")
            self.add_line("if self.hspeed != 0 or self.vspeed != 0:")
            self.push_indent()
            self.add_line("_gs = self.grid_size")
            self.add_line("_push_dx = _gs if self.hspeed > 0 else (-_gs if self.hspeed < 0 else 0)")
            self.add_line("_push_dy = _gs if self.vspeed > 0 else (-_gs if self.vspeed < 0 else 0)")
            self.add_line("# Check if space behind box is free (no wall, no other box)")
            self.add_line("if hasattr(other, 'x') and hasattr(other, 'y'):")
            self.push_indent()
            self.add_line("_behind_x = other.x + _push_dx")
            self.add_line("_behind_y = other.y + _push_dy")
            self.add_line("_can_push = not any(")
            self.push_indent()
            self.add_line("inst.check_collision(type('_TempBox', (), {'x': _behind_x, 'y': _behind_y, 'size': (_gs, _gs), 'has_sprite': True})())")
            self.add_line("for inst in self.scene.instances")
            self.add_line("if inst != self and inst != other and inst.solid")
            self.pop_indent()
            self.add_line(")")
            self.pop_indent()
            self.pop_indent()
            self.add_line("if _can_push:")
            self.push_indent()

            # Handle embedded then_action parameter
            then_action = params.get('then_action', '')
            if then_action == 'push_and_move':
                # Push the box and move the player
                self.add_line("# Push box in the direction of movement")
                self.add_line("other.x += _push_dx")
                self.add_line("other.y += _push_dy")
            elif then_action:
                # Process as a nested action
                self.process_action({'action': then_action, 'parameters': {}}, event_type)
            else:
                self.add_line("pass  # then_action placeholder")

            self.pop_indent()

            # Handle embedded else_action parameter
            else_action = params.get('else_action', '')
            if else_action:
                self.add_line("else:")
                self.push_indent()
                if else_action == 'stop_movement':
                    self.add_line("self.hspeed = 0; self.vspeed = 0; self.speed = 0")
                else:
                    self.process_action({'action': else_action, 'parameters': {}}, event_type)
                self.pop_indent()
            self._complete_unit()
            return

        elif action_type in ('if_next_room_exists', 'if_previous_room_exists'):
            direction = 'next' if action_type == 'if_next_room_exists' else 'previous'
            self.add_line(f"from main import {direction}_room_exists, _room_transition_pending")
            self.add_line("if _room_transition_pending:")
            self.push_indent()
            self.add_line("pass  # Room transition already in progress")
            self.pop_indent()

            then_actions = params.get('then_actions', [])
            if then_actions:
                self.add_line(f"elif {direction}_room_exists():")
                self.push_indent()
                for nested_action in then_actions:
                    if isinstance(nested_action, dict):
                        self.process_action(nested_action, event_type)
                self.pop_indent()

                # Process else_actions if present
                else_actions = params.get('else_actions', [])
                if else_actions:
                    self.add_line("else:")
                    self.push_indent()
                    for nested_action in else_actions:
                        if isinstance(nested_action, dict):
                            self.process_action(nested_action, event_type)
                    self.pop_indent()
                self._complete_unit()
            else:
                # No nested actions: guard the next action / block (H6)
                self._open_guard(f"elif {direction}_room_exists():")
            return

        # LOOP ACTIONS (GM repeat guards the next action / block, like a
        # conditional)
        elif action_type == 'repeat':
            count = params.get('count', 1)
            self._open_guard(f"for _i in range({count}):")
            return

        elif action_type == 'while':
            condition = _resolve_instance_names(params.get('condition', 'False'))
            self._open_guard(f"while {condition}:")
            return

        # SPECIAL CONDITIONAL ACTIONS
        elif action_type == 'stop_if_no_keys':
            # Grid-based movement: stop, snap to grid, then check keys to start new movement
            # This prevents wall-phasing and ensures proper grid alignment
            self.add_line("# Snap to exact grid position")
            self.add_line("self.snap_to_grid()")
            self.add_line("")
            self.add_line("# Always stop when on grid")
            self.add_line("self.hspeed = 0")
            self.add_line("self.vspeed = 0")
            self.add_line("")
            self.add_line("# Check if arrow keys are pressed to start moving to next grid")
            self.add_line("# Use wall collision check to prevent phasing")
            self.add_line("_gs = self.grid_size")
            self.add_line("_spd = max(1, _gs // 8)")
            self.add_line("if self.scene.keys_pressed.get(275, False):  # right")
            self.push_indent()
            self.add_line("if not self._check_wall_ahead(_gs, 0):")
            self.push_indent()
            self.add_line("self.hspeed = _spd")
            self.pop_indent()
            self.pop_indent()
            self.add_line("elif self.scene.keys_pressed.get(276, False):  # left")
            self.push_indent()
            self.add_line("if not self._check_wall_ahead(-_gs, 0):")
            self.push_indent()
            self.add_line("self.hspeed = -_spd")
            self.pop_indent()
            self.pop_indent()
            self.add_line("elif self.scene.keys_pressed.get(273, False):  # up")
            self.push_indent()
            self.add_line("if not self._check_wall_ahead(0, _gs):")
            self.push_indent()
            self.add_line("self.vspeed = _spd")
            self.pop_indent()
            self.pop_indent()
            self.add_line("elif self.scene.keys_pressed.get(274, False):  # down")
            self.push_indent()
            self.add_line("if not self._check_wall_ahead(0, -_gs):")
            self.push_indent()
            self.add_line("self.vspeed = -_spd")
            self.pop_indent()
            self.pop_indent()
            self._complete_unit()
            return

        elif action_type in ('execute_code', 'code') and not self._script_call_name(params):
            # Run the user's code via a real exec() call at runtime instead
            # of inlining it as literal Python — mirrors the desktop/HTML5
            # runtimes' actual execute_code semantics exactly
            # (runtime/action_executor.py's execute_execute_code_action;
            # engine.js's PY_BOOTSTRAP run_code): any bare local the code
            # assigns (e.g. `hp = hp - 10`, no `self.`) lands in exec()'s
            # locals dict and gets setattr'd onto the instance afterward, so
            # it persists as a real instance attribute across frames — the
            # GameMaker-style implicit-instance-var convenience desktop/
            # HTML5 already have. The old literal-inline approach lost this:
            # a bare local was just a real Python local, discarded when the
            # generated method returned (DEFERRED_ITEMS_PLAN.md item 9,
            # "locals copied back onto the instance"). Kivy runs on real
            # CPython (unlike the browser/JS target), so exec() is fully
            # available here — this gives byte-for-byte identical semantics
            # rather than approximating them with an export-time AST
            # rewrite. Trade-off, matching desktop/HTML5 (not a new
            # regression): a syntax error in the user's code now surfaces
            # at runtime via the printed message below, not at export/
            # compile time.
            user_code = params.get('code', '')
            if not isinstance(user_code, str) or not user_code.strip():
                # Empty body must still close a pending guard with valid syntax.
                self.add_line('pass')
                self._complete_unit()
                return
            # `other` is a real method parameter only in a collision handler
            # (params = "self, other" above); everywhere else it's None,
            # matching the desktop runtime's `_collision_other`-or-None
            # binding.
            is_collision = event_type == 'collision' or event_type.startswith('collision_with_')
            # `self` and `other` are handed to the author's Python through _gm_view: the author's
            # Python sees y (and vspeed) in the editor's space, not Kivy's.
            other_expr = 'self._gm_view(other)' if is_collision else 'None'
            # `game`/`instance` — same names + same _script_game() proxy the
            # execute_script branch below binds, closing the "game is
            # undefined on Kivy" gap (score/lives/health specifically;
            # anything else raises AttributeError, caught below rather than
            # crashing). Always bound (cheap; an unused local costs nothing).
            self.add_line('instance = self')
            self.add_line('_gv = self._gm_view()')
            self.add_line('game = self._script_game()')
            # Wrapped the same way execute_script is: an error (e.g. an
            # unsupported game.* call, or now also a syntax error in the
            # user's code) fails loudly via a printed message instead of
            # propagating up and potentially crashing the event.
            self.add_line('try:')
            self.push_indent()
            self.add_line('import math, random, types')
            # `keyboard.check("space")`/`.is_pressed(...)` — bound via
            # GameObject._check_key (base_object.py), which adapts between
            # this format's scene.keys_pressed (dict keyed by raw Kivy
            # keycode) and the name-based lookup desktop's _ExecKeyboard
            # exposes. types.SimpleNamespace(check=..., is_pressed=...)
            # rather than a class so no new type needs defining per call.
            self.add_line(
                '_exec_keyboard = types.SimpleNamespace('
                'check=self._check_key, is_pressed=self._check_key)'
            )
            self.add_line(
                '_exec_globals = {"self": _gv, "sel": _gv, "instance": _gv, '
                f'"other": {other_expr}, "game": game, '
                '"keyboard": _exec_keyboard, "math": math, '
                '"random": random, "__builtins__": __builtins__}'
            )
            self.add_line('_exec_locals = {}')
            self.add_line(
                f'exec(compile({user_code!r}, "<execute_code>", "exec"), '
                '_exec_globals, _exec_locals)'
            )
            self.add_line('for _k, _v in _exec_locals.items():')
            self.push_indent()
            self.add_line('if not _k.startswith("__"):')
            self.push_indent()
            self.add_line('setattr(_gv, _k, _v)')
            self.pop_indent()
            self.pop_indent()
            self.pop_indent()
            self.add_line('except Exception as _code_err:')
            self.push_indent()
            self.add_line("print('[execute_code] ' + str(_code_err))")
            self.pop_indent()
            self._complete_unit()
            return

        elif (action_type in ('execute_script', 'script')
              or (action_type in ('execute_code', 'code') and self._script_call_name(params))):
            # Run a project script's body (self.scripts is the {name: code}
            # map) via a real exec() call at runtime, mirroring the desktop
            # runtime's execute_execute_script_action and execute_code's own
            # Kivy fix just above (same root cause: literal inlining lost
            # "locals copied back onto the instance"; this branch ALSO never
            # bound `other` or `keyboard` at all, unlike desktop). argument0-4
            # are still resolved to real Python expressions at export time
            # (via _resolve_instance_names, so a bare instance-var reference
            # in an argument value keeps working) and passed into exec()'s
            # globals as already-computed values rather than embedded into
            # the exec'd string itself.
            # Imported GameMaker projects call a script by writing just its
            # name in an execute_code action (desktop delegates the same way:
            # runtime/action_misc.py execute_execute_code_action).
            script_name = str(params.get('script', '') or self._script_call_name(params) or '')
            sdata = self.scripts.get(script_name)
            code = sdata.get('code', '') if isinstance(sdata, dict) else (sdata or '')
            if not script_name or not str(code).strip():
                self.add_line(
                    f"print({('[script] ' + (script_name or '(unnamed)') + ' not found or empty')!r})")
                self.add_line('pass')
                self._complete_unit()
                return
            is_collision = event_type == 'collision' or event_type.startswith('collision_with_')
            # `self` and `other` are handed to the author's Python through _gm_view: the author's
            # Python sees y (and vspeed) in the editor's space, not Kivy's.
            other_expr = 'self._gm_view(other)' if is_collision else 'None'
            argument_count = 0
            for i in range(5):
                argv = params.get(f'arg{i}', '')
                if str(argv).strip() in ('', 'None'):
                    self.add_line(f'argument{i} = None')
                else:
                    self.add_line(f'argument{i} = {_resolve_instance_names(str(argv))}')
                    argument_count += 1
            self.add_line('instance = self')
            self.add_line('_gv = self._gm_view()')
            self.add_line('game = self._script_game()')
            self.add_line('try:')
            self.push_indent()
            self.add_line('import math, random, types')
            self.add_line(
                '_exec_keyboard = types.SimpleNamespace('
                'check=self._check_key, is_pressed=self._check_key)'
            )
            self.add_line(
                '_exec_globals = {"self": _gv, "sel": _gv, "instance": _gv, '
                f'"other": {other_expr}, "game": game, '
                '"keyboard": _exec_keyboard, "math": math, "random": random, '
                '"argument0": argument0, "argument1": argument1, '
                '"argument2": argument2, "argument3": argument3, '
                f'"argument4": argument4, "argument_count": {argument_count}, '
                '"__builtins__": __builtins__}'
            )
            self.add_line('_exec_locals = {}')
            self.add_line(
                f'exec(compile({str(code)!r}, {("<script:" + script_name + ">")!r}, "exec"), '
                '_exec_globals, _exec_locals)'
            )
            self.add_line('for _k, _v in _exec_locals.items():')
            self.push_indent()
            self.add_line('if not _k.startswith("__"):')
            self.push_indent()
            self.add_line('setattr(_gv, _k, _v)')
            self.pop_indent()
            self.pop_indent()
            self.pop_indent()
            self.add_line('except Exception as _script_err:')
            self.push_indent()
            self.add_line(f"print('[script:{script_name}] ' + str(_script_err))")
            self.pop_indent()
            self._complete_unit()
            return

        elif action_type == 'move_to_contact':
            # Step pixel-by-pixel along `direction` (degrees) until colliding
            # with the target object type, or until max_distance. Mirrors the
            # runtime's execute_move_to_contact_action; Kivy Y is up so the
            # vertical step is +sin (the runtime negates it for screen coords).
            # direction / max_distance may be expressions that reference the
            # instance's own variables (e.g. the bare word "direction" meaning
            # the current heading) — the runtime resolves these against the
            # instance, so bind bare names to self.<name> the same way
            # conditions do, or they NameError in the export.
            direction = _resolve_instance_names(params.get('direction', 0))
            max_distance = _resolve_instance_names(params.get('max_distance', 1000))
            object_type = params.get('object', 'all')
            obj_arg = 'any' if object_type in ('all', '', None) else object_type
            self.add_line('import math')
            self.add_line(f'_ang = math.radians({direction})')
            self.add_line('_sx = math.cos(_ang); _sy = math.sin(_ang)')
            self.add_line(f'for _ in range(int({max_distance})):')
            self.push_indent()
            self.add_line(
                f"if self.check_collision_at(self.x + _sx, self.y + _sy, '{obj_arg}'):")
            self.push_indent()
            self.add_line('break')
            self.pop_indent()
            self.add_line('self.x += _sx; self.y += _sy')
            self.pop_indent()
            self._complete_unit()
            return

        # SIMPLE ACTIONS - generate code directly
        else:
            code = self._convert_simple_action(action_type, params, event_type)
            if code:
                # Handle multi-line code
                if '\n' in code:
                    for line in code.split('\n'):
                        if line.strip():
                            self.add_line(line.strip())
                else:
                    self.add_line(code)
                # A simple action is a complete unit: it closes a pending
                # conditional's guard scope (audit H6).
                self._complete_unit()

    def _convert_simple_action(self, action_type: str, params: Dict, event_type: str) -> str:
        """Convert a simple (non-block) action to Python code"""

        # MOVEMENT ACTIONS. Numeric params go through _num_code (empty field
        # -> default, bare instance names -> self.<name>, malformed -> default)
        # so a cleared or expression field can't emit uncompilable Python
        # the way a raw f-string embed did.
        if action_type == 'set_hspeed':
            return f"self.hspeed = {_num_code(params.get('speed', params.get('value', 0)))}"

        elif action_type == 'set_vspeed':
            # KIVY COORDINATE FIX: Flip vspeed sign
            # GameMaker: Y=0 at top, increases downward. UP = negative vspeed
            # Kivy: Y=0 at bottom, increases upward. UP = positive vspeed
            # So: kivy_vspeed = -gamemaker_vspeed. Fold the sign into a numeric
            # literal (so -3 -> 3, not "--3"); wrap an expression as -(expr).
            code = _num_code(params.get('speed', params.get('value', 0)))
            try:
                folded = -float(code)
                code = str(int(folded)) if folded.is_integer() else str(folded)
            except ValueError:
                code = f"-{code}"  # code is "(expr)" -> "-(expr)"
            return f"self.vspeed = {code}"

        elif action_type == 'set_speed':
            return f"self.speed = {_num_code(params.get('speed', params.get('value', 0)))}"

        elif action_type == 'set_direction':
            return f"self.direction = {_num_code(params.get('direction', params.get('value', 0)))}"

        elif action_type == 'set_direction_speed':
            # GM's Move Fixed-ish "direction + speed" setter (raycast_1's FPS
            # controls use direction="facing_angle"[+180]). _num_code resolves
            # the bare `facing_angle` to self.facing_angle.
            d = _num_code(params.get('direction', 0))
            s = _num_code(params.get('speed', 4))
            return f"self.direction = {d}; self.speed = {s}"


        elif action_type in ('move_fixed', 'start_moving_direction'):
            # start_moving_direction shares move_fixed's semantics (a set of
            # named directions + a speed; one is chosen at random, 'stop'
            # halts). `directions` may be a LIST (what the events panel's 3x3
            # checkbox picker emits) or a plain STRING naming one direction
            # (what the bundled samples and GMK imports store). Treating a
            # string as a list of directions iterates its CHARACTERS: "right"
            # became five unknown names, each mapped to 0, so every arrow key
            # moved the player right until a wall and then stuck -- issue 5 of
            # the 2026-08-16 pass, on every sample using start_moving_direction.
            speed = params.get('speed', 4)
            dir_map = {
                'right': 0, 'up-right': 45, 'up': 90, 'up-left': 135,
                'left': 180, 'down-left': 225, 'down': 270, 'down-right': 315,
                'stop': -1
            }

            direction_expr = params.get('direction_expr', '')
            if isinstance(direction_expr, str) and direction_expr.strip():
                # direction_expr OVERRIDES `directions` entirely (TODO.md,
                # "start_moving_direction's direction_expr ignored on HTML5
                # and Kivy"), mirroring execute_start_moving_direction_action's
                # own priority: a known direction name (incl. "stop") resolves
                # via dir_map; a plain number is degrees; anything else is an
                # expression resolved through _num_code, which binds bare
                # instance names to self.<name>. move_fixed has no
                # direction_expr param, so this is always skipped for it.
                # random()/irandom()/choose() aren't supported in an
                # expression on this target yet -- a pre-existing, broader
                # _num_code/_resolve_instance_names gap (every action that
                # takes a numeric expression shares it), not specific to this
                # action.
                expr = direction_expr.strip()
                lowered = expr.lower()
                if lowered in dir_map:
                    deg = dir_map[lowered]
                    if deg == -1:
                        return "self.speed = 0"
                    return f"self.direction = {deg}; self.speed = {speed}"
                return f"self.direction = {_num_code(expr, 0)}; self.speed = {speed}"

            directions = _direction_names(params.get('directions', ['right']))
            # Exact membership, not a substring test: `'stop' in "unstoppable"`
            # is True for a raw string.
            if 'stop' in directions:
                return "self.speed = 0"
            movable = [d for d in directions if d != 'stop']
            if not movable:
                return "self.speed = 0"
            elif len(movable) == 1:
                deg = dir_map.get(movable[0], 0)
                return f"self.direction = {deg}; self.speed = {speed}"
            else:
                # GameMaker picks one of the checked directions at random.
                dirs = [str(dir_map.get(d, 0)) for d in movable]
                return f"import random; self.direction = random.choice([{', '.join(dirs)}]); self.speed = {speed}"

        elif action_type == 'stop_movement':
            return "self.hspeed = 0; self.vspeed = 0; self.speed = 0"

        elif action_type == 'snap_to_grid':
            # The action's own grid size, as the desktop reads it (default 32).
            return f"self.snap_to_grid({_num_code(params.get('grid_size', 32), 32)})"

        elif action_type == 'stop_if_no_keys':
            # This is handled as a block action in process_action, not here
            return None

        elif action_type == 'move_grid':
            # Grid-based movement - move one grid cell in specified direction
            # Includes collision checking to prevent moving through walls
            # Also sets hspeed/vspeed to indicate direction for collision handlers
            direction = params.get('direction', 'right')
            grid_size = params.get('grid_size', 32)
            dir_map = {
                'right': (1, 0), 'left': (-1, 0),
                'up': (0, 1), 'down': (0, -1),  # Kivy Y is inverted
                'up-right': (1, 1), 'up-left': (-1, 1),
                'down-right': (1, -1), 'down-left': (-1, -1)
            }
            dx, dy = dir_map.get(direction, (0, 0))
            move_x = dx * grid_size
            move_y = dy * grid_size
            speed = max(1, grid_size // 8)
            # Set hspeed/vspeed to indicate direction (used by collision handlers)
            # Then check for collision before moving; only move if target cell is free
            return f"self.hspeed = {dx * speed}; self.vspeed = {dy * speed}; self._move_grid({move_x}, {move_y})"

        elif action_type == 'move_towards':
            # The old name of move_towards_point. Its own block used to emit an `if` whose body was
            # not re-indented (an IndentationError that stopped the WHOLE object module importing),
            # and took x/y/speed as raw text; it is move_towards_point now.
            return self._convert_simple_action('move_towards_point', params, event_type)

        elif action_type == 'set_gravity':
            # Set gravity direction and strength
            direction = params.get('direction', 270)  # Default: down
            gravity = params.get('gravity', params.get('value', 0.5))
            return f"self.gravity = {gravity}; self.gravity_direction = {direction}"

        elif action_type == 'set_friction':
            # Set friction/deceleration
            friction = params.get('friction', params.get('value', 0.1))
            return f"self.friction = {friction}"

        elif action_type == 'reverse_horizontal':
            # Reverse horizontal direction
            return "self.hspeed = -self.hspeed"

        elif action_type == 'reverse_vertical':
            # Reverse vertical direction
            return "self.vspeed = -self.vspeed"

        elif action_type == 'exit_event':
            # Stop executing remaining actions in this event
            return "return"

        # INSTANCE ACTIONS
        elif action_type == 'create_instance':
            obj_name = params.get('object', '')
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            relative = params.get('relative', False)
            # The position is the author's (y down from the TOP); _create_gm places the new
            # instance there, whatever its own height.
            if relative:
                return f"self._create_gm({obj_name!r}, self._gm_x() + {x}, self._gm_y() + {y})"
            else:
                return f"self._create_gm({obj_name!r}, {x}, {y})"

        elif action_type == 'destroy_instance':
            target = params.get('target', 'self')
            if target == 'object':
                # Destroy EVERY instance of the named object (desktop:
                # runtime/action_spawn.py). A list() snapshot because
                # destroy() only queues the removal, and getattr falls back to
                # the class name like the other object-name matches here.
                target_object = str(params.get('target_object', '') or '')
                if not target_object:
                    return "pass"
                return (f"[_o.destroy() for _o in list(self.scene.instances) "
                        f"if getattr(_o, 'object_name', _o.__class__.__name__) == {target_object!r}]")
            if target == 'other' and 'collision' in event_type:
                return "other.destroy()"
            else:
                return "self.destroy()"

        # ALARM ACTIONS
        elif action_type == 'set_alarm':
            try:
                alarm_num = int(params.get('alarm_number', 0) or 0)
            except (TypeError, ValueError):
                alarm_num = 0
            steps = _num_code(params.get('steps', 30), 30)
            return f"self.alarms[{alarm_num}] = {steps}"

        elif action_type == 'sleep':
            # Blocking pause (matches the desktop runtime); ms clamped to [0, 10000].
            ms = params.get('milliseconds', params.get('ms', params.get('duration', 1000)))
            try:
                ms = max(0, min(10000, int(ms)))
            except (ValueError, TypeError):
                ms = 1000
            return f"import time; time.sleep({ms / 1000.0})"

        # PARTICLES + TIMELINES (Tier 5.1/5.3) -- each emits a single call
        # to the matching GameObject method (kivy_exporter.py's
        # BASE_OBJECT_CODE), mirroring runtime/action_executor.py's
        # execute_*_action signatures. Multi-field/dict-building logic is
        # too big for a one-line expression, the same reason _draw_minimap
        # is a call rather than inline code.
        elif action_type == 'create_particle_system':
            depth = _num_code(params.get('depth', 0))
            return f"self.create_particle_system({depth})"

        elif action_type == 'destroy_particle_system':
            return "self.destroy_particle_system()"

        elif action_type == 'clear_particles':
            return "self.clear_particles()"

        elif action_type == 'create_particle_type':
            sprite = params.get('sprite') or None
            color = str(params.get('color', '#FFFFFF'))
            return (
                "self.create_particle_type("
                f"sprite={sprite!r}, "
                f"size_min={_num_code(params.get('size_min', 1.0))}, "
                f"size_max={_num_code(params.get('size_max', 1.0))}, "
                f"size_increase={_num_code(params.get('size_increase', 0))}, "
                f"color={color!r}, "
                f"alpha={_num_code(params.get('alpha', 1.0))}, "
                f"speed_min={_num_code(params.get('speed_min', 0))}, "
                f"speed_max={_num_code(params.get('speed_max', 0))}, "
                f"direction_min={_num_code(params.get('direction_min', 0))}, "
                f"direction_max={_num_code(params.get('direction_max', 360))}, "
                f"life_min={_num_code(params.get('life_min', 100))}, "
                f"life_max={_num_code(params.get('life_max', 100))})"
            )

        elif action_type == 'create_emitter':
            shape = str(params.get('shape', 'rectangle'))
            return (
                "self.create_emitter("
                f"x={_num_code(params.get('x', 0))}, "
                f"y={_num_code(params.get('y', 0))}, "
                f"width={_num_code(params.get('width', 0))}, "
                f"height={_num_code(params.get('height', 0))}, "
                f"shape={shape!r})"
            )

        elif action_type == 'destroy_emitter':
            return "self.destroy_emitter()"

        elif action_type == 'burst_particles':
            particle_type = _num_code(params.get('particle_type', 0))
            number = _num_code(params.get('number', 10))
            return f"self.burst_particles({particle_type}, {number})"

        elif action_type == 'stream_particles':
            particle_type = _num_code(params.get('particle_type', 0))
            number = _num_code(params.get('number', 1))
            return f"self.stream_particles({particle_type}, {number})"

        elif action_type == 'set_timeline':
            timeline = str(params.get('timeline', ''))
            return f"self.set_timeline({timeline!r})"

        elif action_type == 'set_timeline_position':
            position = _num_code(params.get('position', 0))
            relative = params.get('relative', False)
            if isinstance(relative, str):
                relative = relative.strip().lower() in ('true', '1', 'yes')
            return f"self.set_timeline_position({position}, {bool(relative)!r})"

        elif action_type == 'set_timeline_speed':
            speed = _num_code(params.get('speed', 1.0))
            return f"self.set_timeline_speed({speed})"

        elif action_type == 'start_timeline':
            return "self.start_timeline()"

        elif action_type == 'pause_timeline':
            return "self.pause_timeline()"

        elif action_type == 'stop_timeline':
            return "self.stop_timeline()"

        # ROOM ACTIONS
        elif action_type == 'next_room' or action_type == 'room_goto_next':
            return "from main import goto_next_room; goto_next_room(self.object_name)"

        elif action_type == 'previous_room' or action_type == 'room_goto_previous':
            return "from main import goto_previous_room; goto_previous_room(self.object_name)"

        elif action_type == 'goto_room' or action_type == 'room_goto':
            room_name = params.get('room', params.get('room_name', ''))
            transition = params.get('transition', 'none')
            return f"from main import goto_room; goto_room('{room_name}', '{transition}')"

        elif action_type == 'restart_room' or action_type == 'room_restart':
            # force_rebuild=True: the target IS the current room index, so
            # the normal cache-then-check flow in _do_room_switch would
            # otherwise re-cache-and-reuse the very instance being
            # discarded. Matches the desktop runtime: restart_current_room
            # always rebuilds regardless of the room's persistent flag.
            return ("from main import get_game_app; app = get_game_app(); "
                    "app._switch_to_room(app.current_room_index, force_rebuild=True) "
                    "if app else None")

        elif action_type == 'set_room_speed':
            speed = _num_code(params.get('speed', 30), 30)
            return f"self.scene.set_room_speed({speed})"

        elif action_type == 'set_room_persistent':
            raw = params.get('persistent', True)
            if isinstance(raw, str):
                flag = raw.strip().lower() in ('true', '1', 'yes')
            else:
                flag = bool(raw)
            return f"self.scene.persistent = {flag}"

        elif action_type == 'set_background':
            bg = str(params.get('background', '') or '')
            path = self.background_paths.get(bg) or self.sprite_paths.get(bg) or ''

            visible_raw = params.get('visible', True)
            visible = (visible_raw.strip().lower() in ('true', '1', 'yes')
                       if isinstance(visible_raw, str) else bool(visible_raw))
            foreground_raw = params.get('foreground', False)
            foreground = (foreground_raw.strip().lower() in ('true', '1', 'yes')
                          if isinstance(foreground_raw, str) else bool(foreground_raw))
            tiled_h_raw = params.get('tiled_h', False)
            tiled_h = (tiled_h_raw.strip().lower() in ('true', '1', 'yes')
                       if isinstance(tiled_h_raw, str) else bool(tiled_h_raw))
            tiled_v_raw = params.get('tiled_v', False)
            tiled_v = (tiled_v_raw.strip().lower() in ('true', '1', 'yes')
                       if isinstance(tiled_v_raw, str) else bool(tiled_v_raw))
            hspeed = _num_code(params.get('hspeed', 0), 0)
            vspeed = _num_code(params.get('vspeed', 0), 0)

            if not path and visible:
                return f"pass  # set_background: background {bg!r} not found in export"
            return (f"self.scene.set_background({path!r}, {visible}, {foreground}, "
                    f"{tiled_h}, {tiled_v}, {hspeed}, {vspeed})")

        elif action_type == 'set_background_color':
            color_str = str(params.get('color', '#000000'))
            try:
                hex_str = color_str.lstrip('#')
                rgb = (int(hex_str[0:2], 16) / 255.0,
                       int(hex_str[2:4], 16) / 255.0,
                       int(hex_str[4:6], 16) / 255.0)
            except (ValueError, IndexError):
                rgb = (0.0, 0.0, 0.0)
            show_raw = params.get('show_color', True)
            if isinstance(show_raw, str):
                show = show_raw.strip().lower() in ('true', '1', 'yes')
            else:
                show = bool(show_raw)
            return f"self.scene.set_background_color({rgb!r}, {show})"

        # VIEW / CAMERA ACTIONS — reconfigure the scene's views live. The
        # multi-view render needs the Fbo built at construction (baked
        # views_enabled), so these reconfigure an already-enabled camera; the
        # scene methods no-op safely otherwise. (Was previously "Unknown action
        # type".)
        elif action_type in ('enable_views', 'enable_view'):
            raw = params.get('enable', params.get('enabled', 'true'))
            if isinstance(raw, str):
                flag = raw.strip().lower() in ('true', '1', 'yes')
            else:
                flag = bool(raw)
            return f"self.scene.set_views_enabled({flag})"

        elif action_type in ('set_view', 'view_set'):
            try:
                idx = int(params.get('view', 0))
            except (ValueError, TypeError):
                idx = 0
            if idx < 0 or idx > 7:
                idx = 0
            updates = {}
            for k in ('view_x', 'view_y', 'view_w', 'view_h',
                      'port_x', 'port_y', 'port_w', 'port_h',
                      'hborder', 'vborder', 'hspeed', 'vspeed'):
                if k in params and params[k] not in (None, ''):
                    try:
                        updates[k] = int(float(params[k]))
                    except (ValueError, TypeError):
                        pass
            if 'visible' in params:
                vis = params['visible']
                if isinstance(vis, str):
                    updates['visible'] = vis.strip().lower() in ('true', '1', 'yes')
                else:
                    updates['visible'] = bool(vis)
            if 'follow' in params:
                f = params['follow']
                updates['follow'] = str(f) if f else None
            return f"self.scene.apply_set_view({idx}, {updates!r})"

        # GAME CONTROL ACTIONS
        elif action_type == 'game_end' or action_type == 'end_game':
            return "from kivy.app import App; App.get_running_app().stop()"

        # DELAY ACTION
        elif action_type == 'delay_action':
            frames = params.get('frames', 60)
            then_action = params.get('then_action', '')
            try:
                frames = int(frames)
            except (ValueError, TypeError):
                frames = 60
            delay_seconds = frames / 60.0
            # Room-changing actions need a guard to prevent firing after
            # the room has already changed (e.g., by a subsequent goto_next_room)
            is_room_action = then_action in ('next_room', 'room_goto_next', 'previous_room',
                                              'change_room', 'goto_room', 'restart_room',
                                              'game_end', 'end_game')
            # Generate the delayed action code (import + lambda-friendly call)
            if then_action == 'next_room' or then_action == 'room_goto_next':
                import_code = "from main import goto_next_room"
                call_code = "goto_next_room()"
            elif then_action == 'previous_room':
                import_code = "from main import goto_previous_room"
                call_code = "goto_previous_room()"
            elif then_action == 'game_end' or then_action == 'end_game':
                import_code = "from kivy.app import App"
                call_code = "App.get_running_app().stop()"
            elif then_action == 'restart_room':
                import_code = "from main import get_game_app"
                call_code = "get_game_app()._switch_to_room(get_game_app().current_room_index)"
            elif then_action == 'change_room' or then_action == 'goto_room':
                room_name = params.get('room_name', params.get('room', ''))
                import_code = "from main import goto_room"
                call_code = f"goto_room('{room_name}')"
            else:
                import_code = ""
                call_code = f"None  # delay_action: unknown then_action '{then_action}'"
                is_room_action = False
            if is_room_action:
                # Guard: only fire if still in the same room (prevents double transitions)
                return f"from main import get_game_app; {import_code}; from kivy.clock import Clock; _dr = get_game_app().current_room_index if get_game_app() else -1; Clock.schedule_once(lambda dt: {call_code} if get_game_app() and get_game_app().current_room_index == _dr else None, {delay_seconds})"
            elif import_code:
                return f"{import_code}; from kivy.clock import Clock; Clock.schedule_once(lambda dt: {call_code}, {delay_seconds})"
            else:
                return f"from kivy.clock import Clock; Clock.schedule_once(lambda dt: {call_code}, {delay_seconds})"

        # MESSAGE ACTIONS
        elif action_type == 'show_message' or action_type == 'display_message':
            message = params.get('message', '')
            # Embed via repr() so newlines, quotes and trailing backslashes
            # can't break the generated literal (L21); manual single-quote
            # escaping left those cases as a SyntaxError in the exported module.
            return f"from main import show_message; show_message({message!r})"

        # SCORE/LIVES/HEALTH ACTIONS (use lazy import to avoid circular imports)
        elif action_type == 'set_score':
            value = _num_code(params.get('value', 0))
            relative = bool(params.get('relative', False))
            return f"from main import set_score; set_score({value}, relative={relative})"

        elif action_type == 'set_lives':
            value = _num_code(params.get('value', 3), 3)
            relative = bool(params.get('relative', False))
            return f"from main import set_lives; set_lives({value}, relative={relative})"

        elif action_type == 'set_health':
            value = _num_code(params.get('value', 100), 100)
            relative = bool(params.get('relative', False))
            return f"from main import set_health; set_health({value}, relative={relative})"

        # DRAW ACTIONS — queue runtime-schema commands into
        # self._draw_queue; the scene renders it after on_draw runs
        # (base_object._render_draw_queue).
        elif action_type == 'draw_score':
            caption = str(params.get('caption', 'Score: '))
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            return ("from main import get_game_app as _ga; "
                    f"self._draw_queue.append(dict(type='text', "
                    f"text={caption!r} + str(_ga().score if _ga() else 0), "
                    f"x={x}, y={y}, font=getattr(self, 'draw_font_style', None), "
                    "color=getattr(self, 'draw_color', None) or (255, 255, 255)))")

        elif action_type == 'draw_text':
            text = str(params.get('text', ''))
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            # A bare `global.<name>` draws that global's VALUE, not the seven
            # characters "global.". Deliberately narrow -- exactly the same
            # `^global\.(\w+)$` shape HTML5's engine.js already uses -- so no
            # existing sample's rendered text changes: anything with its own
            # dots, spaces or operators is still drawn literally, matching the
            # note in engine.js's own draw_text case.
            bare_global = _GLOBAL_REF_RE.fullmatch(text.strip())
            if bare_global:
                drawn = "str(%s)" % _GLOBAL_READ.format(name=bare_global.group(1))
            else:
                drawn = repr(text)
            return (f"self._draw_queue.append(dict(type='text', text={drawn}, "
                    f"x={x}, y={y}, font=getattr(self, 'draw_font_style', None), "
                    f"color={_color_code(params)}))")

        elif action_type == 'draw_lives':
            sprite = str(params.get('sprite', '') or '')
            path = self.sprite_paths.get(sprite, '')
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            scale = _num_code(params.get('scale', 1.0), 1.0)
            return ("from main import get_game_app as _ga; "
                    f"self._draw_queue.append(dict(type='lives', "
                    f"count=int(_ga().lives if _ga() else 0), "
                    f"x={x}, y={y}, sprite_path={path!r}, scale={scale}))")

        elif action_type == 'draw_sprite':
            sprite = str(params.get('sprite', params.get('sprite_name', '')) or '')
            path = self.sprite_paths.get(sprite, '')
            if not path:
                return f"pass  # draw_sprite: sprite {sprite!r} not found in export"
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            return (f"self._draw_queue.append(dict(type='sprite', "
                    f"sprite_path={path!r}, x={x}, y={y}))")

        elif action_type in ('draw_rectangle', 'draw_ellipse'):
            # Same shape for both — only the draw-queue 'type' differs,
            # mirroring runtime/action_executor.py's execute_draw_rectangle_
            # /ellipse_action (which are themselves near-identical).
            dq_type = 'rectangle' if action_type == 'draw_rectangle' else 'ellipse'
            x1 = _num_code(params.get('x1', 0))
            y1 = _num_code(params.get('y1', 0))
            x2 = _num_code(params.get('x2', 100))
            y2 = _num_code(params.get('y2', 100))
            filled = params.get('filled', True)
            filled = filled if isinstance(filled, bool) else str(filled).lower() in ('true', '1', 'yes')
            return (f"self._draw_queue.append(dict(type={dq_type!r}, "
                    f"x1={x1}, y1={y1}, x2={x2}, y2={y2}, filled={filled}, "
                    f"color={_color_code(params)}))")

        elif action_type == 'draw_circle':
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            radius = _num_code(params.get('radius', 50))
            filled = params.get('filled', True)
            filled = filled if isinstance(filled, bool) else str(filled).lower() in ('true', '1', 'yes')
            return (f"self._draw_queue.append(dict(type='circle', "
                    f"x={x}, y={y}, radius={radius}, filled={filled}, "
                    f"color={_color_code(params)}))")

        elif action_type == 'draw_line':
            x1 = _num_code(params.get('x1', 0))
            y1 = _num_code(params.get('y1', 0))
            x2 = _num_code(params.get('x2', 100))
            y2 = _num_code(params.get('y2', 100))
            return (f"self._draw_queue.append(dict(type='line', "
                    f"x1={x1}, y1={y1}, x2={x2}, y2={y2}, "
                    "color=getattr(self, 'draw_color', None) or (0, 0, 0)))")

        elif action_type == 'draw_arrow':
            # tip1/tip2 are computed once at RUN time (positions may be
            # expressions), mirroring execute_draw_arrow_action's
            # atan2/cos/sin geometry exactly — the draw-queue renderer
            # (both the pygame runtime and _dq_render_cmd) just draws the
            # three pre-computed segments, it doesn't know about "arrows".
            x1 = _num_code(params.get('x1', 0))
            y1 = _num_code(params.get('y1', 0))
            x2 = _num_code(params.get('x2', 100))
            y2 = _num_code(params.get('y2', 100))
            tip_size = _num_code(params.get('tip_size', 10), 10)
            return (
                "import math as _m; "
                f"_ax1, _ay1, _ax2, _ay2, _ats = {x1}, {y1}, {x2}, {y2}, {tip_size}; "
                "_aang = _m.atan2(_ay2 - _ay1, _ax2 - _ax1); "
                "_at1x = _ax2 - _ats * _m.cos(_aang - _m.pi / 6); "
                "_at1y = _ay2 - _ats * _m.sin(_aang - _m.pi / 6); "
                "_at2x = _ax2 - _ats * _m.cos(_aang + _m.pi / 6); "
                "_at2y = _ay2 - _ats * _m.sin(_aang + _m.pi / 6); "
                "self._draw_queue.append(dict(type='arrow', x1=_ax1, y1=_ay1, "
                "x2=_ax2, y2=_ay2, tip1_x=_at1x, tip1_y=_at1y, tip2_x=_at2x, "
                "tip2_y=_at2y, color=getattr(self, 'draw_color', None) or (0, 0, 0)))"
            )

        elif action_type == 'draw_variable':
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            var_name = str(params.get('variable', '') or '')
            expr = _resolve_instance_names(var_name) if var_name else "''"
            return (f"self._draw_queue.append(dict(type='text', text=str({expr}), "
                    f"x={x}, y={y}, font=getattr(self, 'draw_font_style', None), "
                    "color=getattr(self, 'draw_color', None) or (0, 0, 0)))")


        elif action_type == 'draw_health_bar':
            x1 = _num_code(params.get('x1', 0))
            y1 = _num_code(params.get('y1', 0))
            x2 = _num_code(params.get('x2', 100))
            y2 = _num_code(params.get('y2', 20))
            back_color = str(params.get('back_color', '#FF0000'))
            bar_color = str(params.get('bar_color', '#00FF00'))
            return ("from main import get_game_app as _ga; "
                    f"self._draw_queue.append(dict(type='health_bar', "
                    f"x1={x1}, y1={y1}, x2={x2}, y2={y2}, "
                    f"health=(_ga().health if _ga() else 100), "
                    f"back_color={back_color!r}, bar_color={bar_color!r}))")

        elif action_type == 'draw_background':
            bg = str(params.get('background', params.get('background_name', '')) or '')
            path = self.background_paths.get(bg, '')
            if not path:
                return f"pass  # draw_background: background {bg!r} not found in export"
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            tiled = params.get('tiled', False)
            tiled = tiled if isinstance(tiled, bool) else str(tiled).lower() in ('true', '1', 'yes')
            return (f"self._draw_queue.append(dict(type='background', "
                    f"background_path={path!r}, x={x}, y={y}, tiled={tiled}))")

        elif action_type == 'set_draw_color':
            color = str(params.get('color', '#000000'))
            try:
                hex_str = color.lstrip('#')
                rgb = (int(hex_str[0:2], 16), int(hex_str[2:4], 16),
                       int(hex_str[4:6], 16))
            except (ValueError, IndexError):
                rgb = (0, 0, 0)
            return f"self.draw_color = {rgb!r}"

        elif action_type == 'set_draw_font':
            # Stored for parity; the renderer uses one font, same as the
            # pygame runtime's _draw_text.
            font_name = str(params.get('font', ''))
            style = self.font_styles.get(font_name)
            return f"self.draw_font = {font_name!r}; self.draw_font_style = {style!r}"

        # INSTANCE CREATION / DESTRUCTION CLUSTER
        elif action_type == 'create_moving_instance':
            obj_name = str(params.get('object', ''))
            if not obj_name:
                return "pass  # create_moving_instance: no object specified"
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            direction = _num_code(params.get('direction', 0))
            speed = _num_code(params.get('speed', 0))
            return (f"_cmi = self.scene.create_instance({obj_name!r}, {x}, {y}); "
                    f"_cmi and setattr(_cmi, 'direction', {direction}); "
                    f"_cmi and setattr(_cmi, 'speed', {speed})")

        elif action_type == 'create_random_instance':
            choices = [str(params.get(f'object{i}'))
                       for i in range(1, 5) if params.get(f'object{i}')]
            if not choices:
                return "pass  # create_random_instance: no objects specified"
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            return (f"import random as _rnd; "
                    f"self._create_gm(_rnd.choice({choices!r}), {x}, {y})")

        elif action_type == 'jump_to_random':
            snap_h = _num_code(params.get('snap_h', 1), 1)
            snap_v = _num_code(params.get('snap_v', 1), 1)
            return f"self.jump_to_random({snap_h}, {snap_v})"

        elif action_type == 'wrap_around_room':
            # Wrap to the opposite edge on leaving the room (mirrors
            # execute_wrap_around_room_action). Self-targeted, like the runtime.
            def _flag(key):
                return str(params.get(key, True)).strip().lower() not in ('false', '0', 'no')
            return f"self.wrap_around_room({_flag('horizontal')}, {_flag('vertical')})"

        elif action_type == 'jump_to_start':
            # Reset to spawn (mirrors execute_jump_to_start), honouring GM
            # "Applies to": self, other (in a collision), or every instance of a
            # named object type. Each object carries object_name + jump_to_start().
            target = params.get('target', 'self')
            if target == 'other' and 'collision' in event_type:
                return "other.jump_to_start()"
            if target == 'object':
                obj = str(params.get('target_object', '') or '')
                if obj:
                    return (f"[_o.jump_to_start() for _o in list(self.scene.instances) "
                            f"if getattr(_o, 'object_name', '') == {obj!r}]")
            return "self.jump_to_start()"

        elif action_type == 'destroy_at_position':
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            radius = _num_code(params.get('radius', 32), 32)
            obj_filter = str(params.get('object', 'all') or 'all')
            relative = bool(params.get('relative', False))
            return (f"self.destroy_at_position({x}, {y}, {radius}, "
                    f"{obj_filter!r}, relative={relative})")

        elif action_type in ('set_direction_speed', 'move_free'):
            # move_free is the same "exact direction + speed" primitive as
            # set_direction_speed (identical params) -- runtime/
            # action_handlers/movement_handlers.py's handle_move_free
            # delegates to execute_set_direction_speed_action directly, so
            # this codegen can too (docs/DEFERRED_GAPS_2026_PLAN.md (deleted) Tier 3).
            direction = _num_code(params.get('direction', 0))
            speed = _num_code(params.get('speed', 4))
            return f"self.direction = {direction}; self.speed = {speed}"

        elif action_type == 'move_towards_point':
            # Direct Kivy-space port (Tier 3): target x/y are interpreted in
            # the SAME coordinate space self.x/self.y already live in, same
            # convention jump_to_position uses (no GM-y-down flip) -- so
            # this needs no sign correction the way block_world's
            # move_and_collide did for its own dy parameter.
            #
            # Each line below must stand alone with NO nested indentation --
            # process_action's multi-line handling calls line.strip() on
            # every line before re-indenting it at the SAME base level, so a
            # literal "if:\n    body" here would silently lose its
            # indentation (caught by a real export + compile check, not
            # assumed). Ternaries avoid needing a block at all.
            tx = _num_code(params.get('x', 0))
            ty = _num_code(params.get('y', 0))
            speed = _num_code(params.get('speed', 4))
            return (
                f"_mtp_dx = ({tx}) - self._gm_x()\n"
                # the target is the author's y (down); hspeed/vspeed stay in Kivy's space (up)
                f"_mtp_dy = -(({ty}) - self._gm_y())\n"
                f"_mtp_dist = (_mtp_dx ** 2 + _mtp_dy ** 2) ** 0.5\n"
                f"self.hspeed = 0 if _mtp_dist == 0 else _mtp_dx / _mtp_dist * ({speed})\n"
                f"self.vspeed = 0 if _mtp_dist == 0 else _mtp_dy / _mtp_dist * ({speed})"
            )

        elif action_type == 'bounce':
            # Faithful port of ONLY execute_bounce_action's own "no
            # collision-block-axis info available" fallback branch (Tier 3):
            # Kivy's collision model has no h_blocked/v_blocked equivalent
            # to reverse a specific axis against, so this always takes the
            # larger-magnitude-component path desktop itself falls back to
            # outside a live collision context. A single ternary-based
            # tuple assignment avoids the same nested-indentation trap
            # move_towards_point's comment explains.
            return ("self.hspeed, self.vspeed = "
                    "(-self.hspeed, self.vspeed) if abs(self.hspeed) >= abs(self.vspeed) "
                    "else (self.hspeed, -self.vspeed)")

        elif action_type == 'stop_sound':
            sound = params.get('sound', params.get('sound_name', ''))
            path = self.sound_paths.get(sound)
            if path:
                return f"from main import stop_sound; stop_sound('{path}')"
            return f"pass  # stop_sound: sound '{sound}' not found in export"

        elif action_type == 'check_sound':
            sound = params.get('sound', params.get('sound_name', ''))
            not_flag = params.get('not_flag', False)
            if isinstance(not_flag, str):
                not_flag = not_flag.strip().lower() in ('true', '1', 'yes')
            path = self.sound_paths.get(sound)
            if not path:
                # Unknown sound: matches the desktop no-sound-specified
                # fallback (not not_flag -- "is playing" is False, "is NOT
                # playing" is True).
                self._open_guard(f"if {not bool(not_flag)}:")
                return
            self.add_line("from main import is_sound_playing as _cs_playing")
            cond = (f"if not _cs_playing('{path}'):" if not_flag
                   else f"if _cs_playing('{path}'):")
            self._open_guard(cond)
            return

        elif action_type == 'draw_scaled_text':
            text = str(params.get('text', ''))
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            xscale = _num_code(params.get('xscale', 1.0), 1.0)
            yscale = _num_code(params.get('yscale', 1.0), 1.0)
            return (f"self._draw_queue.append(dict(type='scaled_text', text={text!r}, "
                    f"x={x}, y={y}, xscale={xscale}, yscale={yscale}, font=getattr(self, 'draw_font_style', None), "
                    "color=getattr(self, 'draw_color', None) or (0, 0, 0)))")

        elif action_type == 'fill_color':
            color = str(params.get('color', '#000000'))
            return f"self._draw_queue.append(dict(type='fill', color={color!r}))"

        elif action_type == 'set_alpha':
            alpha = _num_code(params.get('alpha', 1.0), 1.0)
            return (f"self.image_alpha = max(0.0, min(1.0, float({alpha})))")

        elif action_type == 'set_color':
            color = str(params.get('color', '#FFFFFF')).lstrip('#')
            alpha = _num_code(params.get('alpha', 1.0), 1.0)
            try:
                r, g, b = (int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16))
            except (ValueError, IndexError):
                r, g, b = 255, 255, 255
            return (f"self.image_blend = ({r}, {g}, {b}); "
                    f"self.image_alpha = max(0.0, min(1.0, float({alpha})))")

        elif action_type == 'set_image_index':
            frame = _num_code(params.get('frame', 0), 0)
            return f"self.image_index = float({frame})"

        elif action_type == 'set_image_speed':
            speed = _num_code(params.get('speed', 1.0), 1.0)
            return f"self.image_speed = float({speed})"

        elif action_type == 'start_animation':
            return "self.image_speed = 1.0"

        elif action_type == 'stop_animation':
            return "self.image_speed = 0.0"

        elif action_type == 'set_room_caption':
            # Reuses set_window_caption's own generated function -- same
            # underlying effect (game_runner.window_caption + update_caption
            # on desktop), just without the score/lives/health toggle
            # parameters set_window_caption itself exposes.
            caption = params.get('caption', '')
            return (f"from main import set_window_caption; "
                    f"set_window_caption(caption={caption!r})")

        elif action_type == 'check_room':
            room_param = str(params.get('room', ''))
            not_flag = params.get('not_flag', False)
            if isinstance(not_flag, str):
                not_flag = not_flag.strip().lower() in ('true', '1', 'yes')
            self.add_line("from main import get_game_app as _cr_ga, ROOM_ORDER as _cr_ro")
            self.add_line("_cr_app = _cr_ga()")
            self.add_line("_cr_idx = _cr_app.current_room_index if _cr_app else -1")
            self.add_line(f"_cr_target = {room_param!r}")
            self.add_line("if _cr_target == '__current__': _cr_match = True")
            self.add_line("elif _cr_target == '__next__': _cr_match = 0 <= _cr_idx and _cr_idx + 1 < len(_cr_ro)")
            self.add_line("elif _cr_target == '__prev__': _cr_match = _cr_idx - 1 >= 0")
            self.add_line("else: _cr_match = _cr_idx >= 0 and _cr_ro[_cr_idx] == _cr_target")
            cond = "if not _cr_match:" if not_flag else "if _cr_match:"
            self._open_guard(cond)
            return

        elif action_type == 'show_info':
            # Builds the same "Name / Version: x / By: y / description"
            # message shape execute_show_info_action does, from PROJECT_META
            # (baked at export time -- kivy_exporter.py's _generate_main_app).
            self.add_line("from main import PROJECT_META as _si_meta, show_message as _si_show")
            self.add_line("_si_msg = _si_meta['name'] + '\\nVersion: ' + _si_meta['version'] + '\\nBy: ' + _si_meta['author']")
            self.add_line("if _si_meta['description']: _si_msg += '\\n\\n' + _si_meta['description']")
            self.add_line("_si_show(_si_msg)")
            return

        elif action_type == 'show_video':
            # Opens in the system's video player, same as the desktop
            # runtime -- not in-engine playback. The video file itself is
            # NOT copied into the export bundle (no video-asset pipeline
            # exists), so this only works if `filename` resolves to a real
            # path at runtime (e.g. an absolute path) -- an honest, narrower
            # scope than desktop's project-relative resolution.
            filename = params.get('filename', '')
            return f"from main import show_video_file; show_video_file({filename!r})"

        elif action_type == 'open_webpage':
            url = params.get('url', '')
            return f"from main import open_webpage as _ow; _ow({url!r})"

        elif action_type == 'splash_show_text':
            text = str(params.get('text', ''))
            return f"from main import show_message; show_message({text!r})"

        elif action_type == 'splash_show_image':
            image = params.get('image', '')
            path = self.sprite_paths.get(image)
            if path:
                return f"from main import show_splash_image; show_splash_image('{path}')"
            return f"pass  # splash_show_image: sprite '{image}' not found in export"

        elif action_type == 'save_game':
            filename = params.get('filename', 'savegame.sav')
            return f"from savegame import save_game as _sg; _sg({filename!r})"

        elif action_type == 'load_game':
            filename = params.get('filename', 'savegame.sav')
            return f"from savegame import load_game as _lg; _lg({filename!r})"

        elif action_type == 'test_question':
            # Kivy's dialogs are callback-driven (see show_message), not a
            # blocking call that can hand back an immediate bool the way
            # desktop's Qt QMessageBox.exec() does -- there is no
            # synchronous "wait for the click" primitive to build a real
            # Yes/No gate on here. Defaults to True (proceed), matching the
            # desktop handler's OWN documented fallback for when a modal
            # can't be shown ("Qt not available, defaulting to True") rather
            # than silently dropping the action or guessing False.
            self._open_guard("if True:  # test_question: Kivy has no blocking Yes/No dialog; defaults to Yes")
            return

        elif action_type == 'set_window_caption':
            # repr() the caption (free text) so an apostrophe/newline/backslash
            # can't break the literal — same fix as show_message. bool() the
            # flags so a non-bool stored value can't emit invalid Python.
            caption = params.get('caption', '')
            show_score = bool(params.get('show_score', True))
            show_lives = bool(params.get('show_lives', True))
            show_health = bool(params.get('show_health', False))
            return (f"from main import set_window_caption; set_window_caption("
                    f"caption={caption!r}, show_score={show_score}, "
                    f"show_lives={show_lives}, show_health={show_health})")

        elif action_type == 'jump_to_position':
            # Teleport to a specific position
            x = _num_code(params.get('x', 0))
            y = _num_code(params.get('y', 0))
            relative = params.get('relative', False)
            # The author's y is down from the top: +y is DOWN (a smaller Kivy y), and an
            # absolute y is converted.
            if relative:
                return f"self.x += {x}; self.y -= {y}"
            else:
                return f"self._set_gm_x({x}); self._set_gm_y({y})"

        elif action_type == 'change_instance':
            # Change the object type (sprite) of this instance
            new_object = params.get('object', params.get('new_object', ''))
            # B17: a literal True/False, decided by the same rule as the
            # desktop engine (the raw value was pasted in, so "false"
            # produced uncompilable code and "0" only worked by accident).
            from runtime.gm_math import param_is_true
            perform_events = param_is_true(params.get('perform_events'), True)
            if new_object:
                return f"self.change_to('{new_object}', perform_events={perform_events})"
            else:
                return "pass  # change_instance: no target object specified"

        elif action_type == 'if_object_exists':
            # Conditional: gate the nested then/else actions on object existence.
            # Returning a bare expression (the old behaviour) left the gated
            # actions running unconditionally. Mirror if_condition's block handling.
            object_name = params.get('object', '')
            # The runtime stores the negation flag as not_flag; accept the older
            # negate/not keys too so existing project JSON still exports correctly.
            negate = params.get('not_flag', params.get('negate', params.get('not', False)))
            cond = f"self.scene.object_exists('{object_name}')"
            condition = f"not {cond}" if negate else cond

            then_actions = params.get('then_actions', [])
            if then_actions:
                self.add_line(f"if {condition}:")
                self.push_indent()
                for nested_action in then_actions:
                    if isinstance(nested_action, dict):
                        self.process_action(nested_action, event_type)
                self.pop_indent()

                # Process else_actions if present
                else_actions = params.get('else_actions', [])
                if else_actions:
                    self.add_line("else:")
                    self.push_indent()
                    for nested_action in else_actions:
                        if isinstance(nested_action, dict):
                            self.process_action(nested_action, event_type)
                    self.pop_indent()
                self._complete_unit()
            else:
                # No nested actions: guard the next action / block (H6)
                self._open_guard(f"if {condition}:")
            return

        elif action_type == 'set_variable':
            # Set a variable to a value. Known-numeric attrs go through
            # _num_code (empty/expression safe); a custom var may hold a
            # number OR a string, so use _literal (number as-is, else a
            # repr'd string) — either way a cleared or quoted field can't
            # emit uncompilable Python.
            var_name = params.get('variable', params.get('name', 'temp'))
            raw = params.get('value', 0)
            relative = params.get('relative', False)
            numeric_attrs = ['x', 'y', 'hspeed', 'vspeed', 'speed', 'direction',
                             'visible', 'solid']

            # gm=True: the author's arithmetic on `y` (`y = y - 4`, `hp = y`) is in the editor's
            # y-down space, so a read of y is converted from Kivy's, and a WRITE to y is
            # converted back below. x needs neither.
            value = (_num_code(raw, gm=True) if var_name in numeric_attrs
                     else _value_code(raw, gm=True))

            # Who it applies to: the `scope` parameter (self / other / global) or GameMaker's
            # "Applies to" `target`, as the desktop resolves them (see _applies_to) -- unless the
            # NAME carries its own prefix, which the action's description also offers
            # ("self.var, global.var, or bare names"). This used to prepend `self.`
            # unconditionally, so `self.coins` wrote to `self.self.coins` and `global.coins`
            # emitted `self.global.coins`, a SyntaxError (`global` is reserved) that took the
            # whole generated module's import with it -- and the scope parameter was ignored.
            name = str(var_name).strip()
            kind, object_name = _applies_to(params)

            target = _GLOBAL_REF_RE.fullmatch(name)
            if target:
                kind, name = 'global', target.group(1)
            elif name.startswith('self.'):
                kind, name = 'self', name[len('self.'):]
            elif name.startswith('other.'):
                kind, name = 'other', name[len('other.'):]

            if kind == 'global':
                if relative:
                    value = "%s + %s" % (_GLOBAL_READ.format(name=name), value)
                return _GLOBAL_WRITE.format(name=name, value=value)

            if kind == 'object':
                if not object_name:
                    return f"pass  # set_variable {var_name!r}: 'object' target with no object"
                # Every live instance of that object (GM's "Applies to": an object).
                return (f"self._set_var_all({object_name!r}, {name!r}, {value}, "
                        f"{bool(relative)!r})")

            holder = 'self'
            if kind == 'other':
                # `other` is a real name only inside a collision handler; the generator emits
                # None for it everywhere else (see the other_expr sites), matching the runtime's
                # _collision_other-or-None. Writing through None would raise, so drop the write
                # the way the runtime silently does.
                if 'collision' not in (event_type or ''):
                    return (f"pass  # set_variable {var_name!r}: 'other' only "
                            "exists in a collision event")
                holder = 'other'

            if name == 'y':
                # The author's y is down from the top; Kivy's is up from the bottom: +y is DOWN
                # (a smaller Kivy y), and an absolute y is converted.
                return (f"{holder}.y -= {value}" if relative else f"{holder}._set_gm_y({value})")
            if name == 'x' and not relative:
                # The author's x is the sprite's origin point; the widget's is the picture's edge.
                return f"{holder}._set_gm_x({value})"
            if name == 'vspeed':
                # The author's vspeed is positive DOWN; Kivy's is positive UP (set_vspeed flips on
                # export the same way), so a jump written `vspeed = -8` went DOWN.
                return (f"{holder}.vspeed -= {value}" if relative else f"{holder}.vspeed = -({value})")
            if name in numeric_attrs and relative:
                return f"{holder}.{name} += {value}"
            if relative:
                return f"{holder}.{name} = getattr({holder}, {name!r}, 0) + {value}"
            return f"{holder}.{name} = {value}"

        elif action_type == 'comment':
            # GM comments are real (no-op) actions: they can be the guarded
            # unit of a conditional, so emit a statement, not a bare comment.
            text = str(params.get('text', '')).replace('\n', ' ')
            return f"pass  # {text}" if text else "pass  # comment"

        elif action_type == 'set_sprite':
            # Swap the instance's sprite and/or set the current frame
            # (subimage) / animation speed. sprite='<self>' (or empty) keeps
            # the current sprite and only touches frame/speed, matching the
            # runtime's execute_set_sprite_action.
            sprite_name = params.get('sprite', '<self>')
            parts = []
            if sprite_name and sprite_name != '<self>':
                path = self.sprite_paths.get(sprite_name)
                if path:
                    parts.append(f"self.set_sprite('{path}')")
                else:
                    parts.append(f"pass  # set_sprite: '{sprite_name}' not found in export")
            # subimage / speed default to -1 ("don't change"), so a literal
            # below zero is skipped. An EXPRESSION is emitted rather than
            # dropped: these used to go through int()/float(), and anything
            # non-numeric raised and was silently discarded. plateforme_3 gives
            # every bonus a random frame with `subimage=random(image_number)`,
            # so all 52 of them showed frame 0 (issue 8). The base object
            # provides `image_number`, `random` and `irandom` for exactly these
            # expressions; _num_code binds the bare names to self.
            #
            # The -1 sentinel stays a LITERAL convention: an expression's value
            # is not known at export time, and evaluating it twice to test for
            # -1 would draw a different random frame than it assigned.
            parts.extend(_sprite_frame_code(params))
            return "; ".join(parts) if parts else "pass  # set_sprite: no change"

        elif action_type == 'restart_game':
            # Restart from the first room. GameApp.restart_game() clears the
            # persistent-room cache (every room rebuilds fresh again, even
            # ones marked persistent) before switching — mirrors the desktop
            # runtime's restart_game, which unconditionally rebuilds every
            # room regardless of its persistent flag.
            return ("from main import get_game_app; _app = get_game_app(); "
                    "(_app.restart_game() if _app else None)")

        elif action_type == 'play_sound':
            # Resolve the sound name to its exported path and call the
            # SoundLoader-backed play_sound() helper in the generated main.py.
            sound = params.get('sound', params.get('sound_name', ''))
            volume = params.get('volume', 1.0)
            try:
                volume = float(volume)
            except (ValueError, TypeError):
                volume = 1.0
            path = self.sound_paths.get(sound)
            if path:
                return (f"from main import play_sound; "
                        f"play_sound('{path}', {volume})")
            return f"pass  # play_sound: sound '{sound}' not found in export"

        elif action_type == 'play_music':
            # Music assets live in the same sounds dict/folder as sound
            # effects, so the same path map resolves them (desktop reads the
            # asset's kind instead). Same parameters as the desktop action:
            # music, loop (default True), volume (default 0.7).
            music = params.get('music', params.get('sound', ''))
            path = self.sound_paths.get(music)
            if not path:
                return f"pass  # play_music: music '{music}' not found in export"
            loop = params.get('loop', True)
            if isinstance(loop, str):
                loop = loop.strip().lower() not in ('false', '0', 'no', '')
            volume = _num_code(params.get('volume', 0.7), 0.7)
            return (f"from main import play_music; "
                    f"play_music('{path}', {bool(loop)}, {volume})")

        elif action_type == 'stop_music':
            return "from main import stop_music; stop_music()"

        elif action_type == 'set_volume':
            volume = _num_code(params.get('volume', 1.0), 1.0)
            return f"from main import set_volume; set_volume({volume})"

        elif action_type == 'show_highscore':
            # Show the high-score table (highscore.py module), prompting for a
            # name when the current score qualifies unless disabled.
            allow = params.get('allow_new_entry', True)
            return ("from highscore import show_highscore; "
                    f"show_highscore(allow_new_entry={bool(allow)})")

        elif action_type == 'clear_highscore':
            return "from highscore import clear_highscore; clear_highscore()"

        # DEFAULT
        else:
            # Extension-contributed action codegen (Stage C2c): an action an
            # extension owns (e.g. the raycast 3D-View actions) generates its
            # code here instead of code_generator enumerating it.
            _ext = _extension_codegen().get(action_type)
            if _ext is not None:
                return _ext(self, params, event_type)
            logger.warning(f"Unknown action type '{action_type}'")
            _UNSUPPORTED_ACTIONS.add(action_type)   # surfaced to the user post-export
            return f"pass  # TODO: {action_type}"


