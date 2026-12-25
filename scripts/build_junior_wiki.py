#!/usr/bin/env python3
"""Build the Junior-edition wiki pages and downloads from docs/junior/.

Sources: docs/junior/{student,teacher}.{en,fr}.md (+ .pdf/.odt next to them)
and the lessons under docs/junior/lessons/<name>/ (same file names).
Outputs: wiki/Junior-Student-Handout[_fr].md, wiki/Junior-Teacher-Guide[_fr].md,
wiki/Junior-Maze-Lesson-{Student,Teacher}[_fr].md,
wiki/Junior-Treasure-Lesson-{Student,Teacher}[_fr].md and wiki/downloads/Junior-*
({pdf,odt}, plus each lesson's starter/finished project zips from
tools/junior_maze_lesson.py and tools/junior_maze2_lesson.py). Never hand-edit the outputs: edit the
.md (or hand-edit the .odt and fold it back, docs/TUTORIAL_HANDOUT_WORKFLOW.md)
and re-run. Publishing to the live wiki is a separate, explicit step
(scripts/sync_wiki.sh).

Usage: python3 scripts/build_junior_wiki.py
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "junior"
WIKI = ROOT / "wiki"
DL = WIKI / "downloads"

PAGES = {
    "student": "Junior-Student-Handout",
    "teacher": "Junior-Teacher-Guide",
}
# docs/junior/lessons/<name>/: (page name per kind, extra download links).
LESSONS = {
    "maze": {
        "pages": {"student": "Junior-Maze-Lesson-Student",
                  "teacher": "Junior-Maze-Lesson-Teacher"},
        "extra": {"en": [("Starter project", "Junior-Maze-Starter.zip"),
                         ("Finished project", "Junior-Maze-Finished.zip")],
                  "fr": [("Projet de départ", "Junior-Maze-Starter.zip"),
                         ("Projet terminé", "Junior-Maze-Finished.zip")]},
    },
    "maze2": {
        "pages": {"student": "Junior-Treasure-Lesson-Student",
                  "teacher": "Junior-Treasure-Lesson-Teacher"},
        "extra": {"en": [("Starter project", "Junior-Treasure-Starter.zip"),
                         ("Finished project", "Junior-Treasure-Finished.zip")],
                  "fr": [("Projet de départ", "Junior-Treasure-Starter.zip"),
                         ("Projet terminé", "Junior-Treasure-Finished.zip")]},
    },
}
NAV = {
    "en": "*[Home](Home) | [Teacher resources](Teacher-Resources)*",
    "fr": "*[Accueil](Home_fr) | [Ressources pour enseignants](Teacher-Resources_fr)*",
}
DOWNLOAD = {"en": "**Download:**", "fr": "**Télécharger :**"}
NOTES_HEADING = {"en": "## My Notes", "fr": "## Mes notes"}
# Languages with a translated source (<kind>.<lang>.md) but no PDF/ODT and no Teacher resources page of
# their own (docs/WIKI_TRANSLATION_CATCHUP_PLAN.md, C4-C6). Their page is built only where the source
# exists; the banner links the English Teacher resources and says so.
MORE = {
    "de": ("Startseite", "Lehrmaterial", "(englisch)", "**Herunterladen:**", "## Meine Notizen",
           ("Startprojekt", "Fertiges Projekt")),
    "it": ("Home", "Risorse per insegnanti", "(in inglese)", "**Scarica:**", "## Le mie note",
           ("Progetto di partenza", "Progetto finito")),
    "es": ("Inicio", "Recursos para docentes", "(en inglés)", "**Descargar:**", "## Mis notas",
           ("Proyecto inicial", "Proyecto terminado")),
    "pt": ("Início", "Recursos para professores", "(em inglês)", "**Baixar:**", "## Minhas anotações",
           ("Projeto inicial", "Projeto pronto")),
    "ru": ("Главная", "Материалы для учителей", "(на английском)", "**Скачать:**", "## Мои заметки",
           ("Начальный проект", "Готовый проект")),
    "uk": ("Головна", "Матеріали для вчителів", "(англійською)", "**Завантажити:**", "## Мої нотатки",
           ("Початковий проєкт", "Готовий проєкт")),
    "sl": ("Domov", "Gradivo za učitelje", "(v angleščini)", "**Prenos:**", "## Moji zapiski",
           ("Začetni projekt", "Dokončan projekt")),
}
for _lang, (_home, _res, _english, _dl, _notes, _) in MORE.items():
    NAV[_lang] = f"*[{_home}](Home_{_lang}) | [{_res}](Teacher-Resources) {_english}*"
    DOWNLOAD[_lang] = _dl
    NOTES_HEADING[_lang] = _notes


IMG_DST = WIKI / "images" / "junior"


def copy_images():
    """docs/junior/images/** -> wiki/images/junior/** (the French shots sit
    directly in images/, the English ones in images/en/)."""
    for im in (SRC / "images").rglob("*.png"):
        dst = IMG_DST / im.relative_to(SRC / "images")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(im, dst)


_IMG_LINK = re.compile(r'\]\(images/([^)\s]+?)(?:\s+"[^"]*")?\)')


def wiki_images(text: str) -> str:
    """``![alt](images/x.png "55%")`` -> ``![alt](images/junior/x.png)``: the
    wiki has its own image folder, and a width hint is print-only."""
    return _IMG_LINK.sub(lambda m: f"](images/junior/{m.group(1)})", text)


def body(md: str, lang: str):
    """Source markdown -> wiki markdown: drop the print-only notes block and
    the H1 (re-emitted by the caller)."""
    md = wiki_images(md)
    lines = md.splitlines()
    title = lines[0].lstrip("# ").strip()
    text = "\n".join(lines[1:]).strip("\n")
    text = re.sub(r"^\[\[notes:\d+\]\]\s*$", "", text, flags=re.M)
    text = text.replace(NOTES_HEADING[lang], "").rstrip() + "\n"
    return title, text


def extra_links_for(extra_links, lang):
    """The teacher page's project downloads in ``lang`` (MORE languages reuse the English zips)."""
    extra_links = extra_links or {}
    if lang in extra_links or lang not in MORE:
        return extra_links.get(lang, [])
    return [(label, filename) for label, (_, filename) in zip(MORE[lang][5], extra_links.get("en", []))]


def page_text(src, page, kind, lang, extra_links=None, copy=False):
    """The wiki page for one source file (``copy``: also publish its PDF/ODT)."""
    suffix = "" if lang == "en" else f"_{lang}"
    title, text = body(src.read_text(encoding="utf-8"), lang)
    links = []
    for ext in ("pdf", "odt"):
        f = src.parent / f"{kind}.{lang}.{ext}"
        if f.exists():
            if copy:
                shutil.copyfile(f, DL / f"{page}{suffix}.{ext}")
            links.append(f"[{ext.upper()}](downloads/{page}{suffix}.{ext})")
    if kind == "teacher":
        for label, filename in extra_links_for(extra_links, lang):
            links.append(f"[{label}](downloads/{filename})")
    download = f"{DOWNLOAD[lang]} {' · '.join(links)}\n\n" if links else ""
    return f"# {title}\n\n{NAV[lang]}\n\n{download}---\n\n{text}"


def build_set(src_dir, pages, extra_links=None):
    """One student handout + one teacher guide, in every language."""
    for lang in ("en", "fr") + tuple(MORE):
        suffix = "" if lang == "en" else f"_{lang}"
        for kind, page in pages.items():
            src = src_dir / f"{kind}.{lang}.md"
            if lang in MORE and not src.exists():
                continue
            out = page_text(src, page, kind, lang, extra_links, copy=True)
            (WIKI / f"{page}{suffix}.md").write_text(out, encoding="utf-8", newline="\n")
            print("wrote", f"{page}{suffix}.md")


def main():
    DL.mkdir(exist_ok=True)
    copy_images()
    build_set(SRC, PAGES)
    sys.path.insert(0, str(ROOT / "tools"))
    import junior_maze_lesson
    import junior_maze2_lesson
    junior_maze_lesson.write_zips(DL)
    junior_maze2_lesson.write_zips(DL)
    for name, lesson in LESSONS.items():
        build_set(SRC / "lessons" / name, lesson["pages"], lesson["extra"])


if __name__ == "__main__":
    main()
