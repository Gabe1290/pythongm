// Python games offline (docs/WEB_OFFLINE_PLAN.md OF6).
//
// A game that uses Python (an execute_code action: the match-3 examples) needs Pyodide, ~14 MB. By default the game
// page loads it from the internet (jsDelivr). "Make Python games work offline" in the ☰ menu downloads the pinned
// files from this site (data/pyodide/, described with their SHA-256 in data/pyodide.json), checks every one, and
// keeps them in their own cache on this device. Play and Export then put them inside the game page, in the desktop
// export's EMBEDDED_PYODIDE format, because the sandboxed game page cannot fetch anything itself (OF0).

export const DESCRIPTION = 'data/pyodide.json';
export const PREFIX = 'pygm-pyodide-';
export const MARKER = 'const EMBEDDED_PYODIDE = null; // __PYGM_EMBEDDED_PYODIDE_MARKER__';

/** Does any event of any object (top level, nested branches, keyboard sub-maps) contain execute_code or execute_script? The same
 *  rule as engine.js's PythonBridge.projectNeedsPython and the desktop's project_needs_python. */
export function needsPython(gameData) {
  const scan = (actions) => (Array.isArray(actions) ? actions : []).some((a) => {
    if (!a || typeof a !== 'object') return false;
    if ([a.action, a.action_type].some((k) => k === 'execute_code' || k === 'execute_script')) return true;
    const p = a.parameters || {};
    return scan(p.then_actions) || scan(p.else_actions) || scan(p.actions) || scan(a.sub_actions);
  });
  const objects = gameData?.assets?.objects || {};
  for (const obj of Object.values(objects)) {
    if (!obj || typeof obj !== 'object') continue;
    for (const ev of Object.values(obj.events || {})) {
      if (!ev || typeof ev !== 'object') continue;
      if (scan(ev.actions)) return true;
      for (const sub of Object.values(ev)) if (sub && typeof sub === 'object' && scan(sub.actions)) return true;
    }
  }
  return false;
}

async function description(base, win) {
  const res = await win.fetch(new URL(DESCRIPTION, base));
  if (!res.ok) throw new Error(`${DESCRIPTION}: ${res.status}`);
  return res.json();
}

function hex(buffer) {
  return [...new Uint8Array(buffer)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

/** { size, kept } for the menu: the download's size, and whether this device keeps the files (all of them, for the
 *  pinned version). Never throws: { size: null, kept: false } when the description cannot be read. */
export async function pythonOfflineState({ base = document.baseURI, win = window } = {}) {
  try {
    const d = await description(base, win);
    const name = PREFIX + d.version;
    let kept = false;
    if (win.caches && await win.caches.has(name)) {
      const cache = await win.caches.open(name);
      kept = (await Promise.all(d.files.map((f) => cache.match(new URL(`${d.folder}/${f.name}`, base).href)))).every(Boolean);
    }
    return { size: d.bytes, kept };
  } catch {
    return { size: null, kept: false };
  }
}

/**
 * Downloads every file, checks its size and SHA-256 against data/pyodide.json, and keeps them all or none (a
 * failed or refused file leaves nothing behind). onProgress(fraction) as bytes arrive. Older versions' caches are
 * deleted once the new one is complete.
 */
export async function downloadPython({ base = document.baseURI, win = window, onProgress = () => {} } = {}) {
  const d = await description(base, win);
  const name = PREFIX + d.version;
  const blobs = [];
  let done = 0;
  for (const f of d.files) {
    const url = new URL(`${d.folder}/${f.name}`, base).href;
    const res = await win.fetch(url, { cache: 'reload' });
    if (!res.ok) throw new Error(`${f.name}: ${res.status}`);
    const bytes = await res.arrayBuffer();
    if (bytes.byteLength !== f.size || hex(await win.crypto.subtle.digest('SHA-256', bytes)) !== f.sha256) {
      throw new Error(`${f.name}: not the expected file`);
    }
    blobs.push([url, bytes]);
    done += f.size;
    onProgress(done / d.bytes);
  }
  const cache = await win.caches.open(name);
  try {
    for (const [url, bytes] of blobs) await cache.put(url, new Response(bytes));
  } catch (e) {
    await win.caches.delete(name);                 // a full disk: never half a runtime
    throw e;
  }
  for (const other of await win.caches.keys()) if (other.startsWith(PREFIX) && other !== name) await win.caches.delete(other);
  return { size: d.bytes };
}

/** gzip with the browser's own CompressionStream; the game page unpacks it with pako.inflate. */
export async function gzipBytes(bytes) {
  const stream = new Blob([bytes]).stream().pipeThrough(new CompressionStream('gzip'));
  return new Uint8Array(await new Response(stream).arrayBuffer());
}

function base64(bytes) {
  let s = '';
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return btoa(s);
}

/**
 * The kept files as the text of engine.js's EMBEDDED_PYODIDE object (the loader scripts gzip-then-base64, the rest
 * base64), or null when this device does not keep them.
 */
export async function embeddedPyodide({ base = document.baseURI, win = window, gzip = gzipBytes } = {}) {
  let d;
  try { d = await description(base, win); } catch { return null; }
  const name = PREFIX + d.version;
  if (!win.caches || !(await win.caches.has(name))) return null;
  const cache = await win.caches.open(name);
  const out = {};
  for (const f of d.files) {
    const hit = await cache.match(new URL(`${d.folder}/${f.name}`, base).href);
    if (!hit) return null;
    const bytes = new Uint8Array(await hit.arrayBuffer());
    out[f.name] = base64(f.gzip ? await gzip(bytes) : bytes);
  }
  return JSON.stringify(out);
}

/** engine.js with the runtime inside, or the engine unchanged when there is nothing to put in. */
export function withEmbeddedPyodide(engine, embedded) {
  if (!embedded || !engine.includes(MARKER)) return engine;
  return engine.replace(MARKER, () => `const EMBEDDED_PYODIDE = ${embedded};`);
}
