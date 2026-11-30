"""The game window's size for a room -- one rule for every target.

A room is shown at its own size. Only a room with views enabled is clamped,
per axis and only downwards, to the window size the project declares
(``settings.window_width`` / ``window_height``): there a camera scrolls
through the rest of the room (views_1: a 2400x800 room seen through an
800x600 window). Without views nothing scrolls, so clamping would just hide
part of the room -- a 1024x768 room added to maze_1 (480x480 declared) ran
in a 480x480 window showing only its top-left corner.

Used by the desktop runtime (``GameRunner._window_size_for``), the HTML5
exporter (the page's first size; ``engine.js`` ``_windowSizeFor`` mirrors
it for room changes) and the Kivy exporter. Pure: no pygame, no Qt.
"""


def _declared(value):
    """A usable declared dimension, or None (missing, zero, rubbish)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if value != value or value in (float('inf'), float('-inf')):
        return None
    return value if value > 0 else None


def room_views_enabled(room_data) -> bool:
    """Whether a room's JSON turns views on (both spellings in use)."""
    room_data = room_data or {}
    return bool(room_data.get('views_enabled', room_data.get('enable_views', False)))


def window_size_for(width, height, views_enabled, settings) -> tuple:
    """Window size for a room of ``width`` x ``height``."""
    if not views_enabled:
        return width, height
    settings = settings or {}
    declared_w = _declared(settings.get('window_width'))
    declared_h = _declared(settings.get('window_height'))
    if declared_w is not None and declared_w < width:
        width = int(declared_w)
    if declared_h is not None and declared_h < height:
        height = int(declared_h)
    return width, height
