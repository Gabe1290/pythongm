// Sprite settings (not a drawing tool): number of frames in a strip, animation speed, origin.

import { setAnimation, setOrigin, refreshThumbnail } from './asset_import.js';
import { loadImage } from './room_editor.js';
import { t } from './i18n.js';

export async function openSpriteEditor(project, assets, name, container, { onChange = () => {}, thumbnail } = {}) {
  const body = assets.get('sprites', name);
  if (!body) throw new Error(`no sprite called ${name}`);
  const image = await loadImage(project, body.file_path);
  if (!image) throw new Error(t('spriteNoImage', { file: body.file_path || '?' }));

  const root = document.createElement('div');
  root.className = 'spriteEditor';
  const field = (label, value, apply) => {
    const l = document.createElement('label');
    const input = document.createElement('input');
    input.type = 'number'; input.min = '0'; input.value = value;
    input.addEventListener('change', () => { apply(input.value); });
    l.append(`${label} `, input);
    return { l, input };
  };
  const changed = () => { show(); onChange(); };
  const frames = field(t('frames'), 1, (v) => {
    setAnimation(assets, name, { frames: v });
    changed();
    refreshThumbnail(assets, name, thumbnail);
  });
  const speed = field(t('speed'), 0, (v) => { setAnimation(assets, name, { speed: v }); changed(); });
  const ox = field(t('originX'), 0, (v) => { setOrigin(assets, name, v, body.origin_y); changed(); });
  const oy = field(t('originY'), 0, (v) => { setOrigin(assets, name, body.origin_x, v); changed(); });
  const preset = (text, point) => {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = text;
    b.addEventListener('click', () => { setOrigin(assets, name, ...point()); changed(); });
    return b;
  };
  const row = document.createElement('div');
  row.className = 'row';
  row.append(frames.l, speed.l);
  const origin = document.createElement('div');
  origin.className = 'row';
  origin.append(ox.l, oy.l,
    preset(t('originCenter'), () => [Math.floor(body.frame_width / 2), Math.floor(body.frame_height / 2)]),
    preset(t('originTopLeft'), () => [0, 0]));
  const hint = document.createElement('p');
  hint.className = 'muted'; hint.textContent = t('originHint');
  const size = document.createElement('p');
  size.className = 'muted';
  const scroll = document.createElement('div');
  scroll.className = 'spriteScroll';
  const canvas = document.createElement('canvas');
  canvas.className = 'spriteCanvas';
  scroll.append(canvas);
  root.append(row, origin, hint, size, scroll);
  container.replaceChildren(root);

  let zoom = 1;
  function show() {
    const w = body.width || image.width; const h = body.height || image.height;
    const n = Number(body.frames) || 1;
    const fw = body.frame_width || w; const fh = body.frame_height || h;
    frames.input.value = n; speed.input.value = body.speed ?? 10;
    ox.input.value = body.origin_x ?? 0; oy.input.value = body.origin_y ?? 0;
    size.textContent = t('spriteSize', { w, h, fw, fh });
    zoom = Math.max(1, Math.min(8, Math.floor(512 / w), Math.floor(384 / h)));
    canvas.width = w * zoom; canvas.height = h * zoom;
    const g = canvas.getContext('2d');
    g.imageSmoothingEnabled = false;
    g.drawImage(image, 0, 0, w * zoom, h * zoom);
    g.lineWidth = 1;
    g.strokeStyle = '#e0007a';
    for (let i = 1; i < n; i++) { g.beginPath(); g.moveTo(i * fw * zoom + 0.5, 0); g.lineTo(i * fw * zoom + 0.5, h * zoom); g.stroke(); }
    for (let i = 0; i < n; i++) {                              // the origin, shown on every frame
      const x = (i * fw + (body.origin_x || 0)) * zoom; const y = (body.origin_y || 0) * zoom;
      g.strokeStyle = '#000'; g.lineWidth = 3; cross(g, x, y);
      g.strokeStyle = '#fff'; g.lineWidth = 1; cross(g, x, y);
    }
  }
  function cross(g, x, y) { g.beginPath(); g.moveTo(x - 7, y); g.lineTo(x + 7, y); g.moveTo(x, y - 7); g.lineTo(x, y + 7); g.stroke(); }

  canvas.addEventListener('pointerdown', (ev) => {
    const r = canvas.getBoundingClientRect();
    const px = (ev.clientX - r.left) * (canvas.width / r.width) / zoom;
    const py = (ev.clientY - r.top) * (canvas.height / r.height) / zoom;
    const fw = body.frame_width || image.width;
    const frame = Math.min((Number(body.frames) || 1) - 1, Math.floor(px / fw));
    setOrigin(assets, name, px - frame * fw, py);
    changed();
  });
  show();

  return { name, refreshAssets() {}, close() { root.remove(); } };
}
