// The background tab: the drawing surface (paint_panel.js) on one picture. A background has no frames, no origin and
// no collision box. Its tiling and tilesheet settings come with P7 of docs/WEB_PAINT_EDITORS_PLAN.md.

import { NEW_BACKGROUND, refreshThumbnail } from './asset_import.js';
import { createPaintEditor } from './paint_panel.js';
import { createPictureWriter, readPicture } from './picture_file.js';
import { blankPicture, resizeCanvas, scalePicture } from './paint_tools.js';
import { rasterOf } from './sprite_sheet.js';
import { askSize } from './resize_dialog.js';
import { t } from './i18n.js';

export const MAX_SIDE = 2048;                        // a larger picture is shown, but cannot be drawn on

/** Returns { name, paint, refreshAssets(), settle(), close() }, as the sprite editor does. */
export async function openBackgroundEditor(project, assets, name, container, { onChange = () => {}, thumbnail } = {}) {
  await project.settled();                           // the last strokes of an editor that has just closed
  const body = assets.get('backgrounds', name);
  if (!body) throw new Error(`no background called ${name}`);
  // the desktop's Create Background makes no file until something is drawn: start blank, as its editor does
  const picture = body.file_path ? await readPicture(project, body.file_path)
    : blankPicture(Number(body.width) || NEW_BACKGROUND.width, Number(body.height) || NEW_BACKGROUND.height);
  if (!picture) throw new Error(t('spriteNoImage', { file: body.file_path }));

  const root = document.createElement('div');
  root.className = 'backgroundEditor';
  let paint = null; let writer = null;
  if (picture.width <= MAX_SIDE && picture.height <= MAX_SIDE) {
    paint = createPaintEditor({ picture, onChange: drawn });
    const { history } = paint.canvas;
    writer = createPictureWriter(assets, 'backgrounds', body, {
      current: () => (history.open ? { ...picture, data: history.open.before } : picture),       // a stroke may yet be cancelled
      written: () => refreshThumbnail(assets, body.name, thumbnail, 'backgrounds'),
    });
    paint.addCommand('resize', t('resizeTitle'), resize);
    root.append(paint.element);
  } else {
    const why = document.createElement('p');
    why.className = 'muted';
    why.textContent = t('backgroundTooLarge', { side: MAX_SIDE });
    const view = document.createElement('canvas');
    view.className = 'spriteCanvas';
    const zoom = Math.min(1, 800 / picture.width, 600 / picture.height);
    view.width = Math.ceil(picture.width * zoom); view.height = Math.ceil(picture.height * zoom);
    view.getContext('2d').drawImage(rasterOf(picture), 0, 0, view.width, view.height);
    root.append(why, view);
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
