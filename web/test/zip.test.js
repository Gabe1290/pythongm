import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readZip, writeZip, crc32, safeEntryName, ZipError, LIMITS } from '../src/zip.js';

const enc = (s) => new TextEncoder().encode(s);
const rand = (n) => { const a = new Uint8Array(n); let x = 12345; for (let i = 0; i < n; i++) { x = (x * 1103515245 + 12345) & 0x7fffffff; a[i] = x >> 16; } return a; };

test('crc32 known answer', () => { assert.equal(crc32(enc('123456789')), 0xcbf43926); });

test('round trip: text, binary, empty file, unicode name, nested folders', async () => {
  const files = new Map([
    ['project.json', enc('{"name":"é"}')],
    ['sprites/spr_é.png', rand(5000)],
    ['sounds/boom.ogg', rand(200)],
    ['empty.txt', new Uint8Array(0)],
    ['objects/a/b/c.json', enc('x'.repeat(10000))],
  ]);
  const back = await readZip(await writeZip(files));
  assert.deepEqual([...back.keys()].sort(), [...files.keys()].sort());
  for (const [k, v] of files) assert.deepEqual(back.get(k), v, k);
});

test('output is stable for the same input and time', async () => {
  const files = new Map([['b', enc('2')], ['a', enc('1')]]);
  const now = new Date(2026, 11, 14, 10, 0, 0);
  assert.deepEqual(await writeZip(files, { now }), await writeZip(new Map([...files].reverse()), { now }));
});

test('unsafe names are refused on read and on write', async () => {
  for (const bad of ['../x', '/etc/passwd', 'a/../../x', 'C:/x', 'a\0b', '']) assert.equal(safeEntryName(bad), null, JSON.stringify(bad));
  assert.equal(safeEntryName('sprites\\a.png'), 'sprites/a.png');
  assert.equal(safeEntryName('./a//b.png'), 'a/b.png');
  await assert.rejects(writeZip(new Map([['../x', enc('x')]])), (e) => e.code === 'unsafe-name');
  // a hand-made archive with a traversal name
  const zip = await writeZip(new Map([['aaaa', enc('x')]]));
  const text = new TextDecoder('latin1').decode(zip).replaceAll('aaaa', '../a');
  const evil = Uint8Array.from(text, (c) => c.charCodeAt(0));
  await assert.rejects(readZip(evil), (e) => e instanceof ZipError && e.code === 'unsafe-name');
});

test('a damaged file is detected by its CRC', async () => {
  const zip = await writeZip(new Map([['a.bin', rand(300)]]));
  zip[40 + 10] ^= 0xff;                       // a byte inside the stored/deflated data
  await assert.rejects(readZip(zip), (e) => e instanceof ZipError);
});

test('not a zip, truncated, encrypted', async () => {
  await assert.rejects(readZip(enc('hello world, this is not a zip file at all')), (e) => e.code === 'not-a-zip');
  const zip = await writeZip(new Map([['a', enc('1')]]));
  await assert.rejects(readZip(zip.slice(0, zip.length - 30)), (e) => e instanceof ZipError);
  const enc2 = zip.slice();
  const dv = new DataView(enc2.buffer);
  const cd = dv.getUint32(enc2.length - 22 + 16, true);
  dv.setUint16(cd + 8, 1, true);              // general-purpose flag bit 0: encrypted
  await assert.rejects(readZip(enc2), (e) => e.code === 'encrypted');
});

test('size and entry-count limits', async () => {
  const zip = await writeZip(new Map([['a', enc('x'.repeat(100))]]));
  const old = LIMITS.maxTotalBytes;
  LIMITS.maxTotalBytes = 50;
  try { await assert.rejects(readZip(zip), (e) => e.code === 'too-big'); } finally { LIMITS.maxTotalBytes = old; }
  const oldN = LIMITS.maxEntries;
  LIMITS.maxEntries = 0;
  try { await assert.rejects(readZip(zip), (e) => e.code === 'too-many'); } finally { LIMITS.maxEntries = oldN; }
});

test('an entry that inflates beyond its declared size is cut off (zip bomb)', async () => {
  const zip = await writeZip(new Map([['a', enc('x'.repeat(100000))]]));
  const dv = new DataView(zip.buffer);
  const cd = dv.getUint32(zip.length - 22 + 16, true);
  dv.setUint32(cd + 24, 10, true);            // central directory now claims 10 bytes
  await assert.rejects(readZip(zip), (e) => e.code === 'too-big');
});
