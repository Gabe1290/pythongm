// The sprite tab: the drawing surface (paint_panel.js) on the sprite's picture, with the sprite's own settings as on
// the desktop -- origin, precise collision, frames, speed, size. One frame is drawn on at a time; the file holds them all.

import { LIMITS, setAnimation, setOrigin, refreshThumbnail } from './asset_import.js';
import { createPaintEditor } from './paint_panel.js';
import { createPictureWriter, readPicture } from './picture_file.js';
import { createFrameStrip } from './frame_strip.js';
import { blankPicture, copyPicture, resizeCanvas, scalePicture } from './paint_tools.js';
import { cutFrame, frameRects, joinFrames, rasterOf, sheetFields } from './sprite_sheet.js';
import { askSize } from './resize_dialog.js';
import { t } from './i18n.js';

export const MAX_SIDE = 2048;                        // a larger frame opens with its settings only
export const MAX_STRIP = LIMITS.imageSide;           // ... and so do frames that would be wider than this side by side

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

/** reopen(): called when a picture too large to draw on has been cut into frames that are not.
 *  Returns { name, refreshAssets(), settle(), close() }. settle(): lay down a pasted piece before saving or playing. */
export async function openSpriteEditor(project, assets, name, container, { onChange = () => {}, thumbnail, reopen = () => {} } = {}) {
  await project.settled();                           // the last strokes of an editor that has just closed
  const body = assets.get('sprites', name);
  if (!body) throw new Error(`no sprite called ${name}`);
  let sheet = await readPicture(project, body.file_path);      // the picture as it is in the file, until something is drawn (then null)
  if (!sheet) throw new Error(t('spriteNoImage', { file: body.file_path || '?' }));
  const whole = sheet;
  const cutSheet = (picture) => frameRects(body, picture.width, picture.height).map((r) => cutFrame(picture, r));
  function whyNot() {                                // why it cannot be drawn on, or ''
    const [first, ...others] = frameRects(body, whole.width, whole.height);
    if (first.w > MAX_SIDE || first.h > MAX_SIDE) return t('paintTooLarge', { side: MAX_SIDE });
    return first.w * (others.length + 1) > MAX_STRIP ? t('framesTooWide', { side: MAX_STRIP }) : '';
  }
  const tooLarge = whyNot();
  let frames = tooLarge ? [] : cutSheet(whole);
  let index = 0;
  const frameSize = () => { const r = frames[0] ? { w: frames[0].width, h: frames[0].height } : frameRects(body, whole.width, whole.height)[0]; return [r.w, r.h]; };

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
    if (preset.value) setOrigin(assets, name, ...PRESETS[preset.value](...frameSize()));
    changed();
  });
  const ox = number((v) => setOrigin(assets, name, v, body.origin_y));
  const oy = number((v) => setOrigin(assets, name, body.origin_x, v));
  const precise = el('input', { type: 'checkbox', className: 'precise' });
  precise.addEventListener('change', () => { body.precise = precise.checked; assets.touch('sprites', name); changed(); });
  const cutInto = number((v) => {
    if (paint) recut(v); else setAnimation(assets, name, { frames: v });
    refreshThumbnail(assets, name, thumbnail);
    if (!paint && !whyNot()) setTimeout(reopen);      // after this change has been shown
  });
  const speed = number((v) => setAnimation(assets, name, { speed: v }));
  const originBox = [el('label', { title: t('originHint') }, el('span', { textContent: t('origin') }), preset),
    labelled(t('originX'), ox), labelled(t('originY'), oy)];
  const preciseLabel = labelled(t('precise'), precise);
  preciseLabel.title = t('preciseHint');
  const size = el('span', { className: 'muted' });
  const animation = el('div', { className: 'row' }, labelled(t('frames'), cutInto), labelled(t('speed'), speed), size);
  cutInto.title = t('framesHint');

  const marks = (g, { x, y, zoom }) => cross(g, x + (body.origin_x || 0) * zoom, y + (body.origin_y || 0) * zoom);
  function show() {
    const [w, h] = frameSize();
    const full = Boolean(paint) && w * (frames.length + 1) > MAX_STRIP;
    ox.value = body.origin_x ?? 0; oy.value = body.origin_y ?? 0;
    preset.value = Object.keys(PRESETS).find((id) => { const [x, y] = PRESETS[id](w, h); return x === body.origin_x && y === body.origin_y; }) ?? '';
    precise.checked = Boolean(body.precise);
    cutInto.value = frames.length || Number(body.frames) || 1; speed.value = body.speed ?? 10;
    size.textContent = t('spriteSize', { w: sheet?.width ?? w * frames.length, h: sheet?.height ?? h, fw: w, fh: h })
      + (full ? ` ${t('framesTooWide', { side: MAX_STRIP })}` : '');
    strip?.show({ frames, index, playing: timer !== 0, faint, full });
  }
  function changed() { show(); paint?.canvas.redraw(); preview?.(); onChange(); }

  // ---- the picture
  const root = el('div', { className: 'spriteEditor' });
  let paint = null; let preview = null; let writer = null; let strip = null;
  let timer = 0;                                     // playing
  let faint = false; let ghost = null;               // the previous frame shown under this one: { of, raster }
  let rewritten = false;                             // the file is no longer the one that was opened
  if (!tooLarge) {
    paint = createPaintEditor({ picture: frames[0], overlay: marks, underlay: drawPrevious, onChange: drawn });
    const { canvas } = paint;
    writer = createPictureWriter(assets, 'sprites', body, {
      current() {
        if (sheet) return sheet;
        const { open } = canvas.history;              // a stroke may yet be cancelled: write the frame as it was before
        const settled = frames.map((f) => (f === open?.picture ? { ...f, data: open.before } : f));
        return settled.length === 1 ? settled[0] : joinFrames(settled);
      },
      written: () => refreshThumbnail(assets, body.name, thumbnail),
    });
    strip = createFrameStrip({
      select: (i) => { stop(); goTo(i); },
      add: () => insert(() => blankPicture(...frameSize())),
      duplicate: () => insert(() => copyPicture(frames[index])),
      remove: () => { ready(); reshape(frames.filter((_, i) => i !== index), Math.min(index, frames.length - 2)); },
      left: () => move(-1), right: () => move(1),
      play: () => { if (timer) { stop(); show(); } else { canvas.settle(); timer = setTimeout(turnPage, 1000 / pace()); show(); } },
      previous: () => { faint = !faint; canvas.redraw(); show(); },
    });
    // whatever is done to the picture is done to the frame seen at that moment, not to the next one
    const halt = (ev) => { if (timer && !paint?.below.contains(ev.target)) { stop(); show(); } };
    for (const type of ['pointerdown', 'keydown']) paint.element.addEventListener(type, halt, true);
    paint.addCommand('resize', t('resizeTitle'), resize);
    paint.side.append(...originBox, preciseLabel);
    paint.below.append(strip.element, animation);
    root.append(paint.element);
  } else {
    const view = el('canvas', { className: 'spriteCanvas' });
    const raster = rasterOf(whole);
    const zoom = Math.min(1, 512 / whole.width, 384 / whole.height);
    preview = () => {
      view.width = Math.ceil(whole.width * zoom); view.height = Math.ceil(whole.height * zoom);
      const g = view.getContext('2d');
      g.drawImage(raster, 0, 0, view.width, view.height);
      for (const r of frameRects(body, whole.width, whole.height)) marks(g, { x: r.x * zoom, y: r.y * zoom, zoom });
    };
    preview();
    root.append(el('p', { className: 'muted', textContent: tooLarge }),
      el('div', { className: 'row' }, ...originBox, preciseLabel), animation, el('div', { className: 'spriteScroll' }, view));
  }

  // ---- frames
  const pace = () => Math.max(0.1, Number(body.speed ?? 10));
  function stop() { clearTimeout(timer); timer = 0; }
  function turnPage() { timer = setTimeout(turnPage, 1000 / pace()); goTo((index + 1) % frames.length); }
  function goTo(i) { paint.canvas.settle(); index = i; paint.canvas.setPicture(frames[i]); show(); }
  function ready() { stop(); paint.canvas.settle(); }

  function drawPrevious(g, { zoom }) {
    const before = frames[index - 1];
    if (!faint || timer || !before) return;
    if (ghost?.of !== before) ghost = { of: before, raster: rasterOf(before) };
    g.globalAlpha = 0.3;
    g.drawImage(ghost.raster, 0, 0, before.width * zoom, before.height * zoom);
  }

  /** After every change: a stroke, a change of the frames, or either undone or redone (step). */
  function drawn(step) {
    stop();
    if (step) {                                      // it may belong to another frame than the one shown
      const at = frames.indexOf(step.picture);
      if (at >= 0) index = at;
      showFrame();
    }
    if (!step?.frames) sheet = null;
    if (!sheet) Object.assign(body, sheetFields(frames.length, ...frameSize()));
    if (!sheet || rewritten) { rewritten = true; writer.changed(); }
    ghost = null;
    strip.refresh(frames[index]);
    assets.touch('sprites', name);
    show();
    onChange();
  }
  function showFrame() {
    const { canvas } = paint; const was = canvas.picture; const now = frames[index];
    if (was === now) return;
    canvas.setPicture(now);
    if (was.width !== now.width || was.height !== now.height) canvas.fit();
  }

  /** Other frames, as one undo step. `picture`: the file's picture, when the frames are only cut from it in another way;
   *  `fields`: what the sprite's data says from then on. */
  function reshape(next, at, { picture = null, fields = sheetFields(next.length, next[0].width, next[0].height) } = {}) {
    let other = { frames: next, index: at, sheet: picture, fields };
    const swap = () => {
      const now = { frames, index, sheet, fields: Object.fromEntries(Object.keys(other.fields).map((k) => [k, body[k]])) };
      ({ frames, index, sheet } = other);
      Object.assign(body, other.fields);
      other = now;
    };
    const bytes = [...next.filter((f) => !frames.includes(f)), ...frames.filter((f) => !next.includes(f))].reduce((sum, f) => sum + f.data.length, 0);
    const step = { swap, bytes, frames: true };
    swap();
    paint.canvas.history.record(step);
    drawn(step);
    paint.update();
  }
  function insert(make) {
    ready();
    if (frameSize()[0] * (frames.length + 1) > MAX_STRIP) return;
    reshape(frames.toSpliced(index + 1, 0, make()), index + 1);
  }
  function move(by) {
    ready();
    const next = [...frames];
    [next[index], next[index + by]] = [next[index + by], next[index]];
    reshape(next, index + by);
  }

  /** Cut the whole picture into n equal frames (an imported strip). Nothing is drawn, so the file can stay as it is. */
  function recut(value) {
    ready();
    const picture = sheet ?? joinFrames(frames);
    const n = Math.min(picture.width, Math.max(1, Math.round(Number(value)) || 1));
    const w = Math.floor(picture.width / n);
    if (n === frames.length || w > MAX_SIDE || picture.height > MAX_SIDE) return;
    const fields = { ...sheetFields(n, w, picture.height), width: picture.width, origin_x: half(w), origin_y: half(picture.height) };
    reshape(Array.from({ length: n }, (_, i) => cutFrame(picture, { x: i * w, y: 0, w, h: picture.height })), 0, { picture: sheet, fields });
  }

  async function resize() {
    ready();
    show();
    const [w, h] = frameSize(); const from = frames;
    const asked = await askSize({ width: w, height: h, maxWidth: Math.min(MAX_SIDE, Math.floor(MAX_STRIP / frames.length)), maxHeight: MAX_SIDE });
    if (!asked || !paint || from !== frames || (asked.width === w && asked.height === h)) return;
    reshape(frames.map((f) => (asked.scale ? scalePicture(f, asked.width, asked.height)
      : resizeCanvas(f, asked.width, asked.height, asked.anchorX, asked.anchorY))), index);
  }

  container.replaceChildren(root);
  show();
  return {
    name, paint, refreshAssets() {},
    settle() { if (paint && !paint.canvas.history.open) paint.canvas.settle(); },
    close() {
      stop();
      const closing = paint;
      closing?.canvas.settle();
      paint = null;
      closing?.close();
      root.remove();
      writer?.flush();
    },
  };
}
