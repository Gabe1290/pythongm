"""PyGameMaker.spec -- macOS build opened a window that immediately closed
on the first double-click, then showed two Dock icons and a working window
on the second.

Classroom report (macOS, GitHub-built release). Root cause: the spec's
macOS branch built a single-file EXE() (binaries embedded directly) and
wrapped THAT in BUNDLE() -- but a .app is a *directory*, and PyInstaller's
own packaging guidance is explicit that wrapping a onefile executable in
a macOS .app bundle is unsupported, for exactly this reason: a onefile
executable's bootloader unpacks itself to a temp directory at launch and
re-execs the real program from there, outside the bundle -- a bare Mach-O
process Finder never launched as a .app, so it gets its own, second Dock
icon. The first icon (the bootloader's own launch) disappears once it
hands off to the re-exec'd child, which looks like "opens then closes".

This project already solved this once, for the desktop GAME exporter
(export/macos/macos_exporter.py / export/desktop/pygame_desktop_exporter.py's
SPEC_TEMPLATE_ONEDIR): EXE(exclude_binaries=True) holds only the bootloader,
COLLECT() gathers the binaries/datas beside it, and BUNDLE() wraps the
COLLECT (a real directory) rather than the EXE. The IDE's own
PyGameMaker.spec never got the same treatment -- this pins that it now
does, structurally (no way to actually run PyInstaller for macOS from this
Linux box), while leaving Windows/Linux on the onefile artifact they're
meant to have (a single file a student can hand to a classmate on a USB
stick).
"""
import ast
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC_SOURCE = (REPO_ROOT / "PyGameMaker.spec").read_text(encoding="utf-8")


def _darwin_if_branch():
    """The `if sys.platform == 'darwin': ...` block's source, via AST so a
    comment or a string literal mentioning BUNDLE/COLLECT can't satisfy the
    checks below by accident."""
    tree = ast.parse(SPEC_SOURCE, "PyGameMaker.spec")
    for node in ast.walk(tree):
        if not isinstance(node, ast.If):
            continue
        test = node.test
        if (isinstance(test, ast.Compare) and isinstance(test.left, ast.Attribute)
                and test.left.attr == "platform"
                and any(isinstance(c, ast.Constant) and c.value == "darwin"
                        for c in test.comparators)):
            return ast.get_source_segment(SPEC_SOURCE, node), node
    raise AssertionError("no `if sys.platform == 'darwin':` block found in PyGameMaker.spec")


def _calls_named(node, name):
    """Every direct assignment `<x> = <name>(...)` inside `node`'s own body
    (NOT node.orelse -- ast.walk descends into both, which would also pick
    up the else branch's calls for an `ast.If`)."""
    body = node.body if isinstance(node, ast.If) else node
    return [n.value for n in ast.walk(ast.Module(body=body, type_ignores=[]))
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
            and isinstance(n.value.func, ast.Name) and n.value.func.id == name]


def test_macos_branch_builds_onedir_not_onefile():
    source, node = _darwin_if_branch()
    exe_calls = _calls_named(node, "EXE")
    assert len(exe_calls) == 1, f"expected exactly one EXE() in the darwin branch, found {len(exe_calls)}"
    exe_call = exe_calls[0]
    kwarg_names = {kw.arg for kw in exe_call.keywords}
    assert "exclude_binaries" in kwarg_names, (
        "macOS EXE() must set exclude_binaries=True (onedir) -- a bare "
        "onefile EXE() wrapped directly in BUNDLE() reproduces the two-Dock-"
        "icon bug")
    exclude_binaries_value = next(
        kw.value for kw in exe_call.keywords if kw.arg == "exclude_binaries")
    assert isinstance(exclude_binaries_value, ast.Constant) and exclude_binaries_value.value is True


def test_macos_branch_collects_before_bundling():
    source, node = _darwin_if_branch()
    collect_calls = _calls_named(node, "COLLECT")
    bundle_calls = _calls_named(node, "BUNDLE")
    assert len(collect_calls) == 1, "macOS branch must COLLECT() the onedir output"
    assert len(bundle_calls) == 1, "macOS branch must wrap the result in BUNDLE()"
    # BUNDLE's first positional arg must be the COLLECT result (`coll`), not
    # the bare EXE (`exe`) -- wrapping the EXE directly is the original bug.
    bundle_first_arg = bundle_calls[0].args[0]
    assert isinstance(bundle_first_arg, ast.Name) and bundle_first_arg.id == "coll", (
        "BUNDLE() must wrap the COLLECT() result, not the EXE() result directly")


def test_windows_linux_branch_still_builds_onefile():
    tree = ast.parse(SPEC_SOURCE, "PyGameMaker.spec")
    else_branch = None
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and node.orelse:
            test = node.test
            if (isinstance(test, ast.Compare) and isinstance(test.left, ast.Attribute)
                    and test.left.attr == "platform"):
                else_branch = node.orelse
                break
    assert else_branch is not None, "expected an else branch for non-macOS platforms"
    # Build a synthetic Module so the same helper can walk just the else body.
    synthetic = ast.Module(body=else_branch, type_ignores=[])
    exe_calls = [n.value for n in ast.walk(synthetic)
                 if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
                 and isinstance(n.value.func, ast.Name) and n.value.func.id == "EXE"]
    assert len(exe_calls) == 1
    kwarg_names = {kw.arg for kw in exe_calls[0].keywords}
    assert "exclude_binaries" not in kwarg_names, (
        "Windows/Linux must stay onefile (no exclude_binaries) -- a single "
        "artifact a student can hand to a classmate on a USB stick")


def test_spec_is_still_valid_python():
    ast.parse(SPEC_SOURCE, "PyGameMaker.spec")
