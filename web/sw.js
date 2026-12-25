// The web editor's service worker: the editor keeps working without a connection (docs/WEB_OFFLINE_PLAN.md, OF2).
//
// install   fetch every file of data/offline.json into the cache "pygm-web-<VERSION>"; if one is missing,
//           the install fails and the editor simply stays online-only until the next visit.
// activate  delete the caches of other versions; take charge of the open editor tabs.
// fetch     a GET for a file of the list is answered from the cache, without waiting for the network;
//           anything else (other sites, files not in the list, data/offline.json itself) goes to the network
//           untouched, and fails offline as it should.
//
// A new version waits (no skipWaiting on its own): it takes over once every editor tab is closed, so a page
// never changes under a student's hands. The editor's "Reload" notice (OF3) sends it {type: 'take-over'} to
// switch at once, after keeping the draft.
//
// VERSION is written by tools/web_offline.py (run tools/gen_web_data.py): the browser installs a new worker
// only when this file changes, so the version of the list must be in it. Do not edit that line by hand.
const VERSION = 'e4a8407e06945b57';
const PREFIX = 'pygm-web-';
const CACHE = PREFIX + VERSION;
const LIST = 'data/offline.json';
const SCOPE = new URL(self.registration.scope);

/** The path of a URL inside the editor's folder ('' for the folder itself), or null outside it. */
function inScope(url) {
  if (url.origin !== SCOPE.origin || !url.pathname.startsWith(SCOPE.pathname)) return null;
  return decodeURIComponent(url.pathname.slice(SCOPE.pathname.length));
}

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const res = await fetch(new URL(LIST, SCOPE), { cache: 'no-store' });
    if (!res.ok) throw new Error(`${LIST}: ${res.status}`);
    const list = await res.clone().json();
    if (list.version !== VERSION) throw new Error(`${LIST} is version ${list.version}, this worker ${VERSION}`);
    const cache = await caches.open(CACHE);
    try {
      // cache: 'reload' skips the browser's HTTP cache, so a file published a minute ago is not taken stale.
      await cache.addAll(list.files.map((f) => new Request(new URL(f.path, SCOPE), { cache: 'reload' })));
      await cache.put(new URL(LIST, SCOPE), res);        // kept for OF4 (size of what is available offline)
    } catch (e) {
      await caches.delete(CACHE);                         // never leave half a version behind
      throw e;
    }
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    for (const name of await caches.keys()) {
      if (name.startsWith(PREFIX) && name !== CACHE) await caches.delete(name);
    }
    await self.clients.claim();                           // the first visit is served offline without a reload
  })());
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  let path = inScope(url);
  if (path === null || path === LIST) return;
  if (path === '') path = 'index.html';
  event.respondWith((async () => {
    const hit = await (await caches.open(CACHE)).match(new URL(path, SCOPE).href);  // the query (?lang=fr) does not change a file
    return hit || fetch(req);
  })());
});

self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'take-over') self.skipWaiting();   // the student pressed Reload (OF3)
});
