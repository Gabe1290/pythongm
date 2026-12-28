// The lessons (data/tutorials/, generated from Tutorials/ and, where rewritten for this editor, web/lessons/)
// beside the editor.
// A page is shown in a sandboxed iframe with no scripts; its own styles apply to it alone.

import { t } from './i18n.js';

/** The lesson language: the wanted one if the lessons exist in it, else English (as on the desktop). */
export function tutorialLanguage(wanted, languages) {
  const code = String(wanted || '').toLowerCase().split(/[-_]/)[0];
  return languages.includes(code) ? code : 'en';
}

/** The page's HTML with a <base> so that its relative pictures are found. */
export function withBase(html, href) {
  const tag = `<base href="${href.replace(/"/g, '%22')}">`;
  return /<head[^>]*>/i.test(html) ? html.replace(/<head[^>]*>/i, (head) => head + tag) : tag + html;
}

export const ZOOM_MIN = 60;
export const ZOOM_MAX = 200;
export const ZOOM_STEP = 10;
export const ZOOM_DEFAULT = 100;
const ZOOM_KEY = 'pygm-web-lesson-zoom';

/** A text-size percentage as the panel uses it: a multiple of the step, within the limits; the default for anything else. */
export function clampZoom(value) {
  if (value === null || value === undefined || value === '') return ZOOM_DEFAULT;
  const n = Math.round(Number(value) / ZOOM_STEP) * ZOOM_STEP;
  return Number.isFinite(n) ? Math.max(ZOOM_MIN, Math.min(ZOOM_MAX, n)) : ZOOM_DEFAULT;
}

/** The page's HTML scaled to `percent` of its size (the page's own styles are kept; 100 changes nothing). */
export function withZoom(html, percent) {
  if (percent === ZOOM_DEFAULT) return html;
  const tag = `<style>html{zoom:${percent / 100}}</style>`;
  return /<head[^>]*>/i.test(html) ? html.replace(/<head[^>]*>/i, (head) => head + tag) : tag + html;
}

function savedZoom() {
  try { return clampZoom(localStorage.getItem(ZOOM_KEY)); } catch { return ZOOM_DEFAULT; }
}

function saveZoom(percent) {
  try { localStorage.setItem(ZOOM_KEY, String(percent)); } catch { /* private window: the size just is not remembered */ }
}

/**
 * Opens the panel in `container`. index: data/tutorials/index.json.
 * addPictures(files) imports [{name, url}] into the open project. onClose() when the panel is closed.
 * onHide(): "Back to the editor" on a phone, where the lesson covers the editor (mobile U5); the button and the
 * phone tip only show there (index.html's CSS).
 */
export function openTutorialPanel(container, index, { language, base = document.baseURI, addPictures, onClose, onHide = () => {} }) {
  const root = new URL('data/tutorials/', base).href;
  let lang = tutorialLanguage(language, Object.keys(index.languages));
  let lesson = 0;
  let page = 0;
  let ticket = 0;
  let zoom = savedZoom();
  let pageHtml = '';

  const el = (tag, props = {}) => Object.assign(document.createElement(tag), props);
  const lessonSelect = el('select', { className: 'lesson', ariaLabel: t('lesson') });
  const langSelect = el('select', { className: 'language', ariaLabel: t('language') });
  const close = el('button', { type: 'button', textContent: t('close') });
  const note = el('p', { className: 'muted desktopNote', textContent: t('tutorialNote') });
  const toEditor = el('button', { type: 'button', className: 'toEditor', textContent: t('lessonToEditor') });
  const phoneTip = el('p', { className: 'muted phoneTip', textContent: t('lessonPhoneTip') });
  const pictures = el('button', { type: 'button', className: 'pictures', textContent: t('addPictures') });
  const frame = el('iframe', { title: t('lesson') });
  frame.setAttribute('sandbox', '');
  const smaller = el('button', { type: 'button', className: 'zoom-out', textContent: '\u2212', title: t('textSmaller') });
  const larger = el('button', { type: 'button', className: 'zoom-in', textContent: '+', title: t('textLarger') });
  smaller.setAttribute('aria-label', t('textSmaller'));
  larger.setAttribute('aria-label', t('textLarger'));
  const zoomLabel = el('span', { className: 'zoom-label' });
  const prev = el('button', { type: 'button', textContent: t('previous') });
  const next = el('button', { type: 'button', textContent: t('next') });
  const where = el('span', { className: 'where' });
  const row = (...items) => { const d = el('div', { className: 'row' }); d.append(...items); return d; };
  container.replaceChildren(row(lessonSelect, langSelect, close), row(toEditor), phoneTip, note, pictures, row(smaller, zoomLabel, larger), frame, row(prev, where, next));

  for (const code of Object.keys(index.languages)) langSelect.append(el('option', { value: code, textContent: code.toUpperCase() }));
  langSelect.value = lang;
  const lessons = () => index.languages[lang];

  function fillLessons() {
    lessonSelect.replaceChildren(...lessons().map((l, i) => el('option', { value: String(i), textContent: l.title })));
    lessonSelect.value = String(lesson);
  }

  /** Puts the current page in the frame at the chosen text size (the sandbox stops us touching its document, so it is reloaded). */
  function render() {
    smaller.disabled = zoom <= ZOOM_MIN;
    larger.disabled = zoom >= ZOOM_MAX;
    zoomLabel.textContent = `${zoom}%`;
    frame.srcdoc = pageHtml ? withZoom(withBase(pageHtml, root), zoom) : `<p>${t('lessonMissing')}</p>`;
  }

  function setZoom(percent) {
    const next = clampZoom(percent);
    if (next === zoom) return;
    zoom = next;
    saveZoom(zoom);
    render();
  }

  async function show() {
    const current = lessons()[lesson];
    page = Math.max(0, Math.min(page, current.pages.length - 1));
    pictures.hidden = !(index.pictures[current.folder] || []).length;
    note.hidden = Boolean(current.web);                          // a lesson written for this editor
    prev.disabled = page === 0;
    next.disabled = page === current.pages.length - 1;
    where.textContent = t('pageOf', { n: page + 1, total: current.pages.length });
    const mine = ++ticket;
    let html;
    try {
      const r = await fetch(`${root}${lang}/${current.folder}/${current.pages[page]}`);
      if (!r.ok) throw new Error(r.status);
      html = await r.text();
    } catch { html = ''; }
    if (mine !== ticket) return;                                   // another page was asked for meanwhile
    pageHtml = html;
    render();
  }

  lessonSelect.addEventListener('change', () => { lesson = Number(lessonSelect.value); page = 0; show(); });
  langSelect.addEventListener('change', () => { lang = langSelect.value; fillLessons(); show(); });
  smaller.addEventListener('click', () => setZoom(zoom - ZOOM_STEP));
  larger.addEventListener('click', () => setZoom(zoom + ZOOM_STEP));
  prev.addEventListener('click', () => { page--; show(); });
  next.addEventListener('click', () => { page++; show(); });
  close.addEventListener('click', () => onClose());
  toEditor.addEventListener('click', () => onHide());
  pictures.addEventListener('click', () => {
    const { folder } = lessons()[lesson];
    addPictures((index.pictures[folder] || []).map((name) => ({ name, url: `${root}pictures/${folder}/${name}` })));
  });
  fillLessons();
  show();
  return { close() { ticket++; container.replaceChildren(); } };
}
