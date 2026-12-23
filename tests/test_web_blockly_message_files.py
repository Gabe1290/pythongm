"""The web editor loads the same Blockly message file for a language as the desktop does.

Blockly names its Chinese files zh-hans / zh-hant, not zh: the desktop maps it
(editors/object_editor/blockly_widget.py _BLOCKLY_MESSAGE_FILES); the web editor's loader
(web/src/object_editor.js) and the generator that copies the files (tools/gen_web_data.py) must
map it the same way, or a Chinese web editor would ask for a lib/msg/zh.js that does not exist."""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import tools.gen_web_data as gen  # noqa: E402

BLOCKLY_LIB = ROOT / "editors" / "object_editor" / "blockly" / "lib"


def _desktop_files():
    tree = ast.parse((ROOT / "editors" / "object_editor" / "blockly_widget.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "_BLOCKLY_MESSAGE_FILES":
            return ast.literal_eval(node.value)
    raise AssertionError("_BLOCKLY_MESSAGE_FILES not found")


def _web_table():
    src = (ROOT / "web" / "src" / "object_editor.js").read_text(encoding="utf-8")
    m = re.search(r"export const BLOCKLY_MESSAGE_FILE = \{([^}]*)\};", src)
    assert m, "BLOCKLY_MESSAGE_FILE not found in object_editor.js"
    assert "lib/msg/${BLOCKLY_MESSAGE_FILE[lang] || lang}.js" in src
    return dict(re.findall(r"(\w+): '([\w-]+)'", m.group(1)))


def test_web_loader_asks_for_the_desktops_file_in_every_language():
    web = _web_table()
    for lang, name in _desktop_files().items():
        if lang == "en":
            continue
        assert f"msg/{web.get(lang, lang)}.js" == name, lang
        assert (BLOCKLY_LIB / name).is_file(), name


def test_generator_copies_the_file_the_loader_asks_for():
    assert gen.BLOCKLY_MESSAGE_FILE == _web_table()
    copied = {rel for rel in gen.generate_blockly() if rel.startswith("lib/msg/")}
    for lang in gen.WEB_LANGUAGES:
        assert f"lib/msg/{gen.BLOCKLY_MESSAGE_FILE.get(lang, lang)}.js" in copied, lang
