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

- [ ] A1 `Demarrage_fr` (Getting-Started): 10 of 17 sections; lacks Creating Your First
  Project, Project Structure, Troubleshooting (3 subsections), Getting Help.
- [ ] A2 `Premier_Jeu_fr` (Creating-Your-First-Game): 13 of 21; lacks Outside Room Event,
  Display the Score, Enhancements to Try (4), Complete Project Structure.
- [ ] A3 `Editeur_Objets_fr` (Object-Editor): 14 of 26; lacks Basic Properties, Naming
  Convention, Other Events, Timing / Drawing / Sound / Variable Actions, Tips (3), Example.
- [ ] A4 `Editeur_Salles_fr` (Room-Editor): 17 of 30; lacks Basic Properties, Naming
  Convention, Room Editor Interface (2), Background Layers, Views (3), Instance Properties,
  Level Design, Example.

## Part B -- the other seven languages (de, es, it, pt, ru, uk, sl)

- [ ] B1 Room-Editor: all seven have 23 of 30; lack Basic Properties, Room Editor Interface
  (Toolbar, Panels), Instance Properties, Level Design, Example: Platform Level Layout.
- [ ] B2 Object-Editor: de 24, the others 25 of 26 (check which).
- [ ] B3 Exporting-Games: every translation has 44 sections, English 43 -- find the extra
  one (a section English dropped?) and decide.
- [ ] B4 Events-and-Actions: same sections, 251 vs 265 lines -- find what English added.

## Part C -- pages that exist only in English and French

Each is one unit per page, all seven languages in one commit if it fits, else per language.

- [ ] C1 Web-Editor (114 lines)
- [ ] C2 FileExchange (202 lines)
- [ ] C3 Course-maze-3 + Course-maze-3-blockly (63 + 67 lines)
- [ ] C4 Junior-Teacher-Guide (105), Junior-Student-Handout (138)
- [ ] C5 Junior-Maze-Lesson-Student (123), Junior-Maze-Lesson-Teacher (148)
- [ ] C6 Junior-Treasure-Lesson-Student (226), Junior-Treasure-Lesson-Teacher (203)

Part C is about 1,400 English lines into seven languages: several sessions. The Junior
pages describe the Junior IDE, which has its own translated interface; check its words
in each language before writing.

## Close

- [ ] Re-run the survey (both name forms), update this file, ask the owner to publish.
