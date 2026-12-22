// Offline: register the service worker (web/sw.js, docs/WEB_OFFLINE_PLAN.md OF2) announce new versions (OF3)
// and say where the offline copy stands (OF4).
//
// Only on http(s) -- the editor never runs from file:// anyway. Not on this computer's own address
// (127.0.0.1, localhost: web/serve.py, the USB route), where the editor is already served from the disk and a
// cache would only hide a developer's latest edits; add ?sw=on to the address to have it there too (the
// offline browser tests do).

const LOOPBACK = /^(localhost|127(\.\d{1,3}){3}|\[::1\])$/;

/** Whether the editor at this address registers its service worker. */
export function wantsWorker(href) {
  const url = new URL(href);
  if (url.protocol !== 'https:' && url.protocol !== 'http:') return false;
  const asked = url.searchParams.get('sw');
  if (asked === 'off') return false;
  return asked === 'on' || !LOOPBACK.test(url.hostname);
}

/**
 * Registers sw.js next to index.html. Never throws and never waits: a browser without service workers, a
 * private window that refuses them, or an embedding site that blocks them (O3) just leaves the editor online-only.
 * Returns the registration, or null.
 */
export async function registerWorker(win = window) {
  try {
    if (!('serviceWorker' in win.navigator) || !wantsWorker(win.location.href)) return null;
    return await win.navigator.serviceWorker.register(new URL('sw.js', win.document.baseURI), { updateViaCache: 'none' });
  } catch {
    return null;
  }
}

/** How often an editor left open all day asks for a new version (the browser also asks on every visit). */
export const UPDATE_EVERY_MS = 60 * 60 * 1000;

/**
 * Calls onReady() once, when a new version has installed and waits while this page runs an older one (D5:
 * nothing reloads by itself). The first version of a first visit takes charge alone and is not announced.
 * An unchanged publish installs nothing, so it is never announced either.
 */
export function watchForUpdate(reg, onReady, win = window) {
  if (!reg) return;
  const sw = win.navigator.serviceWorker;
  let told = false;
  // Judged by the worker's own state, the one its statechange event reports.
  const tell = (w) => { if (!told && w && w.state === 'installed' && sw.controller) { told = true; onReady(); } };
  const follow = (w) => {
    if (!w) return;
    tell(w);
    w.addEventListener('statechange', () => tell(w));
  };
  tell(reg.waiting);
  follow(reg.installing);
  reg.addEventListener('updatefound', () => follow(reg.installing));
  const check = () => { reg.update().catch(() => {}); };   // offline, or the site is gone: try again later
  win.setInterval(check, UPDATE_EVERY_MS);
  win.addEventListener('online', check);
}

/**
 * The notice's Reload: await keep() (the editor keeps its draft), then let the waiting version take over and
 * reload this page on it. Without a waiting version (another tab already switched), just reload.
 */
export async function applyUpdate(reg, keep, win = window) {
  await keep();
  const waiting = reg?.waiting || (reg?.installing?.state === 'installed' ? reg.installing : null);
  if (!waiting) { win.location.reload(); return; }
  win.navigator.serviceWorker.addEventListener('controllerchange', () => win.location.reload(), { once: true });
  waiting.postMessage({ type: 'take-over' });
}

/**
 * Where the offline copy stands (OF4), for the ☰ menu:
 *   none         no worker wanted at this address (this computer's own address): nothing to say
 *   unavailable  wanted, but this browser or this page refuses service workers (a private window, an embed, O3)
 *   preparing    the first version is still being stored
 *   notReady     nothing stored (the first visit was cut off, or the install failed); the next visit retries
 *   ready        a version is stored; with `bytes` (its size, from the stored list) and `persisted`
 *                (true / false: the browser's answer to "keep it"; null: this browser cannot say)
 * Never asks the browser anything that shows a question (D6: persist() is asked only from a click).
 */
export async function offlineStatus(reg, win = window) {
  if (!wantsWorker(win.location.href)) return { kind: 'none' };
  if (!reg || !('serviceWorker' in win.navigator)) return { kind: 'unavailable' };
  if (!reg.active) return { kind: reg.installing || reg.waiting ? 'preparing' : 'notReady' };
  let bytes = null;
  try {
    const list = await win.caches.match(new URL('data/offline.json', win.document.baseURI).href);
    if (list) bytes = (await list.json()).bytes ?? null;
  } catch { /* the size is only shown */ }
  let persisted = null;
  try { if (win.navigator.storage?.persisted) persisted = await win.navigator.storage.persisted(); } catch { /* unknown */ }
  return { kind: 'ready', bytes, persisted };
}

/** Calls onChange() whenever the offline state may have moved: a worker found, installed or failed, a new
 *  controller, the network gone or back. */
export function watchOffline(reg, onChange, win = window) {
  const follow = (w) => { if (w) w.addEventListener('statechange', () => onChange()); };
  if (reg) {
    follow(reg.installing); follow(reg.waiting);
    reg.addEventListener('updatefound', () => { follow(reg.installing); onChange(); });
  }
  if ('serviceWorker' in win.navigator) win.navigator.serviceWorker.addEventListener('controllerchange', () => onChange());
  win.addEventListener('online', () => onChange());
  win.addEventListener('offline', () => onChange());
}
