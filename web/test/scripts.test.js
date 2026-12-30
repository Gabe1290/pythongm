import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Project } from '../src/project.js';
import { KINDS } from '../src/assets.js';
import { TREE_ORDER } from '../src/asset_tree.js';
import { outdentedLine, INDENT } from '../src/script_editor.js';

const enc = (v) => new TextEncoder().encode(JSON.stringify(v));
const dec = (b) => JSON.parse(new TextDecoder().decode(b));
const NOW = '2026-12-29T10:00:00';
const ACTIONS = [{ name: 'execute_script', parameters: [{ name: 'script', param_type: 'script' }, { name: 'arg0', param_type: 'string' }] }];

function make() {
  const files = new Map();
  files.set('project.json', enc({ name: 'T', assets: {
    // treasure's script, as the desktop saved it (with keys this editor does not edit)
    scripts: { adapt_direction: { name: 'adapt_direction', asset_type: 'script', code: 'pass\n', language: 'python',
      imported: true, created: '2026-07-17T10:51:41', modified: '2026-07-17T10:51:41' } },
    objects: { monster: { name: 'monster', asset_type: 'object', sprite: '', events: {
      step: { actions: [{ action: 'execute_script', parameters: { script: 'adapt_direction', arg0: '1' } }] } } } },
    rooms: {},
  } }));
  const project = Project.fromFiles(files);
  return { project, assets: project.assets({ actions: ACTIONS, now: () => NOW }) };
}

test('scripts are an asset kind, between rooms and fonts in the tree as on the desktop', () => {
  assert.ok(KINDS.includes('scripts'));
  assert.equal(TREE_ORDER.indexOf('scripts'), TREE_ORDER.indexOf('rooms') + 1);
  assert.equal(TREE_ORDER.at(-1), 'fonts');
});

test('a new script is Python that runs as it is, kept in project.json only', () => {
  const { project, assets } = make();
  const name = assets.create('scripts', 'scr_new');
  const saved = dec(project.toFiles().get('project.json')).assets.scripts[name];
  assert.deepEqual(saved, { name: 'scr_new', asset_type: 'script', imported: true, code: '# Script code goes here\n',
    language: 'python', created: NOW, modified: NOW });
  assert.ok(![...project.toFiles().keys()].some((p) => p.startsWith('scripts/')));
});

test('an edited script keeps its other keys (modified becomes the edit time)', async () => {
  const { project, assets } = make();
  assets.get('scripts', 'adapt_direction').code = 'if instance.hspeed == 0:\n    instance.vspeed = 4\n';
  assets.touch('scripts', 'adapt_direction');
  const again = await Project.fromZip(await project.toZip());
  assert.deepEqual(again.data.assets.scripts.adapt_direction, { name: 'adapt_direction', asset_type: 'script',
    code: 'if instance.hspeed == 0:\n    instance.vspeed = 4\n', language: 'python', imported: true,
    created: '2026-07-17T10:51:41', modified: NOW });
});

test('renaming a script renames Execute Script; deleting one says where it is used', () => {
  const { project, assets } = make();
  assert.equal(assets.usages('scripts', 'adapt_direction').length, 1);
  assets.rename('scripts', 'adapt_direction', 'choose_way');
  const data = dec(project.toFiles().get('project.json'));
  assert.deepEqual(Object.keys(data.assets.scripts), ['choose_way']);
  assert.deepEqual(data.assets.objects.monster.events.step.actions[0].parameters, { script: 'choose_way', arg0: '1' });
  assets.remove('scripts', 'choose_way');
  assert.deepEqual(Object.keys(dec(project.toFiles().get('project.json')).assets.scripts), []);
});

test('Shift+Tab removes at most one indent from the start of the line', () => {
  const text = `a\n${INDENT}${INDENT}b\n  c\nd`;
  assert.deepEqual(outdentedLine(text, text.indexOf('b')), { start: 2, end: 2 + INDENT.length });
  assert.deepEqual(outdentedLine(text, text.indexOf('c') + 1), { start: text.indexOf('  c'), end: text.indexOf('c') });
  assert.equal(outdentedLine(text, text.indexOf('d')), null);
  assert.equal(outdentedLine(text, 0), null);
});
