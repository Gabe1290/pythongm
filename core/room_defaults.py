"""Room defaults shared by the IDE, the room editor and the runtime.

A fresh project contains no room; the first one the student creates starts the game, and every
new room is 640 x 480 unless the student (or a lesson) says otherwise
(docs/CLASSROOM_PROJECTS_PLAN.md, part B).
"""

DEFAULT_ROOM_WIDTH = 640
DEFAULT_ROOM_HEIGHT = 480

# Common sizes offered by the New Room dialog (width, height).
COMMON_ROOM_SIZES = [(640, 480), (800, 600), (320, 320), (480, 480), (1024, 768)]


def end_rooms_last(rooms):
    """Return ``rooms`` (name -> data) with rooms flagged ``"end_room": true`` moved after the
    others, keeping each group's order.

    The game starts in the FIRST room, and a template such as "game over screen" ships a room that
    must never be that one. The student's own rooms are created after the template's, so without
    this the game would open on the game-over screen.
    """
    if not isinstance(rooms, dict):
        return rooms
    flagged = [k for k, v in rooms.items() if isinstance(v, dict) and v.get("end_room")]
    if not flagged:
        return rooms
    ordered = {k: v for k, v in rooms.items() if k not in flagged}
    ordered.update({k: rooms[k] for k in flagged})
    return ordered
