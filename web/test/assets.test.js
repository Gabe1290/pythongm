import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Project } from '../src/project.js';
import { AssetError } from '../src/assets.js';

const enc = (v) => new TextEncoder().encode(typeof v === 'string' ? v : JSON.stringify(v));
const dec = (b) => JSON.parse(new TextDecoder().decode(b));
const NOW = '2026-12-14T10:00:00';
const ACTIONS = [
  { name: 'set_sprite', parameters: [{ name: 'sprite', param_type: 'sprite' }] },
  { name: 'play_sound', parameters: [{ name: 'sound', param_type: 'sound' }] },
  { name: 'goto_room', parameters: [{ name: 'room', param_type: 'room' }] },
  { name: 'create_instance', parameters: [{ name: 'object', param_type: 'object' }] },
  { name: 'spawn', parameters: [{ name: 'what', param_type: 'object' }] },     // typed, with a name the desktop does not know
  { name: 'if_condition', parameters: [{ name: 'then_actions', param_type: 'action_list' }, { name: 'else_actions', param_type: 'action_list' }] },
];

function make({ side = true, extraFiles = {} } = {}) {
  const objects = {
    obj_player: { name: 'obj_player', asset_type: 'object', sprite: 'spr_p', parent: 'obj_base', events: {} },
    obj_base: { name: 'obj_base', asset_type: 'object', sprite: '', events: {} },
    obj_wall: { name: 'obj_wall', asset_type: 'object', sprite: 'spr_w', events: {} },
  };
  const sideBodies = {
    obj_player: { events: {
      create: { actions: [{ action: 'set_sprite', parameters: { sprite: 'spr_p' } }, { action: 'play_sound', parameters: { sound: 'boom' } }] },
      collision_with_obj_wall: { actions: [{ action: 'goto_room', parameters: { room: 'room1' } }], target_object: 'obj_wall' },
      not_collision_with_obj_wall: { actions: [] },
      keyboard: { left: { actions: [{ action: 'if_condition', parameters: {
        then_actions: [{ action: 'create_instance', parameters: { object: 'obj_wall' } }],
        else_actions: [{ action: 'spawn', parameters: { what: 'obj_wall' } }, { action: 'set_sprite', parameters: { sprite: 'spr_p' } }] } }] } },
    } },
    obj_base: { events: {} },
    obj_wall: { events: {}, mystery_key: 7 },
  };
  const files = new Map();
  files.set('project.json', enc({ name: 'T', assets: {
    objects: side ? Object.fromEntries(Object.entries(objects).map(([k, v]) => [k, { ...v, events: {}, _external_file: `objects/${k}.json` }])) : Object.fromEntries(Object.entries(objects).map(([k, v]) => [k, { ...v, events: sideBodies[k].events }])),
    sprites: { spr_p: { name: 'spr_p', asset_type: 'sprite', file_path: 'sprites/spr_p.png', thumbnail: 'thumbnails/spr_p_thumb.png' }, spr_w: { name: 'spr_w', asset_type: 'sprite' } },
    sounds: { boom: { name: 'boom', asset_type: 'sound', file_path: 'sounds/boom.ogg' } },
    backgrounds: { sky: { name: 'sky', asset_type: 'background', file_path: 'backgrounds/sky.png' } },
    rooms: { room0: { name: 'room0', asset_type: 'room', instances: [], _external_file: 'rooms/room0.json' }, room1: { name: 'room1', asset_type: 'room', instances: [], _external_file: 'rooms/room1.json' }, room2: { name: 'room2', asset_type: 'room', instances: [] } },
  } }));
  if (side) for (const [k, v] of Object.entries(sideBodies)) files.set(`objects/${k}.json`, enc(v));
  files.set('rooms/room0.json', enc({ instances: [{ object_name: 'obj_player', x: 0, y: 0 }, { object: 'obj_player', x: 5, y: 5 }, { object_name: 'obj_wall', x: 9, y: 9 }], background_image: 'sky', backgrounds: [{ background_image: 'sky' }, { background_image: '' }], width: 320 }));
  files.set('rooms/room1.json', enc({ instances: [{ object_name: 'obj_wall', x: 1, y: 1 }] }));
  files.set('sprites/spr_p.png', new Uint8Array([1, 2, 3]));
  files.set('sprites/spr_p.json', enc({ width: 32, height: 32, file_path: 'sprites/spr_p.png', thumbnail: 'thumbnails/spr_p_thumb.png' }));
  files.set('thumbnails/spr_p_thumb.png', new Uint8Array([9]));
  files.set('sounds/boom.ogg', new Uint8Array([4, 5]));
  for (const [k, v] of Object.entries(extraFiles)) files.set(k, v);
  const project = Project.fromFiles(files);
  return { project, assets: project.assets({ actions: ACTIONS, now: () => NOW }) };
}

test('lists assets in project order and merges the side files', () => {
  const { assets } = make();
  assert.deepEqual(assets.names('objects'), ['obj_player', 'obj_base', 'obj_wall']);
  assert.deepEqual(assets.names('rooms'), ['room0', 'room1', 'room2']);
  assert.equal(assets.get('rooms', 'room0').instances.length, 3);
  assert.equal(assets.get('rooms', 'room0').width, 320);
  assert.equal(Object.keys(assets.get('objects', 'obj_player').events).length, 4);
  assert.equal(assets.get('sprites', 'spr_p').width, 32);
  assert.equal(assets.get('objects', 'nope'), undefined);
});

test('create: an object and a room, validated, placed last, written like the desktop does', () => {
  const { project, assets } = make();
  assert.throws(() => assets.create('objects', 'bad/name'), (e) => e instanceof AssetError && e.code === 'chars');
  assert.throws(() => assets.create('objects', 'OBJ_WALL'), (e) => e.code === 'exists');
  assert.throws(() => assets.create('objects', '5'), (e) => e.code === 'digits');
  assert.throws(() => assets.create('sprites', 'x'), (e) => e.code === 'kind');
  assert.equal(assets.create('objects', ' obj_new '), 'obj_new');
  assert.equal(assets.create('rooms', 'level2'), 'level2');
  assert.equal(project.dirty, true);
  const out = project.toFiles();
  assert.deepEqual(dec(out.get('objects/obj_new.json')).events, {});
  assert.equal(dec(out.get('rooms/level2.json')).width, 640);
  const data = dec(out.get('project.json'));
  assert.deepEqual(Object.keys(data.assets.objects).slice(-1), ['obj_new']);
  assert.equal(data.assets.objects.obj_new._external_file, 'objects/obj_new.json');
  assert.deepEqual(data.assets.rooms.level2.instances, []);               // instances live in the room file only
  assert.equal(data.assets.rooms.level2._external_file, 'rooms/level2.json');
});

test('create in a project with no objects/ folder keeps the object embedded, like the desktop', () => {
  const { project, assets } = make({ side: false });
  assets.create('objects', 'obj_new');
  const out = project.toFiles();
  assert.equal(out.has('objects/obj_new.json'), false);
  assert.deepEqual(dec(out.get('project.json')).assets.objects.obj_new.events, {});
  assert.equal(dec(out.get('project.json')).assets.objects.obj_new.solid, false);
});

test('rename a sprite: file, thumbnail, side file, and every reference', () => {
  const { project, assets } = make();
  const r = assets.rename('sprites', 'spr_p', 'spr_hero');
  assert.deepEqual(r.objects, ['obj_player']);
  const out = project.toFiles();
  assert.deepEqual([...out.keys()].filter((k) => k.includes('spr_p')), []);
  assert.deepEqual(out.get('sprites/spr_hero.png'), new Uint8Array([1, 2, 3]));
  assert.deepEqual(out.get('thumbnails/spr_hero_thumb.png'), new Uint8Array([9]));
  const body = dec(out.get('sprites/spr_hero.json'));
  assert.equal(body.name, 'spr_hero'); assert.equal(body.file_path, 'sprites/spr_hero.png'); assert.equal(body.width, 32);
  const player = dec(out.get('objects/obj_player.json'));
  assert.equal(player.sprite, 'spr_hero');
  assert.equal(player.events.create.actions[0].parameters.sprite, 'spr_hero');
  assert.equal(player.events.keyboard.left.actions[0].parameters.else_actions[1].parameters.sprite, 'spr_hero');
  assert.equal(JSON.stringify(dec(out.get('objects/obj_wall.json'))).includes('spr_p'), false);
  assert.deepEqual(Object.keys(dec(out.get('project.json')).assets.sprites), ['spr_hero', 'spr_w']);   // keeps its place
});

test('rename an object: instances (both keys), parent, collision events, targets, nested actions, typed params', () => {
  const { project, assets } = make();
  const r = assets.rename('objects', 'obj_wall', 'obj_brick');
  assert.deepEqual(r.rooms.sort(), ['room0', 'room1']);
  assert.deepEqual(r.objects, ['obj_player']);
  const out = project.toFiles();
  const rooms = dec(out.get('rooms/room0.json'));
  assert.deepEqual(rooms.instances.map((i) => i.object_name ?? i.object), ['obj_player', 'obj_player', 'obj_brick']);
  assert.equal(dec(out.get('rooms/room1.json')).instances[0].object_name, 'obj_brick');
  const ev = dec(out.get('objects/obj_player.json')).events;
  assert.deepEqual(Object.keys(ev), ['create', 'collision_with_obj_brick', 'not_collision_with_obj_brick', 'keyboard']);   // order kept
  assert.equal(ev.collision_with_obj_brick.target_object, 'obj_brick');
  const left = ev.keyboard.left.actions[0].parameters;
  assert.equal(left.then_actions[0].parameters.object, 'obj_brick');
  assert.equal(left.else_actions[0].parameters.what, 'obj_brick');            // found by its declared type, not a hard-coded name
  assert.equal(out.has('objects/obj_wall.json'), false);
  assert.equal(dec(out.get('objects/obj_brick.json')).mystery_key, 7);          // an unknown key of the file is carried through
  const base = assets.rename('objects', 'obj_base', 'obj_root');
  assert.deepEqual(base.objects, ['obj_player']);                              // parent
  assert.equal(dec(project.toFiles().get('objects/obj_player.json')).parent, 'obj_root');
});

test('rename a room keeps the room order; rename sounds and backgrounds update their references', () => {
  const { project, assets } = make();
  assets.rename('rooms', 'room0', 'menu');
  assert.deepEqual(assets.names('rooms'), ['menu', 'room1', 'room2']);        // room0 started the game; it still does
  assets.rename('rooms', 'room1', 'level');
  assert.equal(assets.get('objects', 'obj_player').events.collision_with_obj_wall.actions[0].parameters.room, 'level');
  assets.rename('sounds', 'boom', 'bang');
  assert.equal(assets.get('objects', 'obj_player').events.create.actions[1].parameters.sound, 'bang');
  const out0 = project.toFiles();
  assert.ok(out0.has('sounds/bang.ogg') && !out0.has('sounds/boom.ogg'));
  assert.equal(dec(out0.get('project.json')).assets.sounds.bang.file_path, 'sounds/bang.ogg');
  assets.rename('backgrounds', 'sky', 'ciel');
  const room = assets.get('rooms', 'menu');
  assert.equal(room.background_image, 'ciel'); assert.equal(room.backgrounds[0].background_image, 'ciel'); assert.equal(room.backgrounds[1].background_image, '');
});

test('rename refuses bad names and leaves everything as it was', () => {
  const { project, assets } = make();
  const before = [...project.toFiles()].map(([k, v]) => [k, [...v].join()]).join('|');
  for (const bad of ['', 'a/b', 'obj_base', 'OBJ_BASE', '9']) assert.throws(() => assets.rename('objects', 'obj_wall', bad), AssetError, bad);
  assert.throws(() => assets.rename('objects', 'ghost', 'x'), (e) => e.code === 'missing');
  assert.equal([...project.toFiles()].map(([k, v]) => [k, [...v].join()]).join('|'), before);
  assert.deepEqual(assets.rename('objects', 'obj_wall', 'obj_wall'), { objects: [], rooms: [] });   // same name: no-op
});

test('delete: files and entry go, a deleted sprite is blanked in the objects that used it', () => {
  const { project, assets } = make();
  assert.deepEqual(assets.usages('sprites', 'spr_p').map((u) => u.holder).sort(), ['obj_player', 'obj_player', 'obj_player']);
  const r = assets.remove('sprites', 'spr_p');
  assert.deepEqual(r.cleared, [{ object: 'obj_player', field: 'sprite' }]);
  const out = project.toFiles();
  assert.deepEqual([...out.keys()].filter((k) => k.includes('spr_p')), []);
  assert.equal(dec(out.get('objects/obj_player.json')).sprite, '');
  assert.equal(assets.has('sprites', 'spr_p'), false);
  assets.remove('objects', 'obj_base');
  assert.equal(project.toFiles().has('objects/obj_base.json'), false);
  assert.throws(() => assets.remove('objects', 'obj_base'), (e) => e.code === 'missing');
});

test('untouched assets are never rewritten, and a project nobody edited saves byte-identical', async () => {
  const { project, assets } = make();
  assets.get('objects', 'obj_player');                      // merely reading
  assets.names('rooms');
  const before = new Map(project.files);
  const out = project.toFiles();
  for (const [k, v] of before) assert.equal(out.get(k), v, k);          // the very same bytes objects
  assets.rename('objects', 'obj_base', 'obj_root');
  const out2 = project.toFiles();
  assert.equal(out2.get('rooms/room1.json'), before.get('rooms/room1.json'));     // not part of the change
  assert.equal(out2.get('sprites/spr_p.json'), before.get('sprites/spr_p.json'));
});

test('a rename survives a save and reopen through the zip', async () => {
  const { project, assets } = make();
  assets.rename('objects', 'obj_wall', 'obj_brick');
  const again = await Project.fromZip(await project.toZip());
  const a2 = again.assets({ actions: ACTIONS });
  assert.deepEqual(a2.names('objects'), ['obj_player', 'obj_base', 'obj_brick']);
  assert.equal(a2.get('objects', 'obj_player').events.collision_with_obj_brick.target_object, 'obj_brick');
  assert.equal(a2.get('rooms', 'room0').instances[2].object_name, 'obj_brick');
});

test('a background is renamed where actions and tiles name it too; a sprite only where no background has the name', () => {
  const act = (action, parameters) => ({ action, parameters });
  const make = () => {
    const data = { name: 'T', assets: {
      sprites: { spr_sky: { name: 'spr_sky' }, both: { name: 'both' } },
      backgrounds: { sky: { name: 'sky', file_path: 'backgrounds/sky.png' }, both: { name: 'both' } },
      objects: { o: { name: 'o', events: { create: { actions: [act('set_background', { background: 'sky' }), act('draw_background', { background: 'spr_sky' }),
        act('show_highscore', { background: 'sky' }), act('set_background', { background: 'both' })] } } } },
      rooms: { r: { name: 'r', instances: [], tiles: [{ background_name: 'sky', x: 0 }, { background_name: 'both', x: 1 }] } } } };
    return Project.fromFiles(new Map([['project.json', new TextEncoder().encode(JSON.stringify(data))], ['backgrounds/sky.png', new Uint8Array([1])]])).assets();
  };
  const named = (assets) => assets.get('objects', 'o').events.create.actions.map((a) => a.parameters.background);
  let assets = make();
  assert.equal(assets.usages('backgrounds', 'sky').length, 2);
  assert.deepEqual(assets.rename('backgrounds', 'sky', 'ciel'), { objects: ['o'], rooms: ['r'] });
  assert.deepEqual(named(assets), ['ciel', 'spr_sky', 'sky', 'both']);                     // show_highscore's is a colour
  assert.deepEqual(assets.get('rooms', 'r').tiles.map((x) => x.background_name), ['ciel', 'both']);
  assert.equal(assets.get('backgrounds', 'ciel').file_path, 'backgrounds/ciel.png');
  assets = make();
  assets.rename('sprites', 'spr_sky', 'spr_ciel');
  assets.rename('sprites', 'both', 'spr_both');                                            // the game shows the background
  assert.deepEqual(named(assets), ['sky', 'spr_ciel', 'sky', 'both']);
});

test('a sprite and a background never get the same name', () => {
  const data = { name: 'T', assets: { sprites: { hero: { name: 'hero' }, twin: { name: 'twin' } }, backgrounds: { sky: { name: 'sky' }, twin: { name: 'twin' } }, objects: { sun: { name: 'sun' } } } };
  const assets = Project.fromFiles(new Map([['project.json', new TextEncoder().encode(JSON.stringify(data))]])).assets();
  assert.equal(assets.validateNewName('sprites', 'Sky').code, 'exists');
  assert.equal(assets.validateNewName('backgrounds', 'hero').code, 'exists');
  assert.equal(assets.validateNewName('backgrounds', 'sun').valid, true);                  // an object may
  assert.equal(assets.uniqueName('backgrounds', 'hero'), 'hero_1');
  assert.throws(() => assets.rename('backgrounds', 'sky', 'hero'));
  assert.deepEqual(assets.names('backgrounds'), ['sky', 'twin']);
  assets.rename('backgrounds', 'sky', 'Sky');                                              // only its own old name
  assets.rename('sprites', 'twin', 'twin');                                                // a project that already has a pair opens and can be repaired
  assets.rename('sprites', 'twin', 'spr_twin');
  assert.deepEqual(assets.names('sprites'), ['hero', 'spr_twin']);
});
