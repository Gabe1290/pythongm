import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { listEvents, eventLabel, addableEvents, addEvent, removeEvent, newAction, moveItem, parseValue } from '../src/event_model.js';

const load = (n) => JSON.parse(readFileSync(new URL(`../data/${n}.json`, import.meta.url)));
const catalog = load('events');
const actions = load('actions').actions;
const specs = (events, objects = ['obj_a'], preset = catalog.presets.beginner) => addableEvents(events, catalog, preset, objects).flatMap((g) => g.items.map((i) => i.spec));
const find = (events, path, ...rest) => specs(events, ...rest).find((s) => s.path.join('/') === path);

test('events are added in the desktop shapes', () => {
  const events = {};
  for (const path of ['create', 'collision_with_obj_a', 'keyboard/LEFT', 'alarm/alarm_3']) addEvent(events, find(events, path));
  assert.deepEqual(events.create, { actions: [] });
  assert.deepEqual(events.collision_with_obj_a, { actions: [], target_object: 'obj_a', negate: false });
  assert.deepEqual(events.keyboard.LEFT, { actions: [], key_code: catalog.keys.find((k) => k.key === 'LEFT').code });
  assert.deepEqual(events.alarm, { alarm_3: { actions: [] } });
  assert.deepEqual(listEvents(events).map((e) => e.path.join('/')), ['create', 'collision_with_obj_a', 'keyboard/LEFT', 'alarm/alarm_3']);
});

test('what exists is not offered again, whatever its case', () => {
  const events = { create: { actions: [] }, keyboard: { left: { actions: [] } }, alarm_2: { actions: [] } };
  assert.equal(find(events, 'create'), undefined);
  assert.equal(find(events, 'keyboard/LEFT'), undefined);
  assert.equal(find(events, 'alarm/alarm_2'), undefined);
  assert.ok(find(events, 'keyboard_press/LEFT'));
});

test('the preset limits what is offered', () => {
  const junior = specs({}, ['obj_a'], catalog.presets.junior).map((s) => s.path[0]);
  const all = specs({}, ['obj_a'], null).map((s) => s.path[0]);
  assert.ok(junior.length < all.length);
  assert.ok(junior.includes('create'));
});

test('removing the last key removes the container', () => {
  const events = { keyboard: { LEFT: { actions: [] }, up: { actions: [] } } };
  removeEvent(events, ['keyboard', 'LEFT']);
  assert.deepEqual(Object.keys(events.keyboard), ['up']);
  removeEvent(events, ['keyboard', 'up']);
  assert.deepEqual(events, {});
});

test('labels', () => {
  assert.equal(eventLabel(['not_collision_with_x'], catalog), 'Not colliding with x');
  assert.equal(eventLabel(['alarm', 'alarm_4'], catalog), 'Alarm 4');
  assert.equal(eventLabel(['unknown_event'], catalog), 'unknown_event');
});

test('a new action carries every default and no shared objects', () => {
  const def = actions.find((a) => a.name === 'if_next_room_exists');
  const a = newAction(def); const b = newAction(def);
  assert.deepEqual(Object.keys(a.parameters).filter((k) => !['target', 'target_object'].includes(k)), def.parameters.map((p) => p.name));
  const list = def.parameters.find((p) => p.param_type === 'action_list').name;
  a.parameters[list].push(1);
  assert.deepEqual(b.parameters[list], []);
});

test('typed values', () => {
  assert.equal(parseValue('number', ' 5 '), 5);
  assert.equal(parseValue('float', '-0.5'), -0.5);
  assert.equal(parseValue('number', 'self.x + 32'), 'self.x + 32');
  assert.equal(parseValue('string', '5'), '5');
  const l = [1, 2];
  assert.equal(moveItem(l, 0, -1), false);
  assert.equal(moveItem(l, 0, 1), true);
  assert.deepEqual(l, [2, 1]);
});
