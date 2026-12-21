// The background tab: the drawing surface (paint_panel.js) on one picture. A background has no frames, no origin and
// no collision box; it has the desktop's tiling and tilesheet settings, and a repeated view to check its edges.

import { NEW_BACKGROUND, refreshThumbnail } from './asset_import.js';
import { createPaintEditor } from './paint_panel.js';
import { createPictureWriter, readPicture } from './picture_file.js';
import { blankPicture, resizeCanvas, scalePicture } from './paint_tools.js';
import { rasterOf } from './sprite_sheet.js';
import { askSize } from './resize_dialog.js';
import { TILE_FIELDS, drawTileGrid, tileGrid } from './tile_sheet.js';
import { showRepeated } from './tiling_preview.js';
import { t } from './i18n.js';

export const MAX_SIDE = 2048;                        // a larger picture is shown, but cannot be drawn on

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

/** Returns { name, paint, refreshAssets(), settle(), close() }, as the sprite editor does. */
export async function openBackgroundEditor(project, assets, name, container, { onChange = () => {}, thumbnail } = {}) {
  await project.settled();                           // the last strokes of an editor that has just closed
  const body = assets.get('backgrounds', name);
  if (!body) throw new Error(`no background called ${name}`);
  // the desktop's Create Background makes no file until something is drawn: start blank, as its editor does
  const picture = body.file_path ? await readPicture(project, body.file_path)
    : blankPicture(Number(body.width) || NEW_BACKGROUND.width, Number(body.height) || NEW_BACKGROUND.height);
  if (!picture) throw new Error(t('spriteNoImage', { file: body.file_path }));

  const root = el('div', { className: 'backgroundEditor' });
  let paint = null; let writer = null; let preview = null;

  // ---- settings. They do not touch the picture's file.
  function set(fields) {
    Object.assign(body, fields);
    assets.touch('backgrounds', name);
    paint?.canvas.redraw(); preview?.();
    onChange();
  }
  const check = (text, checked, apply, title = '') => {
    const box = el('input', { type: 'checkbox', checked });
    box.addEventListener('change', () => apply(box.checked));
    return el('label', { title }, el('span', { textContent: text }), box);
  };
  const repeat = el('button', { type: 'button', textContent: t('backgroundRepeated'), title: t('backgroundRepeatedHint') });
  repeat.addEventListener('click', () => { paint?.canvas.settle(); showRepeated(picture); });
  const tiling = el('fieldset', { className: 'bgSettings' }, el('legend', { textContent: t('bg_tiling') }),
    check(t('bg_tileH'), Boolean(body.tile_horizontal), (on) => set({ tile_horizontal: on })),
    check(t('bg_tileV'), Boolean(body.tile_vertical), (on) => set({ tile_vertical: on })), repeat);
  // As on the desktop, all the numbers are written once one of them (or the box) is changed, and none before.
  const boxes = Object.entries(TILE_FIELDS).map(([key, [min, max]]) => {
    const box = el('input', { type: 'number', min, max, value: tileGrid(body)[key] });
    box.dataset.field = key;
    box.addEventListener('change', () => setGrid(body.use_as_tileset));
    return box;
  });
  function setGrid(on) {
    const typed = Object.fromEntries(boxes.map((box) => [box.dataset.field, box.value]));
    const grid = tileGrid(typed);
    for (const box of boxes) box.value = grid[box.dataset.field];
    set({ ...grid, use_as_tileset: Boolean(on) });
  }
  const sheet = el('fieldset', { className: 'bgSettings' }, el('legend', { textContent: t('bg_tileSheet') }),
    check(t('bg_useAsTileset'), Boolean(body.use_as_tileset), setGrid, t('bg_useAsTilesetHint')),
    ...boxes.map((box) => {
      const key = box.dataset.field;
      return el('label', { title: key.startsWith('tile_') ? '' : t(`bg_${key}Hint`) }, el('span', { textContent: t(`bg_${key}`) }), box);
    }));
  const tiles = (g, at) => { if (body.use_as_tileset) drawTileGrid(g, body, picture, at); };

  if (picture.width <= MAX_SIDE && picture.height <= MAX_SIDE) {
    paint = createPaintEditor({ picture, onChange: drawn, overlay: tiles });
    const { history } = paint.canvas;
    writer = createPictureWriter(assets, 'backgrounds', body, {
      current: () => (history.open ? { ...picture, data: history.open.before } : picture),       // a stroke may yet be cancelled
      written: () => refreshThumbnail(assets, body.name, thumbnail, 'backgrounds'),
    });
    paint.addCommand('resize', t('resizeTitle'), resize);
    paint.side.append(tiling, sheet);
    root.append(paint.element);
  } else {
    const view = el('canvas', { className: 'spriteCanvas' });
    const raster = rasterOf(picture);
    const zoom = Math.min(1, 800 / picture.width, 600 / picture.height);
    view.width = Math.ceil(picture.width * zoom); view.height = Math.ceil(picture.height * zoom);
    preview = () => {
      const g = view.getContext('2d');
      g.clearRect(0, 0, view.width, view.height);
      g.drawImage(raster, 0, 0, view.width, view.height);
      tiles(g, { x: 0, y: 0, zoom });
    };
    preview();
    root.append(el('p', { className: 'muted', textContent: t('backgroundTooLarge', { side: MAX_SIDE }) }),
      el('div', { className: 'bgLarge' }, el('div', { className: 'paintSide' }, tiling, sheet), el('div', { className: 'spriteScroll' }, view)));
  }

  /** After every stroke, resize, undo and redo (the picture object stays the same one throughout). */
  function drawn() {
    body.width = picture.width; body.height = picture.height;
    writer.changed();
    assets.touch('backgrounds', name);
    onChange();
  }

  async function resize() {
    paint.canvas.settle();
    const { width, height } = picture;
    const asked = await askSize({ width, height, maxWidth: MAX_SIDE, maxHeight: MAX_SIDE });
    if (!asked || !paint || (asked.width === width && asked.height === height)) return;
    paint.canvas.replace(asked.scale ? scalePicture(picture, asked.width, asked.height)
      : resizeCanvas(picture, asked.width, asked.height, asked.anchorX, asked.anchorY));
    paint.canvas.fit();
  }

  container.replaceChildren(root);
  return {
    name, paint, refreshAssets() {},
    settle() { if (paint && !paint.canvas.history.open) paint.canvas.settle(); },
    close() {
      const closing = paint;
      closing?.canvas.settle();
      paint = null;
      closing?.close();
      root.remove();
      writer?.flush();
    },
  };
}
