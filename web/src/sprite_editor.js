// The sprite tab: the drawing surface (paint_panel.js) on the sprite's picture, with the sprite's own settings as on
// the desktop -- origin, precise collision, frames, speed, size. All frames are shown side by side, as in the file.

import { setAnimation, setOrigin, refreshThumbnail } from './asset_import.js';
import { createPaintEditor } from './paint_panel.js';
import { createPictureWriter, readPicture } from './picture_file.js';
import { resizeCanvas, scalePicture } from './paint_tools.js';
import { cutFrame, frameRects, joinFrames, sheetFields } from './sprite_sheet.js';
import { askSize } from './resize_dialog.js';
import { t } from './i18n.js';

export const MAX_SIDE = 2048;                        // larger pictures open with their settings only

const half = (v) => Math.floor(v / 2);
// _on_origin_preset_changed
const PRESETS = {
  originTopLeft: () => [0, 0], originTopCenter: (w) => [half(w), 0], originCenter: (w, h) => [half(w), half(h)],
  originBottomCenter: (w, h) => [half(w), h], originBottomLeft: (w, h) => [0, h], originBottomRight: (w, h) => [w, h],
};

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

function cross(g, x, y) {
  for (const [colour, width] of [['#000', 3], ['#fff', 1]]) {
    g.strokeStyle = colour; g.lineWidth = width;
    g.beginPath(); g.moveTo(x - 7, y); g.lineTo(x + 7, y); g.moveTo(x, y - 7); g.lineTo(x, y + 7); g.stroke();
  }
}

/** Returns { name, refreshAssets(), settle(), close() }. settle(): lay down a pasted piece before saving or playing. */
export async function openSpriteEditor(project, assets, name, container, { onChange = () => {}, thumbnail } = {}) {
  await project.settled();                           // the last strokes of an editor that has just closed
  const body = assets.get('sprites', name);
  if (!body) throw new Error(`no sprite called ${name}`);
  const picture = await readPicture(project, body.file_path);
  if (!picture) throw new Error(t('spriteNoImage', { file: body.file_path || '?' }));
  const rects = () => frameRects(body, picture.width, picture.height);

  // ---- settings
  const number = (apply) => {
    const input = el('input', { type: 'number', min: 0 });
    input.addEventListener('change', () => { apply(input.value); changed(); });
    return input;
  };
  const labelled = (text, input) => el('label', {}, el('span', { textContent: text }), input);
  const preset = el('select', { className: 'originPreset' }, ...Object.keys(PRESETS).map((id) => el('option', { value: id, textContent: t(id) })),
    el('option', { value: '', textContent: t('originCustom') }));
  preset.addEventListener('change', () => {
    if (preset.value) { const { w, h } = rects()[0]; setOrigin(assets, name, ...PRESETS[preset.value](w, h)); }
    changed();
  });
  const ox = number((v) => setOrigin(assets, name, v, body.origin_y));
  const oy = number((v) => setOrigin(assets, name, body.origin_x, v));
  const precise = el('input', { type: 'checkbox', className: 'precise' });
  precise.addEventListener('change', () => { body.precise = precise.checked; assets.touch('sprites', name); changed(); });
  const frames = number((v) => { setAnimation(assets, name, { frames: v }); refreshThumbnail(assets, name, thumbnail); });
  const speed = number((v) => setAnimation(assets, name, { speed: v }));
  const originBox = [el('label', { title: t('originHint') }, el('span', { textContent: t('origin') }), preset),
    labelled(t('originX'), ox), labelled(t('originY'), oy)];
  const preciseLabel = labelled(t('precise'), precise);
  preciseLabel.title = t('preciseHint');
  const size = el('span', { className: 'muted' });
  const animation = el('div', { className: 'row' }, labelled(t('frames'), frames), labelled(t('speed'), speed), size);

  function marks(g, { x, y, zoom }) {
    const all = rects();
    g.strokeStyle = '#e0007a'; g.lineWidth = 1;
    if (all.length > 1) for (const r of all) g.strokeRect(x + r.x * zoom + 0.5, y + r.y * zoom + 0.5, r.w * zoom, r.h * zoom);
    for (const r of all) cross(g, x + (r.x + (body.origin_x || 0)) * zoom, y + (r.y + (body.origin_y || 0)) * zoom);
  }
  function show() {
    const [{ w, h }] = rects();
    ox.value = body.origin_x ?? 0; oy.value = body.origin_y ?? 0;
    preset.value = Object.keys(PRESETS).find((id) => { const [x, y] = PRESETS[id](w, h); return x === body.origin_x && y === body.origin_y; }) ?? '';
    precise.checked = Boolean(body.precise);
    frames.value = Number(body.frames) || 1; speed.value = body.speed ?? 10;
    size.textContent = t('spriteSize', { w: picture.width, h: picture.height, fw: w, fh: h });
  }
  function changed() { show(); paint?.canvas.redraw(); preview?.(); onChange(); }

  // ---- the picture
  const root = el('div', { className: 'spriteEditor' });
  let paint = null; let preview = null; let writer = null;
  if (picture.width <= MAX_SIDE && picture.height <= MAX_SIDE) {
    paint = createPaintEditor({
      picture, overlay: marks,
      onChange: () => { writer.changed(); assets.touch('sprites', name); show(); onChange(); },
    });
    const { canvas } = paint;
    writer = createPictureWriter(assets, 'sprites', body, {
      current: () => (canvas.history.open ? { ...picture, data: canvas.history.open.before } : picture),      // a stroke may yet be cancelled
      written: () => refreshThumbnail(assets, body.name, thumbnail),
    });
    paint.addCommand('resize', t('resizeTitle'), resize);
    paint.side.append(...originBox, preciseLabel);
    paint.below.append(animation);
    root.append(paint.element);
  } else {
    const view = el('canvas', { className: 'spriteCanvas' });
    const sheet = new OffscreenCanvas(picture.width, picture.height);
    sheet.getContext('2d').putImageData(new ImageData(picture.data, picture.width, picture.height), 0, 0);
    const zoom = Math.min(1, 512 / picture.width, 384 / picture.height);
    preview = () => {
      view.width = Math.ceil(picture.width * zoom); view.height = Math.ceil(picture.height * zoom);
      const g = view.getContext('2d');
      g.drawImage(sheet, 0, 0, view.width, view.height);
      marks(g, { x: 0, y: 0, zoom });
    };
    preview();
    root.append(el('p', { className: 'muted', textContent: t('paintTooLarge', { side: MAX_SIDE }) }),
      el('div', { className: 'row' }, ...originBox, preciseLabel), animation, el('div', { className: 'spriteScroll' }, view));
  }

  /** Every frame gets the new size; the frames are then side by side, as the desktop saves them. */
  async function resize() {
    paint.canvas.settle();
    const cut = rects(); const n = cut.length;
    const asked = await askSize({ width: cut[0].w, height: cut[0].h, maxWidth: Math.floor(MAX_SIDE / n), maxHeight: MAX_SIDE });
    if (!asked || !paint || (asked.width === cut[0].w && asked.height === cut[0].h)) return;
    const next = joinFrames(cut.map((r) => {
      const frame = cutFrame(picture, r);
      return asked.scale ? scalePicture(frame, asked.width, asked.height) : resizeCanvas(frame, asked.width, asked.height, asked.anchorX, asked.anchorY);
    }));
    let other = sheetFields(n, asked.width, asked.height);
    const swapFields = () => { const now = Object.fromEntries(Object.keys(other).map((k) => [k, body[k]])); Object.assign(body, other); other = now; };
    swapFields();                                    // before replace(): it reports the change
    if (!paint.canvas.replace(next)) return;
    const step = paint.canvas.history.done.at(-1);   // undoing the size undoes what the sprite says about it
    const { swap } = step;
    step.swap = () => { swap(); swapFields(); };
  }

  container.replaceChildren(root);
  show();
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
