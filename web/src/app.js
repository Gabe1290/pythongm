// The page: open a project zip, show what is in it, keep an autosaved draft, save it back as a zip.
// (Editors arrive in later units; this is the load/save/safety skeleton they plug into.)

import { Project, ProjectError, ProjectTooNewError } from './project.js';
import { ZipError } from './zip.js';
import { SUPPORTED_FORMAT } from './project_format.js';
import { DraftStore, createAutosaver, openBrowserBackend } from './store.js';
import { AssetError, KINDS } from './assets.js';
import { exportGame, play } from './play.js';
import { openObjectEditor } from './object_editor.js';
import { openListEditor } from './list_editor.js';
import { openRoomEditor } from './room_editor.js';
import { openSpriteEditor } from './sprite_editor.js';
import { openBackgroundEditor } from './background_editor.js';
import { openFontEditor } from './font_editor.js';
import { openScriptEditor } from './script_editor.js';
import { ACCEPT, IMAGE_TYPES, drawNewBackground, drawNewSprite, importFile, kindOfFile } from './asset_import.js';
import { browserProbe, browserThumbnail } from './image_probe.js';
import { newProject } from './new_project.js';
import { openTutorialPanel } from './tutorial_panel.js';
import { setupPanes } from './panes.js';
import { setupTheme, THEMES } from './theme.js';
import { setupDrawers } from './drawers.js';
import { setupPhoneToolbar } from './phone_toolbar.js';
import { ICONS } from './icons.js';
import { renderTree, TREE_ORDER } from './asset_tree.js';
import { validateNewAssetName } from './asset_name.js';
import { parentChoices } from './object_parent.js';
import { nonSolidStops } from './solid_check.js';
import { t, tn, setLanguage, getLanguage, pickLanguage, LANGUAGES, LANGUAGE_NAMES } from './i18n.js';
import { blocklyActions, listActions, localEvents } from './localize.js';
import { registerWorker, watchForUpdate, applyUpdate, offlineStatus, watchOffline } from './offline.js';
import { pythonOfflineState, downloadPython } from './python_offline.js';

const $ = (id) => document.getElementById(id);
const state = { theme: null, drawers: null, tabs: [], activeTab: null, unsaved: new Set(), tree: { selected: null, collapsed: new Set(), filter: '' }, pictures: new Map(), panes: null, project: null, store: null, autosaver: null, actions: [], actionsReady: null, game: null, editions: null, events: null, editor: null, editTicket: 0, tutorial: null, overlay: null, picturesAs: 'sprites' };
const LANGUAGE_KEY = 'pygm-web-language';
const CREATABLE = ['objects', 'rooms', 'scripts', 'fonts'];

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
  $('play').disabled = !p;
  $('exportGame').disabled = !p;
  $('import').disabled = !p;
  renderObjectProps();
  if (!p) { $('summary').textContent = t('noProject'); $('dirty').textContent = ''; renderAssets(); renderProperties(); renderTabs(); return; }
  const counts = Object.entries(p.assetCounts()).filter(([, n]) => n > 0).map(([k, n]) => countText(k, n)).join(', ');
  $('summary').textContent = t('summary', { name: p.name, counts: counts || t('noAssets') });
  $('dirty').textContent = p.dirty ? t('unsaved') : '';
  renderAssets();
  renderProperties();
  renderTabs();
}

function assetsOf(p) { return p.assets({ actions: state.actions }); }

/** "3 objects" in the interface language; a kind without a translation keeps its key. */
function countText(kind, n) {
  const key = `count_${kind}`;
  const text = tn(key, n);
  return text === key ? `${n} ${kind}` : text;
}

function renderAssets() {
  const box = $('assets');
  const p = state.project;
  $('assetFilter').disabled = !p;
  if (!p) { box.replaceChildren(); return; }
  const assets = assetsOf(p);
  const OPENERS = { objects: editObject, rooms: editRoom, sprites: editSprite, backgrounds: editBackground, scripts: editScript, fonts: editFont };
  renderTree(box, {
    kinds: TREE_ORDER,
    names: (kind) => assets.names(kind),
    title: (kind) => t('kind_' + kind),
    picture: (kind, name) => pictureOf(p, assets, kind, name),
    canOpen: (kind) => Boolean(OPENERS[kind]),
    canAdd: (kind) => CREATABLE.includes(kind) || ['sprites', 'backgrounds', 'sounds'].includes(kind),
    state: state.tree,
    onOpen: (kind, name) => openFromTree(() => OPENERS[kind](name)),
    addChoices: (kind) => ({ sprites: [[t('drawSprite'), () => createPicture('sprites')], [t('importPicture'), () => pickFiles()]],
      backgrounds: [[t('drawBackground'), () => createPicture('backgrounds')], [t('importPicture'), () => pickFiles('backgrounds')]] }[kind] || null),
    onAdd: (kind) => {
      if (!CREATABLE.includes(kind)) { pickFiles(); return; }        // sounds come from files
      assetAction(() => {
        const name = window.prompt(t(`newName_${kind}`), assets.uniqueName(kind, { rooms: 'room', scripts: 'scr_', fonts: 'font_' }[kind] || 'obj_'));
        if (name !== null) assets.create(kind, name);
      });
    },
    onRename: renameAsset,
    onDelete: deleteAsset,
    onSelect: renderProperties,
    words: { tree: t('assetTree'), add: t('new'), edit: t('edit'), rename: t('rename'), delete: t('delete') },
  });
}

function renameAsset(kind, name) {
  const p = state.project;
  if (!p) return;
  const assets = assetsOf(p);
  const to = window.prompt(t('renameTo', { name }), name);
  if (to === null || to.trim() === name) return;
  withoutEditor(() => {
    assets.rename(kind, name, to);
    const sel = state.tree.selected;
    if (sel?.kind === kind && sel.name === name) state.tree.selected = { kind, name: to.trim() };
    renameTab(kind, name, to.trim());
  });
}

function deleteAsset(kind, name) {
  const p = state.project;
  if (!p) return;
  const assets = assetsOf(p);
  const uses = assets.usages(kind, name);
  if (!window.confirm(uses.length ? t('deleteUsed', { name, n: uses.length }) : t('deleteAsk', { name }))) return;
  withoutEditor(() => {
    assets.remove(kind, name);
    dropTab(`${kind}/${name}`);
  });
}

/** Renames or deletes while no editor holds the assets, then opens the active tab again (another asset's, usually). */
async function withoutEditor(change) {
  const p = state.project;
  let problem = '';
  closeEditor();
  try { change(); } catch (e) {
    if (!(e instanceof AssetError)) throw e;
    problem = e.message;
  }
  const sel = state.tree.selected;
  say(problem, problem ? 'error' : 'info');
  const opening = openActiveTab();
  if (sel && assetsOf(p).has(sel.kind, sel.name)) state.tree.selected = sel;       // opening a tab selects its asset
  render();
  await opening;
  if (problem && state.project === p) say(problem, 'error');                       // opening clears the message
}

/** The right-hand pane: what the tree has selected, as the desktop's properties panel shows it. While a room is
 *  open its own editor puts Width / Height / Background Color in #paneEditorFields, with undo. */
function renderProperties() {
  const p = state.project;
  $('properties').hidden = !p;
  $('propertiesToggle').disabled = !p;
  if (!p) { if (state.drawers?.current() === 'properties') state.drawers.close(); return; }
  const assets = assetsOf(p);
  const sel = state.tree.selected;
  const ok = Boolean(sel && assets.has(sel.kind, sel.name));
  const body = ok ? assets.get(sel.kind, sel.name) : null;
  const yesNo = (v) => t(v ? 'paneYes' : 'paneNo');
  const list = (box, rows) => box.replaceChildren(...rows.flatMap(([label, value]) => {
    const dt = document.createElement('dt'); dt.textContent = t(label);
    const dd = document.createElement('dd'); dd.textContent = String(value);     // values come from the file
    return [dt, dd];
  }));
  if (ok) list($('paneInfo'), [['paneName', sel.name], ['paneType', t('kind_' + sel.kind)]]);
  else { const none = document.createElement('dd'); none.textContent = t('paneNothing'); $('paneInfo').replaceChildren(none); }
  $('paneActions').hidden = !ok;

  const editorOwns = ok && sel.kind === 'rooms' && state.editor?.mode === 'room' && state.editor.name === sel.name;
  $('paneEditorFields').hidden = !editorOwns;
  let rows = [];
  if (ok && !editorOwns) {
    if (sel.kind === 'rooms') {
      rows = [['paneWidth', body.width ?? 1024], ['paneHeight', body.height ?? 768],
        ['paneBackground', body.background_color || '#87CEEB'], ['paneInstances', (body.instances || []).length]];
    } else if (sel.kind === 'sprites') {
      rows = [['paneWidth', body.frame_width ?? body.width ?? 0], ['paneHeight', body.frame_height ?? body.height ?? 0],
        ['paneFrames', body.frames ?? 1], ['paneOriginX', body.origin_x ?? 0], ['paneOriginY', body.origin_y ?? 0],
        ['paneSpeed', `${body.speed ?? 10} FPS`], ['paneFile', body.file_path || '']];
    } else if (sel.kind === 'backgrounds') {
      rows = [['paneWidth', body.width ?? 0], ['paneHeight', body.height ?? 0], ['paneFile', body.file_path || '']];
    } else if (sel.kind === 'objects') {
      rows = [['paneSprite', body.sprite || t('paneNone')], ['paneVisible', yesNo(body.visible ?? true)],
        ['paneSolid', yesNo(body.solid)], ['panePersistent', yesNo(body.persistent)]];
      if (body.parent) rows.push(['paneParent', body.parent]);
    } else if (sel.kind === 'sounds') {
      rows = [['paneFile', body.file_path || '']];
    } else if (sel.kind === 'scripts') {
      const code = typeof body.code === 'string' ? body.code : '';
      rows = [['paneLines', code ? code.replace(/\n$/, '').split('\n').length : 0]];
    } else if (sel.kind === 'fonts') {
      rows = [['fontFamily', body.font_name || 'Arial'], ['fontSize', body.size ?? 12],
        ['paneBold', yesNo(body.bold)], ['paneItalic', yesNo(body.italic)]];
    }
  }
  list($('paneFields'), rows);
  const url = ok ? pictureOf(p, assets, sel.kind, sel.name) : null;
  const shown = $('panePreview').querySelector('img');
  $('panePreviewBox').hidden = !url;
  if (!url) $('panePreview').replaceChildren();
  else if (shown?.getAttribute('src') !== url) {
    const img = document.createElement('img'); img.alt = sel.name; img.src = url;
    $('panePreview').replaceChildren(img);
  }
}

/** The small picture of a sprite (its thumbnail, else its picture), background or object, as a cached object URL. */
function pictureOf(p, assets, kind, name) {
  if (kind === 'objects') {                                // an object shows its sprite, as on the desktop
    const sprite = assets.get('objects', name)?.sprite;
    return sprite && assets.has('sprites', sprite) ? pictureOf(p, assets, 'sprites', sprite) : null;
  }
  if (kind !== 'sprites' && kind !== 'backgrounds') return null;
  const body = assets.get(kind, name);
  const path = [body?.thumbnail, body?.file_path].find((f) => f && p.files.get(f));
  if (!path) return null;
  const bytes = p.files.get(path);
  const cached = state.pictures.get(path);
  if (cached?.bytes === bytes) return cached.url;
  if (cached) URL.revokeObjectURL(cached.url);
  const url = URL.createObjectURL(new Blob([bytes]));
  state.pictures.set(path, { bytes, url });
  return url;
}

function button(text, onClick) {
  const b = document.createElement('button');
  b.type = 'button'; b.textContent = text; b.addEventListener('click', onClick);
  return b;
}

// ---- editor tabs (U5): one per opened asset, the Welcome tab first; only the active one has a live editor,
// switching rebuilds it from the project, which the editors keep up to date as they change.

const OPEN_TAB = { objects: (tab) => editObject(tab.name, tab.mode || 'blocks'), rooms: (tab) => editRoom(tab.name), sprites: (tab) => editSprite(tab.name),
  backgrounds: (tab) => editBackground(tab.name), scripts: (tab) => editScript(tab.name), fonts: (tab) => editFont(tab.name) };

function addTab(kind, name, mode) {
  const key = `${kind}/${name}`;
  let tab = state.tabs.find((x) => x.key === key);
  if (!tab) { tab = { key, kind, name }; state.tabs.push(tab); }
  if (mode) tab.mode = mode;
  state.activeTab = key;
  renderTabs();
}

function activateTab(key) {
  if (key === null) { closeEditor(); state.activeTab = null; renderTabs(); return; }
  const tab = state.tabs.find((x) => x.key === key);
  if (tab && (state.activeTab !== key || !state.editor)) OPEN_TAB[tab.kind](tab);
}

function closeTab(key) {
  const wasActive = state.activeTab === key;
  if (wasActive) closeEditor();
  dropTab(key);
  if (wasActive) openActiveTab();
}

function openActiveTab() {
  const tab = state.tabs.find((x) => x.key === state.activeTab);
  if (tab) return OPEN_TAB[tab.kind](tab);
  renderTabs();
  return null;
}

/** Removes a tab whose editor is already closed; if it was the active one, its neighbour (or Welcome) becomes active. */
function dropTab(key) {
  const i = state.tabs.findIndex((x) => x.key === key);
  if (i >= 0) state.tabs.splice(i, 1);
  state.unsaved.delete(key);
  if (state.activeTab === key) state.activeTab = (state.tabs[i] || state.tabs[i - 1])?.key ?? null;
  renderTabs();
}

/** A renamed asset keeps its tab. */
function renameTab(kind, from, to) {
  const tab = state.tabs.find((x) => x.key === `${kind}/${from}`);
  if (!tab) return;
  state.unsaved.delete(tab.key);
  if (state.activeTab === tab.key) state.activeTab = `${kind}/${to}`;
  Object.assign(tab, { name: to, key: `${kind}/${to}` });
  state.unsaved.add(tab.key);                                   // a rename is a change too
  renderTabs();
}

/** An editor changed its asset: the tab shows a dot until the project is saved. */
function changed(kind, name) {
  state.unsaved.add(`${kind}/${name}`);
  render();
}

function renderTabs() {
  const strip = $('tabs');
  const focusedKey = strip.contains(document.activeElement) ? document.activeElement.dataset.key : undefined;
  const tabs = [{ key: null, name: t('welcome') }, ...state.tabs];
  strip.replaceChildren(...tabs.map((tab) => {
    const active = state.activeTab === tab.key;
    const wrap = document.createElement('div');
    wrap.className = 'docTab';
    wrap.dataset.active = String(active);
    wrap.setAttribute('role', 'presentation');
    const b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('role', 'tab');
    b.setAttribute('aria-selected', String(active));
    b.tabIndex = active ? 0 : -1;
    b.dataset.key = tab.key ?? '';
    if (tab.key === null) b.id = 'tabWelcome';
    b.textContent = tab.name;                                   // names come from the file: never innerHTML
    b.addEventListener('click', () => activateTab(tab.key));
    wrap.append(b);
    if (tab.key !== null) {
      b.title = `${t('kind_' + tab.kind)}: ${tab.name}`;
      if (state.unsaved.has(tab.key)) {
        const dot = document.createElement('span');
        dot.className = 'dot'; dot.textContent = '●'; dot.title = t('unsaved');
        b.append(dot);
      }
      const x = document.createElement('button');
      x.type = 'button'; x.className = 'tabClose'; x.tabIndex = -1; x.textContent = '×';
      x.setAttribute('aria-label', `${t('close')} ${tab.name}`); x.title = t('close');
      if (active) x.id = 'closeEditor';                          // the active tab's × closes the open editor
      x.addEventListener('click', (e) => { e.stopPropagation(); closeTab(tab.key); });
      wrap.addEventListener('auxclick', (e) => { if (e.button === 1) { e.preventDefault(); closeTab(tab.key); } });
      wrap.append(x);
    }
    return wrap;
  }));
  if (focusedKey !== undefined) strip.querySelector(`[role=tab][data-key="${CSS.escape(focusedKey)}"]`)?.focus();
}

/** Arrows move between tabs, Enter / Space open one (a button does that already), Delete closes it. */
function onTabKey(e) {
  const list = [...$('tabs').querySelectorAll('[role=tab]')];
  const i = list.indexOf(document.activeElement);
  if (i < 0) return;
  const move = { ArrowLeft: i - 1, ArrowRight: i + 1, Home: 0, End: list.length - 1 }[e.key];
  if (move !== undefined) {
    const to = list[(move + list.length) % list.length];
    for (const x of list) x.tabIndex = -1;
    to.tabIndex = 0; to.focus();
  } else if (e.key === 'Delete' && list[i].dataset.key) closeTab(list[i].dataset.key);
  else return;
  e.preventDefault();
}

/** Marks an asset as the tree's selection (opening an editor does this, as on the desktop). */
function select(kind, name) {
  state.tree.selected = { kind, name };
  renderAssets();
  renderProperties();
}

function closeEditor() {
  state.editTicket++;
  state.editor?.close();
  state.editor = null;
  $('editorArea').hidden = true;
  $('objectProps').replaceChildren();
  $('propsToggle').hidden = true;                  // a picture or room editor has no object settings
  renderProperties();
}

/** On a phone the object's settings are folded behind a Properties button (mobile U4); elsewhere always shown. */
function setPropsOpen(open) {
  const box = $('objectProps'), b = $('propsToggle');
  if (open) box.dataset.open = ''; else delete box.dataset.open;
  b.setAttribute('aria-expanded', String(open));
  b.textContent = `${t('paneTitle')} ${open ? '▾' : '▸'}`;
}

/** Sprite and flags of the object being edited (the blocks cover its events only). */
function renderObjectProps() {
  const box = $('objectProps');
  const name = state.editor && (state.editor.mode === 'blocks' || state.editor.mode === 'list') ? state.editor.name : null;
  const assets = state.project && name !== null ? assetsOf(state.project) : null;
  $('propsToggle').hidden = !assets?.has('objects', name);
  if (!assets?.has('objects', name)) { box.replaceChildren(); return; }
  setPropsOpen(box.hasAttribute('data-open'));
  const focused = box.contains(document.activeElement) ? document.activeElement.dataset.prop : null;
  const body = assets.get('objects', name);
  const set = (key, value) => { body[key] = value; state.unsaved.add(`objects/${name}`); assets.touch('objects', name); };
  const sprite = document.createElement('select');
  sprite.dataset.prop = 'sprite';
  const sprites = assets.names('sprites');
  const current = body.sprite || '';
  for (const value of ['', ...sprites, ...(current && !sprites.includes(current) ? [current] : [])]) {
    const o = document.createElement('option');
    o.value = value; o.textContent = value || t('noSprite');
    sprite.append(o);
  }
  sprite.value = current;
  sprite.addEventListener('change', () => set('sprite', sprite.value));
  const label = document.createElement('label');
  label.append(`${t('propSprite')} `, sprite);
  // Parent (as on the desktop): an object takes its parent's events, and a collision with the parent counts
  // for every child. Only objects that do not make a loop are offered.
  const parent = document.createElement('select');
  parent.dataset.prop = 'parent';
  const parentOf = (n) => (assets.has('objects', n) && assets.get('objects', n).parent) || '';
  const choices = parentChoices(name, assets.names('objects'), parentOf);
  const currentParent = body.parent || '';
  for (const value of ['', ...choices, ...(currentParent && !choices.includes(currentParent) ? [currentParent] : [])]) {
    const o = document.createElement('option');
    o.value = value; o.textContent = value || t('noSprite');
    parent.append(o);
  }
  parent.value = currentParent;
  parent.addEventListener('change', () => {
    if (parent.value) set('parent', parent.value);
    else { delete body.parent; state.unsaved.add(`objects/${name}`); assets.touch('objects', name); }
    renderProperties();
  });
  const parentLabel = document.createElement('label');
  parentLabel.append(`${t('propParent')} `, parent);
  box.replaceChildren(label, parentLabel);
  for (const [key, text, fallback] of [['visible', 'propVisible', true], ['solid', 'propSolid', false], ['persistent', 'propPersistent', false]]) {
    const check = document.createElement('input');
    check.type = 'checkbox'; check.dataset.prop = key;
    check.checked = Boolean(body[key] ?? fallback);
    check.addEventListener('change', () => { set(key, check.checked); if (key === 'solid') renderObjectProps(); });
    const l = document.createElement('label');
    l.append(check, ` ${t(text)}`);
    box.append(l);
  }
  // A stopping collision between two non-solid objects does not block (the mover ends up inside the wall).
  const risky = nonSolidStops(name, assets.names('objects'), (n) => (assets.has('objects', n) ? assets.get('objects', n) : undefined));
  if (risky.length) {
    const warn = document.createElement('p');
    warn.className = 'solidWarning'; warn.setAttribute('role', 'alert');
    warn.textContent = t('solidWarning', { names: risky.join(', ') });
    warn.style.cssText = 'margin:.4rem 0;padding:.4rem .6rem;border-left:4px solid #e0a800;background:#fff3cd;color:#533f03;font-size:.85rem';
    box.append(warn);
    $('propsToggle').textContent += ' ⚠';
  }
  if (focused) box.querySelector(`[data-prop="${focused}"]`)?.focus();
}

async function editSprite(name) {
  const p = state.project;
  closeEditor();
  $('editorArea').hidden = false;
  $('editorTitle').textContent = t('editingSprite', { name });
  select('sprites', name);
  addTab('sprites', name);
  $('tabBlocks').hidden = $('tabList').hidden = true;
  const ticket = ++state.editTicket;
  try {
    const editor = await openSpriteEditor(p, assetsOf(p), name, $('blocks'), { onChange: () => changed('sprites', name), thumbnail: browserThumbnail,
      reopen: () => { if (state.project === p && ticket === state.editTicket) editSprite(name); } });
    if (state.project !== p || ticket !== state.editTicket) { editor.close(); return; }
    state.editor = Object.assign(editor, { mode: 'sprite' });
    say('');
  } catch (e) {
    closeEditor();
    say(t('editorFailed', { detail: e.message }), 'error');
  }
}

async function editBackground(name) {
  const p = state.project;
  closeEditor();
  $('editorArea').hidden = false;
  $('editorTitle').textContent = t('editingBackground', { name });
  select('backgrounds', name);
  addTab('backgrounds', name);
  $('tabBlocks').hidden = $('tabList').hidden = true;
  const ticket = ++state.editTicket;
  try {
    const editor = await openBackgroundEditor(p, assetsOf(p), name, $('blocks'), { onChange: () => changed('backgrounds', name), thumbnail: browserThumbnail });
    if (state.project !== p || ticket !== state.editTicket) { editor.close(); return; }
    state.editor = Object.assign(editor, { mode: 'background' });
    say('');
  } catch (e) {
    closeEditor();
    say(t('editorFailed', { detail: e.message }), 'error');
  }
}

/** A script tab (script_editor.js): the script's Python code, as the desktop's script editor. */
function editScript(name) {
  const p = state.project;
  closeEditor();
  $('editorArea').hidden = false;
  $('editorTitle').textContent = t('editingScript', { name });
  select('scripts', name);
  addTab('scripts', name);
  $('tabBlocks').hidden = $('tabList').hidden = true;
  ++state.editTicket;
  try {
    const editor = openScriptEditor(p, assetsOf(p), name, $('blocks'), { onChange: () => changed('scripts', name) });
    state.editor = Object.assign(editor, { mode: 'script' });
    say('');
  } catch (e) {
    closeEditor();
    say(t('editorFailed', { detail: e.message }), 'error');
  }
}

/** A font tab (font_editor.js): family, size, bold, italic and a sample line, as the desktop's font editor. */
function editFont(name) {
  const p = state.project;
  closeEditor();
  $('editorArea').hidden = false;
  $('editorTitle').textContent = t('editingFont', { name });
  select('fonts', name);
  addTab('fonts', name);
  $('tabBlocks').hidden = $('tabList').hidden = true;
  ++state.editTicket;
  try {
    const editor = openFontEditor(p, assetsOf(p), name, $('blocks'), { onChange: () => changed('fonts', name) });
    state.editor = Object.assign(editor, { mode: 'font' });
    say('');
  } catch (e) {
    closeEditor();
    say(t('editorFailed', { detail: e.message }), 'error');
  }
}

/** On a small screen the tree is a drawer: it makes way for the editor. The keyboard's place goes from the hidden tree to
 *  the asset's tab, just before the editor; on a wide screen it stays in the tree. */
function openFromTree(open) {
  const hides = state.drawers?.current() === 'tree';
  state.drawers?.close();
  const opened = open();
  if (hides) $('tabs').querySelector('[aria-selected="true"]')?.focus({ preventScroll: true });
  return opened;
}

/** An empty sprite or background, opened to be drawn on. */
async function createPicture(kind) {
  const p = state.project;
  const assets = assetsOf(p);
  const asked = window.prompt(t(`newName_${kind}`), assets.uniqueName(kind, kind === 'sprites' ? 'spr_' : 'bg_'));
  if (asked === null) return;
  try {
    const name = await (kind === 'sprites' ? drawNewSprite : drawNewBackground)(assets, asked);
    if (state.project !== p) return;
    state.editor?.refreshAssets();
    await openFromTree(() => OPEN_TAB[kind]({ name }));
  } catch (e) {
    if (!(e instanceof AssetError)) throw e;
    say(e.message, 'error');
  }
}

/** Opens the file picker; the pictures chosen become sprites, or backgrounds from the + of Backgrounds. */
function pickFiles(picturesAs = 'sprites') {
  state.picturesAs = picturesAs;
  $('importInput').accept = picturesAs === 'backgrounds' ? Object.keys(IMAGE_TYPES).map((e) => `.${e}`).join(',') : ACCEPT;
  $('importInput').click();
}

async function importFiles(files, picturesAs = 'sprites') {
  const p = state.project;
  if (!p) { say(t('importNeedsProject'), 'error'); return; }
  const assets = assetsOf(p);
  const done = []; const failed = [];
  for (const file of files) {
    try {
      const bytes = new Uint8Array(await file.arrayBuffer());
      if (state.project !== p) return;                      // another project was opened meanwhile
      done.push((await importFile(assets, file.name, bytes, { probe: browserProbe, thumbnail: browserThumbnail, picturesAs })).name);
    } catch (e) {
      if (!(e instanceof AssetError)) throw e;
      failed.push(e.message);
    }
  }
  if (state.project !== p) return;
  state.editor?.refreshAssets();
  render();
  say([done.length ? t('imported', { names: done.join(', ') }) : '', ...failed].filter(Boolean).join(' '), failed.length ? 'error' : 'info');
}

async function editRoom(name) {
  const p = state.project;
  closeEditor();
  $('editorArea').hidden = false;
  $('editorTitle').textContent = t('editingRoom', { name });
  select('rooms', name);
  addTab('rooms', name);
  $('tabBlocks').hidden = $('tabList').hidden = true;
  const ticket = ++state.editTicket;
  try {
    const editor = await openRoomEditor(p, assetsOf(p), name, $('blocks'), { onChange: () => changed('rooms', name), fields: $('paneEditorFields') });
    if (state.project !== p || ticket !== state.editTicket) { editor.close(); return; }
    state.editor = Object.assign(editor, { mode: 'room' });
    renderProperties();
    say('');
  } catch (e) {
    closeEditor();
    say(t('editorFailed', { detail: e.message }), 'error');
  }
}

async function editObject(name, mode = 'blocks') {
  const p = state.project;
  closeEditor();
  $('editorArea').hidden = false;
  $('editorTitle').textContent = t('editing', { name });
  select('objects', name);
  addTab('objects', name, mode);
  $('tabBlocks').hidden = $('tabList').hidden = false;
  for (const [id, m] of [['tabBlocks', 'blocks'], ['tabList', 'list']]) {
    $(id).setAttribute('aria-pressed', String(m === mode));
    $(id).onclick = () => { if (state.editor?.mode !== m) editObject(name, m); };
  }
  const edition = new URLSearchParams(location.search).get('edition') || state.editions?.default;
  const info = state.editions?.editions?.[edition];
  const preset = info?.default_blockly_preset;
  const ticket = ++state.editTicket;
  try {
    await state.languageReady;                       // the action names of the interface language
    if (ticket !== state.editTicket) return;
    const editor = mode === 'list'
      ? openListEditor(p, assetsOf(p), name, $('blocks'), { actions: listActions(state.actions, state.overlay), catalog: localEvents(state.events, state.overlay), preset: state.events?.presets?.[preset], onChange: () => changed('objects', name) })
      : await openObjectEditor(p, assetsOf(p), name, $('blocks'), {
        actions: blocklyActions(state.actions, state.overlay),
        language: getLanguage(),
        preset: state.editions?.blockly_presets?.[preset],
        junior: Boolean(info?.simplify_blockly_chrome),
        compact: Boolean(state.phoneToolbar?.phone()),
        onChange: () => changed('objects', name),
      });
    if (state.project !== p || ticket !== state.editTicket) { editor.close(); return; }    // closed or switched meanwhile
    state.editor = Object.assign(editor, { mode });
    editor.frame?.contentWindow?.addEventListener('keydown', (e) => onShortcut(e, true));
    renderObjectProps();
    say('');
  } catch (e) {
    closeEditor();
    say(t('editorFailed', { detail: e.message }), 'error');
  }
}

function assetAction(fn) {
  try { fn(); state.editor?.refreshAssets(); say(''); } catch (e) {
    if (e instanceof AssetError) say(e.message, 'error'); else throw e;
  }
  render();
}

async function setProject(project) {
  stopGame();
  closeEditor();
  await state.actionsReady;                          // the asset model reads the action list once
  state.project = project;
  state.tabs = []; state.activeTab = null; state.unsaved.clear();
  project.onChange(() => { render(); state.autosaver?.notify(); });
  $('recover').hidden = true;
  render();
}

async function createProject() {
  if (state.project?.dirty && !window.confirm(t('discardChanges'))) return;
  const asked = window.prompt(t('projectName'), 'my_game');
  if (asked === null) return;
  const name = validateNewAssetName(asked);                  // it becomes the zip's (and folder's) name
  if (!name.valid) { say(name.message, 'error'); return; }
  try {
    const blank = await (await fetch('data/blank_project.json')).json();
    const edition = new URLSearchParams(location.search).get('edition') || state.editions?.default;
    const preset = state.editions?.editions?.[edition]?.default_blockly_preset;
    await setProject(newProject(blank, name.name, { preset }));
    say('');
    await state.autosaver?.flush();
  } catch (e) {
    say(describeError(e), 'error');
  }
}

/** On a phone the lesson covers the editor; these put it away and bring it back (mobile U5). */
function showLesson(show) {
  document.body.classList.toggle('lessonAway', !show);
  $('lessonShow').hidden = show;
}

function closeTutorial() {
  state.tutorial?.close();
  state.tutorial = null;
  showLesson(true);
  $('tutorial').hidden = true;
  $('lessons').setAttribute('aria-pressed', 'false');
}

async function toggleTutorial() {
  if (state.tutorial) { closeTutorial(); return; }
  try {
    const index = await (await fetch('data/tutorials/index.json')).json();
    if (state.tutorial) return;
    $('tutorial').hidden = false;
    $('lessons').setAttribute('aria-pressed', 'true');
    showLesson(true);
    state.tutorial = openTutorialPanel($('tutorial'), index, { language: getLanguage(), addPictures, onClose: closeTutorial,
      onHide: () => showLesson(false) });
  } catch (e) {
    say(describeError(e), 'error');
  }
}

/** Imports a lesson's pictures, leaving alone any sprite the project already has under that name. */
let addingPictures = false;
async function addPictures(pictures) {
  if (addingPictures) return;
  const p = state.project;
  if (!p) { say(t('importNeedsProject'), 'error'); return; }
  const missing = pictures.filter((pic) => !assetsOf(p).has('sprites', pic.name.replace(/\.png$/, '')));
  if (!missing.length) { say(t('picturesPresent')); return; }
  addingPictures = true;
  try {
    const files = await Promise.all(missing.map(async (pic) => {
      const r = await fetch(pic.url);
      if (!r.ok) throw new Error(r.status);
      return new File([await r.blob()], pic.name, { type: 'image/png' });
    }));
    if (state.project === p) await importFiles(files);
  } catch {
    say(t('readError'), 'error');
  } finally {
    addingPictures = false;
  }
}

async function openFile(file) {
  if (state.project?.dirty && !window.confirm(t('discardChanges'))) return;
  try {
    const project = await Project.fromZip(await file.arrayBuffer());
    await setProject(project);
    say('');
    await state.autosaver?.flush();          // the opened project becomes the draft straight away
  } catch (e) {
    say(describeError(e), 'error');          // state.project is left exactly as it was
  }
}

function stopGame() {
  state.game?.stop();
  state.game = null;
  $('playArea').hidden = true; $('stop').hidden = true; $('play').hidden = false;
  $('console').replaceChildren();
}

async function playGame() {
  const p = state.project;
  if (!p) return;
  state.editor?.settle?.();
  stopGame();
  $('playArea').hidden = false; $('stop').hidden = false; $('play').hidden = true;
  const log = $('console');
  try {
    state.game = await play(p, $('game'), { language: getLanguage(), onStop: stopGame, onConsole: ({ level, text }) => {
      if (log.children.length >= 200) log.firstChild.remove();
      const li = document.createElement('li');
      li.dataset.level = level; li.textContent = text;        // text from the game: never innerHTML
      log.append(li);
    } });
    say(state.game.python === 'internet' && navigator.onLine === false ? t('pythonNeedsDownload') : '',
      state.game.python === 'internet' && navigator.onLine === false ? 'warn' : 'info');
  } catch (e) {
    stopGame();
    say(t('playFailed', { detail: e.message }), 'error');
  }
}

async function saveZip() {
  const p = state.project;
  if (!p) return;
  state.editor?.settle?.();
  const bytes = await p.toZip();
  const url = URL.createObjectURL(new Blob([bytes], { type: 'application/zip' }));
  const a = document.createElement('a');
  a.href = url; a.download = p.zipFileName;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
  p.markSaved();
  state.unsaved.clear();
  render();
  say(t('saved', { file: p.zipFileName }));
}

/** Downloads the game as one .html file (the desktop's HTML5 export); the project itself is not saved by this. */
async function exportGameFile() {
  const p = state.project;
  if (!p) return;
  state.editor?.settle?.();
  try {
    const { html, fileName, warnings, python } = await exportGame(p, { language: getLanguage() });
    if (python === 'internet') warnings.push(t('pythonExportOnline'));
    const url = URL.createObjectURL(new Blob([html], { type: 'text/html' }));
    const a = document.createElement('a');
    a.href = url; a.download = fileName;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
    say([t('exported', { file: fileName }), ...warnings].join(' '));
  } catch (e) {
    say(t('exportFailed', { detail: e.message }), 'error');
  }
}

// ---- updates (OF3): a new published version waits until the student presses Reload on the notice.

const RESUME = 'pygm-web-resume';    // sessionStorage: what to reopen after the update's reload

/** Before the update's reload: the draft is written now, and the open tabs are remembered for this tab only.
 *  If the draft cannot be written, nothing is promised: the usual "leave the page?" question still comes. */
async function keepForUpdate() {
  state.autosaver?.cancel();
  if (!state.project) return;
  const r = await state.store.save(state.project);
  if (!r.ok) return;
  try {
    sessionStorage.setItem(RESUME, JSON.stringify({ dirty: !!state.project.dirty, activeTab: state.activeTab,
      tabs: state.tabs.map(({ kind, name, mode }) => ({ kind, name, mode })) }));
    state.leaving = true;
  } catch { /* no sessionStorage: the draft is still offered back by the recovery notice */ }
}

/** After the update's reload: reopen the draft and its tabs without asking. True if it did. */
async function resumeAfterUpdate() {
  let resume = null;
  try { resume = JSON.parse(sessionStorage.getItem(RESUME)); sessionStorage.removeItem(RESUME); } catch { return false; }
  if (!resume) return false;
  try {
    const draft = await state.store.load();
    if (!draft) return false;
    draft.dirty = resume.dirty;
    await setProject(draft);
    state.tabs = (resume.tabs || []).filter((tab) => OPEN_TAB[tab.kind]).map((tab) => ({ ...tab, key: `${tab.kind}/${tab.name}` }));
    state.activeTab = state.tabs.some((tab) => tab.key === resume.activeTab) ? resume.activeTab : null;
    try { await openActiveTab(); } catch { state.activeTab = null; renderTabs(); }
    return true;
  } catch {
    return false;
  }
}

// ---- where the offline copy stands (OF4): the toolbar's "Offline" mark, a line and a button in the ☰ menu.

const OFFLINE_LINE = { unavailable: 'offlineUnavailable', preparing: 'offlinePreparing', notReady: 'offlineNotReady' };

/** Megabytes with one decimal, written the interface language's way. */
function megabytes(bytes) {
  return (bytes / 1e6).toLocaleString(getLanguage(), { minimumFractionDigits: 1, maximumFractionDigits: 1 });
}

async function renderOffline() {
  const online = navigator.onLine !== false;
  $('offlineMark').hidden = online;
  const st = await offlineStatus(await state.worker);
  const line = $('offlineState'), keep = $('keepOffline');
  line.hidden = st.kind === 'none';
  keep.hidden = true;
  if (st.kind === 'ready') {
    const parts = [t('offlineReady', { size: st.bytes === null ? '?' : megabytes(st.bytes) })];
    if (st.persisted) parts.push(t('offlineKept'));
    else if (state.persistAnswer === false) parts.push(t('offlineMayClear'));
    else if (st.persisted === false) keep.hidden = false;
    line.textContent = parts.join(' ');
  } else if (st.kind !== 'none') {
    line.textContent = t(OFFLINE_LINE[st.kind]);
  }
  $('offlineMark').title = online ? '' : (st.kind === 'ready' ? line.textContent : t('offlineNotReady'));
  renderPythonOffline();
  // the network is gone before the editor was stored: say it now, not when a lesson or a language fails later
  if (!online && st.kind !== 'ready' && st.kind !== 'none' && !state.toldNotReady) {
    state.toldNotReady = true;
    say(t('offlineNotReady'), 'error');
  }
  if (online) state.toldNotReady = false;
}

// ---- Python games offline (OF6): the runtime is downloaded only when asked, then kept on this device.

async function renderPythonOffline() {
  const button = $('pythonOffline'), line = $('pythonState');
  if (state.pythonDownload) return;                       // the progress text stays until the download ends
  const py = await pythonOfflineState();
  button.hidden = py.kept || py.size === null || !('caches' in window);
  line.hidden = !py.kept && !state.pythonFailed;
  if (py.size !== null) button.textContent = t('pythonOfflineGet', { size: megabytes(py.size) });
  line.textContent = py.kept ? t('pythonOfflineKept') : (state.pythonFailed ? t('pythonOfflineFailed', { detail: state.pythonFailed }) : '');
}

async function getPythonOffline() {
  const button = $('pythonOffline'), line = $('pythonState');
  state.pythonDownload = true;
  button.disabled = true;
  line.hidden = false;
  line.textContent = t('pythonOfflineProgress', { n: 0 });
  try { navigator.storage?.persist?.().catch(() => {}); } catch { /* only asked, never waited for (D6) */ }
  try {
    await downloadPython({ onProgress: (f) => { line.textContent = t('pythonOfflineProgress', { n: Math.floor(f * 100) }); } });
    state.pythonDownload = false;
    state.pythonFailed = null;
  } catch (e) {
    state.pythonDownload = false;
    state.pythonFailed = e.message;
    button.disabled = false;
    line.textContent = t('pythonOfflineFailed', { detail: e.message });
    return;
  }
  button.disabled = false;
  renderPythonOffline();
}

async function offerRecovery() {
  const draft = await state.store.peek();
  if (!draft) return;
  $('recoverText').textContent = t('recoverText', { name: draft.name, when: new Date(draft.savedAt).toLocaleString() });
  $('recover').hidden = false;
}

/** A toolbar button: its icon, its name (read by screen readers, hidden on screen) and a tooltip. */
function tool(id, text, shortcut = '') {
  const b = $(id);
  if (!b.querySelector('.label')) b.innerHTML = `${ICONS[id] ?? ''}<span class="label"></span>`;   // fixed icon strings only
  b.querySelector('.label').textContent = text;
  b.title = shortcut ? `${text} (${shortcut})` : text;
}

/** Ctrl+S saves the zip anywhere on the page; F5 tests the game only from inside an editor, so that F5
 *  elsewhere still reloads the page as people expect. inFrame: the key came from the blocks frame. */
function onShortcut(e, inFrame = false) {
  if ((e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === 's') {
    e.preventDefault();                                  // the browser's "save page" is never what is meant
    if (state.project) saveZip();
    return;
  }
  if (e.key === 'F5' && !e.ctrlKey && !e.metaKey && !e.shiftKey && !e.altKey
      && (inFrame || e.target?.closest?.('#editorArea')) && state.project) {
    e.preventDefault();
    playGame();
  }
}

function setMenu(open) {
  $('mainMenu').hidden = !open;
  $('menuButton').setAttribute('aria-expanded', String(open));
}

/** Every fixed text of the page, in the interface language. */
function applyTexts() {
  document.documentElement.lang = getLanguage();
  $('title').textContent = t('title');
  tool('newProject', t('newProject')); tool('open', t('open')); tool('save', t('save'), 'Ctrl+S');
  tool('play', t('play'), 'F5'); tool('stop', t('stop'), 'Esc');
  tool('exportGame', t('exportGame'));
  tool('import', t('importFiles'));
  tool('lessons', t('lessons'));
  tool('menuButton', t('menu'));
  tool('treeToggle', t('assetTree')); tool('propertiesToggle', t('paneTitle'));
  $('languageLabel').textContent = t('language');
  $('themeLabel').textContent = t('theme');
  for (const o of $('theme').options) o.textContent = t('theme_' + o.value);
  $('assetFilter').placeholder = t('filterAssets');
  $('paneInfoTitle').textContent = t('paneInfo'); $('paneFieldsTitle').textContent = t('paneTitle');
  $('panePreviewTitle').textContent = t('panePreview');
  $('paneRename').textContent = t('rename'); $('paneDelete').textContent = t('delete');
  $('assetFilter').setAttribute('aria-label', t('filterAssets'));
  $('dropHint').textContent = t('dropHint'); $('note').textContent = t('keepsInBrowser');
  $('recoverTitle').textContent = t('recoverTitle');
  $('offlineMark').textContent = t('offlineMark'); $('keepOffline').textContent = t('offlineKeep');
  if (state.worker) renderOffline();
  $('updateText').textContent = t('updateReady'); $('updateReload').textContent = t('updateReload');
  $('restore').textContent = t('recover'); $('discard').textContent = t('discard');
  $('welcomeTitle').textContent = t('welcome');
  $('welcomeNew').textContent = t('newProject'); $('welcomeOpen').textContent = t('open');
  $('welcomeLessons').textContent = t('lessons');
  $('lessonShow').textContent = `📖 ${t('lessonShow')}`;
  $('tabBlocks').textContent = t('tabBlocks'); $('tabList').textContent = t('tabList');
  $('console').setAttribute('aria-label', t('gameMessages'));
  $('language').setAttribute('aria-label', t('language'));
  $('language').title = t('language');
  state.panes?.relabel(t('resizePane'));
  if (state.store) $('autosave').textContent = state.store.available ? t('autosaveOn') : t('autosaveOff');
}

/** ?lang=, else the language chosen last time, else the browser's, else English. */
function startLanguage() {
  let saved = null;
  try { saved = localStorage.getItem(LANGUAGE_KEY); } catch { /* storage blocked in some embeds */ }
  return pickLanguage(new URLSearchParams(location.search).get('lang') || saved || navigator.language);
}

/** The generated names of actions, events and categories (data/i18n/<lang>.json); none for English. */
async function loadLanguageData(lang) {
  if (lang === 'en') { state.overlay = null; return; }
  try {
    const r = await fetch(`data/i18n/${lang}.json`);
    state.overlay = r.ok ? await r.json() : null;
  } catch {
    state.overlay = null;                               // the editor still works, with English action names
  }
}

/** Switch language without reloading (a reload would put an unsaved project through recovery). */
async function changeLanguage(code) {
  const lang = setLanguage(code);
  try { localStorage.setItem(LANGUAGE_KEY, lang); } catch { /* not kept: fine */ }
  const url = new URL(location.href);
  url.searchParams.set('lang', lang);
  history.replaceState(null, '', url);
  state.languageReady = loadLanguageData(lang);
  await state.languageReady;
  if (getLanguage() !== lang) return;                   // changed again meanwhile
  applyTexts();
  const open = state.editor && { name: state.editor.name, mode: state.editor.mode };
  if (open?.mode === 'blocks' || open?.mode === 'list') await editObject(open.name, open.mode);
  else if (open?.mode === 'room') await editRoom(open.name);
  else if (open?.mode === 'sprite') await editSprite(open.name);
  else if (open?.mode === 'background') await editBackground(open.name);
  if (state.tutorial) { closeTutorial(); await toggleTutorial(); }
  render();
}

async function init() {
  setLanguage(startLanguage());
  const menu = $('language');
  for (const code of LANGUAGES) {
    const o = document.createElement('option');
    o.value = code; o.textContent = LANGUAGE_NAMES[code];
    menu.append(o);
  }
  menu.value = getLanguage();
  menu.addEventListener('change', () => changeLanguage(menu.value));
  state.panes = setupPanes($('shell'), { label: t('resizePane') });
  const themeMenu = $('theme');
  for (const name of THEMES) { const o = document.createElement('option'); o.value = name; themeMenu.append(o); }
  state.theme = setupTheme({ onChange: (name) => { themeMenu.value = name; } });
  themeMenu.addEventListener('change', () => state.theme.set(themeMenu.value));
  state.drawers = setupDrawers({
    buttons: { tree: $('treeToggle'), properties: $('propertiesToggle') },
    panes: { tree: $('treePane'), properties: $('properties') },
    keepOpenInside: () => [$('treeMenu')],           // the tree's context menu belongs to the drawer
  });
  state.phoneToolbar = setupPhoneToolbar({ holder: $('menuTools') });
  applyTexts();
  render();                                        // the page is usable text before the storage backend answers
  state.languageReady = loadLanguageData(getLanguage());

  state.actionsReady = fetch('data/actions.json').then((r) => r.json()).then((d) => { state.actions = d.actions || []; })
    .catch(() => { state.actions = []; });           // needed for reference tracking when renaming
  fetch('data/editions.json').then((r) => r.json()).then((d) => { state.editions = d; }).catch(() => {});
  fetch('data/events.json').then((r) => r.json()).then((d) => { state.events = d; }).catch(() => {});
  const backend = await openBrowserBackend();
  state.store = new DraftStore(backend);
  state.autosaver = createAutosaver(state.store, () => state.project,
    { onResult: (r) => { $('autosave').textContent = r.ok ? t('autosaveOn') : t('autosaveOff'); } });
  $('autosave').textContent = state.store.available ? t('autosaveOn') : t('autosaveOff');

  $('file').addEventListener('change', (ev) => { if (ev.target.files[0]) openFile(ev.target.files[0]); ev.target.value = ''; });
  $('open').addEventListener('click', () => $('file').click());
  $('import').addEventListener('click', () => pickFiles());
  $('importInput').addEventListener('change', (ev) => { const files = [...ev.target.files]; ev.target.value = ''; if (files.length) importFiles(files, state.picturesAs); });
  $('newProject').addEventListener('click', createProject);
  $('lessons').addEventListener('click', toggleTutorial);
  $('save').addEventListener('click', saveZip);
  $('play').addEventListener('click', playGame);
  $('stop').addEventListener('click', stopGame);
  $('exportGame').addEventListener('click', exportGameFile);
  $('welcomeNew').addEventListener('click', createProject);
  $('welcomeOpen').addEventListener('click', () => $('file').click());
  $('welcomeLessons').addEventListener('click', toggleTutorial);
  $('tabs').addEventListener('keydown', onTabKey);
  $('paneRename').addEventListener('click', () => { const s = state.tree.selected; if (s) renameAsset(s.kind, s.name); });
  $('paneDelete').addEventListener('click', () => { const s = state.tree.selected; if (s) deleteAsset(s.kind, s.name); });
  $('assetFilter').addEventListener('input', () => { state.tree.filter = $('assetFilter').value; renderAssets(); });
  $('menuButton').addEventListener('click', () => setMenu($('mainMenu').hidden));
  $('lessonShow').addEventListener('click', () => showLesson(true));
  for (const id of ['treeToggle', 'propertiesToggle', 'play']) {     // what they open would be under the lesson
    $(id).addEventListener('click', () => { if (state.tutorial && state.phoneToolbar?.phone()) showLesson(false); });
  }
  $('propsToggle').addEventListener('click', () => setPropsOpen(!$('objectProps').hasAttribute('data-open')));
  $('menuTools').addEventListener('click', (e) => { if (e.target.closest('.tool')) setMenu(false); });   // a moved button
  document.addEventListener('click', (e) => { if (!e.target.closest?.('.menuWrap')) setMenu(false); });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !$('mainMenu').hidden) { setMenu(false); $('menuButton').focus(); return; }
    if (e.key === 'Escape' && !$('treeMenu') && state.drawers.onEscape()) return;
    if (e.key === 'Escape' && state.game) { e.preventDefault(); stopGame(); return; }     // Esc stops the game being tested
    onShortcut(e);
  });
  document.addEventListener('dragover', (ev) => ev.preventDefault());
  document.addEventListener('drop', (ev) => {
    ev.preventDefault();
    const files = [...(ev.dataTransfer?.files || [])];
    if (!files.length) return;
    if (files.some((f) => kindOfFile(f.name))) importFiles(files);      // pictures/sounds are added; a zip is opened
    else openFile(files[0]);
  });
  $('restore').addEventListener('click', async () => {
    try { const draft = await state.store.load(); draft.dirty = true; await setProject(draft); say(''); } catch (e) { say(describeError(e), 'error'); }
  });
  $('discard').addEventListener('click', async () => { await state.store.clear(); $('recover').hidden = true; });
  window.addEventListener('beforeunload', (ev) => { if (state.project?.dirty && !state.leaving) { ev.preventDefault(); ev.returnValue = ''; } });
  $('pythonOffline').addEventListener('click', getPythonOffline);
  $('keepOffline').addEventListener('click', () => {
    $('keepOffline').disabled = true;                // asked once; Firefox shows its own question and waits (D6)
    navigator.storage.persist().then((ok) => { state.persistAnswer = ok; }, () => { state.persistAnswer = false; })
      .then(() => { $('keepOffline').disabled = false; renderOffline(); });
  });
  $('updateReload').addEventListener('click', async () => {
    $('updateReload').disabled = true;
    await applyUpdate(await state.worker, keepForUpdate);
  });

  await state.languageReady;
  render();
  if (!(await resumeAfterUpdate())) await offerRecovery();
  window.pygmWeb = state;   // handle for the browser test
  state.worker = registerWorker();   // offline (OF2): never awaited, never fails the editor
  state.worker.then((reg) => watchForUpdate(reg, () => { $('update').hidden = false; }));   // OF3
  state.worker.then((reg) => { watchOffline(reg, renderOffline); renderOffline(); });          // OF4
}

init();
