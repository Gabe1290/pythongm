"""Guards the U0 reference pictures of docs/WEB_DESKTOP_LOOK_PLAN.md (docs/web_look/)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOOK = ROOT / "docs" / "web_look"
MOMENTS = ("welcome", "project", "object", "room")
THEMES = ("default", "light", "dark")


def _expected():
    names = [f"desktop_{t}_{m}.png" for t in THEMES for m in MOMENTS]
    return names + [f"web_{m}.png" for m in MOMENTS]


def test_every_reference_picture_is_there_and_small():
    for name in _expected():
        path = LOOK / name
        assert path.is_file(), name
        data = path.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n", name
        assert len(data) < 150_000, f"{name} is {len(data)} bytes; regenerate with the tool (it reduces colours)"


def test_no_stray_files():
    allowed = set(_expected()) | {"README.md", "colors.json"}
    assert {p.name for p in LOOK.iterdir()} == allowed


def test_colour_tokens_match_the_desktop_themes():
    tokens = json.loads((LOOK / "colors.json").read_text(encoding="utf-8"))
    assert set(tokens) == set(THEMES)
    themes = json.loads((ROOT / "utils" / "themes.json").read_text(encoding="utf-8"))
    for name in ("light", "dark"):
        assert tokens[name]["colors"] == themes[name]["colors"], f"{name}: rerun tools/capture_web_look.py --desktop"
    default = tokens["default"]["colors"]
    for role in ("window", "base", "text", "button", "highlight"):
        assert default[role].startswith("#") and len(default[role]) == 7, role


def test_readme_names_the_tool_and_every_moment():
    text = (LOOK / "README.md").read_text(encoding="utf-8")
    assert "tools/capture_web_look.py" in text
    for m in MOMENTS:
        assert m in text
    assert (ROOT / "tools" / "capture_web_look.py").is_file()
