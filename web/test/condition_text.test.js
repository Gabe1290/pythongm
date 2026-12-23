// The List tab's read-only If Condition line reads as a condition, not as "key = JSON" (2026-12-23).
import test from 'node:test';
import assert from 'node:assert/strict';
import { conditionText } from '../src/condition_text.js';
import { setLanguage } from '../src/i18n.js';

test('each condition type reads as a person would say it', () => {
  setLanguage('en');
  const cases = [
    [{ condition_type: 'expression', expression: 'global.network_connected != 1' }, 'global.network_connected != 1'],
    [{ condition_type: 'variable_compare', variable: 'score', operator: '>=', value: 10 }, 'score >= 10'],
    [{ condition_type: 'position_check', check_type: 'y position', operator: '<', value: 0 }, 'y position < 0'],
    [{ condition_type: 'instance_count', object_name: 'obj_coin', operator: '==', value: 0 }, 'number of obj_coin == 0'],
    [{ condition_type: 'collision_check', object: 'obj_wall', offset_x: 4, offset_y: 0 }, 'collision with obj_wall at (4, 0)'],
    [{ condition_type: 'key_pressed', key: 'space' }, 'key space pressed'],
    [{ condition_type: 'mouse_check', check: 'left' }, 'mouse: left'],
    [{ condition_type: 'random_chance', chance: 25 }, '25% chance'],
  ];
  for (const [params, expected] of cases) assert.equal(conditionText(params), expected, JSON.stringify(params));
});

test('missing settings take the runtime defaults', () => {
  setLanguage('en');
  assert.equal(conditionText({}), 'number of  == 0');                       // instance_count, as the runtime
  assert.equal(conditionText({ condition_type: 'variable_compare', variable: 'lives' }), 'lives == 0');
  assert.equal(conditionText({ condition_type: 'random_chance' }), '50% chance');
  assert.equal(conditionText(undefined), 'number of  == 0');
});

test('no quotes, no key = value, branches left out', () => {
  setLanguage('en');
  const out = conditionText({ condition_type: 'expression', expression: 'a == "b"', then_actions: [{}], else_actions: [] });
  assert.equal(out, 'a == "b"');
  assert.ok(!conditionText({ condition_type: 'key_pressed', key: 'up' }).includes('='));
});

test('an unknown type shows its settings readably', () => {
  setLanguage('en');
  assert.equal(conditionText({ condition_type: 'future_thing', target_kind: 'x', loud: true, empty: '', then_actions: [] }),
    'Target kind: x, Loud: ✓');
});

test('French', () => {
  setLanguage('fr');
  try {
    assert.equal(conditionText({ condition_type: 'instance_count', object_name: 'obj_coin', value: 0 }), 'nombre de obj_coin == 0');
    assert.equal(conditionText({ condition_type: 'key_pressed', key: 'space' }), 'touche space appuyée');
    assert.equal(conditionText({ condition_type: 'random_chance', chance: 25 }), '25 % de chance');
  } finally { setLanguage('en'); }
});
