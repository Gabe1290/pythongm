"""A lesson page never points students at a Tutorials/<lesson>/assets/ folder that is not shipped."""
import re
from pathlib import Path

TUTORIALS = Path(__file__).resolve().parent.parent / "Tutorials"
REF = re.compile(r"Tutorials/([0-9]{2}_[a-z_]+)/assets")


def test_every_assets_folder_a_lesson_names_exists():
    missing = {}
    for page in TUTORIALS.rglob("*.html"):
        for lesson in REF.findall(page.read_text(encoding="utf-8")):
            if not (TUTORIALS / lesson / "assets").is_dir():
                missing.setdefault(lesson, set()).add(str(page.relative_to(TUTORIALS)))
    assert not missing, f"lessons name asset folders that do not exist: { {k: sorted(v)[:2] for k, v in missing.items()} }"
