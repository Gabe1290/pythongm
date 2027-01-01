"""Regression test: Polish (pl) translation catalog guard.

Unlike the de/es/fr/it/ru/sl/uk "unfinished" guards (which each filled a
specific historical gap and pin that exact SOURCES list), pygm2_pl.ts was
built from scratch in one arc (docs/POLISH_I18N_PLAN.md Phase 1) covering
every located-active message across all 70 real contexts in one pass, so
there's no fixed gap list to pin -- this test sweeps the whole file
instead: no empty unfinished entries, every message has a real non-empty
translation that differs from the English source (barring documented
cognates), Polish diacritics survive, and a representative sample
resolves through a live QTranslator.

Uses a hand-rolled offscreen QApplication (no qapp fixture), matching
this repo's established audit-regression / i18n-fix convention, so this
runs even without pytest-qt.
"""
import re
from pathlib import Path
from xml.sax.saxutils import unescape

REPO_ROOT = Path(__file__).resolve().parent.parent
TS_PATH = REPO_ROOT / "translations" / "pygm2_pl.ts"
QM_PATH = REPO_ROOT / "translations" / "pygm2_pl.qm"

# Genuine cross-language cognates / deliberately-unchanged strings --
# same category CLAUDE.md and the other i18n guard tests already carve
# out for "v{0}" and (for fr) "Extensions". Three sub-categories, found
# by scanning the whole file for source==translation: (1) bare
# symbol/template strings with no translatable prose ("+", "-", "D",
# coordinate labels like "X:"/"Y:", time abbreviations, bare `{n}`
# placeholder templates); (2) proper nouns (Robot, Thymio, Port is a
# tech term not a name but behaves the same way); (3) borrowed tech
# terms kept as-is in Polish UI text (Sprite, Zoom, Web) and keyboard
# key names kept universal across languages, matching fr's own
# precedent of leaving "Enter"/"Escape"/"Shift"/"Alt" untranslated.
_COGNATE_SOURCES = {
    "v{0}", "{0} ({1})", "+", "-", "D",
    "X:", "Y:",
    "15s", "30s", "1m", "2m", "5m",
    "Robot", "Port:",
    "Alarm",  # Polish "alarm" (ObjectEventsPanel, inherited from EventCrudMixin)
    "Web", "Web (HTML5)",
    "🧩 Blockly", "🤖 Thymio", "Thymio",
    "🎮  {0}", "🎨 {0}",
    "{0}: {1}", "{0}\n{1}x{2}", "{0} x {1}",
    "Sprite:", "Sprite: {0}",
    "L: 0", "Zoom: 100%", "Zoom: {0}%",
    "Enter", "Escape", "Shift", "Alt",
    "Menu",  # Polish "menu" (Web style's menu button)
    "Tablet",  # Polish "tablet" (Web style Preview as)
    "Stop",  # Polish "stop" (the web editor's word; phone preview Test Game)
}

# A representative sample spanning small/medium contexts, the two huge
# ones (RoomEditor, PyGameMakerIDE), and HTML/entity-heavy content --
# (context, source) pairs, in the raw entity-escaped <source> form.
_SAMPLE = [
    ("SpriteEditor", "Pencil"),
    ("RoomEditor", "Room Editor"),
    ("ThymioPlaygroundWindow", "Thymio Playground"),
    ("ObjectEventsPanel", "Object Events"),
    ("PyGameMakerIDE", "&amp;File"),
    ("PyGameMakerIDE", "E&amp;xit"),
    ("PyGameMakerIDE",
     "Object &apos;{0}&apos; imported successfully!"),
    ("PyGameMakerIDE", "Clean Project"),
]


def _parse_messages(content):
    """Yield (context, source, translation_inner_xml) for every message
    with a <source> tag, across every <context> block in the file."""
    for ctx_body in re.findall(r"<context>(.*?)</context>", content, re.S):
        name = re.search(r"<name>(.*?)</name>", ctx_body).group(1)
        for msg in re.findall(r"<message>(.*?)</message>", ctx_body, re.S):
            srcm = re.search(r"<source>(.*?)</source>", msg, re.S)
            if not srcm:
                continue
            transm = re.search(r"<translation[^>]*>(.*?)</translation>", msg, re.S)
            yield name, srcm.group(1), (transm.group(1) if transm else None)


def test_no_empty_unfinished_entries():
    content = TS_PATH.read_text(encoding="utf-8")
    assert '<translation type="unfinished"></translation>' not in content


def test_every_message_has_a_real_non_empty_translation():
    content = TS_PATH.read_text(encoding="utf-8")
    checked = 0
    for context, source, translation in _parse_messages(content):
        assert translation is not None, f"[{context}] {source!r}: no <translation> tag"
        stripped = translation.strip()
        assert stripped, f"[{context}] {source!r}: translation is empty"
        if source not in _COGNATE_SOURCES:
            assert stripped != source, (
                f"[{context}] {source!r}: translation equals the English source"
            )
        checked += 1
    assert checked == 2067, checked  # +4 phone preview Test Game: Stop + three fall-back reasons (2027-01-01), +1 phone preview note: the web editor shows this editor differently (2027-01-01), +2 phone preview lesson sheet: Back to the editor, Show the lesson (2027-01-01), +1 object editor "Properties" fold button on a phone preview (2027-01-01), +2 Assets / Properties revived in PyGameMakerIDE (the preview drawer buttons, 2027-01-01), +6 Preview as menu: Preview as, Computer, Tablet, Phone, Phone sideways, screen-too-small note (2027-01-01), +2 Web style object editor tabs Blocks / List (2027-01-01), +2 Web style Properties pane Rename / Delete (2027-01-01), +1 Web style menu button "Menu" (2027-01-01), +4 Preferences Layout: Classic / Web style + tooltip (2027-01-01), +1 reseau_5 "Draw Together" example title (2026-12-26), +4 network example titles (2026-12-25), +16 asset-tree category menu, one whole sentence per type (2026-12-25), +29 Welcome-tab sample titles (2026-12-25), +2 events-list summary "{0}: {1}" + "Applies to: {0}" (2026-12-23), +1 Preferences "Show toolbar" checkbox (2026-12-23), +2 object editor Depth label + tooltip (2026-12-23), +2 HTML5 export Save As title + web-page filter (2026-12-22), +6 tidy-old-example-copies question and status (SamplesMixin + PyGameMakerIDE, 2026-12-18), +16 Examples dialog, button, menu entry and theme names (2026-12-18), +5 unsaved-example title, dialog and text (PyGameMakerIDE + ProjectActionsMixin, 2026-12-18), +4 Create-a-room-first dialog, title + text under PyGameMakerIDE and TestGameMixin (2026-12-18), +70 background paint editor + Tile Palette "Tile H:" (2026-12-11), +15 Save Project As name + location dialog (2026-12-08), +1 update kept-old note (2026-12-07), +4 update restart question (2026-12-07), +4 update self-test + swap (2026-12-07), +10 update Install flow (2026-12-07), +14 update notice, Help > Check for Updates, Preferences > Updates (2026-12-07), +7 Events panel keyboard labels (2026-12-05), +2 Events list then/else branch rows (2026-12-04), +10 parameter-summary words (2026-11-22), +4 Thymio picker labels: Category / Parameters / parameter count (2026-11-22), +6 Stop Thymio robot menu entry and messages (2026-11-22), +36 strings translated through ide.tr() (micro:bit export dialogs + one export error, 2026-11-21), +135 mixin/base-class strings filed under the concrete classes that run them (121 copied + 14 new, 2026-11-21), +10 ActionConfigDialog / ConditionalActionEditor expression-help strings (catch-up to fr, 2026-11-21), +5 Open Roberta export dialog strings (2026-11-19), +30 ThymioDiagramWidget (2026-11-06, closing the fr-reference context gap), +3 Thymio activity-sheet sample names (2026-11-03), +16 'Send to Thymio robot' (File menu) dialogs and status lines (2026-11-02), +1 Thymio hardware-test sample name (2026-11-02), +1 Preferences extension UI toggle checkbox (2026-11-02), +1 Create Sprite menu entry (2026-10-16), +2 Save As "Replace Project?" dialog, +1 HTML5 export crash dialog, +4 folder-based Open Project (2026-10-07)


def test_diacritics_survive():
    """Sanity check that Polish diacritics weren't stripped anywhere in
    the file (CLAUDE.md's accent-integrity rule, extended from French)."""
    content = TS_PATH.read_text(encoding="utf-8")
    diacritics = set("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ")
    found = diacritics & set(content)
    assert found, "no Polish diacritics found anywhere in pygm2_pl.ts"
    # Expect the common ones, not just one lonely character.
    assert len(found) >= 6, found


def _source(message_xml):
    import html
    m = re.search(r"<source>(.*?)</source>", message_xml, re.S)
    return html.unescape(m.group(1)) if m else None


def _sample_titles():
    import json
    data = json.loads((REPO_ROOT / "examples" / "index.json").read_text(encoding="utf-8"))
    entries = data if isinstance(data, list) else data.get("examples", [])
    return {e["title"] for e in entries if isinstance(e, dict) and e.get("title")}


_SAMPLE_TITLES = _sample_titles()


def test_context_and_message_count_matches_fr_reference():
    """pygm2_pl.ts must cover exactly the same (located-active) contexts
    and message count as the fr reference it was built from -- zero
    missing, zero extra (see CLAUDE.md's 2026-10-07 Polish session note)."""
    fr_path = REPO_ROOT / "translations" / "pygm2_fr.ts"
    fr_content = fr_path.read_text(encoding="utf-8")
    fr_contexts = {}
    for ctx_body in re.findall(r"<context>(.*?)</context>", fr_content, re.S):
        name = re.search(r"<name>(.*?)</name>", ctx_body).group(1)
        # sample titles come from examples/index.json, not a tr() literal, so French files
        # some of them without a <location>; they are used all the same (2026-12-25)
        active = [m for m in re.findall(r"<message>(.*?)</message>", ctx_body, re.S)
                  if "<location" in m or (name == "WelcomeTab" and _source(m) in _SAMPLE_TITLES)]
        if active:
            fr_contexts[name] = len(active)

    pl_content = TS_PATH.read_text(encoding="utf-8")
    pl_contexts = {}
    for ctx_body in re.findall(r"<context>(.*?)</context>", pl_content, re.S):
        name = re.search(r"<name>(.*?)</name>", ctx_body).group(1)
        msgs = re.findall(r"<message>(.*?)</message>", ctx_body, re.S)
        pl_contexts[name] = len(msgs)

    assert pl_contexts == fr_contexts, (
        set(fr_contexts) ^ set(pl_contexts),
        {k: (fr_contexts.get(k), pl_contexts.get(k))
         for k in set(fr_contexts) | set(pl_contexts)
         if fr_contexts.get(k) != pl_contexts.get(k)},
    )


def test_runtime_translate_resolves_sample():
    """SOURCES/_SAMPLE holds each <source>'s literal XML-entity-escaped
    text; the real self.tr() call at runtime sees the UNESCAPED Python
    string, so unescape before calling QCoreApplication.translate (the
    lrelease-decodes-entities landmine documented in
    docs/POLISH_I18N_PLAN.md)."""
    from PySide6.QtCore import QCoreApplication, QTranslator
    from PySide6.QtWidgets import QApplication

    assert QM_PATH.exists(), f"{QM_PATH} not compiled"
    app = QApplication.instance() or QApplication([])
    translator = QTranslator()
    assert translator.load(str(QM_PATH)), f"{QM_PATH.name} failed to load"
    app.installTranslator(translator)
    try:
        for context, source in _SAMPLE:
            runtime_source = unescape(source, {"&apos;": "'", "&quot;": '"'})
            resolved = QCoreApplication.translate(context, runtime_source)
            assert resolved != runtime_source, (
                f"[{context}] {source!r} did not resolve (still English)"
            )
            assert resolved, f"[{context}] {source!r} resolved empty"
    finally:
        app.removeTranslator(translator)
