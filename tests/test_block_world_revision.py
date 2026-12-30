"""The Block World revision count (docs/BLOCK_WORLD_SPEED_PLAN_2026-12.md, S1).

The renderer reuses an unchanged frame while the world's revision is the same, so EVERY
change to the blocks must raise it (else a stale picture), and reading must never raise it
(else the reuse never happens). Both halves are pinned here, plus a source check that no
write path clears the merged column cache without going through ``_note_world_change``.
"""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from conftest import skip_without_pygame

pytestmark = skip_without_pygame

import pygame  # noqa: E402
pygame.init()

from runtime.game_runner import GameRoom  # noqa: E402
from extensions.block_world import state  # noqa: E402
from extensions.block_world.state import (  # noqa: E402
    CHUNK_SIZE, block_world_state, column_index, ensure_chunks_loaded, generate_chunk,
    get_block, iter_blocks, load_block_list, load_world_state, remove_block, set_block,
    to_block_list, to_touched_block_list, unload_distant_chunks, world_revision,
)


def _room():
    return GameRoom("bw_revision_test", {"width": 640, "height": 640}, action_executor=None)


def _changed(room, fn):
    before = world_revision(room)
    fn()
    return world_revision(room) != before


def test_a_room_without_block_world_state_is_revision_zero():
    room = _room()
    assert world_revision(room) == 0
    assert getattr(room, "extension_state", {}).get(state.BLOCK_WORLD_KEY) is None


def test_every_write_raises_the_revision():
    room = _room()
    assert _changed(room, lambda: set_block(room, 1, 2, 0, "stone"))
    assert _changed(room, lambda: set_block(room, 1, 2, 0, "dirt"))   # same cell, new type
    assert _changed(room, lambda: remove_block(room, 1, 2, 0))
    assert _changed(room, lambda: load_block_list(room, [{"x": 0, "y": 0, "z": 0, "type": "grass"}]))
    assert _changed(room, lambda: load_world_state(room, 7, []))
    assert _changed(room, lambda: generate_chunk(room, 0, 0))
    # A chunk far from the camera is evicted.
    assert _changed(room, lambda: unload_distant_chunks(room, 100 * CHUNK_SIZE, 0, CHUNK_SIZE))
    assert _changed(room, lambda: ensure_chunks_loaded(room, 0, 0, CHUNK_SIZE))


def test_reading_and_no_op_writes_keep_the_revision():
    room = _room()
    block_world_state(room)["seed"] = 3
    ensure_chunks_loaded(room, 0, 0, CHUNK_SIZE)
    set_block(room, 2, 2, 9, "stone")
    for fn in (
        lambda: get_block(room, 2, 2, 9),
        lambda: list(iter_blocks(room)),
        lambda: column_index(room),
        lambda: column_index(room),          # rebuilt once, then cached
        lambda: to_block_list(room),
        lambda: to_touched_block_list(room),
        lambda: remove_block(room, 50, 50, 50),                 # already air
        lambda: generate_chunk(room, 0, 0),                     # already loaded
        lambda: ensure_chunks_loaded(room, 0, 0, CHUNK_SIZE),   # all loaded
        lambda: unload_distant_chunks(room, 0, 0, 10 * CHUNK_SIZE),  # nothing far
    ):
        assert not _changed(room, fn)


def test_no_write_path_skips_the_revision():
    # Every place that drops the merged column cache is a place the blocks changed; it must
    # go through _note_world_change, which also raises the revision.
    source = (REPO_ROOT / "extensions" / "block_world" / "state.py").read_text(encoding="utf-8")
    body = source.split("def _note_world_change", 1)[1].split("\ndef ", 1)[0]
    assert source.count('["_merged_columns"] = None') == body.count('["_merged_columns"] = None') == 1
    assert len(re.findall(r"^\s+_note_world_change\(st\)$", source, re.M)) == 4
