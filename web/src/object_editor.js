// The object editor's Blockly tab: the desktop's own Blockly page (data/blockly/, unchanged) in a same-origin
// iframe, driven through window.blocklyApi, with the desktop's two safety rules (blockly_sync.js):
//   - questions stored flat are shown as if/else blocks;
//   - an object whose events the blocks cannot reproduce is locked, so editing can never lose them.
// The object's events are replaced only when the blocks differ from what was loaded.

import { foldEvents, diffEvents, flatEvents, summarizeIssues, equal } from './blockly_sync.js';
import { t } from './i18n.js';

const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);

async function waitFor(test, timeout = 20000) {
  const end = Date.now() + timeout;
  for (;;) {
    let v;
    try { v = test(); } catch { v = null; }
    if (v) return v;
    if (Date.now() > end) throw new Error(t('blocksTimeout'));
    await new Promise((r) => setTimeout(r, 30));
  }
}

/** Blockly's message file is named after the language code, except Chinese (Blockly ships zh-hans / zh-hant;
 *  the IDE's Chinese is simplified). Same table as blockly_widget._BLOCKLY_MESSAGE_FILES. */
export const BLOCKLY_MESSAGE_FILE = { zh: 'zh-hans' };

/** What the desktop does for the IDE language (blockly_widget._set_blockly_language): Blockly's own message
 *  file for the built-in blocks, then setBlocklyLanguage and our own wording on top of Blockly's file
 *  (applyBlocklyMsgTranslations), all before any block is registered. */
async function applyBlocklyLanguage(win, lang) {
  if (!lang || lang === 'en') return;
  await new Promise((resolve) => {
    const script = win.document.createElement('script');
    script.src = `lib/msg/${BLOCKLY_MESSAGE_FILE[lang] || lang}.js`;
    script.onload = resolve;
    script.onerror = resolve;            // missing file: the built-in blocks stay in English, as on the desktop
    win.document.head.append(script);
  });
  if (typeof win.setBlocklyLanguage === 'function') win.setBlocklyLanguage(lang);
  if (typeof win.applyBlocklyMsgTranslations === 'function') win.applyBlocklyMsgTranslations(lang);
}

/** The labels summarizeIssues fills in, in the interface language. */
const issueLabels = () => ({
  'action-lost': t('issue_action_lost'), 'action-changed': t('issue_action_changed'), 'event-dropped': t('issue_event_dropped'),
  'param-dropped': t('issue_param_dropped'), 'param-changed': t('issue_param_changed'),
});

/** core/project_manager.py update_custom_blocks_registry: this object's "My Blocks" replace its earlier ones. */
export function updateCustomBlocks(projectData, source, exported) {
  const registry = isObj(projectData.custom_blocks) ? projectData.custom_blocks : {};
  const before = JSON.stringify(registry);
  for (const [name, entry] of Object.entries(registry)) if (isObj(entry) && entry.source_object === source) delete registry[name];
  for (const [name, entry] of Object.entries(exported || {})) if (isObj(entry)) registry[name] = { ...entry, source_object: source };
  const changed = JSON.stringify(registry) !== before;
  if (changed || projectData.custom_blocks) projectData.custom_blocks = registry;
  return changed;
}

export function assetLists(assets) {
  return { objects: assets.names('objects'), sprites: assets.names('sprites'), sounds: assets.names('sounds'), rooms: assets.names('rooms'),
    scripts: assets.names('scripts') };
}

/**
 * Opens object `name` in `container`. config: { actions (actions.json list), preset (toolbox preset), junior, base }.
 * onChange() runs after the object was changed. Returns { locked, frame, refreshAssets(), close() }.
 */
export async function openObjectEditor(project, assets, name, container, { actions, preset, junior = false, compact = false, language = 'en', base = document.baseURI, onChange = () => {} }) {
  const body = assets.get('objects', name);
  if (!body) throw new Error(`no object called ${name}`);
  const frame = document.createElement('iframe');
  frame.title = t('blocksOf', { name });
  frame.style.cssText = 'width:100%;height:36rem;border:1px solid var(--border-strong);border-radius:.4rem;background:var(--surface)';
  frame.src = new URL(`data/blockly/blockly_workspace.html?lang=${encodeURIComponent(language)}${junior ? '&junior=1' : ''}${compact ? '&compact=1' : ''}`, base).href;   // compact: a phone (D5)
  container.replaceChildren(frame);
  const win = frame.contentWindow && await waitFor(() => (frame.contentWindow.blocklyApi?.loadEvents ? frame.contentWindow : null));
  const api = win.blocklyApi;
  await applyBlocklyLanguage(win, language);
  api.registerCustomBlocks(structuredClone(actions));
  api.setAssetLists(assetLists(assets));
  api.setSharedCustomBlocks(isObj(project.data.custom_blocks) ? structuredClone(project.data.custom_blocks) : {});
  if (preset) api.reconfigureToolbox(structuredClone(preset));

  const original = { events: structuredClone(body.events || {}), xml: body.blockly_workspace };
  const code = () => JSON.parse(api.getCode() || '{}');
  let baseline = null;
  let locked = false;

  // A saved layout is used only when it says the same as the events (the events may have been edited elsewhere).
  if (original.xml) {
    api.loadXml(original.xml);
    const got = code();
    const shown = foldEvents(original.events);
    const same = Object.keys(flatEvents(shown)).sort().join('\n') === Object.keys(flatEvents(got)).sort().join('\n');
    if (same && !diffEvents(shown, got).length) baseline = got;       // no event removed or added behind its back
  }
  if (baseline === null) {
    const shown = foldEvents(original.events);
    api.clear();
    if (Object.keys(shown).length) api.loadEvents(shown);
    baseline = code();
    const issues = diffEvents(shown, baseline);
    if (issues.length) {
      locked = true;
      api.setLocked(true, t('blocksLocked', { issues: summarizeIssues(issues, 3, issueLabels()).join('; ') }));
    }
  }
  if (!locked) api.setLocked(false, '');

  win.pyBridge = {
    onBlocksChanged(json) {
      if (locked || !frame.isConnected || !assets.has('objects', name)) return;
      let parsed;
      try { parsed = JSON.parse(json); } catch { return; }          // a half-typed field: keep the last good state
      const back = equal(parsed, baseline);
      const events = back ? structuredClone(original.events) : parsed;
      const xml = back ? original.xml : api.getXml();
      const blocks = updateCustomBlocks(project.data, name, JSON.parse(api.getCustomBlocksExport() || '{}'));
      if (equal(events, body.events || {}) && (back ? body.blockly_workspace === xml : true) && !blocks) return;
      body.events = events;
      if (xml) body.blockly_workspace = xml; else delete body.blockly_workspace;
      assets.touch('objects', name);
      if (blocks) project.touch();
      onChange();
    },
  };

  return {
    frame,
    name,
    locked,
    refreshAssets() { api.setAssetLists(assetLists(assets)); },
    close() { win.pyBridge = null; frame.remove(); },
  };
}
