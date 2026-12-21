import { test } from 'node:test';
import assert from 'node:assert/strict';
import { History, addCommand, removeCommand, moveCommand, reorderCommand, propertyCommand, backgroundCommand, backgroundLayers, newInstance, instancesAt, clampSize, snap } from '../src/room_model.js';

const room = () => ({ width: 320, instances: [{ object_name: 'a', x: 0, y: 0, extra: 1 }, { object: 'b', x: 32, y: 0 }] });
const info = () => ({ w: 32, h: 32, ox: 0, oy: 0 });

test('every command undoes back to the exact room', () => {
  const r = room(); const original = structuredClone(r);
  const h = new History(r);
  h.run(addCommand([newInstance('c', 64, 0)]));
  h.run(removeCommand(r, [r.instances[0], r.instances[2]]));
  h.run(moveCommand([{ instance: r.instances[0], from: [32, 0], to: [96, 64] }]));
  h.run(addCommand([newInstance('d', 0, 0)]));
  h.run(reorderCommand(r, r.instances[1], false));
  h.run(propertyCommand(r, 'width', 640));
  h.run(propertyCommand(r, 'background_color', '#000000'));
  const after = structuredClone(r);
  while (h.undo());
  assert.deepEqual(r, original);
  assert.equal(Object.hasOwn(r, 'background_color'), false);
  while (h.redo());
  assert.deepEqual(r, after);
});

test('nothing to do is not recorded; a new command drops the redo list', () => {
  const r = room(); const h = new History(r);
  assert.equal(h.run(propertyCommand(r, 'width', 320)), false);
  assert.equal(h.run(reorderCommand(r, r.instances[1], true)), false);
  assert.equal(h.canUndo, false);
  h.run(addCommand([newInstance('c', 1, 1)])); h.undo();
  h.run(addCommand([newInstance('c', 2, 2)]));
  assert.equal(h.canRedo, false);
});

test('hit test is topmost first and honours origin and scale', () => {
  const r = { instances: [{ object_name: 'low', x: 0, y: 0 }, { object_name: 'high', x: 0, y: 0, scale_x: 2 }] };
  assert.deepEqual(instancesAt(r, 10, 10, info).map((i) => i.object_name), ['high', 'low']);
  assert.deepEqual(instancesAt(r, 40, 10, info).map((i) => i.object_name), ['high']);
  assert.equal(instancesAt(r, 40, 10, () => ({ w: 32, h: 32, ox: -16, oy: 0 })).length, 2);
});

test('sizes and snapping', () => {
  assert.equal(clampSize('10', 99), 64);
  assert.equal(clampSize('1e9', 99), 16384);
  assert.equal(clampSize('', 99), 99);
  assert.equal(clampSize('abc', 99), 99);
  assert.equal(snap(95, 32), 64);
  assert.equal(snap(95.6, 0), 96);
});

test('a background goes in the first layer, and undoes back to the older single one', () => {
  const r = { background_image: 'old', tile_vertical: true }; const h = new History(r);
  const original = structuredClone(r);
  assert.equal(h.run(backgroundCommand(r, { background_image: 'old' })), false);      // it is already shown
  h.run(backgroundCommand(r, { background_image: 'sky', stretch: false }));
  assert.equal(r.backgrounds.length, 8);
  assert.deepEqual([r.backgrounds[0].background_image, r.backgrounds[0].visible, r.backgrounds[0].tile_v, r.backgrounds[0].stretch], ['sky', true, true, false]);
  h.run(backgroundCommand(r, { visible: false, background_image: '' }));
  assert.equal(r.background_image, '');                                                  // or the game would show it again
  assert.equal(backgroundLayers(r)[0].visible, false);
  while (h.undo());
  assert.deepEqual(r, original);
});
