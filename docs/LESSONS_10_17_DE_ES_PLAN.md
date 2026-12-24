# In-app lessons 10–17 in German and Spanish (2026-12-24)

Lessons 10–17 exist only in English and French (Polish has 10–14), so German and Spanish users see the
English pages. This plan translates them from the **current English** lesson, one lesson and language per
commit, so a stop part-way loses nothing. The checkboxes are the resume state.

## Rules

- Translate the current English page (`Tutorials/<lesson>/`), not the French. Keep the English page's
  `<head>` (styles) and its structure: same pages, block groups, block lines, pictures and headings
  (`tests/test_tutorial_translation_parity.py` checks all lessons 01–09; the build script checks 10–17).
- Pretend blocks use the names the German / Spanish Blockly workspace shows
  (`editors/object_editor/blockly/blockly_i18n.js`, `config/ui_names/<lang>.py`, extension translation
  tables); `tests/test_tutorial_names_match_ide.py` fails on English block names left in a page.
- Menu paths use the IDE's own translations (`translations/pygm2_<lang>*.ts`).
- Object, sprite, room and variable names (`obj_player`, `held_level`…) stay as in the English lesson: the
  sample projects and reference checkpoints use them.
- German keeps its umlauts and ß, Spanish its accents and ¿ ¡ (guard tests check both). German addresses
  the reader with *Sie*, Spanish with *tú*, as lessons 01–09 do.
- Each lesson's entry is added to `Tutorials/<lang>/index.json` in the English order, with a translated
  title and description.
- After any lesson change run the `Tutorials` tests and `tools/gen_web_data.py --check` (lessons 10–17
  are not web lessons, so the web data should not change).

## Units

| Lesson | Pages | de | es |
|---|---|---|---|
| 10_file_exchange_multiplayer | 5 | [x] | [x] |
| 11_raycast_first_steps | 4 | [x] | [x] |
| 12_raycast_textures | 4 | [x] | [x] |
| 13_raycast_goals_monsters | 4 | [x] | [x] |
| 14_raycast_hud_minimap | 4 | [x] | [x] |
| 15_fruit_fusion | 6 | [x] | [x] |
| 16_fruit_basket | 6 | [x] | [x] |
| 17_microbit_intro | 4 | [x] | [x] |

Closing unit [x] (2026-12-24): extend `tests/test_tutorial_translation_parity.py` to lessons 10–17 for de and es, update
`TODO.md` ("Lessons 10-17 exist only in English and French") and the release QA checklist item that asks a
person to read the translated lessons. Done: the parity test now checks every lesson in every language
that has it (de, es and fr 10-17, pl 10-14 all matched the English already), mutation-checked by dropping
a block line from German lesson 15 and a page from the Spanish lesson 17 list.

**Plan closed 2026-12-24.** No native speaker has read the new text.
