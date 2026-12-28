// The room editor: place, move and delete instances on a grid, set size and background colour, change the drawing
// order, undo/redo. Pointer events throughout, so a tablet works like a mouse.

import { t } from './i18n.js';
import { drawLayer, visibleLayers } from './background_layers.js';
import { History, addCommand, removeCommand, moveCommand, reorderCommand, propertyCommand, backgroundCommand, backgroundLayers, newInstance,
  instancesAt, footprint, objectOf, clampSize, snap } from './room_model.js';

const IMAGE_TYPES = { png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', gif: 'image/gif', bmp: 'image/bmp', webp: 'image/webp' };

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}
const button = (text, onclick, title = '') => el('button', { type: 'button', textContent: text, title, onclick });

export async function loadImage(project, path) {
  const bytes = path && project.files.get(path);
  if (!bytes) return null;
  try {
    return await createImageBitmap(new Blob([bytes], { type: IMAGE_TYPES[path.split('.').pop().toLowerCase()] || 'image/png' }));
  } catch { return null; }
}

/** Returns { name, refreshAssets(), close() }. onChange() runs after every change to the room.
 *  fields: where the room's size, colour and background go (the properties pane, as on the desktop); without it they
 *  stay in the editor's own row. Grid and Snap stay with the editor either way, as on the desktop's room toolbar. */
export async function openRoomEditor(project, assets, name, container, { onChange = () => {}, fields = null } = {}) {
  const room = assets.get('rooms', name);
  if (!room) throw new Error(`no room called ${name}`);
  const history = new History(room);
  const looks = new Map();          // object name -> {image, fw, fh, w, h, ox, oy}
  const backgrounds = new Map();    // background name -> ImageBitmap | null
  const plain = { image: null, w: 32, h: 32, ox: 0, oy: 0 };
  let selected = null;
  let tool = 'place';
  let gesture = null;
  let choice = 0;                   // of a background: loading its picture takes a moment

  const canvas = el('canvas', { className: 'roomCanvas', tabIndex: 0 });
  const palette = el('select', { className: 'palette' });
  const grid = el('input', { type: 'number', min: 1, max: 256, value: 32, className: 'gridSize' });
  const snapBox = el('input', { type: 'checkbox', checked: true, className: 'snap' });
  const width = el('input', { type: 'number', className: 'roomWidth' });
  const height = el('input', { type: 'number', className: 'roomHeight' });
  const color = el('input', { type: 'color', className: 'roomColor' });
  const picture = el('select', { className: 'roomBackground' });
  const flags = Object.fromEntries([['tile_h', 'roomTileH'], ['tile_v', 'roomTileV'], ['stretch', 'roomStretch']]
    .map(([key, className]) => [key, el('input', { type: 'checkbox', className })]));
  const info = el('p', { className: 'muted roomInfo' });
  const undo = button(t('undo'), () => step(() => history.undo()), 'Ctrl+Z');
  const redo = button(t('redo'), () => step(() => history.redo()), 'Ctrl+Y');
  const erase = button(t('erase'), () => { tool = tool === 'erase' ? 'place' : 'erase'; draw(); }, t('eraseHint'));
  const del = button(t('delete'), () => removeSelected());
  const front = button(t('toFront'), () => reorder(true));
  const back = button(t('toBack'), () => reorder(false));
  // Touch screens (docs/WEB_MOBILE_LAYOUT_PLAN.md D8): one finger paints, so "Scroll" lets it move the view
  // instead; two fingers always scroll. The button only shows on a touch screen (index.html's CSS).
  const pan = button(`✋ ${t('roomPan')}`, () => { tool = tool === 'pan' ? 'place' : 'pan'; draw(); }, t('roomPanHint'));
  pan.classList.add('roomPan');
  const labelled = (text, input) => el('label', {}, `${text.replace(/ :$/, '\u00a0:')} `, input);     // French: never a colon on a line of its own
  const properties = [labelled(t('paneWidth'), width), labelled(t('paneHeight'), height), labelled(t('paneBackgroundColor'), color),
    labelled(t('paneBackground'), picture), labelled(t('bg_tileH'), flags.tile_h), labelled(t('bg_tileV'), flags.tile_v),
    labelled(t('roomStretch'), flags.stretch)];
  const scroller = el('div', { className: 'roomScroll' }, canvas);
  const root = el('div', { className: 'roomEditor' },
    el('div', { className: 'row roomTools' }, labelled(t('roomObject'), palette), pan, erase, undo, redo, del, front, back),
    el('div', { className: 'row' }, labelled(t('roomGrid'), grid), labelled(t('roomSnap'), snapBox),
      ...(fields ? [] : properties)),
    scroller, info);

  const infoOf = (object) => looks.get(object) || plain;
  const gridSize = () => Math.max(1, Math.trunc(Number(grid.value)) || 32);

  async function loadLooks() {
    await project.settled();                         // a sprite or background drawn a moment ago
    for (const object of assets.names('objects')) {
      const spriteName = assets.get('objects', object)?.sprite;
      const sprite = spriteName ? assets.get('sprites', spriteName) : null;
      const image = sprite ? await loadImage(project, sprite.file_path) : null;
      const frames = Math.max(1, Number(sprite?.frames) || 1);
      const fw = image ? Math.min(image.width, Number(sprite.frame_width) || Math.floor(image.width / frames)) : 32;
      const fh = image ? Math.min(image.height, Number(sprite.frame_height) || image.height) : 32;
      looks.set(object, { image, w: fw, h: fh, ox: Number(sprite?.origin_x) || 0, oy: Number(sprite?.origin_y) || 0 });
    }
    const used = [room.background_image, ...(room.backgrounds || []).map((l) => l?.background_image), ...(room.tiles || []).map((t) => t?.background_name)];
    for (const bg of new Set(used.filter(Boolean))) await loadBackground(bg);
  }
  async function loadBackground(bg) { backgrounds.set(bg, await loadImage(project, assets.get('backgrounds', bg)?.file_path)); }

  function fillPalette() {
    const current = palette.value;
    palette.replaceChildren(...assets.names('objects').map((n) => el('option', { value: n, textContent: n })));
    if (assets.has('objects', current)) palette.value = current;
  }

  /** The first layer when the game shows it. A hidden layer, or one without a picture, counts as no background. */
  function shownBackground() {
    const [layer] = backgroundLayers(room);
    return layer.visible && layer.background_image ? layer : null;
  }

  function drawBackgroundFields() {
    const layer = shownBackground();
    const names = assets.names('backgrounds');
    if (layer && !names.includes(layer.background_image)) names.push(layer.background_image);     // deleted since: still say so
    if (names.join('\n') !== picture.dataset.names) {
      picture.dataset.names = names.join('\n');
      picture.replaceChildren(el('option', { value: '', textContent: t('paneNone') }), ...names.map((n) => el('option', { value: n, textContent: n })));
    }
    picture.value = layer?.background_image || '';
    for (const [key, box] of Object.entries(flags)) { box.checked = Boolean(layer?.[key]); box.disabled = !layer; }
    if (layer?.tile_h || layer?.tile_v || Number(layer?.hspeed) || Number(layer?.vspeed)) flags.stretch.disabled = true;   // the game never stretches a repeated picture
  }

  async function chooseBackground(bg) {
    const asked = ++choice;
    if (!bg) { step(() => history.run(backgroundCommand(room, { visible: false, background_image: '' }))); return; }
    await project.settled();                         // it may have been drawn a moment ago
    await loadBackground(bg);
    if (asked !== choice) return;                    // another one was chosen meanwhile
    // It starts repeated or not as the background itself is set; from then on the room's own boxes decide.
    const own = assets.get('backgrounds', bg);
    step(() => history.run(backgroundCommand(room, { visible: true, background_image: bg, tile_h: Boolean(own?.tile_horizontal), tile_v: Boolean(own?.tile_vertical) })));
  }

  function changed() {
    if (selected && !room.instances.includes(selected)) selected = null;
    assets.touch('rooms', name);
    draw();
    onChange();
  }
  function step(fn) { if (fn()) changed(); }
  function removeSelected() { if (selected && history.run(removeCommand(room, [selected]))) changed(); }
  function reorder(toFront) { if (selected && history.run(reorderCommand(room, selected, toFront))) changed(); }

  function draw() {
    const w = clampSize(room.width, 1024); const h = clampSize(room.height, 768);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = room.background_color || '#87CEEB';
    ctx.fillRect(0, 0, w, h);
    const layers = visibleLayers(room);
    const drawLayers = (foreground) => {
      for (const layer of layers) if (Boolean(layer.foreground) === foreground) drawLayer(ctx, layer, backgrounds.get(layer.background_image), w, h);
    };
    drawLayers(false);
    for (const t of room.tiles || []) {
      const image = backgrounds.get(t.background_name);
      if (image) ctx.drawImage(image, t.tile_x, t.tile_y, t.width, t.height, t.x, t.y, t.width, t.height);
    }
    for (const inst of room.instances || []) {
      const look = infoOf(objectOf(inst));
      const f = footprint(inst, look);
      ctx.save();
      ctx.globalAlpha = inst.visible === false ? 0.4 : 1;
      ctx.translate(f.x + f.w / 2, f.y + f.h / 2);
      ctx.rotate(((inst.rotation || 0) * Math.PI) / 180);
      if (look.image) ctx.drawImage(look.image, 0, 0, look.w, look.h, -f.w / 2, -f.h / 2, f.w, f.h);
      else {
        ctx.fillStyle = '#8890c0'; ctx.fillRect(-f.w / 2, -f.h / 2, f.w, f.h);
        ctx.fillStyle = '#fff'; ctx.font = '10px sans-serif'; ctx.fillText(String(objectOf(inst)).slice(0, 6), -f.w / 2 + 2, 4);
      }
      ctx.restore();
    }
    drawLayers(true);
    if (snapBox.checked) {
      const g = gridSize();
      ctx.beginPath();
      for (let x = g; x < w; x += g) { ctx.moveTo(x + 0.5, 0); ctx.lineTo(x + 0.5, h); }
      for (let y = g; y < h; y += g) { ctx.moveTo(0, y + 0.5); ctx.lineTo(w, y + 0.5); }
      ctx.strokeStyle = 'rgba(0,0,0,0.15)'; ctx.stroke();
    }
    if (selected) {
      const f = footprint(selected, infoOf(objectOf(selected)));
      ctx.strokeStyle = '#ff0000'; ctx.lineWidth = 2; ctx.strokeRect(f.x, f.y, f.w, f.h); ctx.lineWidth = 1;
    }
    for (const [input, value] of [[width, w], [height, h]]) if (document.activeElement !== input) input.value = value;
    color.value = /^#[0-9a-f]{6}$/i.test(room.background_color || '') ? room.background_color : '#87ceeb';
    drawBackgroundFields();
    undo.disabled = !history.canUndo; redo.disabled = !history.canRedo;
    del.disabled = front.disabled = back.disabled = !selected;
    erase.setAttribute('aria-pressed', String(tool === 'erase'));
    pan.setAttribute('aria-pressed', String(tool === 'pan'));
    const n = (room.instances || []).length;
    info.textContent = selected ? t('roomInfoSelected', { n, object: objectOf(selected), x: selected.x, y: selected.y }) : t('roomInfo', { n });
  }

  // ---- pointer gestures: one gesture is one undo step
  const point = (ev) => {
    const r = canvas.getBoundingClientRect();
    return [(ev.clientX - r.left) * (canvas.width / r.width), (ev.clientY - r.top) * (canvas.height / r.height)];
  };

  function paintAt(px, py) {
    const object = palette.value;
    if (!assets.has('objects', object) || px < 0 || py < 0 || px >= canvas.width || py >= canvas.height) return;
    const g = snapBox.checked ? gridSize() : 0;
    const cell = g ? `${snap(px, g)},${snap(py, g)}` : 'free';
    if (gesture.cells.has(cell) || (!g && gesture.cells.size)) return;
    gesture.cells.add(cell);
    // As on the desktop: a square whose corner an instance already covers stays as it is, so a row of 32 px
    // bricks dragged on a 16 px grid gets one brick every 32 px, not overlapping ones.
    if (g && instancesAt(room, snap(px, g), snap(py, g), infoOf).length) return;
    const look = infoOf(object);
    const inst = newInstance(object, snap(px, g) + look.ox, snap(py, g) + look.oy);
    if (room.instances?.some((i) => objectOf(i) === object && i.x === inst.x && i.y === inst.y)) return;   // no invisible duplicates
    gesture.added.push(inst);
    (room.instances ||= []).push(inst);
  }

  /** Paint every grid square between the last pointer position and this one: a quick drag skips squares
   *  between two pointer events, and a wall dragged along an edge must not have holes. */
  function paintAlong(px, py) {
    const [x0, y0] = gesture.last;
    const step = Math.max(1, (snapBox.checked ? gridSize() : 32) / 4);
    const n = Math.ceil(Math.hypot(px - x0, py - y0) / step);
    for (let k = 1; k <= n; k++) paintAt(x0 + (px - x0) * k / n, y0 + (py - y0) * k / n);
    gesture.last = [px, py];
  }

  function eraseAt(px, py) {
    const [hit] = instancesAt(room, px, py, infoOf);
    if (!hit) return;
    const command = removeCommand(room, [hit]);
    command.apply(room);
    gesture.removed.push(command);
  }

  // The fingers on the canvas; with two, or with "Scroll" on, a drag moves the view instead of editing.
  const fingers = new Map();
  const middle = () => { const ps = [...fingers.values()]; return [ps.reduce((s, p) => s + p[0], 0) / ps.length, ps.reduce((s, p) => s + p[1], 0) / ps.length]; };
  const startPan = () => { gesture = { kind: 'pan', from: middle(), scroll: [scroller.scrollLeft, scroller.scrollTop] }; };

  canvas.addEventListener('pointerdown', (ev) => {
    if (ev.pointerType === 'touch' || tool === 'pan') fingers.set(ev.pointerId, [ev.clientX, ev.clientY]);
    if (fingers.size >= 2) {                         // a second finger: what the first one did is undone, the view moves
      ev.preventDefault();
      canvas.setPointerCapture(ev.pointerId);
      if (gesture && gesture.kind !== 'pan') end(true);
      startPan();
      return;
    }
    if (tool === 'pan' && !gesture) {
      ev.preventDefault();
      canvas.setPointerCapture(ev.pointerId);
      startPan();
      return;
    }
    if (gesture || (ev.button !== 0 && ev.button !== 2)) return;
    ev.preventDefault();
    canvas.focus({ preventScroll: true });
    canvas.setPointerCapture(ev.pointerId);
    const [px, py] = point(ev);
    if (ev.button === 2 || tool === 'erase') {
      gesture = { kind: 'erase', removed: [] };
      eraseAt(px, py);
    } else {
      const pile = instancesAt(room, px, py, infoOf);
      if (pile.length) {
        // clicking the selected one again picks the instance under it
        const next = pile.includes(selected) ? pile[(pile.indexOf(selected) + 1) % pile.length] : pile[0];
        const keep = pile.includes(selected) ? selected : next;
        gesture = { kind: 'move', instance: keep, from: [keep.x, keep.y], start: [px, py], next, moved: false };
        selected = keep;
      } else {
        selected = null;
        gesture = { kind: 'paint', added: [], cells: new Set(), last: [px, py] };
        paintAt(px, py);
      }
    }
    draw();
  });

  canvas.addEventListener('pointermove', (ev) => {
    if (fingers.has(ev.pointerId)) fingers.set(ev.pointerId, [ev.clientX, ev.clientY]);
    if (!gesture) return;
    if (gesture.kind === 'pan') {
      const [mx, my] = middle();
      scroller.scrollLeft = gesture.scroll[0] - (mx - gesture.from[0]);
      scroller.scrollTop = gesture.scroll[1] - (my - gesture.from[1]);
      return;
    }
    const [px, py] = point(ev);
    if (gesture.kind === 'paint') paintAlong(px, py);
    else if (gesture.kind === 'erase') eraseAt(px, py);
    else {
      const dx = px - gesture.start[0]; const dy = py - gesture.start[1];
      if (!gesture.moved && Math.hypot(dx, dy) < 4) return;
      gesture.moved = true;
      const g = snapBox.checked ? gridSize() : 0;
      const look = infoOf(objectOf(gesture.instance));
      // the sprite's top-left lands on the grid; x, y keeps the origin offset
      gesture.instance.x = snap(gesture.from[0] - look.ox + dx + g / 2, g) + look.ox;
      gesture.instance.y = snap(gesture.from[1] - look.oy + dy + g / 2, g) + look.oy;
    }
    draw();
  });

  function end(cancelled) {
    const g = gesture;
    gesture = null;
    if (!g) return;
    let command = null;
    if (g.kind === 'paint' && g.added.length) command = addCommand(g.added);
    if (g.kind === 'erase' && g.removed.length) {
      command = { apply: (r) => g.removed.forEach((c) => c.apply(r)), revert: (r) => [...g.removed].reverse().forEach((c) => c.revert(r)) };
    }
    if (g.kind === 'move') {
      const to = [g.instance.x, g.instance.y];
      if (to[0] !== g.from[0] || to[1] !== g.from[1]) command = moveCommand([{ instance: g.instance, from: g.from, to }]);
      else if (!g.moved) selected = g.next;
    }
    if (command) {
      if (cancelled) command.revert(room); else { history.record(command); changed(); return; }
    }
    draw();
  }
  function lift(ev, cancelled) {
    fingers.delete(ev.pointerId);
    if (gesture?.kind === 'pan') {
      if (fingers.size) startPan(); else gesture = null;    // one finger left: it goes on scrolling from here
      return;
    }
    end(cancelled);
  }
  canvas.addEventListener('pointerup', (ev) => lift(ev, false));
  canvas.addEventListener('pointercancel', (ev) => lift(ev, true));
  canvas.addEventListener('contextmenu', (ev) => ev.preventDefault());

  canvas.addEventListener('keydown', (ev) => {
    const ctrl = ev.ctrlKey || ev.metaKey;
    const key = ev.key.toLowerCase();
    const arrows = { arrowleft: [-1, 0], arrowright: [1, 0], arrowup: [0, -1], arrowdown: [0, 1] };
    if (ctrl && key === 'z' && !ev.shiftKey) step(() => history.undo());
    else if (ctrl && (key === 'y' || key === 'z')) step(() => history.redo());
    else if (key === 'delete' || key === 'backspace') removeSelected();
    else if (arrows[key] && selected) {
      const d = ev.shiftKey || !snapBox.checked ? 1 : gridSize();
      step(() => history.run(moveCommand([{ instance: selected, from: [selected.x, selected.y], to: [selected.x + arrows[key][0] * d, selected.y + arrows[key][1] * d] }])));
    } else return;
    ev.preventDefault();
  });

  width.onchange = () => step(() => history.run(propertyCommand(room, 'width', clampSize(width.value, clampSize(room.width, 1024)))) || (draw(), false));
  height.onchange = () => step(() => history.run(propertyCommand(room, 'height', clampSize(height.value, clampSize(room.height, 768)))) || (draw(), false));
  color.onchange = () => step(() => history.run(propertyCommand(room, 'background_color', color.value)));
  picture.onchange = () => chooseBackground(picture.value);
  for (const [key, box] of Object.entries(flags)) box.onchange = () => step(() => history.run(backgroundCommand(room, { [key]: box.checked })));
  grid.onchange = snapBox.onchange = () => draw();

  await loadLooks();
  fillPalette();
  container.replaceChildren(root);
  if (fields) fields.replaceChildren(...properties);
  draw();
  return {
    name,
    async refreshAssets() { await loadLooks(); fillPalette(); draw(); },
    close() { root.remove(); if (fields?.contains(width)) fields.replaceChildren(); },
  };
}
