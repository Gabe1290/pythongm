// The page: open a project zip, show what is in it, keep an autosaved draft, save it back as a zip.
// (Editors arrive in later units; this is the load/save/safety skeleton they plug into.)

import { Project, ProjectError, ProjectTooNewError } from './project.js';
import { ZipError } from './zip.js';
import { SUPPORTED_FORMAT } from './project_format.js';
import { DraftStore, createAutosaver, openBrowserBackend } from './store.js';
import { t } from './i18n.js';

const $ = (id) => document.getElementById(id);
const state = { project: null, store: null, autosaver: null };

function say(text, kind = 'info') {
  const el = $('status');
  el.textContent = text;
  el.dataset.kind = kind;
}

function describeError(e) {
  if (e instanceof ProjectTooNewError) return t('tooNew', { fmt: e.fmt.join('.'), max: SUPPORTED_FORMAT.join('.') });
  if (e instanceof ProjectError) {
    return { 'no-project': t('noProjectJson'), ambiguous: t('ambiguous'), 'bad-json': t('badJson') }[e.code] ?? e.message;
  }
  if (e instanceof ZipError) return t('badZip', { detail: e.message });
  return t('readError');
}

function render() {
  const p = state.project;
  $('save').disabled = !p;
  if (!p) { $('summary').textContent = t('noProject'); $('dirty').textContent = ''; return; }
  const counts = Object.entries(p.assetCounts()).filter(([, n]) => n > 0).map(([k, n]) => `${n} ${k}`).join(', ');
  $('summary').textContent = t('summary', { name: p.name, counts: counts || t('noAssets') });
  $('dirty').textContent = p.dirty ? t('unsaved') : '';
}

function setProject(project) {
  state.project = project;
  project.onChange(() => { render(); state.autosaver?.notify(); });
  $('recover').hidden = true;
  render();
}

async function openFile(file) {
  if (state.project?.dirty && !window.confirm(t('discardChanges'))) return;
  try {
    const project = await Project.fromZip(await file.arrayBuffer());
    setProject(project);
    say('');
    await state.autosaver?.flush();          // the opened project becomes the draft straight away
  } catch (e) {
    say(describeError(e), 'error');          // state.project is left exactly as it was
  }
}

async function saveZip() {
  const p = state.project;
  if (!p) return;
  const bytes = await p.toZip();
  const url = URL.createObjectURL(new Blob([bytes], { type: 'application/zip' }));
  const a = document.createElement('a');
  a.href = url; a.download = p.zipFileName;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
  p.markSaved();
  render();
  say(t('saved', { file: p.zipFileName }));
}

async function offerRecovery() {
  const draft = await state.store.peek();
  if (!draft) return;
  $('recoverText').textContent = t('recoverText', { name: draft.name, when: new Date(draft.savedAt).toLocaleString() });
  $('recover').hidden = false;
}

async function init() {
  $('title').textContent = t('title');
  $('open').textContent = t('open'); $('save').textContent = t('save');
  $('dropHint').textContent = t('dropHint'); $('note').textContent = t('keepsInBrowser');
  $('recoverTitle').textContent = t('recoverTitle');
  $('restore').textContent = t('recover'); $('discard').textContent = t('discard');

  const backend = await openBrowserBackend();
  state.store = new DraftStore(backend);
  state.autosaver = createAutosaver(state.store, () => state.project,
    { onResult: (r) => { $('autosave').textContent = r.ok ? t('autosaveOn') : t('autosaveOff'); } });
  $('autosave').textContent = state.store.available ? t('autosaveOn') : t('autosaveOff');

  $('file').addEventListener('change', (ev) => { if (ev.target.files[0]) openFile(ev.target.files[0]); ev.target.value = ''; });
  $('open').addEventListener('click', () => $('file').click());
  $('save').addEventListener('click', saveZip);
  document.addEventListener('dragover', (ev) => ev.preventDefault());
  document.addEventListener('drop', (ev) => { ev.preventDefault(); const f = ev.dataTransfer?.files?.[0]; if (f) openFile(f); });
  $('restore').addEventListener('click', async () => {
    try { const draft = await state.store.load(); draft.dirty = true; setProject(draft); say(''); } catch (e) { say(describeError(e), 'error'); }
  });
  $('discard').addEventListener('click', async () => { await state.store.clear(); $('recover').hidden = true; });
  window.addEventListener('beforeunload', (ev) => { if (state.project?.dirty) { ev.preventDefault(); ev.returnValue = ''; } });

  render();
  await offerRecovery();
  window.pygmWeb = state;   // handle for the browser test
}

init();
