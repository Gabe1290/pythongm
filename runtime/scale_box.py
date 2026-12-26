"""Where a scaled instance's boxes are (docs/FOLLOWUPS_2026-12-26_PLAN.md A2).

GameMaker scales an instance about its sprite's origin. These helpers give the collision box and
the spatial-grid extent under that rule. With scale 1 they return exactly the arithmetic the engine
has always used, so an unscaled game does not move by even a float rounding.
"""
from numbers import Real


def instance_scale(instance):
    """(scale_x, scale_y), each 1 when absent, zero or not a number (a test stand-in)."""
    def one(name):
        v = getattr(instance, name, 1)
        return v if isinstance(v, Real) and v else 1
    return one('scale_x'), one('scale_y')


def box_at(instance, x, y):
    """(x, y, w, h) of the instance's collision box with its origin at (x, y): the sprite's bbox
    placed by its origin and scaled about it (a negative scale mirrors). The mouse box
    (input_handler.point_over_instance) uses the same rule."""
    s = instance.sprite
    sx, sy = instance_scale(instance)
    if sx == 1 and sy == 1:
        return (x - s.origin_x + s.bbox_left, y - s.origin_y + s.bbox_top,
                s.bbox_right - s.bbox_left, s.bbox_bottom - s.bbox_top)
    x1, x2 = sorted((x + (s.bbox_left - s.origin_x) * sx, x + (s.bbox_right - s.origin_x) * sx))
    y1, y2 = sorted((y + (s.bbox_top - s.origin_y) * sy, y + (s.bbox_bottom - s.origin_y) * sy))
    return (x1, y1, x2 - x1, y2 - y1)


def grid_extent(instance, x, y):
    """(x, y, w, h) the spatial grid files an instance under, origin at (x, y).

    Unscaled: exactly the old (x, y, cached size), which the grid's one-cell query margin already
    covers for any origin. Scaled: the scaled picture about its origin, so a large scale cannot
    reach past that margin and miss a collision."""
    w = instance._cached_width
    h = instance._cached_height
    sx, sy = instance_scale(instance)
    if sx == 1 and sy == 1:
        return x, y, w, h
    spr = getattr(instance, 'sprite', None)
    ox = getattr(spr, 'origin_x', 0) if spr else 0
    oy = getattr(spr, 'origin_y', 0) if spr else 0
    x1, x2 = sorted((x - ox * sx, x + (w - ox) * sx))
    y1, y2 = sorted((y - oy * sy, y + (h - oy) * sy))
    return x1, y1, max(1, int(x2 - x1) + 1), max(1, int(y2 - y1) + 1)
