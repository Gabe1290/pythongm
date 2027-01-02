#!/usr/bin/env python3
"""Export-time DATA collection for the Block World extension (Phase 6,
Units 8-9 of docs/VOXEL_WORLD_PLAN.md, deleted).

Desktop's ``load_block_world`` action (handlers.py) opens a project-relative
JSON file straight off disk at ``game_start``. A browser export has no
filesystem, and a Kivy export's runtime has no live copy of ``project.json``
to read a path out of (see export_kivy.py's own docstring) -- both need the
referenced world data EMBEDDED at export time instead. This module is the
generic hook ``html5_exporter.py``/``kivy_exporter.py`` call for every
enabled extension (see their own ``_collect_extension_data`` docstrings);
it does not import pygame or anything export-target-specific.

``collect_export_data`` walks every object's events for ``load_block_world``
actions, reads each referenced file relative to ``project_path``, and
returns ``{"block_world_files": {data_file: block_list}}`` -- exactly the
``to_block_list`` shape ``state.load_block_list`` already expects, so both
export ports can hand the result straight to their own load_block_list port
with no reshaping.

It also returns ``{"block_textures": {filename: base64_png_bytes}}`` --
every one of the 32 CC0 block-face textures (extensions/block_world/
textures/source_hand_painted_expanded/), base64-encoded, so the real
per-pixel wall/top/bottom rendering added in Phase 6 Tier 4
(docs/DEFERRED_GAPS_2026_PLAN.md, deleted) has real pixels to draw on HTML5 (data
URIs, no filesystem) and Kivy (decoded back to real files at export time
by KivyExporter -- see its own docstring). Embedded unconditionally
(~1.2MB total) rather than scanning which block types a given project
actually uses -- the same simplicity/bound tradeoff BLOCK_FACE_COLORS
already makes on both export ports for all 30 block types.
"""
import base64
import json
from pathlib import Path

_TEXTURE_DIR = Path(__file__).parent / "textures" / "source_hand_painted_expanded"


def _iter_action_lists(events):
    """Yield every action LIST reachable from an object's ``events`` dict --
    top-level event actions, and each keyed sub-event's (keyboard/
    keyboard_press, one list per key) actions."""
    if not isinstance(events, dict):
        return
    for value in events.values():
        if not isinstance(value, dict):
            continue
        if "actions" in value:
            yield value["actions"]
        else:
            # A keyed sub-event dict (keyboard/keyboard_press: {key: {...}}).
            for sub in value.values():
                if isinstance(sub, dict) and "actions" in sub:
                    yield sub["actions"]


def _iter_actions(action_list):
    """Yield every action dict in ``action_list``, recursing into
    if_condition's then_actions/else_actions -- the only nesting shape this
    project's action model has (see events/action_types.py)."""
    if not isinstance(action_list, list):
        return
    for action in action_list:
        if not isinstance(action, dict):
            continue
        yield action
        params = action.get("parameters", {})
        if isinstance(params, dict):
            for key in ("then_actions", "else_actions"):
                yield from _iter_actions(params.get(key, []))


def _load_block_world_data_files(project_data):
    """Every distinct ``data_file`` a ``load_block_world`` action in this
    project references, across every object."""
    files = set()
    objects = project_data.get("assets", {}).get("objects", {})
    for obj_data in objects.values():
        if not isinstance(obj_data, dict):
            continue
        for action_list in _iter_action_lists(obj_data.get("events", {})):
            for action in _iter_actions(action_list):
                action_type = action.get("action_type", action.get("action", ""))
                if action_type != "load_block_world":
                    continue
                data_file = str(action.get("parameters", {}).get("data_file", ""))
                if data_file:
                    files.add(data_file)
    return files


def _collect_block_textures():
    """{filename: base64_bytes} for every unique texture file
    state.BLOCK_TYPES references. ABSOLUTE import (not `from .state import`)
    -- both exporters exec() this module in a bare namespace dict with no
    __name__/__package__, and a relative import needs __package__ to
    resolve; an absolute import works fine off sys.path either way."""
    from extensions.block_world.state import BLOCK_TYPES

    filenames = set()
    for faces in BLOCK_TYPES.values():
        for key, value in faces.items():
            if key in ("top", "bottom", "side", "all"):
                filenames.add(value)

    textures = {}
    for filename in filenames:
        try:
            with open(_TEXTURE_DIR / filename, "rb") as f:
                textures[filename] = base64.b64encode(f.read()).decode("ascii")
        except OSError:
            continue   # a missing texture file degrades to the flat-color fallback
    return textures


def collect_export_data(project_path, project_data):
    """Read every referenced block-world data file plus the full texture set,
    returning both embeddable.

    Silently skips a missing/unreadable/malformed world-data file (mirrors
    handlers.execute_load_block_world_action's own no-op-on-bad-input
    behaviour) rather than failing the whole export over one bad path.
    """
    result = {}
    for data_file in _load_block_world_data_files(project_data):
        try:
            path = Path(project_path) / data_file
            with open(path, "r", encoding="utf-8") as f:
                block_list = json.load(f)
            if isinstance(block_list, list):
                result[data_file] = block_list
        except (OSError, ValueError):
            continue
    return {"block_world_files": result, "block_textures": _collect_block_textures()}
