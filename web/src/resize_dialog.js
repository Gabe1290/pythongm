// The desktop's Resize / Scale window (ResizeCanvasDialog): stretch the picture, or keep it and add or crop space.

import { t } from './i18n.js';

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}
const ARROWS = ['↖', '↑', '↗', '←', '•', '→', '↙', '↓', '↘'];

/** Resolves to { width, height, scale, anchorX, anchorY } (anchors 0, 0.5 or 1), or null when cancelled. */
export function askSize({ width, height, maxWidth, maxHeight }) {
  return new Promise((resolve) => {
    const number = (value, max) => el('input', { type: 'number', min: 1, max, value, required: true });
    const w = number(width, maxWidth); const h = number(height, maxHeight);
    const mode = (value, text, checked) => el('label', {}, el('input', { type: 'radio', name: 'resizeMode', value, checked }), ` ${text}`);
    const anchors = el('fieldset', { className: 'anchors', hidden: true }, el('legend', { textContent: t('resizeAnchor') }),
      ...ARROWS.map((arrow, i) => el('label', {}, el('input', { type: 'radio', name: 'resizeAnchor', value: i, checked: i === 0 }), arrow)));
    const cancel = el('button', { type: 'button', textContent: t('cancel'), onclick: () => dialog.close() });
    const form = el('form', { method: 'dialog' },
      el('h2', { textContent: t('resizeTitle') }),
      el('p', { className: 'muted', textContent: t('resizeNow', { w: width, h: height }) }),
      mode('scale', t('resizeScale'), true), mode('canvas', t('resizeCanvas'), false),
      el('p', { className: 'row' }, el('label', {}, `${t('paneWidth')} `, w), el('label', {}, `${t('paneHeight')} `, h)),
      anchors,
      el('p', { className: 'row' }, el('button', { type: 'submit', value: 'ok', textContent: t('ok') }), cancel));
    const dialog = el('dialog', { className: 'resizeDialog' }, form);
    dialog.setAttribute('aria-label', t('resizeTitle'));
    form.addEventListener('change', () => { anchors.hidden = form.elements.resizeMode.value !== 'canvas'; });
    dialog.addEventListener('keydown', (ev) => ev.stopPropagation());           // Escape closes this window and nothing else
    dialog.addEventListener('close', () => {
      const i = Number(form.elements.resizeAnchor.value);
      dialog.remove();
      resolve(dialog.returnValue !== 'ok' ? null : {
        width: Number(w.value), height: Number(h.value), scale: form.elements.resizeMode.value === 'scale', anchorX: (i % 3) / 2, anchorY: Math.floor(i / 3) / 2,
      });
    });
    document.body.append(dialog);
    dialog.showModal();
    w.select();
  });
}
