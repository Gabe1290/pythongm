// A script tab: the script's Python code in a plain text box, as the desktop's script editor
// (editors/script_editor.py). Only `code` is edited; every other field of the project.json entry is kept.
// Execute Script runs the code on the desktop and in a browser (HTML5 engine, through Pyodide).
import { t } from './i18n.js';

export const INDENT = '    ';

const el = (tag, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
};

/** Insert text at the caret through the browser's own editing, so Ctrl+Z still undoes it. */
function insertText(area, text) {
  area.focus();
  if (!document.execCommand?.('insertText', false, text)) area.setRangeText(text, area.selectionStart, area.selectionEnd, 'end');
}

/** Shift+Tab: remove up to one indent from the start of the caret's line. Returns whether anything was removed. */
export function outdentedLine(value, caret) {
  const start = value.lastIndexOf('\n', caret - 1) + 1;
  let n = 0;
  while (n < INDENT.length && value[start + n] === ' ') n++;
  return n ? { start, end: start + n } : null;
}

export function openScriptEditor(project, assets, name, container, { onChange = () => {} } = {}) {
  const body = assets.get('scripts', name);
  if (!body) throw new Error(`no script called ${name}`);

  const hint = el('p', { className: 'muted scriptHint', textContent: t('scriptHint') });
  const area = el('textarea', { className: 'scriptCode', value: typeof body.code === 'string' ? body.code : '', spellcheck: false });
  area.setAttribute('wrap', 'off');
  area.setAttribute('autocapitalize', 'off');
  area.setAttribute('autocomplete', 'off');
  area.setAttribute('aria-label', t('editingScript', { name }));

  area.addEventListener('input', () => {
    if (body.code === area.value) return;
    body.code = area.value;
    if (!('language' in body)) body.language = 'python';    // the desktop adds it on save too
    assets.touch('scripts', name);
    onChange();
  });

  // Tab indents (Python needs it); Esc, then Tab, leaves the box so the keyboard is never trapped in it.
  let leaving = false;
  area.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape') { leaving = true; return; }
    if (ev.key !== 'Tab' || leaving || ev.ctrlKey || ev.altKey || ev.metaKey) { leaving = false; return; }
    ev.preventDefault();
    if (!ev.shiftKey) { insertText(area, INDENT); return; }
    const cut = outdentedLine(area.value, area.selectionStart);
    if (!cut) return;
    const caret = area.selectionStart;
    area.setSelectionRange(cut.start, cut.end);
    insertText(area, '');
    const back = Math.max(cut.start, caret - (cut.end - cut.start));
    area.setSelectionRange(back, back);
  });

  const root = el('div', { className: 'scriptEditor' }, hint, area);
  container.replaceChildren(root);

  return {
    name,
    refreshAssets() {},
    settle() {},
    close() { root.remove(); },
  };
}
