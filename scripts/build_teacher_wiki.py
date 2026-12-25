#!/usr/bin/env python3
"""Publish the tutorial handouts/guides/worksheets as wiki pages + downloads.

Source of truth: docs/handouts/<NN_slug>/{student,teacher,worksheet}.<en|fr>.md
(plus optional images and hand-edited .odt drafts alongside), and the course
overview docs/handouts/course_overview.<lang>.md. Courses built on a sample
(docs/handouts/courses/<course>/<NN_slug>/, see scripts/handout_dirs.py) are
published the same way, with the lesson id "<course>_<NN_slug>", plus one page
per course (Course-<course>[_fr].md, from its overview.<lang>.md; also
Course-<course>_<lang>.md for each OVERVIEW_ONLY language with an overview) and a
section on the landing page. answer_key.<lang>.md is
ALSO generated (by scripts/extract_worksheet_answer_keys.py, called below) --
it is a slice of teacher.<lang>.md's own "Worksheet Answer Key" section, not
a second hand-authored source; edit the teacher guide, not this file.

Output (all under wiki/, then pushed by scripts/sync_wiki.sh):
    Student-Handout-<NN>-<slug>[_fr].md     Teacher-Guide-<NN>-<slug>[_fr].md
    Worksheet-<NN>-<slug>[_fr].md           Answer-Key-<NN>-<slug>[_fr].md
    Teacher-Resources[_fr].md (landing)     images/handouts/...
    downloads/<same stem>.pdf / .odt

The wiki pages and downloads are GENERATED -- edit the docs/handouts sources.

HAND-FINISHED HANDOUTS (docs/handouts/hand_exported.txt): the PDF of a listed
handout is exported by hand from its hand-edited .odt. This script never
regenerates it and never overwrites its copy in wiki/downloads/. To publish a
new hand export (saved next to the .odt as docs/handouts/<stem>.pdf):
    python scripts/build_teacher_wiki.py --adopt-exports

Usage:  python scripts/build_teacher_wiki.py [--no-pdf | --adopt-exports]
"""
import glob
import importlib.util
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand_exported import hand_exported_stems, is_hand_exported  # noqa: E402
from handout_dirs import all_lesson_dirs, course_dirs, course_lesson_dirs, course_meta  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "handouts")
WIKI = os.path.join(ROOT, "wiki")
KINDS = {  # kind -> (wiki prefix, label en, label fr)
    "student": ("Student-Handout", "Student handout", "Fiche élève"),
    "worksheet": ("Worksheet", "Worksheet", "Feuille d'exercices"),
    "answer_key": ("Answer-Key", "Answer key", "Corrigé"),
    "teacher": ("Teacher-Guide", "Teacher guide", "Guide de l'enseignant"),
}
LANGS = {"en": "", "fr": "_fr"}
HOME = {"en": ("Home", "Home", "Teacher-Resources", "Teacher resources"),
        "fr": ("Home_fr", "Accueil", "Teacher-Resources_fr", "Ressources pour enseignants")}
DL_LABEL = {"en": "Download:", "fr": "Télécharger :"}
# A course overview can exist in more languages than its lessons (docs/WIKI_TRANSLATION_CATCHUP_PLAN.md, C3):
# write docs/handouts/courses/<course>/overview.<lang>.md and the course page is built in that language too.
# Its lesson table and banner then link the English pages and say so.
OVERVIEW_ONLY = {
    "de": {"home": ("Home_de", "Startseite"), "res": "Lehrmaterial", "english": "(englisch)",
           "published": "Veröffentlichte Lektionen",
           "note": "Die Lektionen gibt es auf Englisch und Französisch; die Links führen zu den englischen Seiten.",
           "cols": ("Lektion", "Schülerblatt", "Arbeitsblatt", "Lösungen", "Lehrerhandbuch")},
    "it": {"home": ("Home_it", "Home"), "res": "Risorse per insegnanti", "english": "(in inglese)",
           "published": "Lezioni pubblicate",
           "note": "Le lezioni esistono in inglese e in francese; i link portano alle pagine in inglese.",
           "cols": ("Lezione", "Scheda studente", "Foglio di esercizi", "Soluzioni", "Guida per l'insegnante")},
    "es": {"home": ("Home_es", "Inicio"), "res": "Recursos para docentes", "english": "(en inglés)",
           "published": "Lecciones publicadas",
           "note": "Las lecciones existen en inglés y en francés; los enlaces llevan a las páginas en inglés.",
           "cols": ("Lección", "Ficha del alumno", "Hoja de ejercicios", "Solucionario", "Guía del profesor")},
    "pt": {"home": ("Home_pt", "Início"), "res": "Recursos para professores", "english": "(em inglês)",
           "published": "Lições publicadas",
           "note": "As lições existem em inglês e em francês; os links levam às páginas em inglês.",
           "cols": ("Lição", "Ficha do aluno", "Folha de exercícios", "Gabarito", "Guia do professor")},
    "ru": {"home": ("Home_ru", "Главная"), "res": "Материалы для учителей", "english": "(на английском)",
           "published": "Опубликованные уроки",
           "note": "Уроки есть на английском и французском; ссылки ведут на английские страницы.",
           "cols": ("Урок", "Памятка ученика", "Рабочий лист", "Ответы", "Руководство для учителя")},
    "uk": {"home": ("Home_uk", "Головна"), "res": "Матеріали для вчителів", "english": "(англійською)",
           "published": "Опубліковані уроки",
           "note": "Уроки є англійською та французькою; посилання ведуть на англійські сторінки.",
           "cols": ("Урок", "Пам’ятка учня", "Робочий аркуш", "Відповіді", "Посібник для вчителя")},
    "sl": {"home": ("Home_sl", "Domov"), "res": "Gradivo za učitelje", "english": "(v angleščini)",
           "published": "Objavljene lekcije",
           "note": "Lekcije so v angleščini in francoščini; povezave vodijo na angleške strani.",
           "cols": ("Lekcija", "Učni list", "Delovni list", "Rešitve", "Priročnik za učitelja")},
}
SOLUTIONS_LABEL = {"en": "Reference projects (ZIP)", "fr": "Projets de référence (ZIP)"}
ANSWER_KEY_POINTER = {"en": "For teachers:", "fr": "Pour les enseignant·e·s :"}
NOTES = {"en": "My notes", "fr": "Mes notes"}
CALLOUT = {"en": {"TIP": "Tip", "INFO": "Info", "DONE": "Done"},
           "fr": {"TIP": "Astuce", "INFO": "Info", "DONE": "Réussi"}}


def stem(kind, nn_slug, lang):
    return f"{KINDS[kind][0]}-{nn_slug.replace('_', '-')}{LANGS[lang]}"


def course_stem(course, lang):
    return f"Course-{course.replace('_', '-')}{LANGS.get(lang, f'_{lang}')}"


def course_langs(path):
    """en and fr, plus every OVERVIEW_ONLY language this course has an overview in."""
    return list(LANGS) + [lang for lang in OVERVIEW_ONLY
                          if os.path.exists(os.path.join(path, f"overview.{lang}.md"))]


def convert(md, lang, img_dir_rel):
    """Custom handout markup -> GitHub-flavoured Markdown."""
    out, lines, i = [], md.splitlines(), 0

    def gap():
        if out and out[-1].strip():
            out.append("")

    while i < len(lines):
        ln = lines[i]
        m = re.match(r"^> (TIP|INFO|DONE)\s*:\s*(.*)$", ln)
        if m:
            gap()
            out.append(f"> **{CALLOUT[lang][m.group(1)]}:** {m.group(2)}")
        elif re.match(r"^\[\[notes:(\d+)\]\]$", ln):
            n = int(re.match(r"^\[\[notes:(\d+)\]\]$", ln).group(1))
            out.extend(["<br>", ""] * min(n, 6))
        elif re.match(r"^!\[.*\]\(.+\)$", ln):
            # the print-only width hint ("50%") means nothing on the wiki -- drop it
            ln = re.sub(r'\s+"\d{1,3}%"(?=\)$)', "", ln)
            out.append(re.sub(r"\]\((?!http)([^)]+)\)", lambda mm: f"]({img_dir_rel}/{mm.group(1)})", ln))
        elif ln.startswith("|"):
            gap()
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i])
                i += 1
            i -= 1
            if len(block) > 1 and not re.match(r"^\|[\s\-:|]+\|?$", block[1]):
                cols = block[0].count("|") - 1
                block.insert(1, "|" + "---|" * cols)
            out.extend(block)
            out.append("")
        else:
            out.append(ln)
        i += 1
    return "\n".join(out) + "\n"


def _refresh_answer_keys():
    """Regenerate docs/handouts/*/answer_key.<lang>.md from each teacher guide's
    own "Worksheet Answer Key" section (single source of truth stays the
    teacher guide -- see scripts/extract_worksheet_answer_keys.py)."""
    spec = importlib.util.spec_from_file_location(
        "extract_worksheet_answer_keys", os.path.join(ROOT, "scripts", "extract_worksheet_answer_keys.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["extract_worksheet_answer_keys"] = mod
    spec.loader.exec_module(mod)
    mod.build()


def _build_solutions():
    """Checkpoint project zips (tools/tutorial_reference_projects.py) -> wiki/downloads/solutions/."""
    spec = importlib.util.spec_from_file_location(
        "tutorial_reference_projects", os.path.join(ROOT, "tools", "tutorial_reference_projects.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["tutorial_reference_projects"] = mod
    spec.loader.exec_module(mod)
    mod.build_checkpoint_zips(os.path.join(WIKI, "downloads", "solutions"))
    for course, path in course_dirs(SRC):         # a course's reference projects: course.json "solutions_tool"
        tool = course_meta(path).get("solutions_tool")
        if tool:
            spec = importlib.util.spec_from_file_location(f"{course}_solutions", os.path.join(ROOT, tool))
            cmod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cmod)
            cmod.build_zip(os.path.join(WIKI, "downloads", "solutions"))


def title_of(md):
    for ln in md.splitlines():
        if ln.startswith("# "):
            return ln[2:].strip()
    return "Untitled"


def _run_generators(src, make_pdf):
    """Generate the derived .pdf/.odt next to a source .md -- except a
    hand-finished handout's PDF (never regenerated) and any existing .odt
    (it may hold a human's hand edits)."""
    if make_pdf and not is_hand_exported(src):
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "generate_tutorial_handouts_pdf.py"), src],
                       check=True, stdout=subprocess.DEVNULL)
    odt = src[:-2] + "odt"
    if make_pdf and not os.path.exists(odt) and shutil.which("soffice"):
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "generate_tutorial_handouts_odt.py"), src],
                       check=True, stdout=subprocess.DEVNULL)


def _publish_downloads(src, name, downloads_dir):
    """Copy the derived files into wiki/downloads and return their wiki links.
    A hand-finished handout's PDF is NOT copied (that would overwrite the real
    export with whatever sits next to the .md); the committed download is kept."""
    hand = is_hand_exported(src)
    links = []
    for ext in ("pdf", "odt"):
        f = src[:-2] + ext
        dst = os.path.join(downloads_dir, f"{name}.{ext}")
        if hand and ext == "pdf":
            if not os.path.exists(dst):
                raise SystemExit(f"hand-finished PDF missing: {os.path.relpath(dst, ROOT)} -- "
                                 f"export it from the .odt, then run --adopt-exports")
            links.append(f"[PDF](downloads/{name}.pdf)")
        elif os.path.exists(f):
            shutil.copy(f, dst)
            links.append(f"[{ext.upper()}](downloads/{name}.{ext})")
    return links


def adopt_exports(handouts_dir=SRC, downloads_dir=None, stems=None):
    """Deliberately publish hand-exported PDFs: docs/handouts/<stem>.pdf ->
    wiki/downloads/<wiki stem>.pdf, for the stems in hand_exported.txt."""
    downloads_dir = downloads_dir or os.path.join(WIKI, "downloads")
    os.makedirs(downloads_dir, exist_ok=True)
    adopted = []
    for st in sorted(hand_exported_stems() if stems is None else stems):
        nn_slug, base = st.split("/")
        kind, lang = base.split(".")
        pdf = os.path.join(handouts_dir, nn_slug, base + ".pdf")
        if not os.path.exists(pdf):
            print(f"  no export for {st} (expected {os.path.relpath(pdf, handouts_dir)}) -- skipped")
            continue
        with open(pdf, "rb") as fh:
            if fh.read(5) != b"%PDF-":
                raise SystemExit(f"{pdf} is not a PDF")
        dst = os.path.join(downloads_dir, f"{stem(kind, nn_slug, lang)}.pdf")
        shutil.copy(pdf, dst)
        print(f"  adopted {st}.pdf -> {os.path.relpath(dst, ROOT)}")
        adopted.append(st)
    return adopted


def build(make_pdf=True):
    os.makedirs(os.path.join(WIKI, "downloads"), exist_ok=True)
    catalogue = {}  # nn_slug -> {lang: {kind: (stem, title)}}
    _refresh_answer_keys()
    _build_solutions()
    for nn_slug, d in all_lesson_dirs(SRC):
        for src in sorted(glob.glob(os.path.join(d, "*.md"))):
            kind, lang, _ = os.path.basename(src).split(".")
            if kind not in KINDS or lang not in LANGS:
                continue
            md = open(src, encoding="utf-8").read()
            name = stem(kind, nn_slug, lang)
            home, home_l, res, res_l = HOME[lang]
            _run_generators(src, make_pdf)
            downloads = _publish_downloads(src, name, os.path.join(WIKI, "downloads"))
            zip_rel = f"downloads/solutions/{nn_slug}_checkpoints.zip"
            course_zip = _course_meta_of(d).get("solutions")
            if course_zip:                       # a course shares one zip across its lessons
                zip_rel = f"downloads/solutions/{course_zip}"
            if kind == "teacher" and os.path.exists(os.path.join(WIKI, zip_rel)):
                downloads.append(f"[{SOLUTIONS_LABEL[lang]}]({zip_rel})")
            ak_link = ""
            if kind == "worksheet":
                # answer_key sorts before worksheet, so it is already catalogued
                ak = catalogue.get(nn_slug, {}).get(lang, {}).get("answer_key")
                if ak:
                    ak_label = KINDS["answer_key"][1 if lang == "en" else 2]
                    ak_link = f"\n**{ANSWER_KEY_POINTER[lang]}** [{ak_label}]({ak[0]})\n"
            imgs = glob.glob(os.path.join(d, "*.png"))
            if imgs:
                dst = os.path.join(WIKI, "images", "handouts", nn_slug)
                os.makedirs(dst, exist_ok=True)
                for im in imgs:
                    shutil.copy(im, dst)
            body = convert(md, lang, f"images/handouts/{nn_slug}")
            first, rest = body.split("\n", 1)
            banner = f"*[{home_l}]({home}) | [{res_l}]({res})*"
            dl = f"\n**{DL_LABEL[lang]}** " + " · ".join(downloads) + "\n" if downloads else ""
            open(os.path.join(WIKI, name + ".md"), "w", encoding="utf-8", newline="\n").write(
                f"{first}\n\n{banner}\n{dl}{ak_link}\n---\n{rest}")
            catalogue.setdefault(nn_slug, {}).setdefault(lang, {})[kind] = (name, title_of(md))
    for course, path in course_dirs(SRC):
        for lang in course_langs(path):
            write_course_page(lang, course, path, catalogue)
    for lang in LANGS:
        write_landing(lang, catalogue)
    return catalogue


def _lesson_rows(lang, ids, catalogue, label_of):
    if lang in OVERVIEW_ONLY:            # this language has no lessons: list the English ones in its words
        hdr, cell_labels, lang = list(OVERVIEW_ONLY[lang]["cols"]), OVERVIEW_ONLY[lang]["cols"][1:], "en"
    else:
        hdr = ["Lesson" if label_of else "Tutorial", "Student handout", "Worksheet", "Answer key", "Teacher guide"] \
            if lang == "en" else \
            ["Leçon" if label_of else "Tutoriel", "Fiche élève", "Feuille d'exercices", "Corrigé", "Guide de l'enseignant"]
        cell_labels = [KINDS[k][1 if lang == "en" else 2] for k in ("student", "worksheet", "answer_key", "teacher")]
    rows = [f"| {' | '.join(hdr)} |", "|---|---|---|---|---|"]
    for nn_slug in ids:
        kinds = catalogue.get(nn_slug, {}).get(lang, {})
        if not kinds:
            continue
        cells = [f"[{label}]({kinds[k][0]})" if k in kinds else "—"
                 for k, label in zip(("student", "worksheet", "answer_key", "teacher"), cell_labels)]
        label = label_of(nn_slug, kinds) if label_of else nn_slug.replace('_', ' ', 1).replace('_', ' ')
        rows.append(f"| {label} | " + " | ".join(cells) + " |")
    return rows


def _course_lesson_label(nn_slug, kinds):
    """A course lesson row is labelled with its student handout's title."""
    return kinds.get("student", (None, ""))[1] or nn_slug


def write_course_page(lang, course, path, catalogue):
    """wiki/Course-<course>[_fr].md: the course overview + its lesson table."""
    for im in glob.glob(os.path.join(path, "*.png")):
        dst = os.path.join(WIKI, "images", "handouts", course)
        os.makedirs(dst, exist_ok=True)
        shutil.copy(im, dst)
    open(os.path.join(WIKI, course_stem(course, lang) + ".md"), "w", encoding="utf-8", newline="\n").write(
        course_page_text(lang, course, path, catalogue))


def _course_meta_of(lesson_dir):
    """course.json of the course a lesson folder belongs to ({} for a tutorial)."""
    parent = os.path.dirname(os.path.normpath(lesson_dir))
    return course_meta(parent) if os.path.exists(os.path.join(parent, "course.json")) else {}


def course_page_text(lang, course, path, catalogue):
    ov = os.path.join(path, f"overview.{lang}.md")
    meta = course_meta(path)
    head = open(ov, encoding="utf-8").read() if os.path.exists(ov) else \
        f"# {meta.get('title', {}).get(lang, course)}\n"
    body = convert(head, lang, f"images/handouts/{course}")
    title, _, rest = body.partition("\n")
    ids = [lid for lid, _ in course_lesson_dirs(course, path)]
    rows = _lesson_rows(lang, ids, catalogue, _course_lesson_label)
    if lang in OVERVIEW_ONLY:
        words = OVERVIEW_ONLY[lang]
        (home, home_l), res = words["home"], HOME["en"][2]
        banner = f"*[{home_l}]({home}) | [{words['res']}]({res}) {words['english']}*"
        published = f"{words['published']}\n\n{words['note']}"
    else:
        home, home_l, res, res_l = HOME[lang]
        banner = f"*[{home_l}]({home}) | [{res_l}]({res})*"
        published = "Published lessons" if lang == "en" else "Leçons publiées"
    text = f"{title}\n\n{banner}\n\n---\n{rest}"
    if len(rows) > 2:
        text += f"\n## {published}\n\n" + "\n".join(rows) + "\n"
    return text


def write_landing(lang, catalogue):
    ov = os.path.join(SRC, f"course_overview.{lang}.md")
    head = open(ov, encoding="utf-8").read() if os.path.exists(ov) else f"# {HOME[lang][3]}\n"
    course_ids = {lid for course, path in course_dirs(SRC) for lid, _ in course_lesson_dirs(course, path)}
    rows = _lesson_rows(lang, [i for i in sorted(catalogue) if i not in course_ids], catalogue, None)
    title, _, rest = head.partition("\n")
    home, home_l = HOME[lang][0], HOME[lang][1]
    text = f"{title}\n\n*[{home_l}]({home})*\n\n---\n{rest}\n\n## " + \
           ("All resources" if lang == "en" else "Toutes les ressources") + "\n\n" + "\n".join(rows) + "\n"
    for course, path in course_dirs(SRC):
        meta = course_meta(path)
        name = meta.get("title", {}).get(lang, course)
        intro = ("A course built on the sample" if lang == "en" else "Un cours construit sur l'exemple")
        colon = ":" if lang == "en" else "\u00a0:"   # French puts a (no-break) space before a colon
        text += f"\n## {name}\n\n{intro} `{meta.get('sample', '')}`{colon} [{name}]({course_stem(course, lang)})\n"
        ids = [lid for lid, _ in course_lesson_dirs(course, path)]
        crow = _lesson_rows(lang, ids, catalogue, _course_lesson_label)
        if len(crow) > 2:
            text += "\n" + "\n".join(crow) + "\n"
    open(os.path.join(WIKI, HOME[lang][2] + ".md"), "w", encoding="utf-8", newline="\n").write(text)


if __name__ == "__main__":
    if "--adopt-exports" in sys.argv:
        adopt_exports()
        raise SystemExit(0)
    cat = build(make_pdf="--no-pdf" not in sys.argv)
    print(f"built {sum(len(k) for v in cat.values() for k in v.values())} pages for {len(cat)} tutorial(s)")
