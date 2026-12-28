import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Project } from '../src/project.js';
import { KINDS } from '../src/assets.js';
import { TREE_ORDER } from '../src/asset_tree.js';
import { fontFields, cssFont, MIN_SIZE, MAX_SIZE } from '../src/font_editor.js';

const enc = (v) => new TextEncoder().encode(JSON.stringify(v));
const dec = (b) => JSON.parse(new TextDecoder().decode(b));
const NOW = '2026-12-28T10:00:00';
const ACTIONS = [{ name: 'set_draw_font', parameters: [{ name: 'font', param_type: 'string' }, { name: 'halign', param_type: 'choice' }] }];

function make() {
  const files = new Map();
  files.set('project.json', enc({ name: 'T', assets: {
    fonts: { score_font: { name: 'score_font', asset_type: 'font', font_name: 'Arial', size: 14, bold: true, italic: false, charset: 'ascii', imported: true } },
    objects: { obj_hud: { name: 'obj_hud', asset_type: 'object', sprite: '', events: {
      draw: { actions: [{ action: 'set_draw_font', parameters: { font: 'score_font', halign: 'left' } }] } } } },
    rooms: {},
  } }));
  const project = Project.fromFiles(files);
  return { project, assets: project.assets({ actions: ACTIONS, now: () => NOW }) };
}

test('fonts are an asset kind, shown last in the tree as on the desktop', () => {
  assert.ok(KINDS.includes('fonts'));
  assert.equal(TREE_ORDER.at(-1), 'fonts');
});

test('the fields are cleaned as the desktop saves them', () => {
  assert.deepEqual(fontFields({ family: '  Georgia ', size: '18', bold: 1, italic: 0 }),
    { font_name: 'Georgia', size: 18, bold: true, italic: false });
  assert.equal(fontFields({ family: '', size: 12 }).font_name, 'Arial');
  assert.equal(fontFields({ family: 'A', size: 1 }).size, MIN_SIZE);
  assert.equal(fontFields({ family: 'A', size: 999 }).size, MAX_SIZE);
  assert.equal(fontFields({ family: 'A', size: 12.6 }).size, 13);
  assert.equal(fontFields({ family: 'A', size: '' }, 20).size, 20);          // an emptied box keeps the old size
  assert.equal(fontFields({ family: 'A', size: 'big' }, 20).size, 20);
});

test('the sample line uses the font', () => {
  assert.equal(cssFont({ font_name: 'Arial', size: 14, bold: true, italic: false }), 'bold 14px "Arial", sans-serif');
  assert.equal(cssFont({ font_name: 'Comic "Sans', size: 9, bold: false, italic: true }), 'italic 9px "Comic Sans", sans-serif');
});

test('a new font has the desktop template and lives in project.json only', () => {
  const { project, assets } = make();
  const name = assets.create('fonts', 'title_font');
  const saved = dec(project.toFiles().get('project.json')).assets.fonts[name];
  assert.deepEqual(saved, { name: 'title_font', asset_type: 'font', imported: true, font_name: 'Arial', size: 12,
    bold: false, italic: false, charset: 'ascii', created: NOW, modified: NOW });
  assert.ok(![...project.toFiles().keys()].some((p) => p.startsWith('fonts/')));
});

test('an edited font is saved, its other keys kept', async () => {
  const { project, assets } = make();
  Object.assign(assets.get('fonts', 'score_font'), fontFields({ family: 'Verdana', size: 20, bold: false, italic: true }));
  assets.touch('fonts', 'score_font');
  const again = await Project.fromZip(await project.toZip());
  assert.deepEqual(again.data.assets.fonts.score_font, { name: 'score_font', asset_type: 'font', font_name: 'Verdana',
    size: 20, bold: false, italic: true, charset: 'ascii', imported: true });
});

test('renaming a font renames Set Draw Font; deleting one says where it is used', () => {
  const { project, assets } = make();
  assert.equal(assets.usages('fonts', 'score_font').length, 1);
  assets.rename('fonts', 'score_font', 'hud_font');
  const data = dec(project.toFiles().get('project.json'));
  assert.deepEqual(Object.keys(data.assets.fonts), ['hud_font']);
  assert.equal(data.assets.objects.obj_hud.events.draw.actions[0].parameters.font, 'hud_font');
  assets.remove('fonts', 'hud_font');
  assert.deepEqual(Object.keys(dec(project.toFiles().get('project.json')).assets.fonts), []);
});
