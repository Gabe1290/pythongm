// OF3 and OF4 of docs/WEB_OFFLINE_PLAN.md: when the "new version" notice appears, what Reload does, and what
// the editor says about its offline copy.
// Stand-ins replace the browser's service-worker objects; the real ones are in tests/test_web_offline_update.py.
import test from 'node:test';
import assert from 'node:assert/strict';
import { watchForUpdate, applyUpdate, wantsWorker, UPDATE_EVERY_MS, offlineStatus, watchOffline } from '../src/offline.js';
import { downloadPython, withEmbeddedPyodide, MARKER } from '../src/python_offline.js';

class Events {
  constructor() { this.handlers = {}; }
  addEventListener(name, fn, opts) { (this.handlers[name] ||= []).push({ fn, once: opts?.once }); }
  fire(name) { for (const h of [...(this.handlers[name] || [])]) { h.fn(); if (h.once) this.handlers[name].splice(this.handlers[name].indexOf(h), 1); } }
}

function fakeWorker(state) {
  const w = new Events();
  w.state = state; w.sent = [];
  w.postMessage = (m) => w.sent.push(m);
  w.become = (s) => { w.state = s; w.fire('statechange'); };
  return w;
}

function fakeWindow({ controller = {}, waiting = null, installing = null } = {}) {
  const sw = new Events(); sw.controller = controller;
  const reg = new Events(); reg.waiting = waiting; reg.installing = installing; reg.updates = 0;
  reg.update = () => { reg.updates++; return Promise.resolve(); };
  const win = new Events();
  win.navigator = { serviceWorker: sw };
  win.timers = [];
  win.setInterval = (fn, ms) => win.timers.push({ fn, ms });
  win.reloads = 0;
  win.location = { reload: () => { win.reloads++; } };
  return { win, reg, sw };
}

test('a version already waiting when the page opens is announced once', () => {
  const { win, reg } = fakeWindow({ waiting: fakeWorker('installed') });
  let told = 0;
  watchForUpdate(reg, () => told++, win);
  assert.equal(told, 1);
  reg.fire('updatefound');
  assert.equal(told, 1);
});

test('a version found while the page runs is announced when it has installed, not before', () => {
  const { win, reg } = fakeWindow();
  let told = 0;
  watchForUpdate(reg, () => told++, win);
  const w = fakeWorker('installing');
  reg.installing = w;
  reg.fire('updatefound');
  assert.equal(told, 0);
  reg.installing = null; reg.waiting = w;
  w.become('installed');
  assert.equal(told, 1);
});

test('a version that fails to install is not announced', () => {
  const { win, reg } = fakeWindow();
  let told = 0;
  watchForUpdate(reg, () => told++, win);
  const w = fakeWorker('installing');
  reg.installing = w;
  reg.fire('updatefound');
  reg.installing = null;
  w.become('redundant');
  assert.equal(told, 0);
});

test('the first version of a first visit is not announced', () => {
  const { win, reg } = fakeWindow({ controller: null });
  let told = 0;
  watchForUpdate(reg, () => told++, win);
  const w = fakeWorker('installing');
  reg.installing = w; reg.fire('updatefound');
  reg.waiting = w; w.become('installed');
  assert.equal(told, 0);
});

test('an editor left open asks for new versions every hour and when the network comes back', () => {
  const { win, reg } = fakeWindow();
  watchForUpdate(reg, () => {}, win);
  assert.deepEqual(win.timers.map((x) => x.ms), [UPDATE_EVERY_MS]);
  assert.equal(UPDATE_EVERY_MS, 3600000);
  win.timers[0].fn(); win.fire('online');
  assert.equal(reg.updates, 2);
});

test('no registration (no worker here): nothing is watched', () => {
  const { win } = fakeWindow();
  watchForUpdate(null, () => assert.fail('told'), win);
  assert.deepEqual(win.timers, []);
});

test('Reload keeps the draft first, then lets the waiting version take over, then reloads', async () => {
  const waiting = fakeWorker('installed');
  const { win, reg, sw } = fakeWindow({ waiting });
  const order = [];
  waiting.postMessage = (m) => order.push(['message', m.type]);
  await applyUpdate(reg, async () => { order.push(['keep']); }, win);
  assert.deepEqual(order, [['keep'], ['message', 'take-over']]);
  assert.equal(win.reloads, 0);           // not before the new version is in charge
  sw.fire('controllerchange');
  assert.equal(win.reloads, 1);
});

test('Reload with no waiting version (another tab switched already) just reloads, after keeping the draft', async () => {
  const { win, reg } = fakeWindow();
  let kept = false;
  await applyUpdate(reg, async () => { kept = true; }, win);
  assert.ok(kept);
  assert.equal(win.reloads, 1);
});

test('wantsWorker is unchanged by OF3', () => {
  assert.equal(wantsWorker('https://gabe1290.github.io/pythongm/'), true);
  assert.equal(wantsWorker('http://127.0.0.1:8000/'), false);
});

// ---- OF4

function statusWindow({ href = 'https://gabe1290.github.io/pythongm/', sw = true, list = { bytes: 4970000 }, persisted = false } = {}) {
  const win = new Events();
  win.location = { href };
  win.document = { baseURI: href };
  win.navigator = sw ? { serviceWorker: new Events(), storage: { persisted: async () => persisted } } : {};
  win.asked = [];
  win.caches = { match: async (url) => { win.asked.push(url); return list && { json: async () => list }; } };
  return win;
}

test('the offline state, case by case', async () => {
  const reg = (o) => Object.assign(new Events(), { installing: null, waiting: null, active: null }, o);
  assert.deepEqual(await offlineStatus(null, statusWindow({ href: 'http://127.0.0.1:8000/' })), { kind: 'none' });
  assert.deepEqual(await offlineStatus(null, statusWindow()), { kind: 'unavailable' });
  assert.deepEqual(await offlineStatus(reg({}), statusWindow({ sw: false })), { kind: 'unavailable' });
  assert.deepEqual(await offlineStatus(reg({ installing: {} }), statusWindow()), { kind: 'preparing' });
  assert.deepEqual(await offlineStatus(reg({}), statusWindow()), { kind: 'notReady' });
  assert.deepEqual(await offlineStatus(reg({ waiting: {} }), statusWindow()), { kind: 'preparing' });   // installed, not yet active
  const win = statusWindow();
  assert.deepEqual(await offlineStatus(reg({ active: {} }), win), { kind: 'ready', bytes: 4970000, persisted: false });
  assert.deepEqual(win.asked, ['https://gabe1290.github.io/pythongm/data/offline.json']);
  assert.deepEqual(await offlineStatus(reg({ active: {} }), statusWindow({ persisted: true })), { kind: 'ready', bytes: 4970000, persisted: true });
  assert.deepEqual(await offlineStatus(reg({ active: {}, waiting: {} }), statusWindow({ list: null })), { kind: 'ready', bytes: null, persisted: false });
});

test('the offline state is followed through installs, controllers and the network', () => {
  const win = statusWindow();
  const installing = fakeWorker('installing');
  const r = Object.assign(new Events(), { installing, waiting: null, active: null });
  let n = 0;
  watchOffline(r, () => n++, win);
  installing.become('installed'); assert.equal(n, 1);
  const next = fakeWorker('installing'); r.installing = next; r.fire('updatefound'); assert.equal(n, 2);
  next.become('redundant'); assert.equal(n, 3);
  win.navigator.serviceWorker.fire('controllerchange'); win.fire('offline'); win.fire('online');
  assert.equal(n, 6);
});

// ---- OF6 (python_offline.js), with stand-ins for fetch and the cache

async function sha(bytes) {
  return [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map((b) => b.toString(16).padStart(2, '0')).join('');
}

async function pythonWindow({ failPut = false } = {}) {
  const a = new TextEncoder().encode('first file'), b = new TextEncoder().encode('second');
  const files = [{ name: 'a.js', size: a.length, sha256: await sha(a), gzip: true }, { name: 'b.wasm', size: b.length, sha256: await sha(b), gzip: false }];
  const desc = { version: '9.9', folder: 'data/pyodide', bytes: a.length + b.length, files };
  const store = new Map(), deleted = [];
  const win = {
    crypto,
    fetch: async (url) => {
      const u = String(url);
      if (u.endsWith('data/pyodide.json')) return new Response(JSON.stringify(desc));
      if (u.endsWith('/a.js')) return new Response(a);
      if (u.endsWith('/b.wasm')) return new Response(b);
      return new Response('', { status: 404 });
    },
    caches: {
      open: async (name) => ({ put: async (u, r) => { if (failPut && store.size) throw new Error('quota'); store.set(name + ' ' + u, r); } }),
      keys: async () => ['pygm-pyodide-1.0', 'pygm-web-x', 'pygm-pyodide-9.9'],
      delete: async (name) => { deleted.push(name); return true; },
    },
  };
  return { win, store, deleted };
}

test('the Python download keeps every file, then deletes older versions only', async () => {
  const { win, store, deleted } = await pythonWindow();
  const seen = [];
  await downloadPython({ base: 'https://x.example/pythongm/', win, onProgress: (f) => seen.push(f) });
  assert.equal(store.size, 2);
  assert.deepEqual(deleted, ['pygm-pyodide-1.0']);
  assert.equal(seen.at(-1), 1);
});

test('a failure while storing leaves nothing behind', async () => {
  const { win, deleted } = await pythonWindow({ failPut: true });
  await assert.rejects(downloadPython({ base: 'https://x.example/pythongm/', win }), /quota/);
  assert.deepEqual(deleted, ['pygm-pyodide-9.9']);
});

test('the runtime goes into the engine only at its marker', () => {
  assert.equal(withEmbeddedPyodide('a\n' + MARKER + '\nb', '{"x":1}'), 'a\nconst EMBEDDED_PYODIDE = {"x":1};\nb');
  assert.equal(withEmbeddedPyodide('no marker', '{"x":1}'), 'no marker');
  assert.equal(withEmbeddedPyodide('a ' + MARKER, null), 'a ' + MARKER);
  assert.equal(withEmbeddedPyodide(MARKER, '"$&"'), 'const EMBEDDED_PYODIDE = "$&";');   // no replacement patterns
});
