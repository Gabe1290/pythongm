"""The maze_3 course quotes the IDE exactly (docs/MAZE_3_COURSE_PLAN.md): every
event and action a lesson teaches appears in its student handout and teacher
guide under the name the IDE shows in that language (core.ui_names, the same
tables the Events panel and the action dialogs use). A renamed action, or a
handout that invents a name, fails here.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
COURSE = ROOT / "docs" / "handouts" / "courses" / "maze_3"

# lesson folder -> (events, actions) the lesson teaches
TAUGHT = {
    "01_start_room": (["create", "keyboard"],
                      ["set_score", "set_window_caption", "set_lives", "play_music", "next_room", "restart_game"]),
}


@pytest.fixture(scope="module")
def names():
    from events.plugin_loader import load_all_plugins
    load_all_plugins()
    from events.action_types import ACTION_TYPES
    from events.event_types import get_event_type
    from core.ui_names import action_label, event_label

    def lookup(kind, key, lang):
        if kind == "event":
            return event_label(get_event_type(key), lang=lang)
        return action_label(ACTION_TYPES[key], lang=lang)
    return lookup


def test_every_lesson_folder_is_listed():
    folders = sorted(p.name for p in COURSE.glob("[0-9][0-9]_*") if (p / "student.en.md").is_file())
    assert folders == sorted(TAUGHT)


@pytest.mark.parametrize("lesson", sorted(TAUGHT))
@pytest.mark.parametrize("lang", ["en", "fr"])
@pytest.mark.parametrize("doc", ["student", "teacher"])
def test_the_lesson_uses_the_ides_names(names, lesson, lang, doc):
    text = (COURSE / lesson / f"{doc}.{lang}.md").read_text(encoding="utf-8")
    events, actions = TAUGHT[lesson]
    missing = [names("event", e, lang) for e in events if names("event", e, lang) not in text]
    missing += [names("action", a, lang) for a in actions if names("action", a, lang) not in text]
    assert not missing, f"{lesson}/{doc}.{lang}.md does not name: {missing}"
