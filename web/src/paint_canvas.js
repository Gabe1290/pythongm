// The surface you draw on: shows a picture enlarged and turns mouse, pen, finger and keyboard into tool strokes
// (paint_tools.js) with undo (paint_history.js). The picture itself is our own RGBA array; the canvas only shows it.
// One finger draws, two fingers scroll and zoom; Ctrl + wheel zooms; the middle button drags the view.

import { createTools, mirrorHorizontal, mirrorVertical, setPixel } from './paint_tools.js';
import { PaintHistory } from './paint_history.js';

export const ZOOMS = [1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 64];
export const KEYS = { p: 'pencil', e: 'eraser', i: 'color_picker', g: 'fill', l: 'line', r: 'rectangle', o: 'ellipse', s: 'select' };
const MARGIN = 20;                                   // empty space around the picture, in screen pixels
const CHECK = 8;                                     // size of a square of the "transparent" pattern
const clampZoom = (z) => Math.min(64, Math.max(1, Math.round(z)));

function checkPattern(ctx) {
  const tile = document.createElement('canvas');
  tile.width = tile.height = CHECK * 2;
  const g = tile.getContext('2d');
  g.fillStyle = '#fff'; g.fillRect(0, 0, CHECK * 2, CHECK * 2);
  g.fillStyle = '#ddd'; g.fillRect(CHECK, 0, CHECK, CHECK); g.fillRect(0, CHECK, CHECK, CHECK);
  return ctx.createPattern(tile, 'repeat');
}

/** onChange(step): the picture changed (step: the undo step when it was undone or redone, whose picture may be another one).
 *  onPick(colour), onTool(id): the picker chose a colour / a key or the picker changed the tool.
 *  onState(): zoom, selection or undo availability may have changed.
 *  overlay(ctx, {x, y, zoom}): draws over the picture (origin marker, tile grid).
 *  underlay(ctx, {zoom}): draws under it, from its top left corner (the previous frame). */
export function createPaintCanvas({ picture, label = '', options = { size: 1, filled: false }, onChange = () => {}, onPick = () => {},
  onTool = () => {}, onState = () => {}, overlay = null, underlay = null }) {
  const view = document.createElement('div');
  view.className = 'paintView';
  const space = document.createElement('div');       // as large as the enlarged picture, so the browser scrolls
  const canvas = document.createElement('canvas');   // as large as the view; sticks to it while scrolling
  canvas.tabIndex = 0;
  canvas.setAttribute('role', 'application');
  canvas.setAttribute('aria-label', label);
  space.append(canvas);
  view.append(space);
  const ctx = canvas.getContext('2d');
  const checks = checkPattern(ctx);
  const sheet = document.createElement('canvas');    // the picture at its own size, for drawing it enlarged
  const lifted = document.createElement('canvas');   // the floating part of a selection

  const tools = createTools(options);
  const { select } = tools;
  const history = new PaintHistory();
  let tool = 'pencil';
  let color = [0, 0, 0, 255];
  let zoom = 1;
  let grid = true;
  let hover = null;                                  // the pixel under the pointer, or the keyboard's cursor
  let byKeyboard = false;
  let stroke = null;                                 // { pointer, selection, shape }
  let pan = null;
  let pinch = null;
  const fingers = new Map();
  let stale = true;                                  // the sheet must be refreshed from the picture
  let frame = 0;
  let fitted = false;
  let turned = 0;
  let closed = false;

  // ---- where the picture is
  const origin = () => {
    const across = picture.width * zoom; const down = picture.height * zoom;
    return {
      x: across + 2 * MARGIN <= view.clientWidth ? Math.floor((view.clientWidth - across) / 2) : MARGIN - Math.round(view.scrollLeft),
      y: down + 2 * MARGIN <= view.clientHeight ? Math.floor((view.clientHeight - down) / 2) : MARGIN - Math.round(view.scrollTop),
    };
  };
  const inView = (ev) => { const r = view.getBoundingClientRect(); return [ev.clientX - r.left - view.clientLeft, ev.clientY - r.top - view.clientTop]; };
  const exact = (vx, vy) => { const o = origin(); return [(vx - o.x) / zoom, (vy - o.y) / zoom]; };
  const pixel = (ev) => exact(...inView(ev)).map(Math.floor);

  function layout() {
    const vw = view.clientWidth; const vh = view.clientHeight;
    space.style.width = `${Math.max(vw, picture.width * zoom + 2 * MARGIN)}px`;
    space.style.height = `${Math.max(vh, picture.height * zoom + 2 * MARGIN)}px`;
    canvas.style.width = `${vw}px`; canvas.style.height = `${vh}px`;
    const dpr = globalThis.devicePixelRatio || 1;
    const w = Math.max(1, Math.round(vw * dpr)); const h = Math.max(1, Math.round(vh * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    redraw();
  }

  /** Zoom keeping the picture point (fx, fy) at the place (vx, vy) of the view. */
  function zoomTo(value, vx = view.clientWidth / 2, vy = view.clientHeight / 2, [fx, fy] = exact(vx, vy)) {
    const next = clampZoom(value);
    if (next !== zoom) { zoom = next; layout(); }
    view.scrollLeft = MARGIN + fx * zoom - vx;
    view.scrollTop = MARGIN + fy * zoom - vy;
    redraw();
    onState();
  }
  const zoomBy = (direction, ...at) => zoomTo(direction > 0 ? ZOOMS.find((z) => z > zoom) ?? 64 : ZOOMS.findLast((z) => z < zoom) ?? 1, ...at);
  function fit() {
    const room = Math.min((view.clientWidth - 2 * MARGIN) / picture.width, (view.clientHeight - 2 * MARGIN) / picture.height);
    zoomTo(Math.min(20, Math.max(1, Math.floor(room))), 0, 0, [0, 0]);
  }

  // ---- drawing the view
  function redraw() { if (!frame && !closed) frame = requestAnimationFrame(draw); }

  function draw() {
    frame = 0;
    const { width: w, height: h } = picture;
    const vw = view.clientWidth; const vh = view.clientHeight;
    if (!vw || !vh) return;
    if (stale) {
      if (sheet.width !== w || sheet.height !== h) { sheet.width = w; sheet.height = h; }
      sheet.getContext('2d').putImageData(new ImageData(picture.data, w, h), 0, 0);
      stale = false;
    }
    const { x: ox, y: oy } = origin();
    ctx.setTransform(canvas.width / vw, 0, 0, canvas.height / vh, 0, 0);
    ctx.fillStyle = '#c8c8c8';
    ctx.fillRect(0, 0, vw, vh);
    ctx.save();
    ctx.beginPath(); ctx.rect(ox, oy, w * zoom, h * zoom); ctx.clip();
    ctx.translate(ox, oy);
    ctx.fillStyle = checks;
    const x0 = Math.max(0, Math.floor(-ox / zoom)); const x1 = Math.min(w, Math.ceil((vw - ox) / zoom));
    const y0 = Math.max(0, Math.floor(-oy / zoom)); const y1 = Math.min(h, Math.ceil((vh - oy) / zoom));
    ctx.fillRect(x0 * zoom, y0 * zoom, (x1 - x0) * zoom, (y1 - y0) * zoom);
    ctx.imageSmoothingEnabled = false;
    if (underlay) { ctx.save(); underlay(ctx, { zoom }); ctx.restore(); }
    if (x1 > x0 && y1 > y0) ctx.drawImage(sheet, x0, y0, x1 - x0, y1 - y0, x0 * zoom, y0 * zoom, (x1 - x0) * zoom, (y1 - y0) * zoom);
    if (select.floating) ctx.drawImage(lifted, select.rect.x * zoom, select.rect.y * zoom, lifted.width * zoom, lifted.height * zoom);
    if (grid && zoom >= 4) {
      ctx.beginPath();
      for (let x = x0; x <= x1; x++) { ctx.moveTo(x * zoom + 0.5, y0 * zoom); ctx.lineTo(x * zoom + 0.5, y1 * zoom); }
      for (let y = y0; y <= y1; y++) { ctx.moveTo(x0 * zoom, y * zoom + 0.5); ctx.lineTo(x1 * zoom, y * zoom + 0.5); }
      ctx.strokeStyle = 'rgba(128,128,128,.35)'; ctx.stroke();
    }
    const brush = tool === 'pencil' || tool === 'eraser';
    if (hover && (brush || byKeyboard)) {
      const size = brush ? options.size : 1; const half = size >> 1;
      const box = [(hover[0] - half) * zoom + 0.5, (hover[1] - half) * zoom + 0.5, size * zoom - 1, size * zoom - 1];
      if (tool === 'eraser') { ctx.fillStyle = 'rgba(255,80,80,.2)'; ctx.fillRect(...box); }
      outline(box);
    }
    ctx.restore();
    if (tool === 'select' && select.rect) {
      const r = select.rect;
      outline([ox + r.x * zoom + 0.5, oy + r.y * zoom + 0.5, r.w * zoom - 1, r.h * zoom - 1], [4, 4]);
    }
    if (overlay) { ctx.save(); overlay(ctx, { x: ox, y: oy, zoom }); ctx.restore(); }
  }
  /** Black and white together, so it shows on any picture. */
  function outline(box, dash = []) {
    ctx.save();
    ctx.lineWidth = 1;
    ctx.strokeStyle = '#000'; ctx.strokeRect(...box);
    if (dash.length) { ctx.setLineDash(dash); ctx.strokeStyle = '#fff'; ctx.strokeRect(...box); }
    else { ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.strokeRect(box[0] - 1, box[1] - 1, box[2] + 2, box[3] + 2); }
    ctx.restore();
  }

  function touched() { stale = true; redraw(); }
  function showLifted() {
    const f = select.floating;
    if (!f) return;
    lifted.width = f.width; lifted.height = f.height;
    lifted.getContext('2d').putImageData(new ImageData(f.data, f.width, f.height), 0, 0);
  }
  /** Runs fn as one undo step. */
  function edit(fn) {
    history.begin(picture);
    fn();
    if (history.end()) onChange();
    showLifted();
    touched();
    onState();
  }

  // ---- strokes
  const isShape = () => tool === 'line' || tool === 'rectangle' || tool === 'ellipse';
  function begin(pointer, [x, y]) {
    history.begin(picture);
    stroke = { pointer, selection: { rect: select.rect, floating: select.floating } };
    tools[tool].press(picture, x, y, color);
    if (tool === 'select') showLifted();
    showShape();
    touched();
  }
  function extend([x, y]) { tools[tool].move(picture, x, y, color); showShape(); touched(); }
  /** While a shape is being pulled out it is really drawn, over the picture as it was before. */
  function showShape() {
    if (!isShape()) return;
    picture.data.set(history.open.before);
    tools[tool].preview((x, y) => setPixel(picture, x, y, color));
  }
  function finish([x, y]) {
    if (isShape()) picture.data.set(history.open.before);
    tools[tool].release(picture, x, y, color);
    stroke = null;
    const { picked } = tools.color_picker;
    if (tool === 'color_picker' && picked?.[3]) { color = picked; onPick(picked); api.setTool('pencil'); onTool('pencil'); }   // an empty spot has no colour to take
    if (history.end()) onChange();
    touched();
    onState();
  }
  function cancel() {
    if (!stroke) return;
    const { selection } = stroke;
    stroke = null;
    history.cancel();
    tools[tool].reset();
    if (tool === 'select') { Object.assign(select, selection); showLifted(); }
    touched();
  }

  // ---- pointers
  const midpoint = () => { const [a, b] = [...fingers.values()]; return { x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2, gap: Math.max(1, Math.hypot(a[0] - b[0], a[1] - b[1])) }; };
  canvas.addEventListener('pointerdown', (ev) => {
    ev.preventDefault();
    canvas.focus({ preventScroll: true });
    byKeyboard = false;
    if (ev.pointerType === 'touch') {
      fingers.set(ev.pointerId, inView(ev));
      if (fingers.size === 2) {                      // the first finger was not drawing after all
        cancel();
        const m = midpoint();
        pinch = { gap: m.gap, zoom, at: exact(m.x, m.y) };
      }
      if (fingers.size > 1 || pinch) return;
    }
    if (stroke || pan) return;
    if (ev.button === 1) pan = { pointer: ev.pointerId, x: ev.clientX, y: ev.clientY, left: view.scrollLeft, top: view.scrollTop };
    else if (ev.button !== 0) return;
    try { canvas.setPointerCapture(ev.pointerId); } catch { /* the pointer is already gone */ }
    if (pan) return;
    hover = pixel(ev);
    begin(ev.pointerId, hover);
  });
  canvas.addEventListener('pointermove', (ev) => {
    if (fingers.has(ev.pointerId)) {
      fingers.set(ev.pointerId, inView(ev));
      if (pinch) {
        if (fingers.size === 2) { const m = midpoint(); zoomTo(pinch.zoom * m.gap / pinch.gap, m.x, m.y, pinch.at); }
        return;
      }
    }
    if (pan?.pointer === ev.pointerId) { view.scrollLeft = pan.left + pan.x - ev.clientX; view.scrollTop = pan.top + pan.y - ev.clientY; return; }
    if (stroke && stroke.pointer !== ev.pointerId) return;
    hover = pixel(ev);
    byKeyboard = false;
    if (stroke) extend(hover); else redraw();
  });
  const up = (ev, interrupted) => {
    fingers.delete(ev.pointerId);
    if (!fingers.size) pinch = null;                 // the finger left over from a pinch does not draw
    if (pan?.pointer === ev.pointerId) pan = null;
    if (stroke?.pointer !== ev.pointerId) return;
    if (interrupted) cancel(); else finish(pixel(ev));
    if (ev.pointerType === 'touch') { hover = null; redraw(); }
  };
  canvas.addEventListener('pointerup', (ev) => up(ev, false));
  canvas.addEventListener('pointercancel', (ev) => up(ev, true));
  canvas.addEventListener('pointerleave', () => { if (!stroke && !byKeyboard) { hover = null; redraw(); } });
  canvas.addEventListener('contextmenu', (ev) => ev.preventDefault());
  view.addEventListener('wheel', (ev) => {
    if (!ev.ctrlKey && !ev.metaKey) return;
    ev.preventDefault();
    turned += ev.deltaY * (ev.deltaMode ? 33 : 1);   // a touchpad sends many small steps, a wheel one of about 100
    if (Math.abs(turned) < 50) return;
    zoomBy(-turned, ...inView(ev));
    turned = 0;
  }, { passive: false });
  view.addEventListener('scroll', redraw);

  // ---- keyboard: arrows move a cursor, Space draws; for shapes and selections one Space starts and the next ends
  const ARROWS = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
  function moveCursor([dx, dy], far) {
    const from = hover || [Math.floor(picture.width / 2) - dx, Math.floor(picture.height / 2) - dy];
    const step = far ? 8 : 1;
    hover = [Math.min(picture.width - 1, Math.max(0, from[0] + dx * step)), Math.min(picture.height - 1, Math.max(0, from[1] + dy * step))];
    byKeyboard = true;
    const o = origin(); const x = o.x + hover[0] * zoom; const y = o.y + hover[1] * zoom;
    if (x < 0) view.scrollLeft += x - MARGIN; else if (x + zoom > view.clientWidth) view.scrollLeft += x + zoom - view.clientWidth + MARGIN;
    if (y < 0) view.scrollTop += y - MARGIN; else if (y + zoom > view.clientHeight) view.scrollTop += y + zoom - view.clientHeight + MARGIN;
    if (stroke?.pointer === 'keyboard') extend(hover); else redraw();
  }
  function spaceKey() {
    if (!hover) { moveCursor([0, 0]); return; }
    if (stroke) { if (stroke.pointer === 'keyboard') finish(hover); return; }
    begin('keyboard', hover);
    if (!isShape() && tool !== 'select') finish(hover);
  }
  canvas.addEventListener('keydown', (ev) => {
    const key = ev.key.toLowerCase();
    if (ev.altKey) return;
    if (ev.ctrlKey || ev.metaKey) {
      const does = { z: ev.shiftKey ? api.redo : api.undo, y: api.redo, c: api.copy, x: api.cut, v: api.paste, a: api.selectAll }[key];
      if (!does) return;
      does();
    } else if (ARROWS[ev.key]) moveCursor(ARROWS[ev.key], ev.shiftKey);
    else if (ev.key === ' ') spaceKey();
    else if (key === 'delete' || key === 'backspace') api.remove();
    else if (key === 'escape') { if (!stroke && !select.rect) return; api.deselect(); }
    else if (key === '+' || key === '=') zoomBy(1);
    else if (key === '-') zoomBy(-1);
    else if (KEYS[key] && !stroke) { api.setTool(KEYS[key]); onTool(KEYS[key]); }
    else return;
    ev.preventDefault();
    ev.stopPropagation();
  });

  const turn = (which) => {
    if (stroke) { cancel(); return; }
    if (select.floating) { select.reset(); redraw(); onState(); return; }        // pasted and not laid down yet
    const step = history[which]();
    if (!step) return;
    select.reset();
    if (step.picture === picture) { layout(); touched(); }
    onChange(step);
    onState();
  };

  const watcher = new ResizeObserver(() => {
    if (!view.clientWidth || !view.clientHeight) return;
    layout();
    if (!fitted) { fitted = true; fit(); }
  });
  watcher.observe(view);

  const api = {
    element: view, canvas, history, options,
    get picture() { return picture; },
    /** Show another picture (another frame). */
    setPicture(next) { api.settle(); select.reset(); picture = next; layout(); touched(); onState(); },
    get tool() { return tool; },
    setTool(id) {
      cancel();
      if (tool === 'select' && id !== 'select') { api.settle(); select.reset(); }
      tool = id;
      tools[id].reset();
      redraw();
      onState();
    },
    get color() { return color; },
    setColor(next) { color = next; },
    get zoom() { return zoom; },
    zoomTo, zoomBy, fit,
    get grid() { return grid; },
    set grid(on) { grid = on; redraw(); },
    get canUndo() { return history.canUndo || Boolean(select.floating); },
    get canRedo() { return history.canRedo; },
    undo() { turn('undo'); },
    redo() { turn('redo'); },
    mirror(direction) { api.settle(); select.reset(); api.replace((direction === 'h' ? mirrorHorizontal : mirrorVertical)(picture)); },
    /** Give the picture another content or size as one step. Returns whether it changed. */
    replace(next) { const changed = history.replace(picture, next); if (changed) onChange(); layout(); touched(); onState(); return changed; },
    get hasSelection() { return tool === 'select' && Boolean(select.rect); },
    get canPaste() { return select.canPaste; },
    copy() { if (!stroke) { select.copy(picture); onState(); } },
    cut() { if (!stroke && select.rect) edit(() => select.cut(picture)); },
    remove() { if (!stroke && select.rect) edit(() => select.remove(picture)); },
    paste() {
      if (stroke || !select.canPaste) return;
      if (tool !== 'select') { api.setTool('select'); onTool('select'); }
      edit(() => select.paste(picture));
      const [x, y] = exact(0, 0).map((v) => Math.max(0, Math.ceil(v)));            // where it can be seen
      select.rect.x = Math.min(x, Math.max(0, picture.width - select.rect.w));
      select.rect.y = Math.min(y, Math.max(0, picture.height - select.rect.h));
      redraw();
    },
    selectAll() {
      if (stroke) return;
      if (tool !== 'select') { api.setTool('select'); onTool('select'); }
      edit(() => select.all(picture));
    },
    deselect() { if (stroke) cancel(); else { api.settle(); select.reset(); redraw(); onState(); } },
    /** Lay down what is floating, so the picture is complete (before showing another one, saving, closing). */
    settle() { cancel(); if (select.floating) edit(() => select.commit(picture)); },
    redraw,
    close() { api.settle(); closed = true; cancelAnimationFrame(frame); watcher.disconnect(); view.remove(); },
  };
  return api;
}
