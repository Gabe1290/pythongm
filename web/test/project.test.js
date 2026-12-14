import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Project, ProjectError, ProjectTooNewError } from '../src/project.js';
import { writeZip } from '../src/zip.js';

const enc = (s) => new TextEncoder().encode(s);
const proj = (extra = {}) => JSON.stringify({ name: 'Demo', assets: { objects: { a: {}, b: {} }, rooms: { r: {} }, sprites: {} }, ...extra }, null, 2);
const zipOf = (entries) => writeZip(new Map(Object.entries(entries).map(([k, v]) => [k, typeof v === 'string' ? enc(v) : v])));

test('opens a project zip with project.json at the root', async () => {
  const p = await Project.fromZip(await zipOf({ 'project.json': proj(), 'objects/a.json': '{}', 'sprites/x.png': new Uint8Array([1, 2, 3]) }));
  assert.equal(p.name, 'Demo');
  assert.deepEqual(p.assetCounts(), { objects: 2, rooms: 1, sprites: 0 });
  assert.equal(p.dirty, false);
  assert.deepEqual([...p.files.keys()].sort(), ['objects/a.json', 'project.json', 'sprites/x.png']);
});

test('opens a zip whose project sits in one top-level folder, dropping macOS and trash junk', async () => {
  const p = await Project.fromZip(await zipOf({
    'My Game/project.json': proj(), 'My Game/rooms/r.json': '{}', 'My Game/.DS_Store': 'x',
    'My Game/.trash/old.json': '{}', '__MACOSX/My Game/._project.json': 'x',
  }));
  assert.deepEqual([...p.files.keys()].sort(), ['project.json', 'rooms/r.json']);
});

test('no project.json / several projects / damaged JSON / not an object', async () => {
  await assert.rejects(Project.fromZip(await zipOf({ 'readme.txt': 'x' })), (e) => e instanceof ProjectError && e.code === 'no-project');
  await assert.rejects(Project.fromZip(await zipOf({ 'a/project.json': proj(), 'b/project.json': proj() })), (e) => e.code === 'ambiguous');
  await assert.rejects(Project.fromZip(await zipOf({ 'project.json': '{not json' })), (e) => e.code === 'bad-json');
  await assert.rejects(Project.fromZip(await zipOf({ 'project.json': '[1,2]' })), (e) => e.code === 'bad-json');
  await assert.rejects(Project.fromZip(await zipOf({ 'project.json': 'null' })), (e) => e.code === 'bad-json');
});

test('a project from a newer format is refused', async () => {
  await assert.rejects(Project.fromZip(await zipOf({ 'project.json': proj({ format_version: '2.0' }) })), (e) => e instanceof ProjectTooNewError);
});

test('saving an untouched project writes every file back byte-for-byte', async () => {
  // compact JSON with a trailing newline and unusual key order: re-serialising it would change the bytes
  const original = { 'project.json': JSON.stringify({ z: 1, name: 'Demo', assets: {}, future_key: { keep: 'me' } }) + '\n', 'sounds/s.ogg': Uint8Array.from({ length: 999 }, (_, i) => i % 251) };
  const p = await Project.fromZip(await zipOf(original));
  const again = await Project.fromZip(await p.toZip());
  for (const [k, v] of Object.entries(original)) assert.deepEqual(again.files.get(k), typeof v === 'string' ? enc(v) : v, k);
});

test('a touched project.json is re-serialised and keeps unknown keys', async () => {
  const p = await Project.fromZip(await zipOf({ 'project.json': proj({ future_key: [1, 2] }) }));
  p.data.name = 'Renamed';
  p.touch();
  assert.equal(p.dirty, true);
  const again = await Project.fromZip(await p.toZip());
  assert.equal(again.data.name, 'Renamed');
  assert.deepEqual(again.data.future_key, [1, 2]);
});

test('change listeners fire; markSaved clears the dirty flag', async () => {
  const p = await Project.fromZip(await zipOf({ 'project.json': proj() }));
  let n = 0;
  const off = p.onChange(() => n++);
  p.setFile('sprites/new.png', new Uint8Array([9]));
  assert.equal(n, 1); assert.equal(p.dirty, true);
  p.markSaved(); assert.equal(p.dirty, false);
  off(); p.removeFile('sprites/new.png'); assert.equal(n, 1);
});

test('zip file name is safe', async () => {
  const p = await Project.fromZip(await zipOf({ 'project.json': proj({ name: 'Level 1: Go?' }) }));
  assert.equal(p.zipFileName, 'Level 1_ Go_.zip');
  const q = await Project.fromZip(await zipOf({ 'project.json': JSON.stringify({}) }));
  assert.equal(q.zipFileName, 'project.zip');
});
