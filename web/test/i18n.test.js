// W10: every interface language has every English key, the same {placeholders}, really translated text,
// and no user-visible English is written outside the catalogues.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { CATALOGS, LANGUAGES, LANGUAGE_NAMES, pickLanguage, setLanguage, t, tn } from '../src/i18n.js';
import { TOOLS } from '../src/paint_panel.js';
import { TILE_FIELDS } from '../src/tile_sheet.js';

const en = CATALOGS.en;
const SRC = new URL('../src/', import.meta.url);
const sources = readdirSync(SRC).filter((f) => f.endsWith('.js')).map((f) => [f, readFileSync(new URL(f, SRC), 'utf8')]);
const placeholders = (text) => [...text.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort();

// The same word in English and in the language (a proper name, a loanword, a code).
const SAME = {
  all: new Set(['title', 'roomInfo', 'summary', 'editingSprite', 'propSprite', 'paneSprite']),
  fr: new Set(['kind_scripts', 'kind_sprites', 'count_sprites', 'count_sprites_one', 'count_scripts_one', 'count_scripts', 'editingSprite', 'propSprite', 'propVisible', 'pageOf',
    'branch_actions', 'target_object', 'roomObject', 'collisionWith', 'menu', 'propParent', 'paintName_rectangle', 'paintName_ellipse']),
  // the desktop's own German words
  de: new Set(['offlineMark', 'kind_sprites', 'kind_sounds', 'propPersistent', 'group_alarm', 'alarmN', 'lessons', 'assetTree', 'paneName',
    'paneFrames', 'panePersistent', 'paintName_ellipse']),
  es: new Set(['kind_scripts', 'editingScript', 'count_scripts', 'count_scripts_one', 'kind_sprites', 'count_sprites', 'count_sprites_one', 'propVisible', 'paneVisible', 'paneNo', 'paintColor']),
  it: new Set(['editingScript', 'count_sprites_one', 'count_scripts_one', 'group_mouse', 'condMouse', 'menu', 'paneFile', 'paneNo', 'editingFont']),   // "Font" is Italian too
  pt: new Set(['kind_scripts', 'editingScript', 'count_scripts', 'count_scripts_one', 'kind_sprites', 'count_sprites', 'count_sprites_one', 'group_mouse', 'condMouse', 'menu']),
  pl: new Set(['stop', 'group_alarm', 'alarmN', 'menu']),
  sl: new Set(['group_alarm', 'alarmN']),
};

test('every language has exactly the English keys and the same placeholders', () => {
  for (const lang of LANGUAGES) {
    const cat = CATALOGS[lang];
    assert.deepEqual(Object.keys(cat).sort(), Object.keys(en).sort(), `${lang}: keys differ from English`);
    for (const [key, text] of Object.entries(en)) {
      assert.equal(typeof cat[key], 'string', `${lang}.${key}`);
      assert.ok(cat[key].trim(), `${lang}.${key} is empty`);
      assert.deepEqual(placeholders(cat[key]), placeholders(text), `${lang}.${key}: placeholders`);
    }
  }
});

test('no language shows English it should translate', () => {
  for (const lang of LANGUAGES.filter((l) => l !== 'en')) {
    const same = Object.keys(en).filter((k) => CATALOGS[lang][k] === en[k] && !SAME.all.has(k) && !SAME[lang]?.has(k));
    assert.deepEqual(same, [], `${lang}: left in English`);
  }
});

test('French text carries its accents', () => {
  const fr = Object.values(CATALOGS.fr).join(' ');
  for (const word of ['Événements', 'à', 'é', 'è', 'ç']) assert.ok(fr.includes(word), word);
  // words that are only right with their accent
  for (const bad of [/\bevenement/i, /\bdeja\b/i, /\bLecons?\b/, /\bprecedent/i, /\bmodele\b/i, /\bcree\b/i, /\bArriere/]) {
    assert.ok(!bad.test(fr), String(bad));
  }
});

test('every key the code asks for exists in English', () => {
  const used = new Set();
  for (const [, code] of sources) for (const m of code.matchAll(/\bt\(\s*'([\w]+)'/g)) if (!m[1].endsWith('_')) used.add(m[1]);   // 'kind_' + x: a family, below
  // keys built from a value: their families must be complete
  for (const kind of ['objects', 'sprites', 'rooms', 'sounds', 'backgrounds']) used.add(`kind_${kind}`).add(`count_${kind}`);
  for (const kind of ['objects', 'rooms', 'sprites', 'backgrounds']) used.add(`newName_${kind}`);
  for (const b of ['then_actions', 'else_actions', 'sub_actions', 'actions']) used.add(`branch_${b}`);
  for (const code of ['empty', 'chars', 'reserved', 'long', 'dot']) used.add(`name_${code}`);
  for (const tool of TOOLS) used.add(`paintName_${tool}`).add(`paintHint_${tool}`);
  for (const field of Object.keys(TILE_FIELDS)) { used.add(`bg_${field}`); if (!field.startsWith('tile_')) used.add(`bg_${field}Hint`); }
  const missing = [...used].filter((k) => !(k in en));
  assert.deepEqual(missing, []);
});

test('no user-visible English is written into the code', () => {
  const patterns = [
    /textContent:\s*['`"][^'`"$]*[A-Za-z]{3}/,  // textContent: 'Remove event', '+ Add action…'
    /\bbutton\(\s*['`"][^'`"]*[A-Za-z]{3}/,    // button('Undo', ...)
    /window\.(confirm|prompt|alert)\(\s*[`'"][A-Za-z]/,
    /labelled\(\s*'[A-Z]/,
    /\badd\(\s*'[A-Z]/,                            // event menu groups
  ];
  for (const [file, code] of sources) {
    for (const re of patterns) assert.ok(!re.test(code), `${file}: ${re}`);
  }
});

test('language choice: region codes fall back to their language, unknown ones to English', () => {
  assert.equal(pickLanguage('fr-CH'), 'fr');
  assert.equal(pickLanguage('FR'), 'fr');
  assert.equal(pickLanguage('xx'), 'en');
  assert.equal(pickLanguage(''), 'en');
  for (const lang of LANGUAGES) assert.ok(LANGUAGE_NAMES[lang], lang);
  try {
    setLanguage('fr');
    assert.equal(t('pageOf', { n: 1, total: 4 }), 'Page 1 sur 4');
    assert.equal(t('noSuchKey'), 'noSuchKey');
  } finally {
    setLanguage('en');
  }
});

test('counts: one of a kind reads in the singular, as the language counts it', () => {
  const KINDS = ['objects', 'sprites', 'rooms', 'sounds', 'backgrounds', 'fonts', 'scripts', 'timelines'];
  try {
    assert.equal(tn('count_fonts', 1), '1 font');
    assert.equal(tn('count_fonts', 0), '0 fonts');
    assert.equal(tn('count_fonts', 3), '3 fonts');
    setLanguage('fr');
    assert.equal(tn('count_fonts', 1), '1 police');      // the reported "1 polices"
    assert.equal(tn('count_objects', 1), '1 objet');
    assert.equal(tn('count_fonts', 2), '2 polices');
    setLanguage('de');
    assert.equal(tn('count_rooms', 1), '1 Raum');
    setLanguage('ru');
    assert.equal(tn('count_fonts', 21), 'шрифты: 21');   // Russian's "one" covers 21 too: the label form reads fine
    for (const lang of LANGUAGES) {
      setLanguage(lang);
      for (const kind of KINDS) {
        const one = tn(`count_${kind}`, 1);
        assert.ok(one.includes('1') && one !== `count_${kind}_one`, `${lang} ${kind}: ${one}`);
      }
    }
  } finally {
    setLanguage('en');
  }
});
