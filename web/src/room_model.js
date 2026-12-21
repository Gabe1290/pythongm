// Room editing as undoable commands on the room dict the desktop saves (rooms/<name>.json). Pure: no DOM.
// An instance is {object_name (older files: object), x, y, rotation, scale_x, scale_y, visible, ...}; x, y is the
// sprite's ORIGIN, so it is drawn at (x - origin_x, y - origin_y). Unknown keys are never dropped.

export const MIN_SIZE = 64;          // runtime/game_runner.py ROOM_MIN_DIMENSION / ROOM_MAX_DIMENSION
export const MAX_SIZE = 16384;

export const objectOf = (inst) => inst.object_name || inst.object;
export const clampSize = (v, fallback) => {
  const n = Math.trunc(Number(v));
  return Number.isFinite(n) && String(v).trim() !== '' ? Math.min(MAX_SIZE, Math.max(MIN_SIZE, n)) : fallback;
};
export const snap = (v, grid) => (grid > 0 ? Math.floor(v / grid) * grid : Math.round(v));
export const newInstance = (object, x, y) => ({ object_name: object, x, y, rotation: 0, scale_x: 1, scale_y: 1, visible: true });

const instances = (room) => (Array.isArray(room.instances) ? room.instances : (room.instances = []));

export function addCommand(added) {
  return {
    apply(room) { instances(room).push(...added); },
    revert(room) { room.instances = instances(room).filter((i) => !added.includes(i)); },
  };
}

export function removeCommand(room, gone) {
  const at = gone.map((i) => [instances(room).indexOf(i), i]).filter(([n]) => n >= 0).sort((a, b) => a[0] - b[0]);
  return {
    apply(r) { const out = new Set(at.map(([, i]) => i)); r.instances = instances(r).filter((i) => !out.has(i)); },
    revert(r) { for (const [n, i] of at) instances(r).splice(n, 0, i); },
  };
}

/** moves: [{instance, from: [x, y], to: [x, y]}] */
export function moveCommand(moves) {
  const set = (key) => () => { for (const m of moves) [m.instance.x, m.instance.y] = m[key]; };
  return { apply: set('to'), revert: set('from') };
}

/** toFront: drawn last (on top); otherwise first. */
export function reorderCommand(room, instance, toFront) {
  const from = instances(room).indexOf(instance);
  const to = toFront ? instances(room).length - 1 : 0;
  const move = (r, a, b) => { const [i] = instances(r).splice(a, 1); r.instances.splice(b, 0, i); };
  return from < 0 || from === to ? null : { apply: (r) => move(r, from, to), revert: (r) => move(r, to, from) };
}

export function propertyCommand(room, key, value) {
  const had = Object.hasOwn(room, key);
  const before = room[key];
  if (before === value) return null;
  return {
    apply(r) { r[key] = value; },
    revert(r) { if (had) r[key] = before; else delete r[key]; },
  };
}

const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const emptyLayer = () => ({ visible: false, foreground: false, background_image: '', x: 0, y: 0, tile_h: false, tile_v: false,
  hspeed: 0, vspeed: 0, stretch: false });

/** The room's eight background layers as the desktop edits them (_migrate_backgrounds in
 *  widgets/enhanced_properties_panel.py): the older single background becomes the first one. A single background
 *  that the game shows because every layer is hidden does too, so that what is edited is what is seen. */
export function backgroundLayers(room) {
  const saved = Array.isArray(room.backgrounds) && isObj(room.backgrounds[0]) ? room.backgrounds : [];
  const layers = saved.map((l) => (isObj(l) ? { ...l } : emptyLayer()));
  if (!layers.length || (room.background_image && !layers.some((l) => l.visible))) {
    layers[0] = emptyLayer();
    if (room.background_image) {
      Object.assign(layers[0], { visible: true, background_image: room.background_image,
        tile_h: room.tile_horizontal ?? false, tile_v: room.tile_vertical ?? false,
        hspeed: room.bg_hspeed ?? 0, vspeed: room.bg_vspeed ?? 0, stretch: room.bg_stretch ?? true });
    }
  }
  while (layers.length < 8) layers.push(emptyLayer());
  return layers.slice(0, 8);
}

/** Changes the first layer; the other seven are kept. A room without a picture there also forgets its older single
 *  background, which the game would show again as soon as no layer is visible. */
export function backgroundCommand(room, change) {
  const layers = backgroundLayers(room);
  if (Object.entries(change).every(([key, value]) => layers[0][key] === value)) return null;
  Object.assign(layers[0], change);
  const commands = [propertyCommand(room, 'backgrounds', layers)];
  if (!layers[0].background_image && room.background_image) commands.push(propertyCommand(room, 'background_image', ''));
  return {
    apply(r) { for (const c of commands) c.apply(r); },
    revert(r) { for (const c of commands) c.revert(r); },
  };
}

export class History {
  constructor(room, limit = 200) { this.room = room; this.done = []; this.undone = []; this.limit = limit; }

  /** Applies and records; a null command (nothing to do) returns false. */
  run(command) {
    if (!command) return false;
    command.apply(this.room);
    this.record(command);
    return true;
  }

  /** Records a command already applied (a paint stroke or a drag, shown live while it happened). */
  record(command) {
    this.done.push(command);
    if (this.done.length > this.limit) this.done.shift();
    this.undone = [];
  }

  get canUndo() { return this.done.length > 0; }
  get canRedo() { return this.undone.length > 0; }

  undo() { const c = this.done.pop(); if (!c) return false; c.revert(this.room); this.undone.push(c); return true; }
  redo() { const c = this.undone.pop(); if (!c) return false; c.apply(this.room); this.done.push(c); return true; }
}

/** Footprint in room pixels. info: {w, h, ox, oy} of the instance's object. */
export function footprint(instance, info) {
  return { x: instance.x - info.ox, y: instance.y - info.oy, w: info.w * Math.abs(instance.scale_x ?? 1), h: info.h * Math.abs(instance.scale_y ?? 1) };
}

/** Instances under a point, topmost first. */
export function instancesAt(room, x, y, infoOf) {
  return instances(room).filter((i) => {
    const f = footprint(i, infoOf(objectOf(i)));
    return x >= f.x && x < f.x + f.w && y >= f.y && y < f.y + f.h;
  }).reverse();
}
