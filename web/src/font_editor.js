// The font tab: the desktop's font editor (editors/font_editor.py) in the browser. A font asset is a reference to
// a font installed on the computer -- a family name, a size, bold and italic -- not a file, so there is nothing to
// draw or import: four fields and a sample line that shows them. Other keys of the asset (charset, created...)
// are kept as they are, as the desktop does.

import { t } from './i18n.js';

/** Families every computer is likely to have (the box still takes any name). */
export const COMMON_FAMILIES = ['Arial', 'Verdana', 'Tahoma', 'Trebuchet MS', 'Georgia', 'Times New Roman',
  'Courier New', 'Comic Sans MS', 'Impact'];
export const MIN_SIZE = 4;
export const MAX_SIZE = 200;                       // the desktop's spin box range

/** The four fields as the desktop saves them (FontEditor.get_data): a blank family is Arial, the size an integer
 *  within MIN_SIZE..MAX_SIZE (a value that is not a number keeps `fallback`). */
export function fontFields({ family, size, bold, italic }, fallback = 12) {
  const n = Math.round(Number(size));
  return {
    font_name: String(family ?? '').trim() || 'Arial',
    size: Number.isFinite(n) && String(size).trim() !== '' ? Math.min(MAX_SIZE, Math.max(MIN_SIZE, n)) : fallback,
    bold: Boolean(bold),
    italic: Boolean(italic),
  };
}

/** The CSS font shorthand for a font asset (the sample line). */
export function cssFont(body) {
  const f = fontFields({ family: body.font_name, size: body.size ?? 12, bold: body.bold, italic: body.italic });
  return `${f.italic ? 'italic ' : ''}${f.bold ? 'bold ' : ''}${f.size}px "${f.font_name.replace(/["\\]/g, '')}", sans-serif`;
}

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

/** Returns { name, refreshAssets(), settle(), close() }, like the other editors. */
export function openFontEditor(project, assets, name, container, { onChange = () => {} } = {}) {
  const body = assets.get('fonts', name);
  if (!body) throw new Error(`no font called ${name}`);

  const family = el('input', { type: 'text', value: body.font_name || 'Arial', className: 'fontFamily' });
  family.setAttribute('list', 'fontFamilies');
  const families = el('datalist', { id: 'fontFamilies' }, ...COMMON_FAMILIES.map((f) => el('option', { value: f })));
  const size = el('input', { type: 'number', min: MIN_SIZE, max: MAX_SIZE, step: 1, value: body.size ?? 12, className: 'fontSize' });
  const bold = el('input', { type: 'checkbox', checked: Boolean(body.bold), className: 'fontBold' });
  const italic = el('input', { type: 'checkbox', checked: Boolean(body.italic), className: 'fontItalic' });
  const sample = el('p', { className: 'fontSample', textContent: t('fontSample') });

  function showSample() { sample.style.font = cssFont(body); }

  function save() {
    const fields = fontFields({ family: family.value, size: size.value, bold: bold.checked, italic: italic.checked }, body.size ?? 12);
    if (Object.entries(fields).every(([k, v]) => body[k] === v)) { showSample(); return; }
    Object.assign(body, fields);
    if (!('charset' in body)) body.charset = 'ascii';       // the desktop adds it on save too
    assets.touch('fonts', name);
    showSample();
    onChange();
  }
  family.addEventListener('change', save);
  size.addEventListener('change', () => { save(); size.value = body.size; });
  bold.addEventListener('change', save);
  italic.addEventListener('change', save);

  const row = (text, input) => el('label', { className: 'fontRow' }, el('span', { textContent: text }), input);
  const root = el('div', { className: 'fontEditor' },
    row(t('fontFamily'), family), families, row(t('fontSize'), size),
    el('label', { className: 'fontRow' }, bold, el('span', { textContent: t('fontBold') })),
    el('label', { className: 'fontRow' }, italic, el('span', { textContent: t('fontItalic') })),
    sample);
  showSample();
  container.replaceChildren(root);

  return {
    name,
    refreshAssets() {},
    settle() {},
    close() { root.remove(); },
  };
}
