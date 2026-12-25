# In-app lessons in Japanese and Chinese (written 2026-12-24)

**Status: CLOSED 2026-12-25.** All 17 lessons exist in `Tutorials/ja/` and `Tutorials/zh/` (one commit per
lesson and language, hashes in `git log --grep "in Japanese\|in Chinese" -- Tutorials`). No native speaker has
read them; the release QA checklist asks for that.

Japanese (ja) and Chinese (zh) have a fully translated interface and Blockly workspace, but no
`Tutorials/ja/` or `Tutorials/zh/` folder, so ja / zh users see all 17 lessons in English. This plan adds
them. It is several sessions of work (79 English pages per language), so the checkboxes below are the
resume state: one lesson and language per commit, pushed at once.

## The landmine that comes first (unit 0)

`widgets/tutorial_panel.py` picks ONE folder per language (`localized_tutorials_path`): if
`Tutorials/ja/` exists, the panel lists only the lessons in `Tutorials/ja/index.json`. A partly translated
folder would therefore **hide** every lesson not yet translated, where today the English one is shown.
So before the first Japanese lesson lands, either:

- **U0 (recommended):** make the panel merge per lesson -- list the English index, and for each lesson use
  the language's folder when it has that lesson, the English folder otherwise (titles from the language's
  index when present). Guard it with a test that a language folder holding one lesson still lists all 17.
  Check `tests/test_tutorial_panel_i18n_verification.py` (it drives the real panel for every language
  folder) and the beginner-edition filter (`config/editions.filter_tutorials_for_edition`), which must
  still apply; or
- ship each language only once all 17 lessons are written (no partial folder ever committed).

U0 also lets any other language grow lesson by lesson.

## Rules (as in `docs/LESSONS_10_17_MORE_LANGS_PLAN.md`)

- Translate the current English page (`Tutorials/<lesson>/`); keep its `<head>` and shape (pages, block
  groups, block lines, pictures, headings: `tests/test_tutorial_translation_parity.py`).
- Pretend blocks use the names the ja / zh Blockly workspace shows: `editors/object_editor/blockly/
  blockly_i18n.js` (the `'ja'` / `'zh'` tables), `config/ui_names/ja.py` / `zh.py`, the extension
  translation tables (`extensions/*/translations_ja.py` etc.); drop-down values too. Menu paths from
  `translations/pygm2_ja.ts` / `pygm2_zh.ts`. Menus there keep the English mnemonic in brackets
  (`ファイル(&F)`): write the menu name as the screen shows it, without the `&`.
- Add `ja` and `zh` to `MOCK_LANGS` in `tests/test_tutorial_names_match_ide.py` with the first lesson of
  each.
- Object, sprite, room and variable names and in-game text stay as in English.
- Address the reader politely and plainly (ja: です/ます; zh: 你 is fine for students, as the UI does).
  Panel button: whatever the panel's Next button shows in that language.
- Add each lesson to `Tutorials/<lang>/index.json` in English order with a translated title and
  description (plain text, no HTML entities).
- Run the `Tutorials` tests and `tools/gen_web_data.py --check` before each commit.
- Width: CJK text is wider per character in some fonts; a quick look at lesson pages in the panel is a
  QA-checklist item, not something the tests can see.

## Units

U0 [x] per-lesson English fallback in the Tutorials panel *(done: `widgets/_tutorial_paths.merged_tutorial_index` lists the English index and takes each lesson from the language's folder when it has it; the panel AND the Tutorials dialog use it, each entry carrying its folder. A complete language lists exactly its own index as before. Guard `tests/test_tutorial_lesson_fallback.py`: one ja lesson → all 17 listed, each opens from its own folder, the beginner filter still applies. A language-only lesson not in the English index is no longer listed; none exists.)*

| Lesson | Pages | ja | zh |
|---|---|---|---|
| 01_getting_started | see `Tutorials/index.json` | [x] | [x] |
| 02_first_game | | [x] | [x] |
| 03_pong | | [x] | [x] |
| 04_breakout | | [x] | [x] |
| 05_sokoban | | [x] | [x] |
| 06_maze | | [x] | [x] |
| 07_platformer | | [x] | [x] |
| 08_lunar_lander | | [x] | [x] |
| 09_catch_the_coins | | [x] | [x] |
| 10_file_exchange_multiplayer | 5 | [x] | [x] |
| 11_raycast_first_steps | 4 | [x] | [x] |
| 12_raycast_textures | 4 | [x] | [x] |
| 13_raycast_goals_monsters | 4 | [x] | [x] |
| 14_raycast_hud_minimap | 4 | [x] | [x] |
| 15_fruit_fusion | 6 | [x] | [x] |
| 16_fruit_basket | 6 | [x] | [x] |
| 17_microbit_intro | 4 | [x] | [x] |

Closing unit [x] (done 2026-12-25, the commit that closes this plan): `TODO.md` (the "Lessons 10-17 exist in every language that has a folder" note), the
release QA checklist item for the newer languages, `tests/test_tutorial_panel_i18n_verification.py`'s
ja / zh fallback test (it asserts they fall back to English today), then close this plan.

No native speaker will have read the new text when this plan closes.

## Not in this plan

The teacher resources (`docs/handouts/`: student handout, worksheet, teacher guide, answer key) exist in
English and French only, for all 16 lessons that have them, and `scripts/build_teacher_wiki.py` builds
those two languages. Translating them is a separate decision (one lesson in more languages would be the
odd one out).
