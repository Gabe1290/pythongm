import { test } from 'node:test';
import assert from 'node:assert/strict';
import { MemoryBackend, DraftStore, createAutosaver } from '../src/store.js';
import { Project, ProjectTooNewError } from '../src/project.js';

const enc = (s) => new TextEncoder().encode(s);
const makeProject = (extra = {}) => Project.fromFiles(new Map([
  ['project.json', enc(JSON.stringify({ name: 'D', assets: {}, ...extra }))], ['sprites/a.png', new Uint8Array([1, 2, 3])],
]));

test('a draft survives save -> load, including edits and binary files', async () => {
  const store = new DraftStore(new MemoryBackend(), { now: () => 1000 });
  const p = makeProject();
  p.data.name = 'Edited'; p.touch();
  assert.deepEqual(await store.save(p), { ok: true });
  assert.deepEqual(await store.peek(), { name: 'Edited', savedAt: 1000 });
  const back = await store.load();
  assert.equal(back.name, 'Edited');
  assert.deepEqual(back.files.get('sprites/a.png'), new Uint8Array([1, 2, 3]));
  await store.clear();
  assert.equal(await store.peek(), null);
  assert.equal(await store.load(), null);
});

test('a draft from a newer format is refused when restored', async () => {
  const backend = new MemoryBackend();
  await backend.put('draft', { name: 'X', savedAt: 1, files: { 'project.json': enc(JSON.stringify({ format_version: '3.0' })) } });
  await assert.rejects(new DraftStore(backend).load(), (e) => e instanceof ProjectTooNewError);
});

test('without storage everything degrades quietly', async () => {
  const store = new DraftStore(null);
  assert.equal(store.available, false);
  assert.deepEqual(await store.save(makeProject()), { ok: false, reason: 'unavailable' });
  assert.equal(await store.peek(), null);
  assert.equal(await store.load(), null);
  await store.clear();
});

test('a failing backend (quota) is reported, not thrown', async () => {
  const backend = new MemoryBackend();
  backend.put = async () => { throw new Error('QuotaExceededError'); };
  const r = await new DraftStore(backend).save(makeProject());
  assert.equal(r.ok, false); assert.equal(r.reason, 'error');
});

test('autosaver debounces: many changes, one save, after the delay', async () => {
  const saved = [];
  const store = { save: async (p) => { saved.push(p.name); return { ok: true }; } };
  const timers = { q: [], setTimeout(fn, ms) { this.q.push({ fn, ms }); return this.q.length - 1; }, clearTimeout(i) { this.q[i] = null; } };
  const project = makeProject();
  const results = [];
  const a = createAutosaver(store, () => project, { delayMs: 500, timers, onResult: (r) => results.push(r) });
  a.notify(); a.notify(); a.notify();
  assert.equal(a.pending, true);
  const live = timers.q.filter(Boolean);
  assert.equal(live.length, 1); assert.equal(live[0].ms, 500);
  await live[0].fn();
  assert.deepEqual(saved, ['D']); assert.deepEqual(results, [{ ok: true }]); assert.equal(a.pending, false);
});

test('autosaver does nothing when no project is open', async () => {
  let called = false;
  const a = createAutosaver({ save: async () => { called = true; } }, () => null);
  await a.flush();
  assert.equal(called, false);
});
