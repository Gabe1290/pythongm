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

/**
 * Opens the panel in `container`. index: data/tutorials/index.json.
 * addPictures(files) imports [{name, url}] into the open project. onClose() when the panel is closed.
 */
export function openTutorialPanel(container, index, { language, base = document.baseURI, addPictures, onClose }) {
  const root = new URL('data/tutorials/', base).href;
  let lang = tutorialLanguage(language, Object.keys(index.languages));
  let lesson = 0;
  let page = 0;
  let ticket = 0;

  const el = (tag, props = {}) => Object.assign(document.createElement(tag), props);
  const lessonSelect = el('select', { className: 'lesson', ariaLabel: t('lesson') });
  const langSelect = el('select', { className: 'language', ariaLabel: t('language') });
  const close = el('button', { type: 'button', textContent: t('close') });
  const note = el('p', { className: 'muted', textContent: t('tutorialNote') });
  const pictures = el('button', { type: 'button', className: 'pictures', textContent: t('addPictures') });
  const frame = el('iframe', { title: t('lesson') });
  frame.setAttribute('sandbox', '');
  const prev = el('button', { type: 'button', textContent: t('previous') });
  const next = el('button', { type: 'button', textContent: t('next') });
  const where = el('span', { className: 'where' });
  const row = (...items) => { const d = el('div', { className: 'row' }); d.append(...items); return d; };
  container.replaceChildren(row(lessonSelect, langSelect, close), note, pictures, frame, row(prev, where, next));

  for (const code of Object.keys(index.languages)) langSelect.append(el('option', { value: code, textContent: code.toUpperCase() }));
  langSelect.value = lang;
  const lessons = () => index.languages[lang];

  function fillLessons() {
    lessonSelect.replaceChildren(...lessons().map((l, i) => el('option', { value: String(i), textContent: l.title })));
    lessonSelect.value = String(lesson);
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
    frame.srcdoc = html ? withBase(html, root) : `<p>${t('lessonMissing')}</p>`;
  }

  lessonSelect.addEventListener('change', () => { lesson = Number(lessonSelect.value); page = 0; show(); });
  langSelect.addEventListener('change', () => { lang = langSelect.value; fillLessons(); show(); });
  prev.addEventListener('click', () => { page--; show(); });
  next.addEventListener('click', () => { page++; show(); });
  close.addEventListener('click', () => onClose());
  pictures.addEventListener('click', () => {
    const { folder } = lessons()[lesson];
    addPictures((index.pictures[folder] || []).map((name) => ({ name, url: `${root}pictures/${folder}/${name}` })));
  });
  fillLessons();
  show();
  return { close() { ticket++; container.replaceChildren(); } };
}
