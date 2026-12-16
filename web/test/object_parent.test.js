import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ancestorsOf, parentChoices } from '../src/object_parent.js';

const parents = { b: 'a', c: 'b', x: 'y', y: 'x' };              // x <-> y: a loop already in a file
const of = (n) => parents[n] || '';
const names = ['a', 'b', 'c', 'd', 'x', 'y'];

test('ancestors follow the chain and stop at a loop', () => {
  assert.deepEqual([...ancestorsOf('c', of)], ['b', 'a']);
  assert.deepEqual([...ancestorsOf('a', of)], []);
  assert.deepEqual([...ancestorsOf('x', of)].sort(), ['x', 'y']);
});

test('an object may not take itself or a descendant as parent', () => {
  assert.deepEqual(parentChoices('a', names, of), ['d', 'x', 'y']);
  assert.deepEqual(parentChoices('b', names, of), ['a', 'd', 'x', 'y']);
  assert.deepEqual(parentChoices('d', names, of), ['a', 'b', 'c', 'x', 'y']);
  assert.deepEqual(parentChoices('x', names, of), ['a', 'b', 'c', 'd']);
});
