#!/usr/bin/env python3
"""Copy the web editor's toolbar icons (web/src/icons.js, ICONS) into utils/web_icons.py.

The desktop's Web style (docs/DESKTOP_WEB_STYLE_PLAN.md D5) draws the same SVGs, so they cannot
drift: tests/test_web_style_toolbar.py fails when the copy differs from icons.js. A Python module,
not a read of icons.js at run time, because the packaged IDE does not ship the web folder.

    python3 tools/gen_web_icons.py          # rewrite utils/web_icons.py
    python3 tools/gen_web_icons.py --check  # exit 1 if it is out of date
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "web" / "src" / "icons.js"
TARGET = ROOT / "utils" / "web_icons.py"


def read_icons(text):
    """The ICONS block's name -> SVG body, in order."""
    block = text[text.index("export const ICONS"):]
    block = block[:block.index("});")]
    return dict(re.findall(r"^\s*(\w+): svg\('([^']*)'\),\s*$", block, re.M))


def render(icons):
    lines = [
        '"""The web editor\'s toolbar icons, copied from web/src/icons.js by tools/gen_web_icons.py.',
        "",
        "Generated: do not edit. Each value is the inside of a 16 x 16 SVG (viewBox 0 0 16 16);",
        '"currentColor" is the toolbar\'s text colour."""',
        "",
        "VIEWBOX = 16",
        "",
        "ICONS = {",
    ]
    lines += [f"    {name!r}: {body!r}," for name, body in icons.items()]
    lines += ["}", ""]
    return "\n".join(lines)


def main(argv):
    wanted = render(read_icons(SOURCE.read_text(encoding="utf-8")))
    if "--check" in argv:
        current = TARGET.read_text(encoding="utf-8") if TARGET.exists() else ""
        if current != wanted:
            print(f"{TARGET.relative_to(ROOT)} is out of date: run tools/gen_web_icons.py")
            return 1
        return 0
    TARGET.write_text(wanted, encoding="utf-8")
    print(f"wrote {TARGET.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
