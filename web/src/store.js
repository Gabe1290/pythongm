// Autosave of the working copy ("draft") in the browser, so a closed tab does not lose work.
// The draft lives in IndexedDB; a drafted project is validated again when restored, so the
// format guard cannot be bypassed through the draft. Where storage is unavailable (for example a
// sandboxed iframe with an opaque origin) every call degrades to "not available", never throws.

import { Project } from './project.js';

const DRAFT_KEY = 'draft';

/** Test double and fallback: same async surface as IndexedDBBackend, structured-clone semantics. */
export class MemoryBackend {
  constructor() { this.map = new Map(); }
  async get(key) { return this.map.has(key) ? structuredClone(this.map.get(key)) : undefined; }
  async put(key, value) { this.map.set(key, structuredClone(value)); }
  async delete(key) { this.map.delete(key); }
}

export class IndexedDBBackend {
  constructor(factory = globalThis.indexedDB, dbName = 'pygm-web', storeName = 'drafts') {
    if (!factory) throw new Error('IndexedDB is not available');
    this.factory = factory; this.dbName = dbName; this.storeName = storeName; this._db = null;
  }
  _open() {
    if (this._db) return Promise.resolve(this._db);
    return new Promise((resolve, reject) => {
      const req = this.factory.open(this.dbName, 1);
      req.onupgradeneeded = () => req.result.createObjectStore(this.storeName);
      req.onsuccess = () => { this._db = req.result; resolve(this._db); };
      req.onerror = () => reject(req.error);
    });
  }
  async _run(mode, fn) {
    const db = await this._open();
    return new Promise((resolve, reject) => {
      const tx = db.transaction(this.storeName, mode);
      const req = fn(tx.objectStore(this.storeName));
      tx.oncomplete = () => resolve(req.result);
      tx.onerror = () => reject(tx.error);
      tx.onabort = () => reject(tx.error);
    });
  }
  get(key) { return this._run('readonly', (s) => s.get(key)); }
  put(key, value) { return this._run('readwrite', (s) => s.put(value, key)); }
  delete(key) { return this._run('readwrite', (s) => s.delete(key)); }
}

/** Opens an IndexedDB backend, or returns null when the browser refuses (opaque origin, private mode...). */
export async function openBrowserBackend() {
  try {
    const backend = new IndexedDBBackend();
    await backend.put('probe', 1);
    await backend.delete('probe');
    return backend;
  } catch (e) {
    return null;
  }
}

export class DraftStore {
  constructor(backend, { now = () => Date.now() } = {}) { this.backend = backend; this.now = now; }

  get available() { return this.backend !== null; }

  async save(project) {
    if (!this.backend) return { ok: false, reason: 'unavailable' };
    try {
      if (project.writers?.size) await project.settled();
      await this.backend.put(DRAFT_KEY, {
        name: project.name, savedAt: this.now(), files: Object.fromEntries(project.toFiles()),
      });
      return { ok: true };
    } catch (e) {
      return { ok: false, reason: 'error', error: e };   // quota exceeded, storage cleared...
    }
  }

  /** { name, savedAt } of the stored draft without opening it, or null. */
  async peek() {
    if (!this.backend) return null;
    try {
      const d = await this.backend.get(DRAFT_KEY);
      return d ? { name: d.name, savedAt: d.savedAt } : null;
    } catch (e) { return null; }
  }

  /** The stored draft as a Project (validated again, so a too-new draft is refused), or null. */
  async load() {
    if (!this.backend) return null;
    const d = await this.backend.get(DRAFT_KEY);
    if (!d) return null;
    return Project.fromFiles(new Map(Object.entries(d.files)));
  }

  async clear() {
    if (!this.backend) return;
    try { await this.backend.delete(DRAFT_KEY); } catch (e) { /* nothing to clear */ }
  }
}

/** Debounced autosave: call .notify() on every change; the draft is written `delayMs` after the last one. */
export function createAutosaver(store, getProject, { delayMs = 1500, timers = globalThis, onResult = () => {} } = {}) {
  let handle = null;
  const flush = async () => {
    handle = null;
    const project = getProject();
    if (project) onResult(await store.save(project));
  };
  return {
    notify() { if (handle !== null) timers.clearTimeout(handle); handle = timers.setTimeout(flush, delayMs); },
    flush,
    cancel() { if (handle !== null) timers.clearTimeout(handle); handle = null; },
    get pending() { return handle !== null; },
  };
}
