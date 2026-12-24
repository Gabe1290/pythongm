# Lessons 10–17 in Italian, Portuguese, Ukrainian, Russian, Slovenian (and Polish 15–17)

Follow-on to `docs/LESSONS_10_17_DE_ES_PLAN.md` (German and Spanish, closed 2026-12-24); the same rules
apply. Lessons 10–17 exist in English, French, German and Spanish, and Polish has 10–14; it / pt / uk / ru
/ sl users see the English pages. One lesson and language per commit, pushed at once; the checkboxes are
the resume state.

## Rules (as in the de/es plan)

- Translate the current English page (`Tutorials/<lesson>/`); keep its `<head>` and shape (pages, block
  groups, block lines, pictures, headings: `tests/test_tutorial_translation_parity.py`).
- Pretend blocks use the names that language's Blockly workspace shows (`blockly_i18n.js`,
  `config/ui_names/<lang>.py`, extension translation tables); drop-down values too
  (`test_pretend_blocks_do_not_keep_english_choices`). Menu paths from `translations/pygm2_<lang>*.ts`.
- Object, sprite, room and variable names and in-game text stay as in English.
- Address the reader as lessons 01–09 of that language do. Keep each language's own quotation marks and
  the panel button names lessons 01–09 use ("Next").
- Add each lesson to `Tutorials/<lang>/index.json` in English order with a translated title and description.
- Run the `Tutorials` tests and `tools/gen_web_data.py --check` before each commit.

## Units

| Lesson | Pages | it | pt | uk | ru | sl | pl |
|---|---|---|---|---|---|---|---|
| 10_file_exchange_multiplayer | 5 | [x] | [x] | [x] | [x] | [x] | — |
| 11_raycast_first_steps | 4 | [x] | [x] | [x] | [x] | [x] | — |
| 12_raycast_textures | 4 | [x] | [x] | [x] | [x] | [x] | — |
| 13_raycast_goals_monsters | 4 | [x] | [x] | [x] | [x] | [x] | — |
| 14_raycast_hud_minimap | 4 | [x] | [x] | [x] | [x] | [x] | — |
| 15_fruit_fusion | 6 | [x] | [x] | [x] | [x] | [x] | [x] |
| 16_fruit_basket | 6 | [x] | [x] | [x] | [x] | [x] | [x] |
| 17_microbit_intro | 4 | [x] | [x] | [x] | [x] | [x] | [x] |

Closing unit [x]: `TODO.md` ("Lessons 10-17 exist in English, French, German and Spanish") and the release
QA checklist item, then close this plan.

No native speaker will have read the new text when this plan closes.

**Closed 2026-12-24:** every box above is ticked; TODO.md and the release QA checklist item are updated.
