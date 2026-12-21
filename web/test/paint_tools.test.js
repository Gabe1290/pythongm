import { test } from 'node:test';
import assert from 'node:assert/strict';
import { blankPicture, copyPicture, createTools, getPixel, mirrorHorizontal, resizeCanvas, scalePicture, setPixel, stamp } from '../src/paint_tools.js';
import { PaintHistory } from '../src/paint_history.js';

const RED = [255, 0, 0, 255];
const HALF = [10, 20, 30, 77];
const dots = (p) => { let s = ''; for (let i = 3; i < p.data.length; i += 4) s += (i > 3 && ((i - 3) / 4) % p.width === 0 ? '/' : '') + (p.data[i] ? '#' : '.'); return s; };
const drag = (tool, p, points, color = RED) => { tool.press(p, ...points[0], color); for (const q of points.slice(1)) tool.move(p, ...q, color); tool.release(p, ...points.at(-1), color); };

test('a quick stroke has no holes, and a shape can be previewed without drawing it', () => {
  const p = blankPicture(5, 3); const tools = createTools();
  drag(tools.pencil, p, [[0, 0], [4, 2]]);
  assert.equal(dots(p).replace(/[^#]/g, '').length, 5);
  const q = blankPicture(4, 4); const seen = [];
  tools.rectangle.press(q, 0, 0, RED); tools.rectangle.move(q, 3, 3, RED);
  tools.rectangle.preview((x, y) => seen.push(`${x},${y}`));
  assert.equal(new Set(seen).size, 12);
  assert.equal(dots(q), '..../..../..../....');
  tools.rectangle.release(q, 3, 3, RED);
  assert.equal(dots(q), '####/#..#/#..#/####');
});

test('moving a selection keeps half-transparent pixels exactly', () => {
  const p = blankPicture(6, 1); const { select } = createTools();
  setPixel(p, 0, 0, HALF); setPixel(p, 1, 0, RED);
  drag(select, p, [[0, 0], [1, 0]]);
  drag(select, p, [[0, 0], [4, 0]]);
  assert.equal(dots(p), '....##');
  assert.deepEqual(getPixel(p, 4, 0), HALF);
  assert.deepEqual(select.rect, { x: 4, y: 0, w: 2, h: 1 });            // still selected
  assert.deepEqual(getPixel(resizeCanvas(p, 7, 1, 1), 5, 0), HALF);
});

test('undo and redo give back the exact pixels, also across a change of size', () => {
  const p = blankPicture(8, 8); const { pencil, fill } = createTools(); const h = new PaintHistory(); const states = [copyPicture(p)];
  const stroke = (fn) => { h.begin(p); fn(); assert.equal(h.end(), true); states.push(copyPicture(p)); };
  stroke(() => drag(pencil, p, [[1, 1], [6, 3]], HALF));
  stroke(() => fill.press(p, 0, 7, RED));
  assert.equal(h.replace(p, resizeCanvas(p, 12, 5)), true); states.push(copyPicture(p));
  stroke(() => drag(pencil, p, [[11, 4], [0, 0]]));
  for (let i = states.length - 2; i >= 0; i--) { assert.equal(h.undo().picture, p); assert.deepEqual(copyPicture(p), states[i]); }
  assert.equal(h.undo(), null);
  for (let i = 1; i < states.length; i++) { h.redo(); assert.deepEqual(copyPicture(p), states[i]); }
  assert.equal(h.redo(), null);
});

test('nothing changed is no step; an interrupted stroke leaves no trace; a new stroke ends redo', () => {
  const p = blankPicture(4, 4); const { pencil } = createTools(); const h = new PaintHistory();
  h.begin(p); assert.equal(h.end(), false);
  assert.equal(h.replace(p, mirrorHorizontal(p)), false);
  h.begin(p); pencil.press(p, 1, 1, RED); h.cancel();
  assert.equal(dots(p), '..../..../..../....');
  assert.deepEqual([h.canUndo, h.end()], [false, false]);
  h.begin(p); pencil.press(p, 1, 1, RED); h.end(); h.undo();
  assert.equal(h.canRedo, true);
  h.begin(p); pencil.press(p, 2, 2, RED); h.end();
  assert.equal(h.canRedo, false);
});

test('old steps are dropped at the memory limit, never the last one', () => {
  const p = blankPicture(10, 10); const h = new PaintHistory(900);
  for (let i = 0; i < 5; i++) { h.begin(p); p.data.fill(i + 1); h.end(); }                   // 400 bytes each
  assert.equal(h.done.length, 2);
  const small = new PaintHistory(1);
  small.begin(p); p.data.fill(99); small.end();
  assert.equal(small.canUndo, true);
});

test('scaling keeps an opaque picture opaque and adds no colour from clear pixels', () => {
  const p = blankPicture(2, 1); setPixel(p, 0, 0, RED);
  for (const [w, h] of [[7, 3], [1, 1]]) {
    const s = scalePicture(p, w, h);
    for (let x = 0; x < w; x++) { const c = getPixel(s, x, 0); if (c[3]) assert.deepEqual(c.slice(0, 3), [255, 0, 0]); }
  }
  const under = blankPicture(1, 1); setPixel(under, 0, 0, [0, 0, 255, 255]);
  const top = blankPicture(1, 1); setPixel(top, 0, 0, [255, 0, 0, 128]);
  stamp(under, top, 0, 0);
  assert.deepEqual(getPixel(under, 0, 0), [128, 0, 127, 255]);
});
