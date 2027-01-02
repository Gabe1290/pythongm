# Web versions of lessons 1–4 (EN + FR)

Written 2026-12-15. Resume state: the checkboxes below. Parent plan: `docs/WEB_IDE_LITE_PLAN.md`
("Open candidates").

## Why

The web editor's Lessons panel shows the desktop lessons (`Tutorials/`, copied by
`tools/gen_web_data.py`). They describe the desktop app: File menu, right-click in the asset tree,
F5, the Sprite Editor, *Import Image...* from a folder. The panel opens with a note that maps those
terms, but a student still has to translate every step. Checked in the running editor (2026-12-15),
the differences are bigger than the note admits:

- **Toolbox drawers.** The web blocks are grouped like Scratch: Events, Motion, Looks, Sound,
  Control, Sensing, Operators, Variables, My Blocks (FR: Événements, Mouvement, Apparence, Son,
  Contrôle, Détection, Opérateurs, Variables, Mes Blocs). The desktop lessons name other places
  (*Movement*, *Instance*, *Score/Lives/Health*, *Output*, *Game*). *Destroy other instance* is in
  **Sensing**; *Add to score*, *Draw score*, *Draw lives*, *Show High-Score Table* in **Variables**;
  *End Game*, *Set Alarm*, *Set Variable* in **Control**; *Show message*, *Draw text*, *Set Draw
  Color*, *Draw Variable* in **Looks**.
- **No drawing.** Pictures come from *Add this lesson's pictures* or *Import pictures or sounds*.
- **Making things.** *New* beside **Objects** / **Rooms**; *Edit*, *Rename*, *Delete* on each row.
  An object's Sprite / Visible / Solid / Persistent are above its blocks.
- **Rooms.** A new project's `room0` is 1024 × 768; Width / Height / Grid / Snap / Background
  (a colour) are above the room. Click or drag to place, *Erase* or the right button to remove.
  One Grid value (no separate 32 × 16).
- **Test and keep.** *▶ Play* / *■ Stop* (not F5, not a window); *Save as .zip*; *Export game
  (.html)*; autosave in the browser.
- **No Parent.** The web object editor cannot set an object's parent, which Breakout needs.

## Decisions

- **D1 Where the text lives.** `web/lessons/<lang>/index.json` + `web/lessons/<lang>/<folder>/<page>.html`,
  for `en` and `fr`. Not under `Tutorials/` (the desktop scans that folder for lessons and
  languages). `gen_web_data.py` uses a web page where one exists and the desktop page otherwise, so
  de/es/it/pl/pt/ru/sl/uk keep today's behaviour (desktop text + the note). The Pages workflow drops
  `web/lessons/` from the site (it only needs `data/tutorials/`).
- **D2 Same lessons, same games.** Same titles, page count, object names, numbers and steps, so the
  finished projects equal `tools/tutorial_reference_projects.py` and the teacher resources
  (`docs/handouts/`) still describe the same game. Only *how* a step is done changes. Where the
  desktop lesson is wrong for both apps (a 640-wide room in a 1024-wide default), the web lesson says
  to set the size.
- **D3 Looks.** The desktop pages' own HTML/CSS (step boxes, block mock-ups), so the panel looks
  the same. No screenshots in the first pass (they could not be checked for freshness in CI).
- **D4 The note.** `index.json` marks a lesson `"web": true`; the panel hides the
  "written for the desktop app" note for those.
- **D5 Checked words.** Interface words are marked `<span class="ui">…</span>` and toolbox drawers
  `<span class="cat">…</span>`; a test checks each against the editor's catalogue
  (`web/src/i18n/<lang>.js`) and the drawer names, so a renamed button fails the build.
- **D6 Parent.** Breakout gets a real **Parent** setting in the web editor (L4) rather than a
  rewritten lesson: parents are the lesson's teaching point.

## Units (one commit each, pushed)

**Resumed 2026-12-16** (WEB_DESKTOP_LOOK_PLAN U7 rewrote lessons 1–2 for the new layout and gave the toolbar the desktop's names, *Test Game*, *Save Project*…; L3 onwards uses them). **Paused after L2 (2026-12-15):** the web editor is getting a desktop-like layout first
(`docs/WEB_DESKTOP_LOOK_PLAN.md`), so that lessons 3-4 are written once, for the final look. That plan's
U7 rewrites lessons 1-2 for the new layout; L3 resumes after it.


- [x] **L1** Infrastructure + lesson 1 (EN + FR): source folder, generator, `"web"` flag, panel
  note hidden, Pages workflow excludes sources, `tests/test_web_lessons.py` (structure, EN/FR page
  parity, D5 words, French accents, freshness), lesson 1's four pages.
  Done 2026-12-15. Also fixed: `test_lesson_one_from_an_empty_project` failed on any machine whose browser
  language is not English (it waited for the English "already"); it now opens `?lang=en`. Note for later
  units: Playwright's Chromium takes the system language, so a browser test that reads messages must set
  `?lang=`; several older web browser tests still call `page.goto(site)` bare.
- [x] **L2** Lesson 2 *Catch the Star* (EN + FR), followed through in Chromium.
  Done 2026-12-15. The web lesson adds two steps the desktop one lacks: set `room_game` to 640 x 480
  (a new web room is 1024 x 768) and put both sprites' origin at *Top left* (the lesson's pictures are
  imported with a centred origin; the reference project and Phase 4's 608 = 640 - 32 assume top-left).
  The room is `room0` renamed, as in lesson 1 (the desktop lesson makes a second room and leaves the
  empty `room0` first). New guards: block mock-ups carry `data-block` + a drawer colour class, checked
  against `web/lessons/toolbox.json` (read from the running editor by `tools/dump_web_toolbox.py`;
  a browser test keeps it current); `tests/test_web_lesson_follow.py` does the lesson in Chromium and
  compares the saved project with `build_t02` (same objects, settings, events, actions, values; the
  blocks' nested alarm and `value` parameter name are treated as the engines treat them), then plays it.
  **It found a real bug, fixed in `3e4b9684`:** block-built alarms never fired in HTML5 / Kivy.
- [x] **L3** Lesson 3 *Pong* (EN + FR), followed through in Chromium.
  Done 2026-12-16. Same steps as the reference (`build_t03`): all four pictures (incl. `spr_goal`) come in
  Phase 1 and get a *Top left* origin; `room0` is renamed `room_pong` and set to 640 x 480; walls and goals are
  *dragged* along the edges. The ball's *Move* block: untick the ticked right arrow, type 45 in *or angle*.
  French score labels are « Joueur 1 : » as in the desktop lesson and the handout (the follow test is English).
  **Found on the way:** (1) a quick drag in the room editor skipped grid squares between two pointer events,
  leaving holes in a row of walls -- `room_editor.js` now paints every square along the stroke
  (`test_a_quick_stroke_leaves_no_holes`); (2) with the lesson panel open on a 1500 px screen only ~450 px of
  a 640 px room is visible (the rest is under the Properties pane), so the lesson says to scroll the room
  sideways, and `test_lesson_3_pong` scrolls and drags each edge in two parts as a student would. The
  comparison now treats `"Player 1:"` and `Player 1:` as the same text, and ignores the arrow grid when an
  angle is typed (every engine lets the angle win).
- [x] **L4** Parent setting in the web object editor (drop-down beside Sprite; no cycles; desktop
  loads it; parent collisions work in Play) + tests.
  Done 2026-12-16. *Parent* drop-down after *Sprite* above the blocks (`propParent`, the desktop's word in all ten
  languages; *(none)* removes the key). `web/src/object_parent.js` `parentChoices` offers every object except
  itself and its descendants (a loop already in a file cannot hang it). The HTML5 engine already walked the
  parent chain for collisions, so nothing changed there. Tests: `tests/test_web_object_parent.py` (choices,
  Properties pane, saved file loaded by the desktop, a ball scoring on a child of the collision's object in
  Play; two mutations caught) and `web/test/object_parent.test.js` (Node, publish workflow only).
- [x] **L5** Lesson 4 *Breakout* (EN + FR), followed through in Chromium (incl. the high-score
  table and End Game in Play).
  Done 2026-12-16. Same seven pages and steps as the desktop lesson and `build_t04`; the eight pictures come in
  Phase 1 (page 2 now just lists them) and keep their centred origin, as on the desktop (nothing in Breakout
  depends on it; `_same_game(..., origins=False)`). Bricks: Grid 16, then a dragged row. Parents through L4's
  drop-down. `test_lesson_4_breakout` follows it, plays to the last life and checks the three dialogs
  ("Game Over!", "High Score: 40", "Game Over") and that the game stops.
  **Found on the way:** (1) Test Game's iframe had no `allow-modals`, so the browser silently dropped every
  game dialog -- Show message, the high-score table and End Game's message never appeared and the game just
  froze (fixed in its own commit; this was live on the site); (2) the web room editor painted a 32 px brick in
  every 16 px square of a stroke, so a row overlapped itself; it now skips a square whose corner an instance
  already covers, as the desktop does (`test_a_finer_grid_paints_no_overlapping_instances`).
- [x] **L6** Wrap-up: parent plan, `PROJECT_STATUS.md`, CLAUDE.md note, wiki `Web-Editor` page
  mentions the web lessons. Publishing (Pages workflow, wiki push) only with the owner's go-ahead.
  Done 2026-12-16. The wiki page (EN + FR) now says the lessons are written for the web editor in English and
  French (desktop text + note elsewhere) and names the *Parent* setting; its guard test quotes `propParent` and
  `addPictures` from the catalogues. **Plan closed. Published 2026-12-16** with the owner's go-ahead (Pages run 49920592155, live wiki `02bf32f`).

## Follow-up: German (2026-12-28)

`web/lessons/de/` holds all four lessons in German, translated from the English pages (same pages and steps;
each page's `<head>` is the English one). Words are the German editor's own: buttons from `web/src/i18n/de.js`,
drawer and block names from the German block editor (`web/lessons/toolbox.json` now records `de` too,
`tools/dump_web_toolbox.py`). `tests/test_web_lessons.py` runs every check on German as well, plus
`test_german_keeps_its_umlauts`; the wiki `Web-Editor` page (nine languages) says English, French and German.
No native speaker has read it.

## Not in scope

Other languages (they keep the desktop text + note); lessons 15/16; screenshots; changing the
desktop lessons (their wrong drawer names stay in `TODO.md`).

## Follow-up: Spanish (2026-12-30)

`web/lessons/es/` holds all four lessons in Spanish, made the same way as German: buttons from
`web/src/i18n/es.js`, drawers and blocks from the Spanish block editor (`toolbox.json` records `es`), lesson
titles the desktop's Spanish ones. `tests/test_web_lessons.py` runs every check on Spanish as well, plus
`test_spanish_keeps_its_accents`. The End Game box is quoted as "Game Over": the HTML5 engine has no Spanish
game strings, so that is what a Spanish game shows. No native speaker has read it.

## Follow-up: Italian (2027-01-02)

`web/lessons/it/` holds all four lessons in Italian, made the same way: buttons from `web/src/i18n/it.js`,
drawers and blocks from the Italian block editor (`toolbox.json` records `it`), lesson titles the desktop's
Italian ones. `tests/test_web_lessons.py` runs every check on Italian as well, plus
`test_italian_keeps_its_accents` (accents required per lesson, not per page: the short sprite-list page has no
accented word). The End Game box is quoted as "Game Over", as in Spanish. No native speaker has read it.

## Follow-up: Polish (2027-01-02)

`web/lessons/pl/` holds all four lessons in Polish, made the same way (`toolbox.json` records `pl`; lesson
titles are the desktop's Polish ones). `tests/test_web_lessons.py` runs every check on Polish as well, plus
`test_polish_keeps_its_diacritics` (no word with its diacritics dropped, and Polish letters on every page).
Pages address the student with the informal "ty" and avoid gendered past-tense forms. The editor's own words
are used even where they are unusual (rooms are "Sale" in the tree, "poziom" in the blocks). No native
speaker has read it.

## Follow-up: Portuguese (2027-01-02)

`web/lessons/pt/` holds all four lessons in Portuguese, made the same way (`toolbox.json` records `pt`;
lesson titles are the desktop's Portuguese ones). Brazilian Portuguese with "você", because the editor's own
Portuguese is Brazilian (Salvar, Excluir, Grade). `tests/test_web_lessons.py` runs every check on
Portuguese as well, plus `test_portuguese_keeps_its_accents`. No native speaker has read it.

## Follow-up: Russian (2027-01-02)

`web/lessons/ru/` holds all four lessons in Russian, made the same way (`toolbox.json` records `ru`; lesson
titles are the desktop's Russian ones). The formal "вы", as in the desktop lesson titles ("Ваша первая
игра"); its past tense is not gendered. Button words stay in the nominative (the checks need the editor's exact
text), so sentences are built around them ("инструментом «Карандаш»", "рядом с группой «Объекты»").
`tests/test_web_lessons.py` runs every check on Russian as well, plus `test_russian_is_written_in_russian` (no
prose word in Latin letters outside code and the names that stay English). No native speaker has read it.

## Follow-up: Slovenian (2027-01-02)

Lessons 1–4 are written for the web editor in Slovenian too (`web/lessons/sl/`, index titles are the desktop's
Slovenian ones). The formal "vi" ("kliknite"), and passive or present forms where a past tense would be gendered
("je že dodan"). Button words stay in the nominative, so sentences are built around them ("ob skupini
<strong>Objekti</strong>", "izberite barvo (Barva)"). `tests/test_web_lessons.py` runs every check on Slovenian as
well, plus `test_slovenian_keeps_its_letters` (no common word typed without its č, š, ž). No native speaker has
read it.

## Follow-up: Ukrainian (2027-01-02)

Lessons 1–4 are written for the web editor in Ukrainian too (`web/lessons/uk/`, index titles are the desktop's
Ukrainian ones), so all ten interface languages have them. Formal "ви"; button words in the nominative, with the
sentence built around them ("біля групи <strong>Об'єкти</strong>", "виберіть колір (Колір)"); drawers are
"шухляди", as on the wiki. `tests/test_web_lessons.py` runs every check on Ukrainian as well, plus
`test_ukrainian_is_written_in_ukrainian` (no prose word in Latin letters, none of ы/э/ъ/ё, which would mean
Russian text was left in). No native speaker has read it.
