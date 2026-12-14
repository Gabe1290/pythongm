import { test } from 'node:test';
import assert from 'node:assert/strict';
import { checkProjectFormat, ProjectTooNewError, SUPPORTED_FORMAT } from '../src/project_format.js';

test('a project without format_version is a 1.0-era project', () => {
  assert.deepEqual(checkProjectFormat({}), [1, 0]);
});

test('formats up to the supported one are accepted', () => {
  assert.deepEqual(checkProjectFormat({ format_version: '1.9' }), [1, 9]);
  assert.deepEqual(checkProjectFormat({ format_version: '1' }), [1, 0]);
  assert.deepEqual(checkProjectFormat({ format_version: 1.5 }), [1, 5]);
});

test('a newer format is refused with the format named', () => {
  for (const v of ['1.10', '2.0', '2', '3.1', 2, 2.0]) {
    assert.throws(() => checkProjectFormat({ format_version: v }), (e) => e instanceof ProjectTooNewError && e.code === 'too-new');
  }
  try { checkProjectFormat({ format_version: '2.3' }); } catch (e) { assert.deepEqual(e.fmt, [2, 3]); }
});

test('an unreadable value falls back to 1.0 like the desktop build', () => {
  for (const v of ['abc', '', '1.x', '2x', null, true, [], {}, '1.2.3.x']) {
    assert.deepEqual(checkProjectFormat({ format_version: v }), [1, 0], JSON.stringify(v));
  }
});

test('SUPPORTED_FORMAT is 1.9 (pinned to core/project_format.py by the Python test)', () => {
  assert.deepEqual(SUPPORTED_FORMAT, [1, 9]);
});
