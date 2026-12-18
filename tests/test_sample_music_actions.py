"""Background music in the bundled samples uses Play Music (2026-12-05).

maze_3, maze_4 and treasure were imported from GameMaker with Play Sound and a
``loop`` setting that the action ignores: their long music track played once,
and Restart Game started a second copy over the first. Play Music loops and
replaces the track that is playing. Also: the HTML5 engine knows Play Music and
Stop Music (it used to drop them, so exported games had no music).
"""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "examples"


def _actions(node):
    if isinstance(node, dict):
        if "action" in node:
            yield node
        for value in node.values():
            yield from _actions(value)
    elif isinstance(node, list):
        for item in node:
            yield from _actions(item)


def test_no_sample_plays_a_looping_sound_with_play_sound():
    bad = []
    for f in SAMPLES.glob("*/objects/*.json"):
        for a in _actions(json.loads(f.read_text(encoding="utf-8"))):
            loop = str((a.get("parameters") or {}).get("loop", "0")).strip().lower()
            if a["action"] == "play_sound" and loop in ("1", "true"):   # "0" (no loop) is harmless
                bad.append(str(f.relative_to(ROOT)))
    assert not bad


@pytest.mark.parametrize("sample, music", [("maze_3", "sound_background"), ("maze_4", "sound_background"),
                                           ("treasure", "music")])
def test_the_music_is_marked_as_music(sample, music):
    project = json.loads((SAMPLES / sample / "project.json").read_text(encoding="utf-8"))
    assert project["assets"]["sounds"][music]["kind"] == "music"
    used = [a["parameters"]["music"] for f in (SAMPLES / sample / "objects").glob("*.json")
            for a in _actions(json.loads(f.read_text(encoding="utf-8"))) if a["action"] == "play_music"]
    assert used == [music]


def test_the_html5_engine_plays_music():
    engine = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    body = engine[engine.index("case 'play_music': {"):engine.index("case 'stop_all_sounds':")]
    assert "music.loop = !(loopParam === false" in body and "game._music = music;" in body
    assert "case 'stop_music':" in body
