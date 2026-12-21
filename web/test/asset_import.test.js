import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Project } from '../src/project.js';
import { AssetError } from '../src/assets.js';
import { drawNewBackground, importFile, kindOfFile, nameFromFile, setAnimation, setOrigin, LIMITS } from '../src/asset_import.js';

const enc = (v) => new TextEncoder().encode(typeof v === 'string' ? v : JSON.stringify(v));
const dec = (b) => JSON.parse(new TextDecoder().decode(b));
const probe = (width, height) => async () => ({ width, height });
const png = new Uint8Array([1, 2, 3]);

function make({ side = true } = {}) {
  const data = { name: 'p', assets: { sprites: { hero: { name: 'hero', asset_type: 'sprite' } }, sounds: {}, objects: {}, rooms: {} } };
  const files = new Map([['project.json', enc(data)]]);
  if (side) files.set('sprites/hero.json', enc({ name: 'hero', asset_type: 'sprite', frames: 1 }));
  return Project.fromFiles(files);
}

test('file kinds and names', () => {
  assert.equal(kindOfFile('A.PNG'), 'sprites');
  assert.equal(kindOfFile('a.ogg'), 'sounds');
  for (const f of ['a.zip', 'a.tga', 'a.flac', 'png', 'a.constructor']) assert.equal(kindOfFile(f), null, f);
  assert.equal(nameFromFile('My hero?.png', 'sprites'), 'My hero_');
  assert.equal(nameFromFile('12.png', 'sprites'), 'sprite_12');
  assert.equal(nameFromFile('...png', 'sprites'), 'sprite');
  assert.equal(nameFromFile('con.wav', 'sounds'), 'sound_con');
  assert.equal(nameFromFile('éléphant.png', 'sprites'), 'éléphant');
});

test('a sprite is written like the desktop writes it, in both places', async () => {
  const p = make();
  const assets = p.assets({ now: () => 'NOW' });
  const r = await importFile(assets, 'Hero.png', png, { probe: probe(33, 20), thumbnail: async () => enc('thumb') });
  assert.deepEqual(r, { kind: 'sprites', name: 'Hero_1' });             // "hero" is taken, whatever the case
  const files = p.toFiles();
  assert.deepEqual(files.get('sprites/Hero_1.png'), png);
  assert.ok(files.has('thumbnails/Hero_1_thumb.png'));
  const body = dec(files.get('sprites/Hero_1.json'));
  const { file_hash: hash, ...rest } = body;
  assert.match(hash, /^[0-9a-f]{64}$/);
  assert.deepEqual(rest, { name: 'Hero_1', asset_type: 'sprite', file_path: 'sprites/Hero_1.png', imported: true,
    created: 'NOW', modified: 'NOW', width: 33, height: 20, frame_width: 33, frame_height: 20, origin_x: 16, origin_y: 10,
    frames: 1, speed: 10, animation_type: 'single', thumbnail: 'thumbnails/Hero_1_thumb.png' });
  assert.deepEqual(dec(files.get('project.json')).assets.sprites.Hero_1, { name: 'Hero_1', asset_type: 'sprite', _external_file: 'sprites/Hero_1.json' });
  assert.equal(p.dirty, true);
});

test('a sound goes into project.json', async () => {
  const p = make();
  const { name } = await importFile(p.assets(), 'boom.wav', png);
  const entry = dec(p.toFiles().get('project.json')).assets.sounds[name];
  assert.equal(entry.file_path, 'sounds/boom.wav');
  assert.equal(entry.volume, 1);
  assert.equal(entry.loop, false);
});

test('two imports of one file get different names and files', async () => {
  const p = make();
  const [a, b] = await Promise.all([1, 2].map(() => importFile(p.assets(), 'x.png', png, { probe: probe(4, 4) })));
  assert.notEqual(a.name, b.name);
  assert.ok(p.files.has(`sprites/${a.name}.png`) && p.files.has(`sprites/${b.name}.png`));
});

test('refused files change nothing', async () => {
  const p = make();
  const assets = p.assets();
  const cases = [
    ['a.txt', png, probe(1, 1), 'type'],
    ['a.png', new Uint8Array(), probe(1, 1), 'empty'],
    ['a.png', new Uint8Array(LIMITS.imageBytes + 1), probe(1, 1), 'too-big'],
    ['a.wav', new Uint8Array(LIMITS.soundBytes + 1), probe(1, 1), 'too-big'],
    ['a.png', png, async () => { throw new Error('bad'); }, 'unreadable'],
    ['a.png', png, probe(LIMITS.imageSide + 1, 2), 'too-large'],
  ];
  for (const [file, bytes, pr, code] of cases) {
    await assert.rejects(importFile(assets, file, bytes, { probe: pr }), (e) => e instanceof AssetError && e.code === code, `${file} ${code}`);
  }
  assert.equal(p.dirty, false);
  assert.equal(p.files.size, 2);
});

test('frames cut a strip and recentre the origin; the origin stays inside a frame', async () => {
  const p = make();
  const assets = p.assets();
  const { name } = await importFile(assets, 'walk.png', png, { probe: probe(100, 20) });
  setAnimation(assets, name, { frames: 3 });
  let b = assets.get('sprites', name);
  assert.deepEqual([b.frames, b.frame_width, b.frame_height, b.origin_x, b.origin_y, b.animation_type], [3, 33, 20, 16, 10, 'strip_h']);
  setOrigin(assets, name, 500, -4);
  assert.deepEqual([b.origin_x, b.origin_y], [33, 0]);
  setAnimation(assets, name, { speed: 500 });
  assert.equal(b.speed, 120);
  assert.deepEqual([b.origin_x, b.origin_y], [33, 0]);                  // speed alone leaves the origin
  setAnimation(assets, name, { frames: 0 });
  assert.deepEqual([b.frames, b.frame_width, b.animation_type], [1, 100, 'single']);
});

test('a project without sprite side files keeps the whole sprite in project.json, and delete removes its files', async () => {
  const p = make({ side: false });
  const assets = p.assets();
  const { name } = await importFile(assets, 'dot.png', png, { probe: probe(4, 4), thumbnail: async () => enc('t') });
  let files = p.toFiles();
  assert.equal(dec(files.get('project.json')).assets.sprites[name].width, 4);
  assert.equal(files.has(`sprites/${name}.json`), false);
  assets.remove('sprites', name);
  files = p.toFiles();
  for (const f of files.keys()) assert.ok(!f.includes('dot'), f);
});

test('a picture imported as a background, a sound beside it, and a new blank background', async () => {
  const p = make();
  const assets = p.assets({ now: () => 'NOW' });
  const r = await importFile(assets, '12.png', png, { probe: probe(300, 200), thumbnail: async () => enc('thumb'), picturesAs: 'backgrounds' });
  assert.deepEqual(r, { kind: 'backgrounds', name: 'background_12' });
  assert.equal((await importFile(assets, 'Hero.png', png, { probe: probe(9, 9), picturesAs: 'backgrounds' })).name, 'Hero_1');     // a sprite has it
  assert.equal((await importFile(assets, 'boom.wav', png, { picturesAs: 'backgrounds' })).kind, 'sounds');
  const name = await drawNewBackground(assets, ' bg_sky ');
  assert.equal(name, 'bg_sky');
  await assert.rejects(drawNewBackground(assets, 'hero'), (e) => e.code === 'exists');
  const files = p.toFiles();
  const { background_12: { file_hash: hash, ...got }, bg_sky: blank } = dec(files.get('project.json')).assets.backgrounds;
  assert.match(hash, /^[0-9a-f]{64}$/);
  assert.deepEqual(got, { name: 'background_12', asset_type: 'background', file_path: 'backgrounds/background_12.png', imported: true, created: 'NOW',
    modified: 'NOW', width: 300, height: 200, tile_horizontal: false, tile_vertical: false, thumbnail: 'thumbnails/background_12_thumb.png' });
  assert.deepEqual(blank, { name: 'bg_sky', asset_type: 'background', file_path: 'backgrounds/bg_sky.png', width: 640, height: 480,
    tile_horizontal: false, tile_vertical: false, imported: true, created: 'NOW', modified: 'NOW' });
  assert.ok(files.get('backgrounds/bg_sky.png').length > 50);
  assert.equal([...files.keys()].some((f) => f.startsWith('backgrounds/') && f.endsWith('.json')), false);
});
