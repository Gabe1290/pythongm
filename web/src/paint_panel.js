// The drawing editor around paint_canvas.js: the desktop's tools and colours on the left, commands above.
// Used by the sprite editor and the background editor, which add their own settings to `side` and `below`.

import { t } from './i18n.js';
import { PAINT_ICONS } from './icons.js';
import { createPaintCanvas } from './paint_canvas.js';

// editors/sprite_editor/color_palette.py DEFAULT_COLORS
export const COLORS = ['#000000', '#ffffff', '#ff0000', '#00ff00', '#0000ff', '#ffff00', '#ff00ff', '#00ffff',
  '#808080', '#c0c0c0', '#800000', '#008000', '#000080', '#808000', '#800080', '#008080'];
export const TOOLS = ['pencil', 'eraser', 'color_picker', 'fill', 'line', 'rectangle', 'ellipse', 'select'];

const hex = ([r, g, b]) => `#${[r, g, b].map((v) => v.toString(16).padStart(2, '0')).join('')}`;
const rgb = (text) => [1, 3, 5].map((i) => parseInt(text.slice(i, i + 2), 16));

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

export function createPaintEditor({ picture, onChange = () => {}, overlay = null, underlay = null }) {
  const options = { size: 1, filled: false };
  let ready = false;
  const canvas = createPaintCanvas({
    picture, options, overlay, underlay, onChange, label: t('paintArea'),
    onPick: (color) => showColor(color),
    onTool: () => update(),
    onState: () => { if (ready) update(); },
  });

  const iconButton = (icon, title, onclick) => {
    const b = el('button', { type: 'button', className: 'paintButton', title, onclick });
    b.innerHTML = PAINT_ICONS[icon];                 // fixed strings
    b.setAttribute('aria-label', title);
    return b;
  };
  const command = (icon, title, run) => iconButton(icon, title, () => { run(); canvas.canvas.focus({ preventScroll: true }); });

  const toolButtons = new Map(TOOLS.map((id) => {
    const b = command(id, `${t('paintName_' + id)} – ${t('paintHint_' + id)}`, () => { canvas.setTool(id); });
    b.dataset.tool = id;
    return [id, b];
  }));
  const size = el('input', { type: 'number', min: 1, max: 16, value: 1, className: 'paintSize', title: t('paintSizeHint') });
  size.addEventListener('change', () => { size.value = options.size = Math.min(16, Math.max(1, Math.round(Number(size.value)) || 1)); canvas.redraw(); });
  const filled = el('input', { type: 'checkbox', className: 'paintFilled' });
  filled.addEventListener('change', () => { options.filled = filled.checked; });

  const color = el('input', { type: 'color', value: '#000000', className: 'paintColor' });
  const opacity = el('input', { type: 'range', min: 0, max: 255, value: 255, className: 'paintOpacity' });
  const share = el('output', { className: 'muted' });
  const useColor = () => { canvas.setColor([...rgb(color.value), Number(opacity.value)]); share.textContent = `${Math.round(opacity.value / 2.55)} %`; };
  function showColor(c) { color.value = hex(c); opacity.value = c[3]; useColor(); }
  color.addEventListener('input', useColor);
  opacity.addEventListener('input', useColor);
  const swatches = COLORS.map((c) => {
    const b = el('button', { type: 'button', className: 'paintSwatch', title: c, onclick: () => showColor([...rgb(c), 255]) });
    b.style.background = c;
    b.setAttribute('aria-label', c);
    return b;
  });

  const undo = command('undo', `${t('undo')} (Ctrl+Z)`, canvas.undo);
  const redo = command('redo', `${t('redo')} (Ctrl+Y)`, canvas.redo);
  const copy = command('copy', `${t('paintCopy')} (Ctrl+C)`, canvas.copy);
  const cut = command('cut', `${t('paintCut')} (Ctrl+X)`, canvas.cut);
  const paste = command('paste', `${t('paintPaste')} (Ctrl+V)`, canvas.paste);
  const remove = command('remove', t('delete'), canvas.remove);
  const all = command('selectAll', `${t('paintSelectAll')} (Ctrl+A)`, canvas.selectAll);
  const mirrorH = command('mirrorH', t('paintMirrorH'), () => canvas.mirror('h'));
  const mirrorV = command('mirrorV', t('paintMirrorV'), () => canvas.mirror('v'));
  const grid = command('grid', t('paintGrid'), () => { canvas.grid = !canvas.grid; update(); });
  const smaller = command('zoomOut', `${t('paintZoomOut')} (-)`, () => canvas.zoomBy(-1));
  const larger = command('zoomIn', `${t('paintZoomIn')} (+)`, () => canvas.zoomBy(1));
  const zoom = el('output', { className: 'paintZoom' });
  const names = { undo, redo, copy, cut, paste, remove, selectAll: all, mirrorH, mirrorV, grid, zoomOut: smaller, zoomIn: larger };
  for (const [name, b] of Object.entries(names)) b.dataset.command = name;

  const group = (...items) => el('span', { className: 'paintGroup' }, ...items);
  const labelled = (text, input) => el('label', {}, el('span', { textContent: text }), input);
  const bar = el('div', { className: 'paintBar' }, group(undo, redo), group(copy, cut, paste, remove, all),
    group(mirrorH, mirrorV), group(grid, smaller, zoom, larger));
  // On a phone (docs/WEB_MOBILE_LAYOUT_PLAN.md D7) the tools and the colours are two strips above the drawing,
  // and the settings fold behind "More" (index.html's CSS; the button only shows there).
  const more = el('button', { type: 'button', className: 'paintMore' });
  more.setAttribute('aria-expanded', 'false');
  const showMore = (open) => {
    if (open) side.dataset.more = ''; else delete side.dataset.more;
    more.setAttribute('aria-expanded', String(open));
    more.textContent = `${t('paintMore')} ${open ? '▾' : '▸'}`;
  };
  more.addEventListener('click', () => showMore(!('more' in side.dataset)));
  const side = el('div', { className: 'paintSide' },
    el('div', { className: 'paintTools' }, ...toolButtons.values()),
    labelled(t('paintSize'), size), labelled(t('paintFilled'), filled),
    el('div', { className: 'paintSwatches' }, ...swatches),
    labelled(t('paintColor'), color), labelled(t('paintOpacity'), opacity), share, more);
  const below = el('div', { className: 'paintBelow' });
  const element = el('div', { className: 'paintEditor' }, side, el('div', { className: 'paintMain' }, bar, canvas.element, below));

  function update() {
    for (const [id, b] of toolButtons) b.setAttribute('aria-pressed', String(id === canvas.tool));
    undo.disabled = !canvas.canUndo; redo.disabled = !canvas.canRedo;
    copy.disabled = cut.disabled = remove.disabled = !canvas.hasSelection;
    paste.disabled = !canvas.canPaste;
    grid.setAttribute('aria-pressed', String(canvas.grid));
    zoom.textContent = `${canvas.zoom}x`;
  }
  useColor();
  showMore(false);
  ready = true;
  update();
  /** One more button in the bar, for what only one of the editors can do. */
  const addCommand = (icon, title, run) => { const b = iconButton(icon, title, run); b.dataset.command = icon; bar.append(group(b)); };
  return { element, side, bar, below, canvas, update, addCommand, close() { canvas.close(); element.remove(); } };
}
