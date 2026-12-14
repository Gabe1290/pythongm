import { test } from 'node:test';
import assert from 'node:assert/strict';
import { validateAssetName, validateNewAssetName, uniqueAssetName, isIntegerLikeName } from '../src/asset_name.js';

test('the desktop rules', () => {
  for (const ok of ['obj_player', 'room0', 'a', 'Spr Wall', 'é', ' padded ', 'x'.repeat(100)]) assert.equal(validateAssetName(ok).valid, true, ok);
  const cases = { '': 'empty', '   ': 'empty', 'a/b': 'chars', '..': 'dot', 'x.': 'dot', '.x': 'dot', con: 'reserved', LPT9: 'reserved', 'a|b': 'chars', [`${'x'.repeat(101)}`]: 'long' };
  for (const [name, code] of Object.entries(cases)) assert.equal(validateAssetName(name).code, code, JSON.stringify(name));
  assert.equal(validateAssetName(null).valid, false);
  assert.equal(validateAssetName('a<b>c').message, 'Asset name contains invalid characters: <, >');
});

test('length counts characters, not UTF-16 units', () => {
  assert.equal(validateAssetName('😀'.repeat(100)).valid, true);
  assert.equal(validateAssetName('😀'.repeat(101)).valid, false);
});

test('web-only rules: digits only, and names differing only by case', () => {
  assert.equal(validateNewAssetName('7', []).code, 'digits');
  assert.equal(validateNewAssetName('007', []).valid, true);          // not an array index, so it keeps its place
  assert.equal(validateNewAssetName('room_7', []).valid, true);
  assert.equal(validateNewAssetName('Foo', ['foo']).code, 'exists');
  assert.equal(validateNewAssetName('foo', ['foo']).code, 'exists');
  const v = validateNewAssetName('  spaced  ', []);
  assert.equal(v.name, 'spaced');                                       // the trimmed name is the one used
  assert.equal(isIntegerLikeName('4294967295'), false);
});

test('unique names', () => {
  assert.equal(uniqueAssetName('obj', ['a']), 'obj');
  assert.equal(uniqueAssetName('obj', ['obj', 'obj_1', 'OBJ_2']), 'obj_3');
});
