# Background Editor — upgrade from minimal form to a real paint editor

Written 2026-12-11. Resume state: the checkboxes under **Units**. All units done (2026-12-11). Only a human look at the editor on a real screen remains.

## Goal

Backgrounds currently open in `editors/background_editor.py` (170 lines): a
read-only PNG preview plus two checkboxes (`tile_horizontal`/`tile_vertical`).
There is no way to draw or touch up a background's pixels inside the IDE —
unlike sprites, which get a full pixel-art editor (`editors/sprite_editor/`:
canvas, 8 tools, color palette, zoom/grid, mirror, resize, undo/redo, PNG
export). Give backgrounds the same drawing experience.

A second, related gap found during research: a background's **tileset grid**
metadata (`tile_width`, `tile_height`, `h_sep`, `v_sep`, `h_offset`,
`v_offset`, `use_as_tileset` — lets a background serve as a room tile
source) is currently only editable from inside the Room Editor's floating
"Tile Palette" dialog (`editors/room_editor/tile_palette.py`). There's no
reason that needs a room open first — the new Background Editor is the
natural home for it too, since it's metadata about the image being edited.
The Tile Palette dialog keeps working exactly as today (same underlying
dict); this just gives that metadata a second, more discoverable entry point.

## Scope decisions

- **Reuse, don't duplicate, the sprite editor's painting machinery.** The
  canvas (`SpriteCanvas`), the 8 tools (`sprite_tools.py`), the color palette
  (`ColorPaletteWidget`), and the resize/scale dialog (`ResizeCanvasDialog`,
  defined in `sprite_editor_main.py`) are all already generic `QImage`
  operations with zero sprite-frame coupling — they take a plain `QImage` and
  know nothing about animation. Import them directly from
  `editors.sprite_editor.*` rather than forking copies.
- **No frame timeline.** Backgrounds are single static images
  (`core/asset_manager.py`'s `_create_asset_data` never gives a background
  `frames`/`animation_type`) — drop `FrameTimeline` entirely. The new editor
  keeps one current `QImage`.
- **No origin controls, no "Precise Collision" checkbox.** Both are
  sprite/runtime-collision concepts that don't apply to backgrounds.
- **Add a tileset-grid panel** (checkboxes/spinboxes mirroring
  `TilePaletteDialog`'s `grid_group`), plus the existing tile-scroll flags
  (`tile_horizontal`/`tile_vertical`), as the editor's side panel — in place
  of the old preview label's little form.
- **Blank-canvas fallback mirrors the sprite editor exactly**: if
  `file_path` is missing or the file can't be loaded, start from a blank
  transparent image sized from `data.get('width')`/`data.get('height')`
  (default 1024×768, the same default `_create_asset_data` uses for
  backgrounds) instead of showing "(image not found)" text. A freshly
  created, not-yet-imported background can then be drawn from scratch and
  `save()` creates `backgrounds/<name>.png` for the first time — exactly the
  contract `SpriteEditor.save()` already has.
- **Translations: ship English now (every string wrapped in `self.tr()`),
  do the 10-language translation pass as a fast-follow**, not part of this
  change. Reusing sprite-tool strings ("Pencil", "Eraser (E)", etc.) under
  the new `BackgroundEditor` class means Qt resolves them under a *new*
  translation context — `self.tr()` resolves by runtime class, not by source
  text or file, the same rule the project's "self.ide"/mixin translation
  landmines (see `CLAUDE.md`) document — so those strings render in English
  in every language until a dedicated i18n batch adds them under the
  `BackgroundEditor` context, the same way the "Extensions" tab strings were
  caught and filled in on 2026-08-10. This is the project's established
  two-step pattern (ship translatable code, translate in a follow-up pass).
- **Leave `editors/room_editor/tile_palette.py` untouched.** It keeps
  working as today; the new panel is an additional way to edit the same
  fields, not a replacement.
- **Zero changes to editor-registration/wiring code.** `core/ide/
  _editor_lifecycle.py`'s `open_background_editor` already just does
  `from editors.background_editor import BackgroundEditor` and wires the five
  standard signals — as long as the new `BackgroundEditor` keeps that import
  path and the `BaseEditor` contract (constructor, `load_data`/`get_data`/
  `validate_data`/`save`, the five signals), nothing there changes. Same for
  `widgets/asset_tree/asset_utils.py`'s `ASSET_TYPE_REGISTRY` entry.

## Units

- [x] **U1 — `SpriteCanvas` additive changes** (`editors/sprite_editor/sprite_canvas.py`):
  - `resizeEvent` currently forces `self.setMaximumWidth(h)` (square widget
    footprint) unconditionally — correct for sprites, wrong for a typically
    wide/room-sized background. Add a constructor flag,
    `SpriteCanvas(enforce_square: bool = True)`, defaulting to the current
    behavior (so `SpriteEditor` needs no changes), and skip the cap when
    `False`. The new background editor instantiates
    `SpriteCanvas(enforce_square=False)`.
  - Add an optional **tile-grid overlay**: a small
    `set_tile_grid_overlay(tile_w, tile_h, h_sep, v_sep, h_offset, v_offset,
    enabled: bool)` method storing the params, drawn in `paintEvent` only
    when enabled (same per-cell-rect math as `TileGridWidget.paintEvent` in
    `tile_palette.py`, but mapped through the canvas's existing zoom/
    `_origin()` helpers instead of a fixed screen scale). Disabled by
    default, so `SpriteEditor` never calls it and sees no behavior change.
  - Regression guard: add/extend a sprite-canvas test confirming
    `SpriteEditor` still gets a square-capped canvas and no overlay by
    default (nothing about sprite behavior should change).
  - *(Done 2026-12-11: `SpriteCanvas(enforce_square=False)`,
    `set_tile_grid_overlay(...)` / `get_tile_grid_overlay()` /
    `tile_grid_cells()` (cells in image pixels, Tile Palette layout, drawn
    clipped to the image, yellow over dark). Guard:
    `tests/test_sprite_canvas_background_options.py`, 7 tests, 6 mutations
    all caught.)*

- [x] **U2 — New package `editors/background_editor/`**, replacing the
  single-file `editors/background_editor.py` (same import path keeps
  working: `editors/background_editor/__init__.py` does
  `from .background_editor_main import BackgroundEditor`).
  - `background_editor_main.py` — `BackgroundEditor(BaseEditor)`, structured
    like `sprite_editor_main.py` minus the frame-timeline bits:
    - `_setup_background_ui()`: tool box + color palette + new "Tileset"
      group box on the left (reuse the tool-button-grid construction style
      from `_add_tool_actions`), `SpriteCanvas(enforce_square=False)`
      stretching on the right. No bottom timeline splitter.
    - Toolbar: same Mirror H/V, Resize, Grid toggle, Zoom in/out, Export PNG
      actions as the sprite editor (reuse `ResizeCanvasDialog` from
      `sprite_editor_main` directly — a plain `QImage`-size dialog with no
      frame coupling).
    - New "Tileset" group box, mirroring `TilePaletteDialog.setup_ui`'s
      `grid_group` 1:1 (same ranges/tooltips): `use_as_tileset` checkbox,
      Tile W/H spinboxes (1–512), H/V sep spinboxes (0–64), H/V offset
      spinboxes (0–512) — plus the pre-existing `tile_horizontal`/
      `tile_vertical` checkboxes from the old editor, kept as their own
      small group (distinct from "Tileset"). Toggling any tileset field
      calls `canvas.set_tile_grid_overlay(...)` so the canvas shows the
      grid while editing.
    - `load_data`: read `file_path`, fall back to a blank `QImage` sized
      from `width`/`height` (defaults 1024×768) when missing/unreadable —
      same pattern as `SpriteEditor.load_data`'s blank-frame fallback, just
      without animation-strip slicing (backgrounds are always one full
      image). Populate tile-flag and tileset-grid fields from the asset
      dict, defaulting exactly like `TilePaletteDialog.on_tileset_changed`
      (`tile_width`/`tile_height` clamp to minimum 1 but default to 16 when
      falsy; the rest default to 0/False).
    - `get_data`: `dict(self.asset_data)` base (preserves unknown keys)
      overlaid with `width`/`height` (from the current image),
      `tile_horizontal`/`tile_vertical`, and the six tileset fields; `name`/
      `asset_type` as before.
    - `save()`: override like `SpriteEditor.save()` — flatten any floating
      selection, write the current `QImage` to `backgrounds/<name>.png`,
      update `file_path`/regenerate thumbnail (reuse the
      `_regenerate_thumbnail` walk-up-to-`asset_manager` pattern), then do
      the metadata `save_requested.emit(...)`.
    - A `BackgroundEditCommand(QUndoCommand)` mirroring `SpriteEditCommand`
      but without a frame index (single image: `undo()`/`redo()` just call
      `self.canvas.set_image(...)`).
    - Tool/zoom/grid/mirror/keyboard-shortcut plumbing: port the relevant
      slots from `SpriteEditor` (`_select_tool`, `_on_canvas_modified`,
      `_toggle_grid`, `_zoom_in/out`, `_mirror_h/v`, `_resize_canvas`,
      `_export_png`, clipboard shortcuts, context menu) — generic over "a
      `BaseEditor` with a `.canvas` and `.undo_stack`", no frame references,
      so they port near-verbatim with the frame-sync lines dropped.
  - No other new files needed — tools/canvas/palette/resize-dialog all come
    from `editors.sprite_editor`.
  - *(Done 2026-12-11. Differences from the sketch above, each tested:
    (1) `save()` rewrites the image only when its pixels changed (or there
    is no file yet), so toggling a checkbox never re-encodes a JPEG
    background; drawing on a JPEG then writes `backgrounds/<name>.png`.
    (2) An existing PNG inside `backgrounds/` is overwritten in place, even
    under another name, so no orphan file is left. (3) The six tileset
    fields are written only once the user touches the grid, so an old
    project's `tile_width: 0` stays 0 (the Tile Palette's rule). (4)
    `get_data()` starts from the record `load_data()` received, so unknown
    keys survive even without `load_asset`. (5) The starting zoom fits the
    image (`initial_zoom`: 1 for 1024×768, up to 10 for a small sheet). (6)
    `SpriteCanvas` now draws only the visible checkerboard cells and pixel-
    grid lines: a 1024×768 image at zoom 8 took 0.43 s per repaint (≈800k
    off-screen cells), now ~10 ms; proven pixel-identical to the previous
    canvas over 100 renders (5 image sizes × 5 zooms × 2 viewports ×
    scrolled/not). Offscreen smoke on `maze_3`'s `background_tiles`: draw,
    tileset overlay, save, undo all work.)*

- [x] **U3 — Tests.**
  - Rewrite `TestBackgroundEditor` in `tests/test_asset_type_editors.py`.
    The old assertions (`editor.preview_label.text()` containing "not
    found", tile-flag-only round trip) describe the old minimal editor and
    no longer hold — `preview_label` won't exist, and a missing file now
    falls back to a blank canvas rather than placeholder text. Update to
    exercise the new contract: load/get round-trip including the six new
    tileset fields, defaults-for-minimal-template (no keys at all → sane
    defaults, blank canvas sized 1024×768), and a missing-file case that
    asserts the canvas image is a blank `QImage` of the right size instead
    of asserting label text.
  - New test file (naming convention from the sprite-editor test set, e.g.
    `tests/test_background_editor_canvas.py`): round-trip a draw stroke
    through a tool → `save()` → verify the PNG written to
    `backgrounds/<name>.png` matches the canvas image, verify `get_data()`
    carries the tileset fields, verify `set_tile_grid_overlay` is never
    called for `SpriteEditor` (regression guard that the new `SpriteCanvas`
    flag is opt-in and doesn't change sprite behavior), and that a
    non-square image (e.g. 800×400) isn't width-clamped by `resizeEvent` the
    way a `SpriteCanvas(enforce_square=True)` is.
  - Update `tests/test_i18n_fr_ui_gap_2026_08_27.py`: the
    `('BackgroundEditor', '(image not found)')` / `'(could not load image)'`
    / `'(no file)'` / `'(unknown)'` entries describe strings the new editor
    doesn't have — remove the ones that no longer exist; the strings that do
    carry over (`'Tile horizontally'`, `'Tile vertically'`) stay. Don't add
    the brand-new tileset-panel/tool strings here — that list is specifically
    about an already-identified French gap; the fresh i18n pass (see Units
    below) is the right place for them.
  - Run before considering this unit done:
    `QT_QPA_PLATFORM=offscreen venv/bin/python3 -m pytest tests/test_asset_type_editors.py tests/test_background_editor_canvas.py tests/test_sprite_canvas_lowfixes.py tests/test_sprite_canvas_eyedropper.py tests/test_sprite_frame_undo.py tests/test_room_editor_sprite_metadata_refresh.py -q`
    (the sprite-canvas files confirm the `enforce_square`/overlay addition
    didn't regress the sprite editor), then the full suite as the final
    gate per this repo's own convention (see `CLAUDE.md`'s RAM caveat if
    running the whole suite locally is slow/risky on this machine).
  - *(Done 2026-12-11. `TestBackgroundEditor` rewritten (6 tests, incl. the
    untouched-tileset rule and dirty marking); new
    `tests/test_background_editor_canvas.py` (18 tests: pencil stroke → PNG,
    new file created, JPEG not rewritten / converted when drawn on, in-place
    overwrite, floating selection flattened, tileset fields saved, undo/redo
    of a stroke and of a resize, marquee is not an edit, overlay follows the
    settings, initial zoom, visible-only checkerboard/grid). 14 mutations, all
    caught. The French-gap list lost the four placeholder strings (167 →
    163). pytest-qt is not in this machine's venv; it was installed to a
    scratch folder (`pip install --target`) and put on PYTHONPATH to run the
    `qtbot` tests.)*

- [x] **U4 — 10-language translation pass** for every new/reused string now
  resolving under the `BackgroundEditor` context (tool names/tooltips, size
  label, mirror/resize/grid/zoom/export actions, the two new group-box
  titles, and the six tileset-field labels/tooltips). Use
  `scripts/i18n_catchup.py` (`report`/`worklist`/`apply`) the same way the
  2026-08-10 "Extensions" tab gap and the pt/ja/zh arcs were closed — one
  commit per language or per context, verified via a live `QTranslator`,
  full suite green after each. Deliberately scoped as its own follow-up
  unit, done after U1–U3 land, not blocking them.
  - *(Done 2026-12-11, all 11 languages incl. French and Polish. 62 strings
    reuse each language's existing `SpriteEditor` / `TilePaletteDialog`
    translation of the same text (same terms as the sprite editor and Tile
    Palette); 7 are new ("Tiling", "Tile H:", the "Use as tileset" tooltip,
    "Image size: {0} × {1}", two save errors, "The background has no
    image"). Found on the way: the Room Editor Tile Palette's "Tile H:"
    (tile height) had never been translated in any language -- the only
    translated "Tile H:" was the background-layers checkbox meaning *tile
    horizontally*; now translated as height everywhere. Screenshots (fr, de,
    ja, ru) showed the fixed-width side panel cut off Japanese/Russian spin
    boxes: it is now sized to its content. Guard:
    `tests/test_background_editor_translations.py` (26 tests: every new
    string resolves through a real QTranslator in all 11 languages, the
    built editor shows no English, the panel fits its labels); fails 22/26
    without the new catalogues, 3 with the old panel width. No native
    speaker has read the new strings.)*

## Verification

1. Automated: the test commands in U3, full suite green, 0 failures.
2. Manual/offscreen smoke (matching this repo's established technique):
   drive a real offscreen `QApplication`, open a sample project with an
   existing background (e.g. `examples/maze_3`'s `background_tiles`), open it
   in the new editor, draw a stroke with the Pencil tool, toggle
   `use_as_tileset` and confirm the overlay grid draws, `save()`, and
   confirm `backgrounds/background_tiles.png` on disk changed and
   `project.json`'s asset entry picked up the new tileset fields.
3. Needs human eyes (unaddressed by this plan): nobody will have looked at
   the new editor rendered on a real screen — this plan only covers
   automated + offscreen verification, consistent with how this repo treats
   "needs human eyes" for other GUI work.
