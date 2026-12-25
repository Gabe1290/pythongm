# Wiki translations: catching up with English (plan, 2026-12-24)

Resume state for bringing the translated wiki pages level with English. One unit
= one commit, pushed; tick the box with the commit hash. Publishing to the live
wiki (`scripts/sync_wiki.sh push`) needs the owner's approval each time.

## How the gaps were found

Two kinds of translated page exist:

- `<Page>_<lang>.md` (e.g. `FAQ_de.md`) -- most pages.
- **A localized page name** for seven core pages (e.g. Getting-Started is
  `Demarrage_fr`, `Erste_Schritte_de`, `Iniziare_it`, ...). The names are in the
  language bar at the top of each English page. A survey that only looks for
  `<Page>_<lang>` wrongly reports these seven as English-only.

Each translation's `^##` headings and line count were compared with English.
Already done the same day: Event-Reference, Extensions and FAQ (missing sections,
`910a577d`, `cf7ed05f`, `8174267f`; published `ea7fd79`).

Rules (CLAUDE.md, the 2026-07-29 wiki notes): proper accents; IDE names as the
translated IDE shows them (`translations/pygm2_<lang>*.ts`, `config/ui_names/<lang>.py`);
technical identifiers stay English; never hand-edit generated pages
(`Full-Action-Reference*`, `Student-Handout-*`, `Worksheet-*`, `Teacher-Guide-*`,
`Answer-Key-*`, `Teacher-Resources*`, `wiki/downloads/`); `tests/test_wiki*.py` green.

## Part A -- French is the furthest behind (do first: the students are French-speaking)

- [x] A1 (`e74e98c1`; also: every Getting-Started page now lists all twelve IDE languages) `Demarrage_fr` (Getting-Started): 10 of 17 sections; lacks Creating Your First
  Project, Project Structure, Troubleshooting (3 subsections), Getting Help.
- [x] A2 (`512c8f12`) `Premier_Jeu_fr` (Creating-Your-First-Game): 13 of 21; lacks Outside Room Event,
  Display the Score, Enhancements to Try (4), Complete Project Structure.
- [x] A3 (`f21c8420`) `Editeur_Objets_fr` (Object-Editor): 14 of 26; lacks Basic Properties, Naming
  Convention, Other Events, Timing / Drawing / Sound / Variable Actions, Tips (3), Example.
- [x] A4 (`3b5d8f3d`) `Editeur_Salles_fr` (Room-Editor): 17 of 30; lacks Basic Properties, Naming
  Convention, Room Editor Interface (2), Background Layers, Views (3), Instance Properties,
  Level Design, Example.

## Part B -- the other seven languages (de, es, it, pt, ru, uk, sl)

- [x] B1 Room-Editor (done 2026-12-24, `11c22740`, `5a874a19`; de `17cfe62a`): all seven have 23 of 30. **The English page was corrected in `3b5d8f3d`**
  (it described an older editor: Ctrl-click, arrow-key nudging, a Speed field, a Delete menu...),
  so each translation must be rewritten from the new English, not just topped up. Use
  `Editeur_Salles_fr.md` as the model and each language's `.ts` labels. One commit per language
  is fine.
- [x] B2 Object-Editor (done 2026-12-24): the English page was wrong too (properties, event
  names, mouse events that never fire -- filed in TODO.md); fixed with French in `17891eba`, then
  the seven rewritten from it (`5e5c160d`, `adbf4da5`). All nine have 26 sections.
- [x] B3 Exporting-Games (done 2026-12-24): English had dropped the project `.zip` section,
  and every page described export settings that do not exist (game name, icon, gzip, full
  screen...). All nine now show the real Export Options and the real HTML5 steps; 41 sections each.
  The dead Include Assets check box was then removed (2026-12-25).
- [x] B4 Events-and-Actions (done 2026-12-24): English had three intro lines and eight action
  rows the translations lacked; added with the IDE's names. Three English rows had wrong names
  (Create Moving / Create Random / Else Action), and a few translated rows used old names; all
  match `config/ui_names` now.

## Part C -- pages that exist only in English and French

Each is one unit per page, all seven languages in one commit if it fits, else per language.

- [x] C1 Web-Editor (114 lines) (done 2026-12-25): all seven, in the web editor's own words (its catalogues, which `tests/test_wiki_web_editor_page.py` now checks in every language), linked from each Home page.
- [x] C2 FileExchange (202 lines) (done 2026-12-25): all seven; actions named as the IDE names them, events as Blockly's event block names them with the English name beside it (`tests/test_wiki_fileexchange_pages.py`). Home, Extensions and Network now link the page in their own language. Found on the way: French named five events differently from the IDE (aligned), and every Extensions page said "desktop export only" though the Kivy/Android export works too (corrected in all nine).
- [x] C3 Course-maze-3 + Course-maze-3-blockly (63 + 67 lines) (done 2026-12-25): these pages are GENERATED (`scripts/build_teacher_wiki.py`), so the translations are sources, `docs/handouts/courses/<course>/overview.<lang>.md`; the generator's new `OVERVIEW_ONLY` table builds a course page in every language that has an overview, its lesson table and banner linking the English lessons and saying so (the lessons themselves stay EN + FR). Each Home links both courses. Interface words are checked against the IDE's own tables (`tests/test_course_overview_translations.py`). Found on the way: most sample titles had no Portuguese, Polish, Japanese or Chinese translation (fixed in `ec48ef00`).
- [x] C4 Junior-Teacher-Guide (105), Junior-Student-Handout (138) (done 2026-12-25): generated pages too, so the translations are sources, `docs/junior/{student,teacher}.<lang>.md`; `scripts/build_junior_wiki.py`'s new `MORE` table builds a page for every language with a source (screenshots stay English). `tests/test_junior_page_translations.py` checks the shape against English and every quoted block and menu against the IDE's own tables in that language; it covers C5/C6 too once their sources exist. Pupils are addressed as du/ты/ти/ti, teachers as Sie/вы/ви/vi (es/it tú/tu, pt você).
- [x] C5 Junior-Maze-Lesson-Student (123), Junior-Maze-Lesson-Teacher (148) (done 2026-12-25): sources `docs/junior/lessons/maze/{student,teacher}.<lang>.md`, same generator and guard test as C4; the pages link the English starter and finished zips (the project folder stays **My Maze**).
- [x] C6 Junior-Treasure-Lesson-Student (226), Junior-Treasure-Lesson-Teacher (203) (done 2026-12-25): sources `docs/junior/lessons/maze2/{student,teacher}.<lang>.md`, same generator and guard test; the If block is quoted with its translated words (If/then/else, count of object), and the project folder stays **Treasure Maze**. On the way the French and English Treasure pages were corrected: they claimed the If block stays in English, which it no longer does.

Part C is about 1,400 English lines into seven languages: several sessions. The Junior
pages describe the Junior IDE, which has its own translated interface; check its words
in each language before writing.

## Not checked yet

The English Getting-Started, Creating-Your-First-Game and Object-Editor pages were translated
as they stand; only the Room-Editor page was checked against the code (and was wrong in many
places). The others may have stale menu paths too (e.g. *Right-click Sprites > Create Sprite*,
*Edit Sprite*): worth the same check before Part B rewrites them.

## Close

- [x] Re-run the survey (both name forms), update this file (done 2026-12-25): every wiki page now exists in all nine languages except the per-tutorial resources (`Student-Handout-*`, `Worksheet-*`, `Teacher-Guide-*`, `Answer-Key-*`, `Teacher-Resources*`), which stay English and French by design; the seven pages with localized names resolve through their language bars. No native speaker has read the new de/it/es/pt/ru/uk/sl pages, and the new-language Junior pages have no PDF/ODT downloads (they link the English ones).
- [x] Publish (`scripts/sync_wiki.sh push`, owner approved 2026-12-25): live wiki `3b7ab4e..d1dcff4`, 121 files; a fresh clone matches `wiki/` byte for byte.
