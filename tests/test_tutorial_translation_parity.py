"""Translated lessons keep up with the English ones (TODO.md "Lesson translations a step behind").

The Portuguese maze lesson stayed the older 4-page version for months after the English gained a step
and a bonus page, and nothing noticed. Lessons 01-09 exist in every lesson language; each must list the
same pages as the English lesson."""
import json
from pathlib import Path

import pytest

TUTORIALS = Path(__file__).resolve().parent.parent / "Tutorials"
CORE = [f"{n:02d}" for n in range(1, 10)]


def _pages(index_file):
    return {t["folder"]: t["pages"] for t in json.loads(index_file.read_text(encoding="utf-8"))["tutorials"]}


ENGLISH = _pages(TUTORIALS / "index.json")
LANGS = sorted(d.name for d in TUTORIALS.iterdir() if (d / "index.json").is_file())


@pytest.mark.parametrize("lang", LANGS)
def test_core_lessons_list_the_english_pages(lang):
    theirs = _pages(TUTORIALS / lang / "index.json")
    for folder, pages in ENGLISH.items():
        if folder[:2] in CORE and folder in theirs:
            assert theirs[folder] == pages, f"{lang}/{folder}"
            for page in pages:
                assert (TUTORIALS / lang / folder / page).is_file(), f"{lang}/{folder}/{page}"
