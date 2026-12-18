"""Guards for the teacher resources (docs/handouts -> wiki), see
docs/TUTORIAL_HANDOUTS_PLAN.md.

Structure, EN/FR parity, French accents, page counts matching the tutorial
index, and that the generated wiki pages/links are current with the sources.
Lessons of the sample-based courses (docs/handouts/courses/<course>/NN_slug,
docs/MAZE_3_COURSE_PLAN.md) get the same checks, except the in-app tutorial
ones (they have none), plus checks of the course itself.
"""
import importlib.util
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
HANDOUTS = REPO / "docs" / "handouts"
WIKI = REPO / "wiki"
TUTORIALS = REPO / "Tutorials"
KINDS = ("student", "worksheet", "answer_key", "teacher")
LANGS = ("en", "fr")

DIRS = sorted(p for p in HANDOUTS.glob("[0-9][0-9]_*") if p.is_dir())

_spec = importlib.util.spec_from_file_location("build_teacher_wiki", REPO / "scripts" / "build_teacher_wiki.py")
btw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(btw)
import handout_dirs as hd  # noqa: E402  (on sys.path once build_teacher_wiki is loaded)

COURSES = [(name, Path(path)) for name, path in hd.course_dirs(str(HANDOUTS))]
# (lesson id, folder) for every lesson: tutorial companions and course lessons.
LESSONS = [(d.name, d) for d in DIRS] + [
    (lid, Path(path)) for name, cpath in COURSES for lid, path in hd.course_lesson_dirs(name, str(cpath))]
_ids = [lid for lid, _ in LESSONS]


def _read(p):
    return p.read_text(encoding="utf-8")


def test_there_is_at_least_one_handout_dir():
    assert DIRS


@pytest.mark.parametrize("d", DIRS, ids=lambda p: p.name)
def test_dir_matches_a_real_tutorial_and_is_complete(d):
    assert (TUTORIALS / d.name).is_dir(), f"no Tutorials/{d.name}"
    for kind in KINDS:
        for lang in LANGS:
            assert (d / f"{kind}.{lang}.md").is_file(), f"{d.name}: missing {kind}.{lang}.md"


def _shape(md):
    return {
        "h2": sum(1 for ln in md.splitlines() if ln.startswith("## ")),
        "h3": sum(1 for ln in md.splitlines() if ln.startswith("### ")),
        "checkboxes": len(re.findall(r"^- \[ \] ", md, re.M)),
        "table_rows": sum(1 for ln in md.splitlines() if ln.startswith("|")),
        "images": len(re.findall(r"^!\[", md, re.M)),
        "notes": len(re.findall(r"^\[\[notes:", md, re.M)),
        "numbered": len(re.findall(r"^\d+\. ", md, re.M)),
    }


@pytest.mark.parametrize("lid, d", LESSONS, ids=_ids)
def test_lesson_folder_is_complete(lid, d):
    for kind in KINDS:
        for lang in LANGS:
            assert (d / f"{kind}.{lang}.md").is_file(), f"{lid}: missing {kind}.{lang}.md"


@pytest.mark.parametrize("lid, d", LESSONS, ids=_ids)
@pytest.mark.parametrize("kind", KINDS)
def test_english_and_french_have_the_same_structure(lid, d, kind):
    en, fr = _shape(_read(d / f"{kind}.en.md")), _shape(_read(d / f"{kind}.fr.md"))
    assert en == fr, f"{lid}/{kind}: EN {en} != FR {fr}"


# Words that appear in French text only WITH an accent; the stripped form is the bug.
STRIPPED = ["eleve", "eleves", "ecran", "creer", "deja", "reponse", "reponses", "premiere",
            "evenement", "evenements", "debutant", "etape", "etapes", "selectionne",
            "necessaire", "resultat", "probleme", "problemes", "systeme", "meme", "apres",
            "generique", "activite", "modele", "modeles", "controle", "verifie", "verifier"]


def _accent_stripped(md):
    text = re.sub(r"`[^`]*`", "", md).lower()
    text = re.sub(r"\]\([^)]*\)", "]", text)
    return [w for w in STRIPPED if re.search(rf"(?<![\w/])({w})(?![\w])", text)]


@pytest.mark.parametrize("lid, d", LESSONS, ids=_ids)
@pytest.mark.parametrize("kind", KINDS)
def test_french_keeps_its_accents(lid, d, kind):
    found = _accent_stripped(_read(d / f"{kind}.fr.md"))
    assert not found, f"{lid}/{kind}.fr.md has accent-stripped words: {found}"


@pytest.mark.parametrize("d", DIRS, ids=lambda p: p.name)
@pytest.mark.parametrize("lang", LANGS)
def test_page_count_claim_matches_the_tutorial_index(d, lang):
    base = TUTORIALS / "fr" if lang == "fr" else TUTORIALS
    entry = next(t for t in json.loads(_read(base / "index.json"))["tutorials"] if t["folder"] == d.name)
    m = re.search(r"(\d+) pages?\b", _read(d / f"teacher.{lang}.md"))
    if m:
        assert int(m.group(1)) == len(entry["pages"])


@pytest.mark.parametrize("lid, d", LESSONS, ids=_ids)
@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("lang", LANGS)
def test_wiki_page_is_current_with_its_source(lid, d, kind, lang):
    page = WIKI / f"{btw.stem(kind, lid, lang)}.md"
    assert page.is_file(), f"{page.name} missing; run scripts/build_teacher_wiki.py"
    expected = btw.convert(_read(d / f"{kind}.{lang}.md"), lang, f"images/handouts/{lid}")
    _, rest = expected.split("\n", 1)
    assert _read(page).endswith("---\n" + rest), f"{page.name} is stale; run scripts/build_teacher_wiki.py"


@pytest.mark.parametrize("lid, d", LESSONS, ids=_ids)
@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("lang", LANGS)
def test_wiki_page_links_resolve(lid, d, kind, lang):
    text = _read(WIKI / f"{btw.stem(kind, lid, lang)}.md")
    for rel in re.findall(r"\]\(((?:downloads|images)/[^)]+)\)", text):
        assert (WIKI / rel).is_file(), f"broken link {rel}"


@pytest.mark.parametrize("lang", LANGS)
def test_landing_page_lists_every_tutorial(lang):
    landing = _read(WIKI / (btw.HOME[lang][2] + ".md"))
    for lid, _ in LESSONS:
        for kind in KINDS:
            assert btw.stem(kind, lid, lang) in landing
    for name, _ in COURSES:
        assert f"({btw.course_stem(name, lang)})" in landing


# ------------------------------------------------------------------ courses

def test_the_maze_3_course_exists():
    assert "maze_3" in [name for name, _ in COURSES]


@pytest.mark.parametrize("name, path", COURSES, ids=[n for n, _ in COURSES])
def test_course_metadata_names_a_real_sample(name, path):
    meta = json.loads(_read(path / "course.json"))
    assert (REPO / "examples" / meta["sample"] / "project.json").is_file()
    assert meta["title"]["en"] and meta["title"]["fr"]


@pytest.mark.parametrize("name, path", COURSES, ids=[n for n, _ in COURSES])
def test_course_overview_in_both_languages(name, path):
    en, fr = _read(path / "overview.en.md"), _read(path / "overview.fr.md")
    assert _shape(en) == _shape(fr)
    assert not _accent_stripped(fr)


@pytest.mark.parametrize("name, path", COURSES, ids=[n for n, _ in COURSES])
@pytest.mark.parametrize("lang", LANGS)
def test_course_page_is_current(name, path, lang):
    page = WIKI / f"{btw.course_stem(name, lang)}.md"
    assert page.is_file(), f"{page.name} missing; run scripts/build_teacher_wiki.py"
    catalogue = {}
    for lid, d in hd.course_lesson_dirs(name, str(path)):
        for kind in KINDS:
            src = Path(d) / f"{kind}.{lang}.md"
            if src.is_file():
                catalogue.setdefault(lid, {}).setdefault(lang, {})[kind] = (
                    btw.stem(kind, lid, lang), btw.title_of(_read(src)))
    assert _read(page) == btw.course_page_text(lang, name, str(path), catalogue), \
        f"{page.name} is stale; run scripts/build_teacher_wiki.py"


def test_a_course_lesson_goes_through_the_whole_build(tmp_path, monkeypatch):
    """A made-up course with one lesson, built into a scratch wiki: the lesson's
    four pages per language get flat ids (<course>_<NN_slug>), the course page
    lists the lesson by its student-handout title, and the landing page has a
    section for the course."""
    src, wiki = tmp_path / "handouts", tmp_path / "wiki"
    lesson = src / "courses" / "demo" / "01_first"
    lesson.mkdir(parents=True)
    (src / "courses" / "demo" / "course.json").write_text(
        json.dumps({"sample": "maze_3", "title": {"en": "Demo course", "fr": "Cours démo"}}), encoding="utf-8")
    for lang in LANGS:
        (src / "courses" / "demo" / f"overview.{lang}.md").write_text(f"# Demo {lang}\n\nIntro.\n", encoding="utf-8")
        for kind in KINDS:
            (lesson / f"{kind}.{lang}.md").write_text(f"# {kind} {lang} title\n\nText.\n", encoding="utf-8")
    monkeypatch.setattr(btw, "SRC", str(src))
    monkeypatch.setattr(btw, "WIKI", str(wiki))
    monkeypatch.setattr(btw, "_refresh_answer_keys", lambda: None)
    monkeypatch.setattr(btw, "_build_solutions", lambda: None)
    catalogue = btw.build(make_pdf=False)
    assert set(catalogue) == {"demo_01_first"}
    for lang in LANGS:
        for kind in KINDS:
            assert (wiki / f"{btw.stem(kind, 'demo_01_first', lang)}.md").is_file()
        course_page = _read(wiki / f"{btw.course_stem('demo', lang)}.md")
        assert f"| student {lang} title | [" in course_page
        landing = _read(wiki / f"{btw.HOME[lang][2]}.md")
        assert ("## Demo course" if lang == "en" else "## Cours démo") in landing
        assert btw.stem("teacher", "demo_01_first", lang) in landing
