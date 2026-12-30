import { test } from 'node:test';
import assert from 'node:assert/strict';
import { nonSolidStops } from '../src/solid_check.js';

const stop = { actions: [{ action: 'stop_movement', parameters: {} }] };
const objects = {
  person: { solid: false, events: { collision_with_wall: stop, collision_with_coin: { actions: [{ action: 'destroy_instance', parameters: {} }] } } },
  wall: { solid: false, events: {} },
  coin: { solid: false, events: {} },
  rock: { solid: true, events: {} },
};
const get = (n) => objects[n];
const names = Object.keys(objects);

test('a stopping collision between two non-solid objects is reported on both sides', () => {
  assert.deepEqual(nonSolidStops('person', names, get), ['wall']);
  assert.deepEqual(nonSolidStops('wall', names, get), ['person']);
});

test('a collision that does not stop the mover is fine', () => {
  assert.deepEqual(nonSolidStops('coin', names, get), []);
});

test('nothing is reported once either object is solid', () => {
  objects.wall.solid = true;
  assert.deepEqual(nonSolidStops('person', names, get), []);
  assert.deepEqual(nonSolidStops('wall', names, get), []);
  objects.wall.solid = false;
  objects.person.solid = true;
  assert.deepEqual(nonSolidStops('person', names, get), []);
  objects.person.solid = false;
});

test('zero speed inside a condition counts; a missing object does not', () => {
  objects.person.events = {
    collision_with_wall: { actions: [{ action: 'if_condition', parameters: { then_actions: [{ action: 'set_hspeed', parameters: { value: 0 } }] } }] },
    collision_with_ghost: stop,
  };
  assert.deepEqual(nonSolidStops('person', names, get), ['wall']);
});
