"""Tutorial 5 (Sokoban) only sends students to blocks that exist, in the drawer it names.

Checked against the toolbox record read from the running editor
(web/lessons/toolbox.json, regenerate with tools/dump_web_toolbox.py): every
"<strong>Block</strong> in the <em>Drawer</em>" must be a real block of that drawer.
"""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOLBOX = json.loads((ROOT / "web" / "lessons" / "toolbox.json").read_text(encoding="utf-8"))
PAGES = {"en": ROOT / "Tutorials" / "05_sokoban", "fr": ROOT / "Tutorials" / "fr" / "05_sokoban"}
PAIR = re.compile(r"<strong>([^<]+)</strong>\s+(?:in|dans|from|depuis)\s+(?:the |la |l')?(?:category |catégorie )?<em>([^<]+)</em>")
# Blocks the web toolbox record cannot show (desktop-only) -> checked by name in the desktop toolbox instead.
DESKTOP_ONLY = {"Move grid", "Déplacer grille", "If Can Push", "Si peut pousser", "If Collision"}  # French desktop keeps "If Collision" in English


def _clean(label):
    return re.sub(r"^[^\w]+", "", label).lower()


@pytest.mark.parametrize("lang", sorted(PAGES))
def test_every_block_the_lesson_points_to_is_in_the_drawer_it_names(lang):
    found = 0
    for page in sorted(PAGES[lang].glob("0[234]*.html")):
        for block, drawer in PAIR.findall(page.read_text(encoding="utf-8")):
            if drawer in ("Events", "Événements") and block in ("Collision",):
                pytest.fail(f"{page.name}: 'Collision' is not a block; the event is 'When colliding with'")
            if block in DESKTOP_ONLY or drawer not in TOOLBOX[lang]:
                continue
            found += 1
            labels = [_clean(v) for v in TOOLBOX[lang][drawer].values()]
            assert any(l.startswith(_clean(block)) for l in labels), f"{page.name}: {block!r} is not in {drawer!r}"
    assert found >= 4
