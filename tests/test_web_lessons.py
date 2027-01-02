"""Lessons rewritten for the web editor (docs/WEB_LESSONS_PLAN.md): web/lessons/<lang>/.

Structure, EN/FR parity with each other and with the desktop lesson's pages, the interface words and
toolbox drawers each page names (checked against the editor itself, so a renamed button fails here),
French accents, and the generated panel data marking these lessons as written for the web.
"""
import json
import re
import sys
from html import unescape
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "web" / "lessons"
WEB = ROOT / "web"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
from tools.gen_web_data import WEB_LESSONS  # noqa: E402
from test_teacher_resources import _accent_stripped  # noqa: E402

LANGS = sorted(d.name for d in LESSONS.iterdir() if (d / "index.json").is_file())


def _index(lang):
    return {t["folder"]: t for t in json.loads((LESSONS / lang / "index.json").read_text(encoding="utf-8"))["tutorials"]}


def _desktop_index(lang):
    path = ROOT / "Tutorials" / ("index.json" if lang == "en" else f"{lang}/index.json")
    return {t["folder"]: t for t in json.loads(path.read_text(encoding="utf-8"))["tutorials"]}


def _pages(lang):
    for folder, entry in _index(lang).items():
        for page in entry["pages"]:
            yield folder, page, (LESSONS / lang / folder / page).read_text(encoding="utf-8")


def _catalogue(lang):
    """Every string value of web/src/i18n/<lang>.js."""
    src = (WEB / "src" / "i18n" / f"{lang}.js").read_text(encoding="utf-8")
    values = [v.replace("\\'", "'") for v in re.findall(r":\s*'((?:[^'\\]|\\.)*)'", src)]
    values += [v.replace('\\"', '"') for v in re.findall(r':\s*"((?:[^"\\]|\\.)*)"', src)]
    return set(values)


def _drawer_names(lang):
    """{English drawer name: the name the block editor shows in this language}."""
    workspace = (WEB / "data" / "blockly" / "blockly_workspace.html").read_text(encoding="utf-8")
    colours = re.search(r"TOOLBOX_GROUP_COLORS = \{(.*?)\}", workspace, re.S).group(1)
    english = re.findall(r"'([^']+)':", colours)
    if lang == "en":
        return {e: e for e in english}
    i18n = (WEB / "data" / "blockly" / "blockly_i18n.js").read_text(encoding="utf-8")
    table = re.search(r"const CATEGORY_MESSAGES = \{(.*?)\n\};", i18n, re.S).group(1)
    block = re.search(rf"'{lang}': \{{(.*?)\}}", table, re.S).group(1)
    return dict(re.findall(r"'([^']+)': '([^']+)'", block))


def _drawers(lang):
    """The toolbox drawer names the block editor shows in this language."""
    return set(_drawer_names(lang).values())


def _marked(html, cls):
    return [re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", m))).strip()
            for m in re.findall(rf'<span class="{cls}">(.*?)</span>', html, re.S)]


def test_there_are_english_and_french_lessons():
    assert {"en", "fr"} <= set(LANGS)


@pytest.mark.parametrize("lang", LANGS)
def test_each_lesson_is_complete_and_matches_the_desktop_pages(lang):
    index, desktop = _index(lang), _desktop_index(lang)
    assert set(index) <= set(WEB_LESSONS)
    for folder, entry in index.items():
        assert entry["pages"] == desktop[folder]["pages"], folder       # same lesson, same pages (D2)
        assert entry["title"] == desktop[folder]["title"], folder       # the panel's list reads the same
        assert sorted(p.name for p in (LESSONS / lang / folder).glob("*.html")) == sorted(entry["pages"])


def test_english_and_french_cover_the_same_lessons():
    assert list(_index("en")) == list(_index("fr"))


@pytest.mark.parametrize("lang", LANGS)
def test_every_language_has_the_same_lessons_and_pages_as_english(lang):
    english = _index("en")
    assert list(_index(lang)) == list(english)
    assert {f: t["pages"] for f, t in _index(lang).items()} == {f: t["pages"] for f, t in english.items()}


@pytest.mark.parametrize("lang", LANGS)
def test_pages_are_plain_html_whose_pictures_exist(lang):
    for folder, page, html in _pages(lang):
        assert f'<html lang="{lang}">' in html, (folder, page)
        assert "<script" not in html.lower(), (folder, page)
        for ref in re.findall(r'(?:src|href)="([^"]*)"', html):
            assert (WEB / "data" / "tutorials" / ref).is_file(), (folder, page, ref)


@pytest.mark.parametrize("lang", LANGS)
def test_every_interface_word_is_the_editors_own(lang):
    words, drawers = _catalogue(lang), _drawers(lang)
    for folder, page, html in _pages(lang):
        for word in _marked(html, "ui"):
            assert word in words, f"{lang}/{folder}/{page}: no button or label reads {word!r}"
        for word in _marked(html, "cat"):
            assert word in drawers, f"{lang}/{folder}/{page}: no toolbox drawer is called {word!r}"


# docs/WEB_DESKTOP_LOOK_PLAN.md U7: the lessons describe the desktop-like layout. Assets are made with the + beside a
# category and opened by clicking their name; Rename / Delete live in the Properties pane; there are no Edit / New
# buttons on the rows any more (the tree's own menu still says Edit, but the lessons never send students there).
GONE = {"en": ("Edit", "New"), "fr": ("Modifier", "Nouveau"), "de": ("Bearbeiten", "Neu"),
        "es": ("Editar", "Nuevo"), "it": ("Modifica", "Nuovo"), "pl": ("Edytuj", "Nowy"),
        "pt": ("Editar", "Novo"), "ru": ("Изменить", "Создать"),
        "sl": ("Uredi", "Nov"), "uk": ("Змінити", "Створити")}
TOOLBAR = ("newProject", "open", "save", "play", "stop", "exportGame", "importFiles", "lessons", "menu", "theme")


def _catalogue_entries(lang):
    src = (WEB / "src" / "i18n" / f"{lang}.js").read_text(encoding="utf-8")
    return {k: v.replace("\\'", "'") for k, v in re.findall(r"(\w+): '((?:[^'\\]|\\.)*)'", src)}


@pytest.mark.parametrize("lang", LANGS)
def test_lessons_follow_the_desktop_layout(lang):
    entries = _catalogue_entries(lang)
    for folder, page, html in _pages(lang):
        for word in _marked(html, "ui"):
            assert word not in GONE[lang], f"{lang}/{folder}/{page}: the rows have no {word!r} button now"
    interface = (LESSONS / lang / "01_getting_started" / "02_interface.html").read_text(encoding="utf-8")
    shown = set(_marked(interface, "ui"))
    assert {entries[k] for k in TOOLBAR} <= shown, {entries[k] for k in TOOLBAR} - shown
    assert entries["paneTitle"] in interface and entries["rename"] in shown

TOOLBOX = json.loads((LESSONS / "toolbox.json").read_text(encoding="utf-8"))
DRAWER_CLASS = {"b-events": "Events", "b-motion": "Motion", "b-looks": "Looks", "b-sound": "Sound",
                "b-control": "Control", "b-sensing": "Sensing", "b-operators": "Operators", "b-variables": "Variables"}


def _first_word(text):
    return re.sub(r"^[^\w]+", "", text).split()[0].rstrip(":").lower()


def _blocks(html):
    """(drawer class, block type, the mock-up's own text) for each block mock-up."""
    for m in re.finditer(r'<span class="block (b-[a-z]+)[^"]*"[^>]*data-block="([a-z_]+)"[^>]*>([^<]*)', html):
        yield m.group(1), m.group(2), unescape(m.group(3)).strip()


@pytest.mark.parametrize("lang", LANGS)
def test_every_block_mock_up_is_in_the_drawer_its_colour_says(lang):
    shown = _drawer_names(lang)
    count = 0
    for folder, page, html in _pages(lang):
        assert html.count("data-block=") == len(list(_blocks(html))), f"{lang}/{folder}/{page}: an unreadable mock-up"
        for cls, block, text in _blocks(html):
            drawer = TOOLBOX[lang][shown[DRAWER_CLASS[cls]]]
            assert block in drawer, f"{lang}/{folder}/{page}: {block} is not in {DRAWER_CLASS[cls]}"
            assert _first_word(text) == _first_word(drawer[block]), \
                f"{lang}/{folder}/{page}: {text!r} does not read like the block ({drawer[block]!r})"
            count += 1
    assert count or "02_first_game" not in _index(lang)                 # lessons 2-4 do show blocks


def test_the_toolbox_record_covers_every_lesson_language():
    assert set(TOOLBOX) == set(LANGS)
    assert set(TOOLBOX["en"]) == _drawers("en") - {"My Blocks"}
    assert set(TOOLBOX["fr"]) == _drawers("fr") - {"Mes Blocs"}
    assert set(TOOLBOX["de"]) == _drawers("de") - {"Meine Blöcke"}
    assert set(TOOLBOX["es"]) == _drawers("es") - {"Mis bloques"}
    assert set(TOOLBOX["it"]) == _drawers("it") - {"I Miei Blocchi"}
    assert set(TOOLBOX["pl"]) == _drawers("pl") - {"Moje Bloki"}
    assert set(TOOLBOX["pt"]) == _drawers("pt") - {"Meus blocos"}
    assert set(TOOLBOX["ru"]) == _drawers("ru") - {"Мои блоки"}
    assert set(TOOLBOX["sl"]) == _drawers("sl") - {"Moji bloki"}
    assert set(TOOLBOX["uk"]) == _drawers("uk") - {"Мої Блоки"}


def test_the_word_checks_catch_a_wrong_word():
    assert "Save Project" in _catalogue("en") and "Save as .zip" not in _catalogue("en")
    assert "Détection" in _drawers("fr") and "Instance" not in _drawers("fr")
    assert "Sensing" in _drawers("en") and "Score/Lives/Health" not in _drawers("en")


def test_desktop_words_do_not_slip_in():
    """The point of these pages: no menus, F5, right-clicks or drawing from the desktop app."""
    desktop = re.compile(r"\bF5\b|Ctrl\+|right-click|clic droit|Sprite Editor|éditeur de sprite|"
                         r"File &gt;|Fichier &gt;|Build &gt;|Asset Tree|arborescence|Blockly tab|onglet Blockly", re.I)
    for lang in LANGS:
        for folder, page, html in _pages(lang):
            assert not desktop.search(html), f"{lang}/{folder}/{page}: {desktop.search(html).group(0)}"


def test_french_keeps_its_accents():
    for folder, page, html in _pages("fr"):
        text = re.sub(r"<code>.*?</code>", "", re.sub(r"(?s)<style>.*?</style>", "", html))
        assert not _accent_stripped(text), (folder, page, _accent_stripped(text))


# German written without its letters: ä ö ü ß typed as ae / oe / ue / ss.
GERMAN_STRIPPED = ("fuer", "ueber", "koennen", "muessen", "waehle", "naechste", "oeffne", "zurueck",
                   "schliessen", "groesse", "hinzufuegen", "schlaeger", "fuellen", "aendern", "spaeter",
                   "hoehe", "gruen", "loeschen", "rueckgaengig", "bloecke", "waende", "raeume", "gemaess")


def _german_stripped(text):
    return [w for w in GERMAN_STRIPPED if re.search(rf"(?<!\w){w}", text, re.I)]


def test_german_keeps_its_umlauts():
    assert _german_stripped("Klicke fuer den Schlaeger") == ["fuer", "schlaeger"]
    assert not _german_stripped("Klicke für den Schläger")
    for folder, page, html in _pages("de"):
        text = re.sub(r"<code>.*?</code>", "", re.sub(r"(?s)<style>.*?</style>", "", html))
        assert not _german_stripped(text), (folder, page, _german_stripped(text))
        assert "ä" in html or "ö" in html or "ü" in html or "ß" in html, (folder, page)


# Spanish written without its accents: lección typed as leccion, and so on.
SPANISH_STRIPPED = ("leccion", "tambien", "pagina", "despues", "numero", "aqui", "facil", "imagenes",
                    "boton", "raton", "posicion", "puntuacion", "informacion", "solido", "anadir",
                    "anade", "cuadricula", "menu", "codigo", "tamano", "rapido", "jugaras", "musica",
                    "senal", "dialogo", "ultimo", "ultima", "funcion", "seccion", "direccion")


def _spanish_stripped(text):
    return [w for w in SPANISH_STRIPPED if re.search(rf"(?<!\w){w}(?!\w)", text, re.I)]


def test_spanish_keeps_its_accents():
    assert _spanish_stripped("Haz clic en el boton de la leccion") == ["leccion", "boton"]
    assert not _spanish_stripped("Haz clic en el botón de la lección")
    for folder, page, html in _pages("es"):
        text = re.sub(r"<code>.*?</code>", "", re.sub(r"(?s)<style>.*?</style>", "", html))
        assert not _spanish_stripped(text), (folder, page, _spanish_stripped(text))
        assert re.search("[áéíóúñ¿¡]", html), (folder, page)


# Italian written without its accents: più typed as piu, and so on. ("e" / "é", "da" / "dà" are left
# out: both spellings are words.)
ITALIAN_STRIPPED = ("piu", "puo", "gia", "cosi", "perche", "giu", "velocita", "proprieta", "citta",
                    "pero", "finche", "poiche", "affinche", "cioe", "qualita", "attivita", "possibilita",
                    "difficolta", "quantita", "liberta", "novita", "lunedi")


def _italian_stripped(text):
    return [w for w in ITALIAN_STRIPPED if re.search(rf"(?<!\w){w}(?!\w)", text, re.I)]


def test_italian_keeps_its_accents():
    assert _italian_stripped("Fai clic piu volte, cosi va giu") == ["piu", "cosi", "giu"]
    assert not _italian_stripped("Fai clic più volte, così va giù")
    accented = set()
    for folder, page, html in _pages("it"):
        text = re.sub(r"<code>.*?</code>", "", re.sub(r"(?s)<style>.*?</style>", "", html))
        assert not _italian_stripped(text), (folder, page, _italian_stripped(text))
        if re.search("[àèéìòù]", html):
            accented.add(folder)
    assert accented == set(_index("it"))          # a short page may have no accented word; a lesson has


# Polish written without its diacritics: się typed as sie, and so on. Only words that are not also
# another Polish word ("ze", "za", "los" are left out).
POLISH_STRIPPED = ("sie", "gre", "moze", "mozesz", "juz", "pilka", "pilke", "sciana", "sciany", "zycia",
                   "zycie", "wiecej", "jesli", "wyswietl", "zmien", "usun", "otworz", "przesun", "ktory",
                   "ktore", "nastepny", "wczesniej", "krawedzi", "gore", "zolty", "zrob")


def _polish_stripped(text):
    return [w for w in POLISH_STRIPPED if re.search(rf"(?<!\w){w}(?!\w)", text, re.I)]


def test_polish_keeps_its_diacritics():
    assert _polish_stripped("Kliknij, jesli pilka odbije sie") == ["sie", "pilka", "jesli"]
    assert not _polish_stripped("Kliknij, jeśli piłka odbije się")
    for folder, page, html in _pages("pl"):
        text = re.sub(r"<code>.*?</code>", "", re.sub(r"(?s)<style>.*?</style>", "", html))
        assert not _polish_stripped(text), (folder, page, _polish_stripped(text))
        assert re.search("[ąćęłńóśźż]", html, re.I), (folder, page)


# Portuguese written without its accents: você typed as voce, and so on. Only words that are not also
# another Portuguese word ("e", "esta", "la", "so" are left out).
PORTUGUESE_STRIPPED = ("voce", "nao", "tambem", "licao", "licoes", "botao", "botoes", "posicao", "pontuacao",
                       "direcao", "colisao", "aparencia", "variaveis", "proxima", "ate", "tres", "numero",
                       "facil", "visivel", "solido", "entao", "aleatorio", "instancia")


def _portuguese_stripped(text):
    return [w for w in PORTUGUESE_STRIPPED if re.search(rf"(?<!\w){w}(?!\w)", text, re.I)]


def test_portuguese_keeps_its_accents():
    assert _portuguese_stripped("Voce nao clicou no botao") == ["voce", "nao", "botao"]
    assert not _portuguese_stripped("Você não clicou no botão")
    for folder, page, html in _pages("pt"):
        text = re.sub(r"<code>.*?</code>", "", re.sub(r"(?s)<style>.*?</style>", "", html))
        assert not _portuguese_stripped(text), (folder, page, _portuguese_stripped(text))
        assert re.search("[ãáâàçéêíóôõú]", html, re.I), (folder, page)


def _latin_words(text):
    """Prose words written in Latin letters, outside code, block mock-ups and the names that stay English."""
    text = re.sub(r"<code>.*?</code>|<pre>.*?</pre>|<[^>]+>|&\w+;|#[0-9a-fA-F]{6}", " ", text, flags=re.S)
    allowed = {"PyGameMaker", "Web", "HTML5", "PNG", "GIF", "BMP", "Pong", "PONG", "Breakout", "BREAKOUT",
               "W", "S", "x", "y", "X", "Y", "OK", "Game", "Over", "2D", "global", "p1score", "p2score", "o"}
    return [w for w in re.findall(r"[A-Za-z0-9_]*[A-Za-z][A-Za-z0-9_]*", text) if w not in allowed and not w.startswith(("obj_", "spr_", "room"))]


def test_russian_is_written_in_russian():
    assert _latin_words("<p>Нажмите <code>obj_ball</code> Save</p>") == ["Save"]
    for folder, page, html in _pages("ru"):
        body = re.sub(r"(?s).*?<body>", "", html, count=1)
        assert not _latin_words(body), (folder, page, _latin_words(body))
        assert "ё" in body or len(re.findall("[а-я]", body)) < 400, (folder, page)   # ё kept, as the editor writes it


# Slovenian written without its č, š, ž: širina typed as sirina, and so on. Only words that are not also
# another Slovenian word.
SLOVENIAN_STRIPPED = ("sirina", "visina", "zelite", "stevilo", "nakljucno", "unici", "prikazi", "narisi",
                      "izbrisi", "puscica", "puscico", "zivljenja", "zivljenj", "cestitke", "ze", "ce", "zogica",
                      "zogico", "solsko", "crna")


def _slovenian_stripped(text):
    return [w for w in SLOVENIAN_STRIPPED if re.search(rf"(?<!\w){w}(?!\w)", text, re.I)]


def test_slovenian_keeps_its_letters():
    assert _slovenian_stripped("Ce zogica pade") == ["ce", "zogica"]
    assert not _slovenian_stripped("Če žogica pade")
    for folder, page, html in _pages("sl"):
        text = re.sub(r"<code>.*?</code>", "", re.sub(r"(?s)<style>.*?</style>", "", html))
        assert not _slovenian_stripped(text), (folder, page, _slovenian_stripped(text))
        assert re.search("[čšž]", html, re.I), (folder, page)


def test_ukrainian_is_written_in_ukrainian():
    assert _latin_words("<p>Натисніть <code>obj_ball</code> Save</p>") == ["Save"]
    for folder, page, html in _pages("uk"):
        body = re.sub(r"(?s).*?<body>", "", html, count=1)
        assert not _latin_words(body), (folder, page, _latin_words(body))
        assert not re.findall("[ыэъёЫЭЪЁ]", body), (folder, page)   # Russian letters: text left untranslated
        assert re.search("[іїєІЇЄ]", body), (folder, page)


def test_the_panel_data_marks_web_lessons():
    index = json.loads((WEB / "data" / "tutorials" / "index.json").read_text(encoding="utf-8"))
    for lang, lessons in index["languages"].items():
        web = set(_index(lang)) if lang in LANGS else set()
        for lesson in lessons:
            assert lesson.get("web", False) == (lesson["folder"] in web), (lang, lesson["folder"])
    # a language without web lessons keeps the desktop text
    assert not any(lesson.get("web") for lesson in index["languages"]["ja"])


def _browser_ok():
    from test_web_app_browser import _browser_ok as ok
    return ok()


@pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
def test_the_toolbox_record_is_current():
    """web/lessons/toolbox.json is read from the running editor; regenerate: python tools/dump_web_toolbox.py"""
    from tools.dump_web_toolbox import OUT, read_toolbox, render
    assert OUT.read_text(encoding="utf-8") == render(read_toolbox())
