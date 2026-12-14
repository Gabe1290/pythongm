import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { tutorialLanguage, withBase } from '../src/tutorial_panel.js';
import { newProject } from '../src/new_project.js';

test('lesson language falls back to English', () => {
  const have = ['en', 'fr', 'pt'];
  assert.equal(tutorialLanguage('fr-CH', have), 'fr');
  assert.equal(tutorialLanguage('pt_BR', have), 'pt');
  assert.equal(tutorialLanguage('ja', have), 'en');
  assert.equal(tutorialLanguage(undefined, have), 'en');
});

test('a base address is added to a page', () => {
  assert.equal(withBase('<html><head><meta></head></html>', 'http://x/t/'), '<html><head><base href="http://x/t/"><meta></head></html>');
  assert.equal(withBase('<p>a</p>', 'http://x/'), '<base href="http://x/"><p>a</p>');
});

test('a new project is the blank one, named and dated, and counts as unsaved', () => {
  const blank = JSON.parse(readFileSync(new URL('../data/blank_project.json', import.meta.url), 'utf8'));
  const p = newProject(blank, 'jeu', { preset: 'junior', now: 'NOW' });
  assert.equal(p.name, 'jeu');
  assert.equal(p.dirty, true);
  assert.equal(p.data.settings.window_title, 'jeu');
  assert.equal(p.data.settings.blockly_preset, 'junior');
  assert.equal(p.data.assets.rooms.room0.created, 'NOW');
  assert.equal(blank.name, 'project');                       // the template is not changed
  assert.deepEqual([...p.toFiles().keys()], ['project.json']);
  assert.equal(JSON.parse(new TextDecoder().decode(p.toFiles().get('project.json'))).name, 'jeu');
});
