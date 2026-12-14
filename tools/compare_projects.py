"""Compare two PyGameMaker projects (folders or .zip files) and list every real difference.

"Real" means more than key order or whitespace: JSON files must parse to equal values (1 and 1.0 are
equal, as JSON cannot tell them apart in a browser), every other file must be byte for byte the same, and
both sides must hold the same files. With --desktop, each side is also loaded by the desktop's own loader
(core.project_manager.ProjectManager) and the project data it builds is compared too.

Used by the web editor's acceptance test (docs/WEB_IDE_LITE_PLAN.md W12): a project opened, played and
re-saved in the web editor must reopen in the desktop IDE unchanged.

    python tools/compare_projects.py original/ saved.zip [--desktop]
Exit status 0 when there is no difference, 1 otherwise (each difference on its own line).
"""
import argparse
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# files a project zip may carry that are not part of the project (the desktop's zip export drops them too)
IGNORED_PARTS = {".trash", "__MACOSX", ".DS_Store"}


def read_files(source):
    """{relative posix path: bytes} for a project folder or zip (a zip holding the project in one top
    folder is read from that folder)."""
    source = Path(source)
    files = {}
    if source.is_dir():
        for f in sorted(source.rglob("*")):
            if f.is_file():
                files[f.relative_to(source).as_posix()] = f.read_bytes()
    else:
        with zipfile.ZipFile(source) as z:
            for info in z.infolist():
                if not info.is_dir():
                    files[info.filename] = z.read(info)
    files = {p: b for p, b in files.items() if not IGNORED_PARTS & set(p.split("/"))}
    tops = {p.split("/")[0] for p in files}
    if "project.json" not in files and len(tops) == 1 and all("/" in p for p in files):
        top = tops.pop() + "/"
        files = {p[len(top):]: b for p, b in files.items()}
    return files


def value_diffs(a, b, path):
    """Differences between two JSON values, one line each; numbers compare by value, bools strictly."""
    if isinstance(a, bool) or isinstance(b, bool):
        return [] if a is b else [f"{path}: {a!r} != {b!r}"]
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return [] if a == b else [f"{path}: {a!r} != {b!r}"]
    if isinstance(a, dict) and isinstance(b, dict):
        out = [f"{path}.{k}: only in the first" for k in sorted(set(a) - set(b))]
        out += [f"{path}.{k}: only in the second" for k in sorted(set(b) - set(a))]
        for k in sorted(set(a) & set(b)):
            out += value_diffs(a[k], b[k], f"{path}.{k}")
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path}: {len(a)} items != {len(b)} items"]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += value_diffs(x, y, f"{path}[{i}]")
        return out
    return [] if a == b else [f"{path}: {a!r} != {b!r}"]


def file_diffs(first, second):
    a, b = read_files(first), read_files(second)
    out = [f"{p}: only in the first" for p in sorted(set(a) - set(b))]
    out += [f"{p}: only in the second" for p in sorted(set(b) - set(a))]
    for p in sorted(set(a) & set(b)):
        if a[p] == b[p]:
            continue
        if p.endswith(".json"):
            try:
                out += value_diffs(json.loads(a[p]), json.loads(b[p]), p)
            except ValueError as e:
                out.append(f"{p}: not readable JSON ({e})")
        else:
            out.append(f"{p}: bytes differ")
    return out


def desktop_data(source):
    """The project data the desktop IDE builds when it opens `source` (loaded from a scratch copy, so
    nothing the loader writes can touch the original)."""
    sys.path.insert(0, str(ROOT))
    from core.project_manager import ProjectManager
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "project"
        for p, data in read_files(source).items():
            (folder / p).parent.mkdir(parents=True, exist_ok=True)
            (folder / p).write_bytes(data)
        manager = ProjectManager()
        if not manager.load_project(folder):
            raise RuntimeError(f"the desktop loader refused {source}")
        return json.loads(json.dumps(manager.current_project_data, default=str).replace(str(folder), "<project>"))


def compare(first, second, desktop=False):
    out = file_diffs(first, second)
    if desktop:
        out += [f"desktop {d}" for d in value_diffs(desktop_data(first), desktop_data(second), "$")]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("first")
    ap.add_argument("second")
    ap.add_argument("--desktop", action="store_true", help="also compare what the desktop loader builds")
    args = ap.parse_args(argv)
    diffs = compare(args.first, args.second, args.desktop)
    for d in diffs:
        print(d)
    if not diffs:
        print("same project")
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main())
