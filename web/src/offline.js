// Offline: register the service worker (web/sw.js, docs/WEB_OFFLINE_PLAN.md OF2).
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
