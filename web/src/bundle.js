// Assembles a game from a project: a port of what export/HTML5/html5_exporter.py does before it writes the page
// (side-file merges, collision boxes, translations, notices, embedded art and sound, window size, touch buttons).
// tests/test_web_bundle.py compares the result with HTML5Exporter's own output for the bundled samples.
//
// Extensions are not part of the web editor (plan decision D7), so `_extension_data` is always empty here.

import { mergeRoomFile, mergeObjectFile, mergeSpriteFile } from './project_merge.js';

const td = new TextDecoder('utf-8');
const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);

const IMAGE_MIME = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.bmp': 'image/bmp',
  '.gif': 'image/gif', '.webp': 'image/webp', '.tga': 'image/x-tga' };
const SOUND_MIME = { '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.m4a': 'audio/mp4' };

const extOf = (path) => { const m = /\.[^./\\]*$/.exec(path); return m ? m[0].toLowerCase() : ''; };

/** Python's int() on a JSON value: numbers truncate, numeric strings parse, anything else throws. */
function pyInt(v) {
  if (typeof v === 'number' && Number.isFinite(v)) return Math.trunc(v);
  if (typeof v === 'string' && /^\s*[+-]?\d+\s*$/.test(v)) return parseInt(v, 10);
  throw new TypeError('not an int');
}
const truthy = (v) => !(v === undefined || v === null || v === false || v === 0 || v === '' || (Array.isArray(v) && !v.length) || (isObj(v) && !Object.keys(v).length));

export function toBase64(bytes) {
  let s = '';
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s);
}

/** export/message_localizer.py resolve_translations. */
export function resolveTranslations(node, language) {
  if (Array.isArray(node)) return node.map((x) => resolveTranslations(x, language));
  if (!isObj(node)) return node;
  const out = {};
  for (const [key, value] of Object.entries(node)) {
    if (key.endsWith('_translations') && isObj(value)) continue;
    out[key] = resolveTranslations(value, language);
  }
  const lang = (language || 'en').trim();
  for (const [key, value] of Object.entries(node)) {
    if (!key.endsWith('_translations') || !isObj(value)) continue;
    const base = key.slice(0, -'_translations'.length);
    if (!base) continue;
    if (lang && lang !== 'en' && truthy(value[lang])) out[base] = value[lang];
  }
  return out;
}

const declared = (v) => (typeof v === 'number' && Number.isFinite(v) && v > 0 ? v : null);

/** runtime/window_size.py window_size_for + room_views_enabled; the page's first canvas size. */
export function firstRoomWindowSize(projectData) {
  const settings = isObj(projectData.settings) ? projectData.settings : {};
  const rooms = isObj(projectData.assets?.rooms) ? projectData.assets.rooms : {};
  const first = Object.values(rooms)[0];
  if (!Object.keys(rooms).length) return [settings.window_width || 1024, settings.window_height || 768];
  const room = isObj(first) ? first : {};
  let width; let height;
  try { width = pyInt(truthy(room.width) ? room.width : 1024); height = pyInt(truthy(room.height) ? room.height : 768); } catch { width = 1024; height = 768; }
  if (!truthy('views_enabled' in room ? room.views_enabled : (room.enable_views ?? false))) return [width, height];
  const dw = declared(settings.window_width); const dh = declared(settings.window_height);
  if (dw !== null && dw < width) width = Math.trunc(dw);
  if (dh !== null && dh < height) height = Math.trunc(dh);
  return [width, height];
}

const MOVEMENT = new Set(['left', 'right', 'up', 'down', 'w', 'a', 's', 'd']);
const PSEUDO = new Set(['nokey', 'anykey']);
const ACTION_LABELS = { space: '⎵', enter: '⏎', escape: 'Esc', tab: 'Tab', backspace: '⌫', delete: 'Del' };

export const escapeHtml = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#x27;');

export function detectKeyboardControls(projectData) {
  const used = new Set();
  for (const obj of Object.values(projectData.assets?.objects || {})) {
    if (!isObj(obj) || !isObj(obj.events)) continue;
    for (const ev of ['keyboard', 'keyboard_press', 'keyboard_release']) {
      if (isObj(obj.events[ev])) for (const k of Object.keys(obj.events[ev])) used.add(String(k).toLowerCase());
    }
  }
  for (const p of PSEUDO) used.delete(p);
  return { needsDpad: [...used].some((k) => MOVEMENT.has(k)), actionKeys: [...used].filter((k) => !MOVEMENT.has(k)).sort() };
}

export function touchControlsHtml(needsDpad, actionKeys) {
  if (!needsDpad && !actionKeys.length) return '';
  const parts = ['<div id="touchControls">'];
  if (needsDpad) {
    parts.push('<div id="dpad">'
      + '<button class="dpad-btn dpad-up" data-key="up" aria-label="Up">▲</button>'
      + '<button class="dpad-btn dpad-left" data-key="left" aria-label="Left">◀</button>'
      + '<button class="dpad-btn dpad-right" data-key="right" aria-label="Right">▶</button>'
      + '<button class="dpad-btn dpad-down" data-key="down" aria-label="Down">▼</button></div>');
  }
  if (actionKeys.length) {
    parts.push('<div id="actionButtons">');
    for (const key of actionKeys) {
      const label = Object.hasOwn(ACTION_LABELS, key) ? ACTION_LABELS[key] : key.toUpperCase();
      parts.push(`<button class="action-btn" data-key="${escapeHtml(key)}" aria-label="${escapeHtml(key)}">${escapeHtml(label)}</button>`);
    }
    parts.push('</div>');
  }
  parts.push('</div>');
  return parts.join('');
}

/**
 * files: Map<path, Uint8Array> of the project (project.toFiles()).
 * options.language: language of the baked texts. options.notices: {lang: {next, previous}} (data/runtime/notices.json).
 * options.probe(bytes, mime): optional async image probe -> {width, height, bounds(fw, fh) -> [l,t,r,b] | null}, for the
 *   collision boxes (image_probe.js in a browser). Without it sprites keep whatever box the project already has.
 * Returns { name, gameData, sprites, sounds, width, height, touchHtml, warnings }.
 */
export async function buildBundle(files, { language = 'en', notices = {}, probe = null } = {}) {
  const warnings = [];
  const raw = files.get('project.json');
  const data = JSON.parse(td.decode(raw));
  const has = (path) => files.has(path);
  const readJson = (path) => { try { const v = JSON.parse(td.decode(files.get(path))); return isObj(v) ? v : null; } catch { return null; } };
  const dirExists = (dir) => [...files.keys()].some((p) => p.startsWith(`${dir}/`));
  const assets = isObj(data.assets) ? data.assets : {};
  const bucket = (kind) => (isObj(assets[kind]) ? assets[kind] : {});

  // rooms: instances and the room's own properties live in rooms/<name>.json
  for (const [name, room] of Object.entries(bucket('rooms'))) {
    if (!isObj(room)) continue;
    const path = room._external_file || `rooms/${name}.json`;
    if (has(path)) { const file = readJson(path); if (file) mergeRoomFile(room, file); }
  }
  // objects, sprites: only when the folder exists (as the exporter does); a bare string entry becomes a dict
  for (const [kind, merge] of [['objects', mergeObjectFile], ['sprites', mergeSpriteFile]]) {
    if (!dirExists(kind)) continue;
    const table = bucket(kind);
    for (const [name, entry] of Object.entries(table)) {
      let body = entry;
      if (typeof entry === 'string') { body = { name, asset_type: kind === 'objects' ? 'object' : 'sprite' }; table[name] = body; }
      if (!isObj(body)) continue;
      const path = `${kind}/${name}.json`;
      if (has(path)) { const file = readJson(path); if (file) merge(body, file); }
      if (kind === 'sprites') await fillCollisionBox(files, body, probe, name, warnings);
    }
  }
  data._extension_data = isObj(data._extension_data) ? data._extension_data : {};

  const lang = language || 'en';
  const resolved = resolveTranslations(data, lang);
  resolved.runtime_notices = notices[lang] ?? notices.en ?? {};

  const sprites = {}; const sounds = {};
  for (const kind of ['sprites', 'backgrounds']) {
    for (const [name, info] of Object.entries(isObj(resolved.assets?.[kind]) ? resolved.assets[kind] : {})) {
      if (!isObj(info)) { warnings.push(`${kind} ${name}: unexpected entry`); continue; }
      const path = info.file_path || '';
      if (!path) { warnings.push(`${kind} ${name}: no file`); continue; }
      const bytes = files.get(path);
      if (!bytes) { warnings.push(`${kind} ${name}: file ${path} not found`); continue; }
      sprites[name] = `data:${IMAGE_MIME[extOf(path)] || 'application/octet-stream'};base64,${toBase64(bytes)}`;
    }
  }
  for (const [name, info] of Object.entries(isObj(resolved.assets?.sounds) ? resolved.assets.sounds : {})) {
    if (!isObj(info) || !info.file_path) continue;
    const bytes = files.get(info.file_path);
    if (!bytes) { warnings.push(`sound ${name}: file ${info.file_path} not found`); continue; }
    const mime = SOUND_MIME[extOf(info.file_path)];
    if (!mime) { warnings.push(`sound ${name}: ${extOf(info.file_path)} cannot be played in a browser`); continue; }
    sounds[name] = `data:${mime};base64,${toBase64(bytes)}`;
  }

  const [width, height] = firstRoomWindowSize(resolved);
  const { needsDpad, actionKeys } = detectKeyboardControls(resolved);
  return { name: 'name' in resolved ? String(resolved.name) : 'game',
    gameData: resolved, sprites, sounds, width, height, touchHtml: touchControlsHtml(needsDpad, actionKeys), warnings };
}

/** HTML5Exporter._fill_auto_collision_bbox: frame 0's opaque pixels, unless the author set a box. */
async function fillCollisionBox(files, sprite, probe, name, warnings) {
  if (['bbox_left', 'bbox_top', 'bbox_right', 'bbox_bottom'].every((k) => k in sprite)) return;
  const path = sprite.file_path || sprite.image_file;
  if (!path || !files.has(path) || !probe) return;
  let img;
  try { img = await probe(files.get(path), IMAGE_MIME[extOf(path)] || 'image/png'); } catch { warnings.push(`sprite ${name}: image not readable`); return; }
  const frames = Math.max(1, pyIntOr(sprite.frames, 1));
  const width = pyIntOr(sprite.width, img.width);
  const frameWidth = pyIntOr(sprite.frame_width, frames > 1 ? Math.floor(width / frames) : width);
  const frameHeight = pyIntOr(sprite.frame_height, pyIntOr(sprite.height, img.height));
  const fw = Math.max(1, Math.min(frameWidth, img.width));
  const fh = Math.max(1, Math.min(frameHeight, img.height));
  const box = img.bounds(fw, fh);
  if (!box) return;
  [sprite.bbox_left, sprite.bbox_top, sprite.bbox_right, sprite.bbox_bottom] = box;
}

/** int(value or fallback) */
function pyIntOr(v, fallback) { return pyInt(truthy(v) ? v : fallback); }

async function gzipBase64(text) {
  const stream = new Blob([text]).stream().pipeThrough(new CompressionStream('gzip'));
  return toBase64(new Uint8Array(await new Response(stream).arrayBuffer()));
}

/**
 * The page the engine runs in: game_template.html filled like the exporter fills it (data gzipped and embedded,
 * engine and pako inline). runtime: { template, engine, pako } texts from data/runtime/. headExtra: markup for <head>
 * (Play puts its error reporter there so it runs before the engine).
 */
export async function buildPage(bundle, runtime, { headExtra = '' } = {}) {
  const enc = async (v) => `"${await gzipBase64(JSON.stringify(v))}"`;
  const fill = (text, key, value) => text.split(`{${key}}`).join(value);
  let html = runtime.template;
  html = fill(html, 'game_name', escapeHtml(bundle.name));
  html = fill(html, 'width', String(bundle.width));
  html = fill(html, 'height', String(bundle.height));
  html = fill(html, 'game_data', await enc(bundle.gameData));
  html = fill(html, 'sprites_data', await enc(bundle.sprites));
  html = fill(html, 'sounds_data', await enc(bundle.sounds));
  // function replacers below: engine/pako text contains "$&"-like sequences that a string replacement would interpret
  html = html.replace('{pako_script_tag}', () => `<script>${runtime.pako}</script>`);
  html = html.replace('{engine_script_tag}', () => `<script>\n${runtime.engine}\n</script>`);
  html = html.replace('{pwa_head_tags}', () => headExtra);
  html = fill(html, 'pwa_sw_register_script', '');
  html = html.replace('{touch_controls_html}', () => bundle.touchHtml);
  return html;
}
