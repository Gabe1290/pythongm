"""W10 of docs/WEB_IDE_LITE_PLAN.md: the web editor in other languages.

- The generated overlays (web/data/i18n/<lang>.json), applied by the browser's own localize.js, give exactly
  what the desktop shows: build_action_defs(lang) for Blockly, core/ui_names for the event list.
- The real page in French: interface, event list, Blockly (its own words and the action blocks), room editor,
  and a live switch back to English that keeps the open editor.
The catalogue checks (keys, placeholders, accents, no English in the code) are web/test/i18n.test.js.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)

NODE = shutil.which("node")
DATA = ROOT / "web" / "data"
LANGS = ("fr", "de", "es", "it", "pl", "pt", "ru", "sl", "uk")
BLOCKLY_KEYS = ("name", "display_name", "description", "category", "icon")
BLOCKLY_PARAM_KEYS = ("name", "display_name", "param_type", "default_value", "default_label", "choices", "choice_labels")

EXPECTED = r"""
import json, sys
sys.path.insert(0, 'tools'); sys.path.insert(0, '.')
import gen_web_data as g
action_types = g._load_core()
from config.blockly_action_defs import build_action_defs
from core.ui_names import (action_description_label, action_label, category_label, choice_label, event_label,
                           param_label, ui_name)
from events.event_types import EVENT_TYPES
web = [a['name'] for a in json.load(open('web/data/actions.json', encoding='utf-8'))['actions']]
out = {}
for lang in sys.argv[1:]:
    defs = {d['name']: d for d in build_action_defs(lang)}
    lst = {}
    for name in web:
        at = action_types[name]
        lst[name] = {
            'display_name': action_label(at, lang=lang), 'description': action_description_label(at, lang=lang),
            'category_label': category_label(at.category, lang=lang),
            'parameters': [{'display_name': param_label(p, lang=lang),
                            'description': ui_name('core.param_description', p.description, lang),
                            **({'choice_labels': [choice_label(c, lang=lang) for c in p.choices]}
                               if getattr(p, 'choices', None) else {})} for p in at.parameters or []],
        }
    out[lang] = {'blockly': [defs[n] for n in web], 'list': lst,
                 'events': {n: event_label(e, lang=lang) for n, e in EVENT_TYPES.items()}}
print(json.dumps(out, ensure_ascii=False))
"""

ACTUAL = r"""
import { readFileSync } from 'node:fs';
import { blocklyActions, listActions, localEvents } from './web/src/localize.js';
const read = (p) => JSON.parse(readFileSync(p, 'utf8'));
const actions = read('web/data/actions.json').actions;
const events = read('web/data/events.json');
const out = {};
for (const lang of process.argv.slice(1)) {          // node -e: no script path in argv
  const overlay = read(`web/data/i18n/${lang}.json`);
  out[lang] = { blockly: blocklyActions(actions, overlay), list: listActions(actions, overlay),
                events: Object.fromEntries(localEvents(events, overlay).events.map((e) => [e.name, e.label])) };
}
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def both():
    if NODE is None:
        pytest.skip("needs node")
    expected = subprocess.run([sys.executable, "-c", EXPECTED, *LANGS], capture_output=True, text=True,
                              timeout=300, cwd=ROOT, check=True)
    actual = subprocess.run([NODE, "--input-type=module", "-e", ACTUAL, *LANGS], capture_output=True, text=True,
                            timeout=60, cwd=ROOT, check=True)
    return json.loads(expected.stdout.strip().splitlines()[-1]), json.loads(actual.stdout)


def test_every_language_has_an_overlay():
    assert sorted(p.stem for p in (DATA / "i18n").glob("*.json")) == sorted(LANGS)
    for lang in LANGS:
        assert (DATA / "blockly" / "lib" / "msg" / f"{lang}.js").is_file(), lang


@pytest.mark.parametrize("lang", LANGS)
def test_blockly_gets_what_the_desktop_sends_it(both, lang):
    expected, actual = both
    assert len(actual[lang]["blockly"]) == len(expected[lang]["blockly"])
    for got, want in zip(actual[lang]["blockly"], expected[lang]["blockly"]):
        assert {k: got.get(k) for k in BLOCKLY_KEYS} == {k: want.get(k) for k in BLOCKLY_KEYS}
        for gp, wp in zip(got["parameters"], want["parameters"], strict=True):
            assert {k: gp.get(k) for k in BLOCKLY_PARAM_KEYS} == {k: wp.get(k) for k in BLOCKLY_PARAM_KEYS}, (got["name"], wp["name"])


@pytest.mark.parametrize("lang", LANGS)
def test_event_list_shows_the_desktop_events_panel_names(both, lang):
    expected, actual = both
    lst = {a["name"]: a for a in actual[lang]["list"]}
    for name, want in expected[lang]["list"].items():
        got = lst[name]
        assert (got["display_name"], got["description"], got["category_label"]) == \
               (want["display_name"], want["description"], want["category_label"]), name
        for gp, wp in zip(got["parameters"], want["parameters"], strict=True):
            assert gp["display_name"] == wp["display_name"] and gp["description"] == wp["description"], (name, gp["name"])
            if "choice_labels" in wp:
                assert gp["choice_labels"] == wp["choice_labels"], (name, gp["name"])
    for name, label in actual[lang]["events"].items():
        assert label == expected[lang]["events"][name], name


def test_french_overlay_really_translates():
    """A sanity floor, so an overlay that silently came out empty cannot pass the equality tests."""
    fr = json.loads((DATA / "i18n" / "fr.json").read_text(encoding="utf-8"))
    assert len(fr["blockly"]) > 100 and len(fr["names"]["actions"]) > 100
    assert fr["names"]["events"]["create"] == "Création"
    assert fr["names"]["categories"]["Movement"] == "Mouvement"
    assert fr["names"]["mouse"]["mouse_left_press"] == "Souris <bouton gauche>"


# ------------------------------------------------------------------ the real page

needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


@pytest.fixture()
def browser_page():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(accept_downloads=True).new_page()
        page.errors = []
        page.on("pageerror", lambda e: page.errors.append(str(e)))
        yield page
        assert page.errors == []
        browser.close()


def _open_fr(page, site, tmp_path, sample="maze_1"):
    z = tmp_path / f"{sample}.zip"
    z.write_bytes(_zip_of(ROOT / "examples" / sample))
    page.goto(site + "?lang=fr")
    page.set_input_files("#file", str(z))
    page.wait_for_selector("#assets section[data-kind=objects]")


@needs_browser
def test_the_page_in_french(site, tmp_path, browser_page):
    page = browser_page
    _open_fr(page, site, tmp_path)
    assert page.evaluate("document.documentElement.lang") == "fr"
    assert page.inner_text("#open") == "Ouvrir un projet"
    assert page.inner_text("#play") == "Tester le jeu"
    assert page.input_value("#language") == "fr"
    assert "3 objets" in page.inner_text("#summary") and "2 salles" in page.inner_text("#summary")
    assert page.inner_text("#assets section[data-kind=objects] h2 .catName") == "Objets"
    assert page.get_attribute("#assets", "aria-label") == "Ressources"
    assert page.get_attribute("#assetFilter", "placeholder") == "Filtrer les ressources…"

    # event list: interface words and the desktop's French action / event names
    page.locator("#assets section[data-kind=objects] li", has_text="obj_person").click()
    page.wait_for_function("window.pygmWeb.editor !== null")
    page.click("#tabList")
    page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'list'")
    options = page.eval_on_selector_all(".addAction option, .addAction optgroup",
                                        "els => els.map(e => e.label || e.textContent)")
    assert options[0] == "+ Ajouter une action…"
    assert "Mouvement" in options
    assert page.eval_on_selector(".addEvent option", "o => o.textContent") == "+ Ajouter un événement…"
    assert "Événements" in page.eval_on_selector_all(".addEvent optgroup", "els => els.map(e => e.label)")
    # mouse events in French too (they came straight from events.json's English names)
    added = page.eval_on_selector_all(".addEvent option", "els => els.map(e => e.textContent)")
    assert "Souris globale <bouton gauche>" in added, added


@needs_browser
def test_blockly_in_french(site, tmp_path, browser_page):
    page = browser_page
    _open_fr(page, site, tmp_path)
    page.locator("#assets section[data-kind=objects] li").first.click()
    page.wait_for_selector("#blocks iframe")
    frame = next(f for f in page.frames if "blockly_workspace" in f.url)
    frame.wait_for_function("window.pyBridge && document.querySelector('.blocklySvg')", timeout=20000)
    page.wait_for_function("window.pygmWeb.editor !== null")
    assert frame.evaluate("window.BLOCKLY_LANG") == "fr"
    assert frame.evaluate("Blockly.Msg.LOGIC_BOOLEAN_TRUE") == "vrai"           # blockly_i18n.js's table
    # Blockly's own message file (lib/msg/fr.js, loaded as on the desktop): text no table of ours has
    assert frame.evaluate("Blockly.Msg.CONTROLS_REPEAT_TITLE") == "répéter %1 fois"
    fr = json.loads((DATA / "i18n" / "fr.json").read_text(encoding="utf-8"))
    generated = frame.evaluate("Object.keys(Blockly.Blocks).filter(k => k.startsWith('custom_'))")
    name, entry = next((n, e) for n, e in fr["blockly"].items() if "display_name" in e and f"custom_{n}" in generated)
    shown = frame.evaluate(f"""() => {{
        const b = Blockly.getMainWorkspace().newBlock({json.dumps('custom_' + name)});
        const text = b.inputList.flatMap(i => i.fieldRow).map(f => f.getText()).join(' ');
        b.dispose(); return text; }}""")
    assert entry["display_name"] in shown, (name, shown)


@needs_browser
def test_room_editor_in_french_and_switching_back_to_english_keeps_it_open(site, tmp_path, browser_page):
    page = browser_page
    _open_fr(page, site, tmp_path)
    page.locator("#assets section[data-kind=rooms] li").first.click()
    page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'room'")
    assert page.get_by_role("button", name="Annuler").count() == 1
    assert "instance(s)" in page.inner_text(".roomInfo")
    page.click("#menuButton")                                  # the language lives in the ☰ menu (U2)
    page.select_option("#language", "en")
    page.wait_for_function("document.documentElement.lang === 'en' && window.pygmWeb.editor && window.pygmWeb.editor.mode === 'room'")
    page.get_by_role("button", name="Undo").wait_for()
    assert page.get_attribute("#open", "title") == "Open Project"
    assert "3 objects" in page.inner_text("#summary")
    assert "lang=en" in page.url
    assert page.evaluate("localStorage.getItem('pygm-web-language')") == "en"
    assert page.inner_text("#dirty") == ""                      # switching language changed nothing in the project
