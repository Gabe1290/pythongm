"""W13 of docs/WEB_IDE_LITE_PLAN.md: the wiki's Web Editor page (English and French) and docs/WEB_HOSTING.md
say what the web editor really has.

- The pages name the buttons as the interface does: the texts are read from the editor's own catalogues
  (web/src/i18n/en.js, fr.js), so renaming a button without the page fails here.
- Same shape in both languages, links that resolve, linked from Home, French with its accents, no mojibake.
- The hosting guide's files exist and its language list is the editor's.
"""
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
PAGES = {"en": WIKI / "Web-Editor.md", "fr": WIKI / "Web-Editor_fr.md"}
# The seven other wiki languages (docs/WIKI_TRANSLATION_CATCHUP_PLAN.md, C1), added as they are written.
PAGES.update({lang: WIKI / f"Web-Editor_{lang}.md" for lang in ("de", "it", "es", "pt", "ru", "uk", "sl")
              if (WIKI / f"Web-Editor_{lang}.md").is_file()})
HOMES = {lang: WIKI / ("Home.md" if lang == "en" else f"Home_{lang}.md") for lang in PAGES}
HOSTING = ROOT / "docs" / "WEB_HOSTING.md"
# interface texts each page must quote exactly (catalogue keys)
QUOTED = ["newProject", "open", "save", "importFiles", "edit", "tabBlocks", "tabList", "propVisible", "propSolid", "propPersistent",
          "undo", "redo", "play", "exportGame", "lessons", "menu", "language", "theme", "theme_default", "theme_light",
          "theme_dark", "paneTitle", "welcome", "rename", "delete", "propParent", "addPictures",
          "drawSprite", "drawBackground", "importPicture", "bg_tileH", "bg_tileV", "backgroundRepeated",
          # OF7 (docs/WEB_OFFLINE_PLAN.md): working without internet
          "offlineMark", "offlineKeep", "updateReady", "updateReload", "pythonOfflineKept",
          # docs/WEB_MOBILE_LAYOUT_PLAN.md U9: on a phone
          "lessonToEditor", "lessonShow", "paintMore", "roomPan"]



# The published editor (GitHub Pages, .github/workflows/web-pages.yml; docs/WEB_HOSTING.md).
WEB_EDITOR_URL = "https://gabe1290.github.io/pythongm/"

def _catalogue(lang):
    """{key: text} from web/src/i18n/<lang>.js, read without a JS engine (one `key: 'text'` per entry)."""
    text = (ROOT / "web" / "src" / "i18n" / f"{lang}.js").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"""(\w+): (?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")""", text):
        out[m.group(1)] = (m.group(2) if m.group(2) is not None else m.group(3)).replace("\\'", "'")
    return out


def _page(lang):
    return PAGES[lang].read_text(encoding="utf-8")


def _plain(text):
    return re.sub(r"[*_`]", "", text)


@pytest.mark.parametrize("lang", PAGES)
def test_the_page_quotes_the_interface(lang):
    cat, page = _catalogue(lang), _plain(_page(lang))
    missing = [f"{k}: {cat[k]!r}" for k in QUOTED if cat[k] not in page]
    assert not missing, missing
    assert cat["open"] in page and cat["save"] in page          # "Open Project", "Save Project"


def test_the_catalogue_reader_reads_real_entries():
    assert _catalogue("en")["exportGame"] == "Export as HTML5…"
    assert _catalogue("fr")["autosaveOn"] == "Enregistrement automatique : activé"


def test_the_language_menu_on_the_page_is_the_editors():
    i18n = (ROOT / "web" / "src" / "i18n.js").read_text(encoding="utf-8")
    names = re.findall(r"\w+: '([^']+)'", re.search(r"LANGUAGE_NAMES = \{([^}]*)\}", i18n).group(1))
    assert len(names) == 10
    for lang in PAGES:
        assert ", ".join(names) in _page(lang), lang


def _shape(text):
    return {"headings": len(re.findall(r"^#{1,3} ", text, re.M)), "table_rows": len(re.findall(r"^\|", text, re.M)),
            "bullets": len(re.findall(r"^- ", text, re.M))}


@pytest.mark.parametrize("lang", [l for l in PAGES if l != "en"])
def test_same_shape_as_english(lang):
    assert _shape(_page(lang)) == _shape(_page("en"))


@pytest.mark.parametrize("lang", PAGES)
def test_links_resolve(lang):
    links = re.findall(r"\]\(([^)#\s]+)\)", _page(lang))
    assert links
    for target in links:
        if target == WEB_EDITOR_URL:
            continue
        if target.startswith("https://github.com/Gabe1290/pythongm/blob/main/"):
            assert (ROOT / target.split("/blob/main/", 1)[1]).is_file(), target
        elif target.endswith(".png"):                      # a picture (the desktop's Web style)
            assert (WIKI / target).is_file(), target
        else:
            assert (WIKI / f"{target}.md").is_file(), target
            if lang != "en":
                assert target.endswith(f"_{lang}"), target


@pytest.mark.parametrize("lang", PAGES)
def test_the_page_and_home_give_the_editors_address(lang):
    """Students reach the published editor from its wiki page and from Home (2026-12-28)."""
    link = f"]({WEB_EDITOR_URL})"
    assert link in _page(lang)
    assert link in HOMES[lang].read_text(encoding="utf-8")


def test_the_readme_gives_the_editors_address():
    assert f"]({WEB_EDITOR_URL})" in (ROOT / "README.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("lang", PAGES)
def test_home_links_to_the_page(lang):
    assert f"]({PAGES[lang].stem})" in HOMES[lang].read_text(encoding="utf-8")


def test_all_seven_translations_exist():
    """C1 is done only when every wiki language has the page."""
    assert set(PAGES) == {"en", "fr", "de", "it", "es", "pt", "ru", "uk", "sl"}


def test_french_keeps_its_accents_and_has_no_mojibake():
    fr = _page("fr")
    for word in ["Éditeur", "été" if "été" in fr else "créez", "à", "Tutoriels", "Démarrage", "débutant", "Échap"]:
        assert word in fr, word
    for bad in [r"\bediteur\b", r"\blecons?\b", r"\bdebutant", r"\benregistre\b", r"\bdeja\b", r"\bevenement"]:
        assert not re.search(bad, fr, re.I), bad
    for lang in PAGES:
        assert "Ã" not in _page(lang) and "â€" not in _page(lang), lang


def test_the_hosting_guide_names_real_files_and_the_editors_languages():
    text = HOSTING.read_text(encoding="utf-8")
    for path in re.findall(r"`((?:web|docs|tools|tests|\.github)/[\w./-]+)`", text):
        assert (ROOT / path.rstrip("/")).exists(), path
    assert "serve.py" in text and (ROOT / "web" / "serve.py").is_file()
    codes = re.search(r"`\?lang=fr` \(or ([^)]*)\)", text).group(1)
    listed = {"fr", *re.findall(r"`(\w\w)`", codes)}
    i18n = (ROOT / "web" / "src" / "i18n.js").read_text(encoding="utf-8")
    catalogues = set(re.findall(r"\b(\w\w): '", re.search(r"LANGUAGE_NAMES = \{([^}]*)\}", i18n).group(1)))
    assert listed == catalogues


def test_the_web_folder_size_quoted_in_the_guide_is_about_right():
    """The guide says "about 5.5 MB": keep it honest as the folder grows (git-tracked files only)."""
    files = subprocess.run(["git", "ls-files", "web"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    size_mb = sum((ROOT / f).stat().st_size for f in files) / 1e6
    quoted = float(re.search(r"about ([\d.]+) MB", HOSTING.read_text(encoding="utf-8")).group(1))
    assert abs(size_mb - quoted) / quoted < 0.3, f"web/ is {size_mb:.1f} MB, the guide says {quoted} MB"


@pytest.mark.parametrize("lang", PAGES)
def test_the_phone_section_names_the_phone_buttons_as_they_look(lang):
    """docs/WEB_MOBILE_LAYOUT_PLAN.md U9: the buttons only a phone shows, with their symbols, so a word that
    also appears elsewhere on the page (German "Verschieben") cannot hide a renamed button."""
    cat, page = _catalogue(lang), _plain(_page(lang))
    for shown in (f"✋ {cat['roomPan']}", f"📖 {cat['lessonShow']}", f"{cat['paintMore']} ▸", f"{cat['paneTitle']} ▸",
                  cat["lessonToEditor"]):
        assert shown in page, (lang, shown)
