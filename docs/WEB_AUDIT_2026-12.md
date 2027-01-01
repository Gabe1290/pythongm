# Web editor audit — 2026-12 (registry and resume state)

Started 2026-12-31 after a user report: the Move block's one-direction value was saved as a bare angle
(`directions: 270`) which the HTML5 engine ignored (fixed `850c5f7b`), and a non-solid wall let the player
through (a project setting; now warned about, `9b1d590e`). This audit looks for more bugs of the same
shape: **the web editor saves something the engine does not understand.**

Method (this repo's rules): one area at a time, read on the main thread, **re-verify every claim against
the code before it goes in** (an audit is a lead, not ground truth), one finding per commit with a
regression test, tick the box with the hash. No multi-agent fan-out. Nothing is published to Pages
without the owner's go-ahead.

Mechanical aids written for this audit (throwaway, not committed): compare the action names the block
generators emit with the `case` labels in `export/HTML5/templates/engine.js`; compare the parameter names
each block saves with the `params.X` the engine reads; compare `web/data/actions.json` with the engine.

## Area 1 — Blocks to saved actions to the HTML5 engine (in progress)

- [x] **F1 Draw Rectangle / Draw Circle colour was ignored.** The blocks save `color` (picker `#rrggbb`, or
  the default name `white`); the desktop runtime and the HTML5 engine used only the active draw colour, so
  every shape was black. Fixed on desktop (`runtime/action_drawing.py`, `_explicit_draw_color`, named colours
  and hex) and HTML5. `tests/test_draw_shape_block_colour.py` (`030ae74b`).
- [x] **F2 Rectangle corner built by gluing strings.** `x2 = X + WIDTH` used JS `+` on values that can be
  expression strings (`"global.score" + 100` -> `"global.score100"`). New `addOperands` (`030ae74b`) in
  `editors/object_editor/blockly/blockly_generators.js`.
- [x] **F3 Catalogue actions the HTML5 engine does not handle at all** (the engine only logs
  `Unknown action` to the console, so the block silently does nothing in Play). Not filtered out of
  `web/data/actions.json`. Verified by text search of engine.js, export_html5.js and the exporter:
  `check_room`, `check_sound`, `clear_highscore`, `draw_scaled_text`, `fill_color`, `if_can_push`,
  `load_game`, `open_webpage`, `save_game`, `set_alpha`, `set_color`, `set_image_index`, `set_image_speed`,
  `set_room_caption`, `set_volume`, `show_info`, `show_video`, `splash_show_image`, `splash_show_text`,
  `start_animation`, `stop_animation`, `stop_sound`, `wrap_around_room` (`start_block`/`end_block` are
  structural). Also emitted by the block generators with no engine support: `check_keys_and_move`.
  Plan: per action, either implement it in engine.js (cheap ones first: `set_alpha`, `wrap_around_room`,
  `set_image_index`/`speed`, `start`/`stop_animation`, `stop_sound`, `set_volume`, `set_room_caption`,
  `show_info`, `open_webpage`) or hide it from the web catalogue with a reason. Check `set_volume` /
  `stop_sound` against the audio plugin first (they may be handled elsewhere).
  **First batch done (2c7a3717):** set_alpha, set_image_index, set_image_speed, start_animation,
  stop_animation, wrap_around_room, stop_sound, set_volume, set_room_caption, show_info, open_webpage
  (tests/test_html5_simple_actions.py, verified in Chromium). **Second batch done:** check_room, check_sound, if_can_push,
  fill_color, set_color (multiply tint), draw_scaled_text, check_keys_and_move, clear_highscore, save_game /
  load_game (localStorage), splash_show_text, splash_show_image (overlay), show_video (new tab)
  (tests/test_html5_remaining_actions.py). F3 closed;.
- [x] **F4 (044ddc9a) `if variable` ignores `global.` / `self.` prefixes.** The Set Variable and Test Variable blocks
  split a `global.x` prefix into a `scope`; the If-condition `variable_compare` branch does not, and both
  desktop (`getattr(instance, variable)`) and HTML5 (`this[variable]`) read 0 for `global.score`. Verify,
  then fix on both.
- [x] **F5 (58dde71c) Kivy has the same colour gap** (draw_rectangle/circle/ellipse and draw_text ignore `color`).
  Mobile export only; fix after F1 is confirmed on a real browser.
- [x] **F6 Remaining block values checked against the engine.**
  - **Fixed (6d41b658):** keyboard event blocks offer left/right Shift, Ctrl, Alt, F1-F12, Home/End/PageUp/
    PageDown/Insert and the numpad; the engine only matched arrows, letters, digits, space, enter, escape, tab,
    backspace, delete, so events on any other key never fired. Sides and numpad are told apart by the physical
    KeyboardEvent.code (NumLock-independent); a numpad key is its own event, as on the desktop.
    tests/test_html5_key_event_names.py (real key presses in Chromium).
  - **Checked, fine:** goto_room (names and the next/previous/restart sentinels), move_grid directions,
    set_sprite (<self>, subimage, speed), jump_to_position relative, destroy/create_instance shapes, and the
    saved then/else forms of test_variable, test_expression and if_condition (all four condition kinds probed
    in Chromium).
- [x] **F7 Grid-movement blocks diverge on HTML5.** Desktop's stop_if_no_keys ALWAYS stops and snaps to DECIDED + DONE: when a grid_size is defined the desktop rule applies on HTML5 too (always stop, snap); without one the old rule stays.
  grid_size ("stop at every grid cell"); the HTML5 engine stops only when no arrow key is down and ignores
  grid_size. check_keys_and_move has no HTML5 handler at all (part of F3). Decide the intended behaviour
  before changing either target; the maze samples use these.

## Area 2 — Engine support for every action the web editor offers (see F3)
- [x] Parameter shapes for the other ~100 catalogue actions: scanned each action's declared params against its engine case. Real gaps fixed: relative on draw_score/draw_text/draw_lives, play_sound volume. (Not fixed: draw_lives scale, which the desktop renderer ignores too; show_highscore shows the score only, as the web game keeps no table.)
- [x] Events: draw_gui and room_end never fired on HTML5 (fixed); the other 21 fire. Known failing, unrelated: test_html5_raycast_8_lift browser test.

## Area 3 — Room, sprite, background and font editors
- [x] Saved values, undo/redo, rename and delete (references updated), odd sizes. Checked by reading assets.js,
  references.js, room_model.js, the sprite/background/font editors, comparing every reference-typed action parameter
  in actions.json with the kinds renamed (all covered), and exporting maze_1 with an object / a sprite deleted
  (the engine loads without errors). The 47 existing room/sprite/background/font/asset browser tests pass. Nothing in
  the editors needed a change. CORRECTION and fix (2026-12-31): fonts already worked on the desktop (family, size, bold, italic) but not on HTML5 or Kivy; now Set Draw Font applies the Font asset on all three, each text command keeping the font active when it was queued (HTML5: canvas font; Kivy: size, bold, italic only, as an installed family cannot be loaded by name). Not run here: the node
  comparison tests (tests/test_web_assets.py, no `node` on this box).

## Area 4 — Save, load, export
- [x] Zip round trip on every supported example (tests/test_web_sample_roundtrip.py: maze_1-4, plateforme_1-3, views_1-2, sky_strike_1 open, play, open every editor, save, and tools/compare_projects finds no difference, desktop loader included). Found: maze_2-4 and treasure were listed as unsupported ("uses fonts/scripts") although the web editor has font and script editors; now supported. Not run: examples that need Python (match3, treasure), the Firefox/WebKit round trips.

## Area 5 — Phone behaviour
- [x] Touch controls, drawers, the offline/install features. Checked in an emulated phone: every bound key gets a working button (modifiers, F-keys, numpad, Tab...). Found + fixed: a game that moves with W A S D only got a d-pad that pressed the arrow keys, so nothing moved (the d-pad now also presses the letter when only the letter is bound). Feel on a real phone still needs a human. Pre-existing failures: test_web_touch_controls_on_phone desktop-layout cases (2).

## Area 6 — Translations
- [x] Keys missing in some languages, text that overflows, placeholder mismatches. Checked all 10 catalogues (319 keys each: none missing, none extra, no placeholder mismatch, no empty value, every t() key defined); action/event/category names for the 9 other languages (all 128 actions named, choice lists the same length; untranslated parameter labels are only X, Y, URL and similar cognates); the lessons (21 files each in en/fr/de/es; other languages fall back to English); accents look right; 117 node tests (tools/run_web_node_tests.py) pass; no text overflows or page scrolls sideways at 390 and 1280 px in any language. Nothing needed fixing. Not done: a native speaker reading any catalogue.

## Area 7 — Lessons
- [x] Each step still matches the editor. Re-ran the step-by-step follow tests on the current code (lessons 1-4 in English, panel, pictures, zoom, UI-word checks: 49 pass) and compared fr/de/es pages with English by structure (UI words, pictures, list items, headings, links: no difference). Not done: following the lessons in fr/de/es in the browser (only English is followed).

## Needs a human
- Draw Rectangle / Circle colours in a real browser (F1), the non-solid warning wording, anything on a phone.

## Known gaps, worked through 2027-01-01
- [x] `draw_lives` scale and a persistent top-10 high-score table in the HTML5 engine (`ac586f43`).
- [x] Python examples (match3_1-3, treasure) in the round trip. Found + fixed: `game.current_room` did not exist in the Pyodide bridge (match3_3 failed in every HTML5 export).
- [x] Firefox and WebKit round trips (`test_web_sample_roundtrip_other_browsers.py`). WebKit needed a canvas fallback (no `OffscreenCanvas`) and a wait for the Blockly frame.
- [x] fr/de/es lessons: every interface word they name is on screen in that language (`test_web_lesson_words_in_browser.py`). The lessons were not followed click by click in those languages.
- [x] Windows thumbnails were written `thumbnails\x.png` into project.json (fixed); two brittle tests loosened (1 px click rounding, Chromium's manifest format).
- Still failing on this Windows box only (environment, not the product): `test_web_generated_data` (CRLF in two svgs, zip file order), `test_junior_dialog_clipping` (font metrics), `test_web_touch_controls_on_phone` desktop-layout cases, and the Kivy/raycast-lift cases listed in CLAUDE.md. CI (Linux) is the gate.
