#!/usr/bin/env python3
"""Where the handout lessons live (docs/handouts), for the build scripts and tests.

Two kinds of lesson folder, each holding {student,worksheet,teacher}.<en|fr>.md
(+ the generated answer_key.<lang>.md and images):

* a TUTORIAL companion: docs/handouts/<NN_slug>/, paired with the in-app
  tutorial Tutorials/<NN_slug>/; its id is "<NN_slug>".
* a COURSE lesson: docs/handouts/courses/<course>/<NN_slug>/, part of a course
  built on a bundled sample (docs/MAZE_3_COURSE_PLAN.md); no in-app tutorial.
  Its id is "<course>_<NN_slug>", so wiki stems stay unique and flat. The course
  folder also holds course.json ({"sample": ..., "title": {"en", "fr"}}) and
  overview.<lang>.md.
"""
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "handouts")
COURSES = "courses"


def tutorial_dirs(src=SRC):
    """[(id, path)] for the tutorial companions, sorted."""
    return [(os.path.basename(d), d) for d in sorted(glob.glob(os.path.join(src, "[0-9][0-9]_*")))
            if os.path.isdir(d)]


def course_dirs(src=SRC):
    """[(course name, path)] for the sample-based courses, sorted."""
    return [(os.path.basename(d), d) for d in sorted(glob.glob(os.path.join(src, COURSES, "*")))
            if os.path.isfile(os.path.join(d, "course.json"))]


def course_meta(course_path):
    with open(os.path.join(course_path, "course.json"), encoding="utf-8") as fh:
        return json.load(fh)


def course_lesson_dirs(course, course_path):
    """[(id, path)] for one course's lessons, in order. A folder counts once it
    holds a handout (student.en.md): pictures can be made before the text."""
    return [(f"{course}_{os.path.basename(d)}", d)
            for d in sorted(glob.glob(os.path.join(course_path, "[0-9][0-9]_*")))
            if os.path.isfile(os.path.join(d, "student.en.md"))]


def all_lesson_dirs(src=SRC):
    """[(id, path)] for every lesson folder: tutorials first, then course lessons."""
    out = list(tutorial_dirs(src))
    for course, path in course_dirs(src):
        out.extend(course_lesson_dirs(course, path))
    return out
