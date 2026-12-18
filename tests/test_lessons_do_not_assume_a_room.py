"""A new project has no room (2026-12-18): no lesson or handout may tell students to rename room0."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_no_lesson_page_relies_on_room0():
    bad = [str(p.relative_to(ROOT)) for p in (ROOT / "Tutorials").rglob("*.html") if "room0" in p.read_text(encoding="utf-8")]
    assert not bad, bad


def test_no_student_handout_source_relies_on_room0():
    bad = [str(p.relative_to(ROOT)) for p in (ROOT / "docs" / "handouts").glob("*/*.md")
           if re.search(r"room0", p.read_text(encoding="utf-8"))]
    assert not bad, bad
