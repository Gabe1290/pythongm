"""C2 of docs/WIKI_TRANSLATION_CATCHUP_PLAN.md: the File Exchange wiki page in all nine languages.

- Each page names the seven File Exchange actions as the IDE shows them in that language (core.ui_names) and the
  six events as Blockly's event block shows them (extensions/multiplayer_files `_EVENT_LABELS`), each event
  with the English name the events panel shows beside it.
- Same shape as English (headings, table rows); links resolve and stay in the page's language; Home,
  Extensions and Network link the page in the same language; no mojibake.
"""
import importlib
import re
from pathlib import Path

import pytest

from core.ui_names import action_label

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
LANGS = ("en", "fr", "de", "it", "es", "pt", "ru", "uk", "sl")


def _name(base, lang):
    return base if lang == "en" else f"{base}_{lang}"


def _page(lang):
    return (WIKI / f"{_name('FileExchange', lang)}.md").read_text(encoding="utf-8")


def _plain(text):
    return re.sub(r"[*_`]", "", text)


ACTIONS = ("host_game_files", "join_game_files", "leave_game_files", "set_shared_var_files",
           "get_shared_var_files", "end_turn", "send_network_message_files")
EVENTS_EN = {
    "file_session_started": "File Session Started", "player_joined_files": "Player Joined (Files)",
    "round_resolved": "Round Resolved", "player_skipped_round": "Player Skipped Round",
    "network_message_files": "Network Message (File Exchange)", "file_session_lost": "File Session Lost",
}


def _event_labels(lang):
    module = importlib.import_module("extensions.multiplayer_files")
    return module._EVENT_LABELS[lang]


@pytest.mark.parametrize("lang", LANGS)
def test_the_page_exists(lang):
    assert (WIKI / f"{_name('FileExchange', lang)}.md").is_file()


@pytest.mark.parametrize("lang", LANGS)
def test_the_page_names_every_action_as_the_ide_does(lang):
    from extensions.multiplayer_files.actions import PLUGIN_ACTIONS
    page = _plain(_page(lang))
    labels = {a: action_label(PLUGIN_ACTIONS[a], lang=lang) for a in ACTIONS}
    assert all(labels.values()), labels                      # an empty label would match any page
    missing = {a: t for a, t in labels.items() if t not in page}
    assert not missing, missing


@pytest.mark.parametrize("lang", [l for l in LANGS if l != "en"])
def test_every_event_row_uses_blocklys_name_and_the_english_one(lang):
    page = _page(lang)
    labels = _event_labels(lang)
    for key, english in EVENTS_EN.items():
        row = f"| **{labels[key]}** *({english})* |"
        assert row in page, row


def test_the_english_page_names_every_event():
    page = _page("en")
    for english in EVENTS_EN.values():
        assert f"| **{english}** |" in page, english


def _headings(text):
    return [line for line in text.splitlines() if line.startswith("#")]


def _rows(text):
    return [line for line in text.splitlines() if line.startswith("|")]


@pytest.mark.parametrize("lang", [l for l in LANGS if l != "en"])
def test_same_shape_as_english(lang):
    en, page = _page("en"), _page(lang)
    assert [h.split()[0] for h in _headings(page)] == [h.split()[0] for h in _headings(en)]
    assert len(_rows(page)) == len(_rows(en))


LINK = re.compile(r"\]\(([^)#\s]+)(#[^)]*)?\)")


@pytest.mark.parametrize("lang", LANGS)
def test_links_resolve_and_stay_in_the_language(lang):
    for target, _anchor in LINK.findall(_page(lang)):
        if target.startswith("http"):
            continue
        assert (WIKI / f"{target}.md").is_file(), target
        if lang != "en":
            assert target.endswith(f"_{lang}"), target


@pytest.mark.parametrize("lang", [l for l in LANGS if l != "en"])
@pytest.mark.parametrize("base", ["Home", "Extensions", "Network"])
def test_the_language_links_its_own_page(lang, base):
    text = (WIKI / f"{base}_{lang}.md").read_text(encoding="utf-8")
    assert "](FileExchange)" not in text
    assert f"](FileExchange_{lang})" in text
    assert "Why not every export" not in text


@pytest.mark.parametrize("lang", LANGS)
def test_no_mojibake(lang):
    page = _page(lang)
    for bad in ("Ã", "â€", "\ufffd", "Ð\x9f"):
        assert bad not in page, bad
